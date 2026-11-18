"""Shared service layer for the API, dashboard, MCP server and evals.

Every interface (FastAPI, Streamlit, FastMCP, Next.js via the API) calls these
functions so that data loading, rule-based prioritisation, ML inference and
explanation stay consistent.

Design rules
------------
- The rule engine answers "who may benefit and why" (priority).
- The ML model answers "how likely is simulated engagement" (a separate task).
- A high engagement probability never lowers preventive priority.
- The dataset and every outcome are synthetic.
"""

from __future__ import annotations

import json
import threading
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

from core import config
from core import constants as C
from core import messages
from core.analysis.segments import cohort_is_small, segment_table
from core.data.pipeline import build_person_level, load_tables, validate_tables
from core.engine import Factor, Individual, RiskResult, assess
from core.explainability import (
    ebm_local_explanation,
    logistic_local_explanation,
)
from core.features import build_feature_frame
from core.utils import is_missing, read_json, to_bool, to_date, to_number

try:
    from core.models import load_model
except Exception:  # pragma: no cover - joblib should be present
    load_model = None


# --------------------------------------------------------------------------- #
# Assessment-column -> canonical food-group mapping
# --------------------------------------------------------------------------- #
# The synthetic assessment stores 12 consumed/not-consumed flags. The engine
# uses 13 child groups and a 10-group adult proxy. This mapping is an explicit
# prototype approximation, documented in docs/evals.md and TECHNICAL_NOTES.
DIET_COLUMN_GROUPS: dict[str, list[str]] = {
    "diet_grains_roots_tubers_consumed_24h": ["Cereals & millets", "Roots & tubers", "Vegetables"],
    "diet_pulses_legumes_consumed_24h": ["Pulses & legumes"],
    "diet_nuts_seeds_consumed_24h": ["Nuts & oilseeds"],
    "diet_dairy_consumed_24h": ["Milk & milk products"],
    "diet_meat_poultry_consumed_24h": ["Flesh foods (meat/fish/poultry)"],
    "diet_fish_seafood_consumed_24h": ["Flesh foods (meat/fish/poultry)"],
    "diet_eggs_consumed_24h": ["Eggs"],
    "diet_dark_green_leafy_vegetables_consumed_24h": ["Green leafy vegetables", "Vegetables"],
    "diet_other_vitamin_a_fruits_veg_consumed_24h": [
        "Vitamin-A rich fruits/vegetables",
        "Other vegetables",
        "Vegetables",
    ],
    "diet_other_vegetables_consumed_24h": ["Other vegetables", "Vegetables"],
    "diet_other_fruits_consumed_24h": ["Fruits"],
    "diet_oils_fats_consumed_24h": ["Fats & oils"],
    "diet_sweets_sugary_drinks_consumed_24h": ["Sugar & jaggery"],
}

FAMILY_HISTORY_COLUMNS = {
    "first_degree_diabetes": "diabetes",
    "first_degree_hypertension": "hypertension",
    "first_degree_cardiovascular_disease": "cardiovascular disease",
    "family_history_anaemia": "anaemia",
    "family_history_obesity": "obesity",
}

POPULATION_FILTERS = {
    "age_band": "age_band",
    "sex": "sex",
    "language": "preferred_language",
    "settlement": "settlement_type_simulated",
    "nationality": "nationality_group_simulated",
    "consent": "outreach_consent_status",
}


# --------------------------------------------------------------------------- #
# Runtime state
# --------------------------------------------------------------------------- #
@dataclass
class RuntimeState:
    tables: dict[str, pd.DataFrame] = field(default_factory=dict)
    people: pd.DataFrame | None = None
    people_index: pd.DataFrame | None = None
    checks: list[dict] = field(default_factory=list)
    model: Any = None
    model_name: str = config.DEFAULT_MODEL
    metadata: dict = field(default_factory=dict)
    comparison: dict = field(default_factory=dict)
    importance: dict = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


_LOCK = threading.Lock()
_STATE: RuntimeState | None = None


