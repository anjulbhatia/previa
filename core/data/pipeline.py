"""Load, validate and join the synthetic PreventIQ population tables.

The goal is deliberately simple: read the six CSVs, run a handful of obvious
data-quality checks, and produce one person-level table that the feature and
model code can consume without guessing column names.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from core import config

BASELINE_VISIT_NUMBER = 1


def load_tables(data_dir: Path | None = None) -> dict[str, pd.DataFrame]:
    """Read all six CSVs from ``data/v1`` into a dict of DataFrames."""
    data_dir = Path(data_dir or config.DATA_DIR)
    tables = {}
    for name, filename in config.TABLE_FILES.items():
        path = data_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing dataset file: {path}")
        tables[name] = pd.read_csv(path)
    return tables


def validate_tables(tables: dict[str, pd.DataFrame]) -> list[dict]:
    """Run basic key, duplicate, relationship and range checks.

    Returns a list of check results. Nothing is dropped automatically: invalid
    values are counted and reported so the data profile is honest.
    """
    checks: list[dict] = []

    def add(check: str, ok: bool, detail: str) -> None:
        checks.append({"check": check, "status": "pass" if ok else "warn", "detail": detail})

    for name, key in config.EXPECTED_KEYS.items():
        df = tables[name]
        add(f"{name}: has primary key {key}", key in df.columns, f"columns={len(df.columns)}")
        if key in df.columns:
            duplicates = int(df[key].duplicated().sum())
            add(f"{name}: unique {key}", duplicates == 0, f"duplicate keys={duplicates}")

    # Primary/foreign key relationships.
    known_people = set(tables["individuals"]["person_id"])
    for name in ["assessments", "family_history", "exposure_profiles", "screening_events", "engagement_outcomes"]:
        orphan_count = int((~tables[name]["person_id"].isin(known_people)).sum())
        add(f"{name}: person_id reference", orphan_count == 0, f"orphan rows={orphan_count}")

    # Dates.
    for name, column in [("assessments", "assessment_date"), ("screening_events", "event_date")]:
        parsed = pd.to_datetime(tables[name][column], errors="coerce")
        invalid = int(parsed.isna().sum())
        add(f"{name}: parse {column}", invalid == 0, f"invalid dates={invalid}")

    # Impossible values, reported rather than silently fixed.
    assessments = tables["assessments"]
    range_checks = {
        "bmi_kg_m2": (5, 80),
        "height_cm": (30, 250),
        "weight_kg": (1, 400),
        "systolic_bp_mmHg_if_measured": (50, 300),
        "diastolic_bp_mmHg_if_measured": (20, 200),
        "hba1c_percent_if_measured": (2, 20),
        "hemoglobin_g_dl_if_measured": (1, 25),
    }
    for column, (low, high) in range_checks.items():
        series = assessments[column].dropna()
        bad = int(((series < low) | (series > high)).sum())
        add(f"assessments: {column} range", bad == 0, f"outside [{low}, {high}]={bad}")

    age = tables["individuals"]["age_years"]
    bad_age = int(((age < 0) | (age > 120)).sum())
    add("individuals: age_years range", bad_age == 0, f"outside [0, 120]={bad_age}")

    return checks


def _assessment_for_inference(assessments: pd.DataFrame, use_baseline: bool) -> pd.DataFrame:
    """Pick one assessment per person.

    Baseline (visit 1) is the default for engagement modelling because the
    engagement table has no invitation timestamp. Using baseline avoids using
    follow-up measurements that may have been recorded after the invitation.
    """
    if use_baseline:
        selected = assessments[assessments["visit_number"] == BASELINE_VISIT_NUMBER]
        return selected.sort_values("assessment_date").drop_duplicates("person_id", keep="last")
    return (
        assessments.sort_values(["person_id", "assessment_date"])
        .groupby("person_id", as_index=False)
        .tail(1)
    )


def _screening_summary(screening_events: pd.DataFrame) -> pd.DataFrame:
    """Aggregate historical screening events to one row per person."""
    events = screening_events.copy()
    events["is_completed"] = events["attendance_status"].eq("completed").astype(int)
    events["is_missed"] = events["attendance_status"].eq("missed").astype(int)
    events["is_scheduled"] = events["attendance_status"].eq("scheduled").astype(int)
    events["is_cancelled"] = events["attendance_status"].eq("cancelled").astype(int)
    events["followup_completed"] = events["followup_status"].eq("completed").astype(int)
    events["followup_pending"] = events["followup_status"].eq("pending").astype(int)

    summary = events.groupby("person_id").agg(
        screening_events_total=("screening_event_id", "count"),
        screening_events_completed=("is_completed", "sum"),
        screening_events_missed=("is_missed", "sum"),
        screening_events_scheduled=("is_scheduled", "sum"),
        screening_events_cancelled=("is_cancelled", "sum"),
        screening_followup_completed=("followup_completed", "sum"),
        screening_followup_pending=("followup_pending", "sum"),
    )
    return summary.reset_index()


def build_person_level(tables: dict[str, pd.DataFrame], use_baseline: bool = True) -> pd.DataFrame:
    """Join demographics, family history, exposures, assessment and outcomes."""
    individuals = tables["individuals"].copy()
    family = tables["family_history"].drop(columns=["family_history_id"])
    exposure = tables["exposure_profiles"].drop(columns=["exposure_profile_id"])
    assessment = _assessment_for_inference(tables["assessments"], use_baseline)
    screening = _screening_summary(tables["screening_events"])
    engagement = tables["engagement_outcomes"].drop(
        columns=["outcome_record_id", "outcome_source"]
    )

    people = individuals.merge(family, on="person_id", how="left", validate="1:1")
    people = people.merge(exposure, on="person_id", how="left", validate="1:1")
    people = people.merge(assessment, on="person_id", how="left", validate="1:1")
    people = people.merge(screening, on="person_id", how="left", validate="1:1")
    people = people.merge(engagement, on="person_id", how="left", validate="1:1")

    count_columns = [c for c in people.columns if c.startswith("screening_") and c != "screening_event_count"]
    people[count_columns] = people[count_columns].fillna(0)

    if len(people) != len(individuals):
        raise ValueError(f"Person-level join changed row count: {len(people)} != {len(individuals)}")
    return people


def write_data_profile(
    tables: dict[str, pd.DataFrame],
    checks: list[dict],
    people: pd.DataFrame,
    path: Path | None = None,
) -> Path:
    """Write a readable markdown profile of the raw tables and target."""
    path = Path(path or config.REPORTS_DIR / "data_profile.md")
    path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Data Profile",
        "",
        "Generated from the synthetic PreventIQ population v1 dataset.",
        "All records are synthetic; outcomes are simulated, not observed.",
        "",
        "## Tables",
        "",
        "| Table | Rows | Columns | Duplicate rows | Columns with missing values |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, df in tables.items():
        missing_columns = int((df.isna().sum() > 0).sum())
        lines.append(f"| {name} | {len(df):,} | {len(df.columns)} | {df.duplicated().sum():,} | {missing_columns} |")

    lines += ["", "## Validation checks", "", "| Check | Status | Detail |", "|---|---|---|"]
    for check in checks:
        lines.append(f"| {check['check']} | {check['status']} | {check['detail']} |")

    lines += ["", "## Missingness (columns with nulls)", ""]
    for name, df in tables.items():
        nulls = df.isna().sum()
        nulls = nulls[nulls > 0]
        if nulls.empty:
            continue
        lines.append(f"### {name}")
        for column, count in nulls.items():
            lines.append(f"- `{column}`: {count:,} ({count / len(df):.1%})")
        lines.append("")

    target = config.TARGET_COLUMN
    invited = people[people[config.INVITATION_COLUMN].eq(True)]
    invitation_counts = people[config.INVITATION_COLUMN].value_counts(dropna=False)
    target_counts = invited[target].value_counts(dropna=False)

    lines += [
        "## Engagement target",
        "",
        f"- Target column: `{target}`",
        f"- Total people: {len(people):,}",
        f"- Invited people: {len(invited):,} ({len(invited) / len(people):.1%})",
        f"- Positive outcomes among invited: {int(invited[target].sum()):,} "
        f"({invited[target].mean():.1%})",
        "",
        "### Invitation status",
        "",
    ]
    lines += [f"- `{value}`: {count:,}" for value, count in invitation_counts.items()]
    lines += ["", "### Target distribution among invited people", ""]
    lines += [f"- `{value}`: {count:,}" for value, count in target_counts.items()]
    lines += [
        "",
        "## Modelling implications",
        "",
        "- People who were not invited cannot complete screening after an invitation, "
        "so the engagement models are trained on the invited subset only.",
        "- The baseline assessment is used because the engagement table has no invitation "
        "date. Post-invitation fields (acceptance, completion, follow-up, days-to-action) "
        "are excluded to avoid target leakage.",
        "- Synthetic outcomes may have been generated from the same self-reported context "
        "used as model input. Any performance number describes this simulation only.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def inspect_data(data_dir: Path | None = None, write_report: bool = True) -> dict:
    """Load, validate, join and optionally write the data profile."""
    tables = load_tables(data_dir)
    checks = validate_tables(tables)
    people = build_person_level(tables)
    report_path = write_data_profile(tables, checks, people) if write_report else None
    return {"tables": tables, "checks": checks, "people": people, "report_path": report_path}


if __name__ == "__main__":
    result = inspect_data()
    print("Loaded tables:")
    for name, df in result["tables"].items():
        print(f"  {name}: {df.shape}")
    warnings = [c for c in result["checks"] if c["status"] != "pass"]
    print(f"\nValidation warnings: {len(warnings)}")
    for warning in warnings:
        print(f"  - {warning['check']}: {warning['detail']}")
    print(f"\nPerson-level table: {result['people'].shape}")
    print(f"Data profile written to: {result['report_path']}")