def _read_json(path: Path) -> dict:
    return read_json(path, default={})


def _add_screening_dates(people: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    """Attach last completed and last any screening event dates per person."""
    frame = events.copy()
    frame["event_date"] = pd.to_datetime(frame["event_date"], errors="coerce")
    completed = frame[frame["attendance_status"].eq("completed")]

    if not completed.empty:
        last_completed = (
            completed.groupby("person_id")["event_date"].max().rename("last_completed_screening_date")
        )
        people = people.merge(last_completed, on="person_id", how="left", validate="1:1")
    else:
        people["last_completed_screening_date"] = pd.NaT

    last_any = frame.groupby("person_id")["event_date"].max().rename("last_any_screening_date")
    people = people.merge(last_any, on="person_id", how="left", validate="1:1")
    return people


def get_state(force: bool = False) -> RuntimeState:
    """Load and cache the dataset, models and reports for the current process."""
    global _STATE
    if _STATE is not None and not force:
        return _STATE

    with _LOCK:
        if _STATE is not None and not force:
            return _STATE

        state = RuntimeState()
        try:
            state.tables = load_tables()
            state.checks = validate_tables(state.tables)
            people = build_person_level(state.tables)
            people = _add_screening_dates(people, state.tables["screening_events"])
            state.people = people
            state.people_index = people.set_index("person_id", drop=False)
        except Exception as exc:  # captured for /health instead of crashing
            state.errors.append(f"data: {exc}")

        state.comparison = _read_json(config.REPORTS_DIR / "model_comparison.json")
        state.importance = _read_json(config.REPORTS_DIR / "feature_importance.json")

        active = state.comparison.get("active_model", config.DEFAULT_MODEL)
        state.model_name = active
        metadata_path = config.ARTIFACTS_DIR / active / "metadata.json"
        model_path = config.ARTIFACTS_DIR / active / "model.joblib"
        state.metadata = _read_json(metadata_path)

        if load_model is not None and model_path.exists():
            try:
                state.model = load_model(model_path)
            except Exception as exc:
                state.errors.append(f"model: {exc}")
        else:
            state.errors.append(f"model artifact missing: {model_path}")

        _STATE = state
        return state


def reset_state() -> None:
    """Drop the cached runtime state (used by tests)."""
    global _STATE
    _STATE = None


# --------------------------------------------------------------------------- #
# Person conversion
# --------------------------------------------------------------------------- #
# Shared coercion helpers live in core.utils; keep _bool alias for readability.
_bool = to_bool


def diet_groups_for_row(row: pd.Series, is_child: bool) -> dict[str, float]:
    """Approximate food-group intakes from the 12 synthetic consumption flags."""
    canonical = C.CHILD_DDS_GROUPS if is_child else C.ADULT_DDS_GROUPS
    groups = {group: 0.0 for group in canonical}
    for column, mapped in DIET_COLUMN_GROUPS.items():
        if column not in row.index or not _bool(row.get(column)):
            continue
        for group in mapped:
            if group in groups:
                groups[group] = 10.0
    return groups


def family_history_for_row(row: pd.Series) -> list[str]:
    return [
        label
        for column, label in FAMILY_HISTORY_COLUMNS.items()
        if column in row.index and _bool(row.get(column))
    ]


def _date_or_none(value: Any) -> date | None:
    parsed = to_date(value)
    if parsed is not None:
        return parsed
    # Fall back to pandas' flexible parsing for exotic formats.
    if is_missing(value):
        return None
    try:
        parsed_ts = pd.to_datetime(value)
    except Exception:
        return None
    if pd.isna(parsed_ts):
        return None
    return parsed_ts.date()


def _location_type(row: pd.Series) -> str:
    settlement = str(row.get("settlement_type_simulated", "urban")).lower()
    return "rural" if settlement in {"remote", "rural"} else "urban"


def individual_from_row(row: pd.Series) -> Individual:
    """Convert one person-level dataset row into the rule-engine input."""
    age = float(row.get("age_years") or 0)
    is_child = age < 18

    def number(column: str) -> float | None:
        numeric = to_number(row.get(column))
        return float(numeric) if numeric is not None else None

    return Individual(
        name=str(row.get("person_id", "unknown")),
        age_years=age,
        sex=str(row.get("sex", "male")).lower(),
        height_cm=number("height_cm"),
        weight_kg=number("weight_kg"),
        waist_cm=number("waist_circumference_cm"),
        diet_groups=diet_groups_for_row(row, is_child),
        family_history=family_history_for_row(row),
        last_visit_date=_date_or_none(row.get("last_completed_screening_date")),
        location_type=_location_type(row),
        as_of=config.AS_OF_DATE,
    )


def get_person(person_id: str) -> pd.Series | None:
    state = get_state()
    if state.people_index is None:
        return None
    key = person_id.upper() if person_id.lower().startswith("p") else person_id
    for candidate in (person_id, key):
        if candidate in state.people_index.index:
            return state.people_index.loc[candidate]
    return None


# --------------------------------------------------------------------------- #
# ML inference
# --------------------------------------------------------------------------- #
def engagement_features(rows: pd.DataFrame) -> pd.DataFrame:
    return build_feature_frame(rows)


def predict_engagement(rows: pd.DataFrame) -> list[float] | None:
    """Return model probabilities for person-level rows, or None if unavailable."""
    state = get_state()
    if state.model is None or rows.empty:
        return None
    features = engagement_features(rows)
    probabilities = state.model.predict_proba(features)[:, 1]
    return [float(p) for p in probabilities]


def local_explanation(rows: pd.DataFrame, top_n: int = 8) -> list[dict]:
    state = get_state()
    if state.model is None or rows.empty:
        return []
    features = engagement_features(rows.iloc[[0]])
    try:
        if state.model_name == "ebm":
            return ebm_local_explanation(state.model, features, top_n=top_n)
        return logistic_local_explanation(state.model, features, top_n=top_n)
    except Exception as exc:  # explanation must not break assessment
        return [{"feature": "unavailable", "contribution": 0.0, "note": str(exc)}]


# --------------------------------------------------------------------------- #
# Serialisation helpers
# --------------------------------------------------------------------------- #
def factor_dict(factor: Factor) -> dict:
    return {
        "label": factor.label,
        "detail": factor.detail,
        "weight": factor.weight,
        "direction": factor.direction,
    }


def result_dict(result: RiskResult) -> dict:
    pathway = result.pathway
    return {
        "age_group": result.age_group,
        "risk_score": result.risk_score,
        "risk_level": result.risk_level,
        "bmi": result.bmi,
        "bmi_category": result.bmi_category,
        "waist_elevated": result.waist_elevated,
        "dds_score": result.dds_score,
        "dds_max": result.dds_max,
        "dds_status": result.dds_status,
        "care_gap_status": result.care_gap_status,
        "care_gap_reason": result.care_gap_reason,
        "next_due_date": result.next_due_date.isoformat() if result.next_due_date else None,
        "factors": [factor_dict(f) for f in result.factors],
        "pathway": asdict(pathway) if pathway else None,
        "safeguards_notes": result.safeguards_notes,
        "data_quality_notes": result.data_quality_notes,
    }


def demographic_summary(row: pd.Series) -> dict:
    return {
        "person_id": row.get("person_id"),
        "age_years": _number(row.get("age_years")),
        "age_band": row.get("age_band"),
        "sex": row.get("sex"),
        "preferred_language": row.get("preferred_language"),
        "nationality_group": row.get("nationality_group_simulated"),
        "settlement_type": row.get("settlement_type_simulated"),
        "household_size": _number(row.get("household_size")),
        "preferred_contact_channel": row.get("preferred_contact_channel"),
        "outreach_consent_status": row.get("outreach_consent_status"),
        "reported_access_barrier": row.get("reported_access_barrier"),
        "insurance_access_category": row.get("insurance_access_category"),
    }


def _number(value: Any) -> float | int | None:
    return to_number(value)


def health_measurements(row: pd.Series) -> dict:
    return {
        "height_cm": _number(row.get("height_cm")),
        "weight_kg": _number(row.get("weight_kg")),
        "bmi": _number(row.get("bmi_kg_m2")),
        "waist_cm": _number(row.get("waist_circumference_cm")),
        "diet_diversity_score_12_groups": _number(row.get("diet_diversity_score_12_groups")),
        "systolic_bp_mmHg": _number(row.get("systolic_bp_mmHg_if_measured")),
        "diastolic_bp_mmHg": _number(row.get("diastolic_bp_mmHg_if_measured")),
        "hba1c_percent": _number(row.get("hba1c_percent_if_measured")),
        "hemoglobin_g_dl": _number(row.get("hemoglobin_g_dl_if_measured")),
        "last_completed_screening_date": (
            last_screened.isoformat() if (last_screened := _date_or_none(row.get("last_completed_screening_date"))) else None
        ),
    }


def screening_history(row: pd.Series) -> dict:
    keys = [
        "screening_event_count",
        "screening_events_total",
        "screening_events_completed",
        "screening_events_missed",
        "screening_events_scheduled",
        "screening_events_cancelled",
        "screening_followup_completed",
        "screening_followup_pending",
    ]
    return {key: int(row.get(key) or 0) for key in keys}


def message_for(result: RiskResult, row: pd.Series, language: str = "en") -> dict:
    language = language if language in messages.LANGUAGES else "en"
    audience = "caregiver" if result.age_group == "child" else "adult"
    codes: list[str] = []
    labels = " ".join(f.label.lower() for f in result.factors)
    if "diet diversity" in labels:
        codes.append("low_dds")
    if "overdue" in labels:
        codes.append("overdue")
    if any(word in labels for word in ("obesity", "overweight", "underweight")):
        codes.append("weight")
    if "family history" in labels:
        codes.append("family_history")
    reason = messages.reasons_for(codes, language)
    text = messages.build_message(
        audience, result.risk_level, language, str(row.get("person_id", "you")), reason
    )
    return {
        "language": language,
        "language_label": messages.LANGUAGES[language],
        "audience": audience,
        "reason_codes": codes,
        "text": text,
        "note": C.MESSAGE_REVIEW_NOTE,
    }


def compact_assessment(result: dict) -> dict:
    """Standardised compact assessment row shared by API, MCP and batch outputs."""
    return {
        "person_id": result["person"]["person_id"],
        "age_years": result["person"]["age_years"],
        "sex": result["person"]["sex"],
        "priority_score": result["priority"]["score"],
        "priority_band": result["priority"]["band"],
        "care_gap": result["priority"]["care_gap"],
        "pathway": result["priority"]["pathway"],
        "engagement_probability": result["engagement"]["probability"],
    }


# --------------------------------------------------------------------------- #
# Assessment
# --------------------------------------------------------------------------- #
def assess_person(person_id: str, language: str = "en", model_name: str | None = None) -> dict | None:
    """Full combined assessment for one synthetic person."""
    row = get_person(person_id)
    if row is None:
        return None

    individual = individual_from_row(row)
    result = assess(individual)

    frame = row.to_frame().T
    probabilities = predict_engagement(frame)
    probability = probabilities[0] if probabilities else None

    state = get_state()
    metadata = state.metadata
    result_payload = result_dict(result)

    return {
        "person": demographic_summary(row),
        "measurements": health_measurements(row),
        "screening_history": screening_history(row),
        "rule_engine": result_payload,
        "priority": {
            "score": result.risk_score,
            "band": result.risk_level,
            "care_gap": result.care_gap_status,
            "pathway": result.pathway.label if result.pathway else None,
            "note": C.PRIORITY_NOTE,
        },
        "engagement": {
            "probability": probability,
            "model_name": metadata.get("model_name", state.model_name),
            "model_version": metadata.get("model_version"),
            "active_model": state.model_name,
            "top_factors": local_explanation(frame) if probability is not None else [],
            "note": C.ENGAGEMENT_NOTE if probability is not None else C.ENGAGEMENT_UNAVAILABLE_NOTE,
        },
        "message": message_for(result, row, language),
        "synthetic_data": C.SYNTHETIC_DATA,
        "synthetic_warning": C.SYNTHETIC_DATA_WARNING,
        "disclaimer": C.DISCLAIMER,
    }


# --------------------------------------------------------------------------- #
# Population
# --------------------------------------------------------------------------- #
def filter_people(filters: dict[str, Any] | None = None) -> pd.DataFrame:
    state = get_state()
    if state.people is None:
        raise RuntimeError("Dataset not loaded")
    frame = state.people
    if not filters:
        return frame
    mask = pd.Series(True, index=frame.index)
    for key, value in filters.items():
        column = POPULATION_FILTERS.get(key, key)
        if value is None or value == "" or column not in frame.columns:
            continue
        values = value if isinstance(value, (list, tuple, set)) else [value]
        mask &= frame[column].isin(list(values))
    return frame[mask]


def scan_population(
    filters: dict[str, Any] | None = None,
    sample_size: int | None = config.DEFAULT_SAMPLE_SIZE,
    with_ml: bool = True,
) -> pd.DataFrame:
    """Assess a deterministic sample (or all rows) and return a scan table."""
    frame = filter_people(filters)
    total = len(frame)
    if sample_size and total > sample_size:
        frame = frame.sample(n=sample_size, random_state=config.RANDOM_SEED)

    probabilities = predict_engagement(frame) if with_ml else None
    records: list[dict] = []
    for position, (_, row) in enumerate(frame.iterrows()):
        individual = individual_from_row(row)
        result = assess(individual)
        probability = probabilities[position] if probabilities else None
        records.append(
            {
                "person_id": row.get("person_id"),
                "age_years": row.get("age_years"),
                "age_group": result.age_group,
                "age_band": row.get("age_band"),
                "sex": row.get("sex"),
                "preferred_language": row.get("preferred_language"),
                "settlement_type": row.get("settlement_type_simulated"),
                "risk_score": result.risk_score,
                "risk_level": result.risk_level,
                "care_gap": result.care_gap_status,
                "pathway": result.pathway.label if result.pathway else None,
                "dds_status": result.dds_status,
                "bmi_category": result.bmi_category,
                "engagement_probability": probability,
                "engagement_band": _engagement_band(probability),
            }
        )

    scan = pd.DataFrame(records)
    scan.attrs["total_in_filter"] = total
    scan.attrs["sampled"] = len(scan)
    return scan


def _engagement_band(probability: float | None) -> str:
    if probability is None:
        return "unknown"
    if probability >= 0.66:
        return "high"
    if probability >= 0.4:
        return "moderate"
    return "low"


def population_summary(
    filters: dict[str, Any] | None = None,
    sample_size: int | None = config.DEFAULT_SAMPLE_SIZE,
) -> dict:
    scan = scan_population(filters=filters, sample_size=sample_size)
    n = len(scan)
    total = int(scan.attrs.get("total_in_filter", n))

    records = scan.to_dict("records")
    segments = {
        "age_group": segment_table(records, lambda r: r["age_group"]),
        "sex": segment_table(records, lambda r: r["sex"]),
        "location": segment_table(records, lambda r: r["settlement_type"]),
        "language": segment_table(records, lambda r: r["preferred_language"]),
    }

    risk_distribution = scan["risk_level"].value_counts().to_dict()
    gap_distribution = scan["care_gap"].value_counts().to_dict()
    pathway_distribution = scan["pathway"].value_counts().to_dict()
    engagement_distribution = scan["engagement_band"].value_counts().to_dict()

    high = int((scan["risk_level"] == "high").sum())
    overdue = int((scan["care_gap"] == C.CARE_GAP_STATUS["OVERDUE"]).sum())
    child_pathway = int(scan["pathway"].fillna("").str.contains("Well-Child").sum())
    adult_pathway = int(scan["pathway"].fillna("").str.contains("Adult").sum())

    return {
        "total_individuals": total,
        "sampled_individuals": n,
        "sample_note": (
            f"Distributions computed on a deterministic sample of {n:,} of {total:,} people."
            if n < total
            else "Distributions computed on all matching people."
        ),
        "small_cohort": cohort_is_small(n),
        "kpis": {
            "high_priority": high,
            "high_priority_pct": round(high / n * 100, 1) if n else 0.0,
            "care_gaps": overdue,
            "care_gaps_pct": round(overdue / n * 100, 1) if n else 0.0,
            "well_child_candidates": child_pathway,
            "adult_screening_candidates": adult_pathway,
            "mean_priority_score": round(float(scan["risk_score"].mean()), 1) if n else None,
            "mean_engagement_probability": (
                round(float(scan["engagement_probability"].dropna().mean()), 3)
                if n and scan["engagement_probability"].notna().any()
                else None
            ),
        },
        "risk_distribution": {k: int(v) for k, v in risk_distribution.items()},
        "care_gap_distribution": {k: int(v) for k, v in gap_distribution.items()},
        "pathway_distribution": {k: int(v) for k, v in pathway_distribution.items()},
        "engagement_distribution": {k: int(v) for k, v in engagement_distribution.items()},
        "segments": segments,
        "synthetic_warning": C.SYNTHETIC_POPULATION_WARNING,
        "disclaimer": C.DISCLAIMER,
    }


def search_people(query: str = "", limit: int = 20) -> list[dict]:
    frame = filter_people()
    if query:
        q = query.strip()
        matches = frame[frame["person_id"].str.upper().str.contains(q.upper(), na=False)]
    else:
        matches = frame
    matches = matches.head(limit)
    return [demographic_summary(row) for _, row in matches.iterrows()]


# --------------------------------------------------------------------------- #
# Reports and status
# --------------------------------------------------------------------------- #
def model_info() -> dict:
    state = get_state()
    metadata = state.metadata or {}
    return {
        "active_model": state.model_name,
        "model_name": metadata.get("model_name", state.model_name),
        "model_version": metadata.get("model_version"),
        "training_date_utc": metadata.get("training_date_utc"),
        "target": metadata.get("target"),
        "target_definition": metadata.get("target_definition"),
        "feature_set_version": metadata.get("feature_set_version"),
        "training_rows": metadata.get("training_rows"),
        "synthetic_data_warning": metadata.get("synthetic_data_warning"),
    }


def model_metrics() -> dict:
    state = get_state()
    comparison = state.comparison or {}
    return {
        "generated_at_utc": comparison.get("generated_at_utc"),
        "target": comparison.get("target"),
        "target_population": comparison.get("target_population"),
        "split": comparison.get("split"),
        "active_model": comparison.get("active_model", state.model_name),
        "selection_note": comparison.get("selection_note"),
        "models": comparison.get("models", {}),
        "limitations": comparison.get("limitations", []),
        "synthetic_data_caveat": comparison.get("synthetic_data_caveat"),
    }


def feature_importance(model_name: str | None = None) -> dict:
    state = get_state()
    name = model_name or state.model_name
    return (state.importance or {}).get(name, {})


def subgroup_report() -> dict:
    return _read_json(config.REPORTS_DIR / "subgroup_evaluation.json")


def latest_evals() -> dict:
    return _read_json(config.REPORTS_DIR / "ml_evals.json")


def health() -> dict:
    state = get_state()
    return {
        "status": "ok" if not state.errors else "degraded",
        "data_loaded": state.people is not None,
        "model_loaded": state.model is not None,
        "active_model": state.model_name,
        "target": config.TARGET_COLUMN,
        "as_of_date": config.AS_OF_DATE.isoformat(),
        "synthetic_data": True,
        "errors": state.errors,
    }


def counts_by(scan: pd.DataFrame, column: str) -> dict[str, int]:
    if column not in scan:
        return {}
    return {str(k): int(v) for k, v in Counter(scan[column]).items()}
