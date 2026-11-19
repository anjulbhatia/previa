"""Previa ML — Streamlit data app for model testing and quick evaluation.

Run from the repository root:

    streamlit run dashboard/app.py

The app is deliberately one screen with tabs: an all-at-once view of the
population, the ML model, calibration, safeguards, individual cases, the eval
suite and the operational SQLite store.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import plotly.express as px
import streamlit as st

from core import config
from core import constants as C
from core import db
from dashboard import data

st.set_page_config(
    page_title="Previa ML — Model Studio",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.4rem; padding-bottom: 3rem; }
    [data-testid="stMetric"] {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 0.8rem 1rem;
    }
    [data-testid="stMetricLabel"] { color: #475569; }
    .previa-hero {
        background: linear-gradient(135deg, #0f766e 0%, #134e4a 55%, #0f172a 100%);
        color: white;
        padding: 1.4rem 1.6rem;
        border-radius: 16px;
        margin-bottom: 1rem;
    }
    .previa-hero h1 { color: white; margin: 0 0 .25rem 0; font-size: 1.9rem; }
    .previa-hero p { color: #ccfbf1; margin: 0; }
    .previa-pill {
        display: inline-block; padding: .15rem .55rem; border-radius: 999px;
        font-size: .75rem; font-weight: 600; margin-right: .35rem;
        background: #ecfeff; color: #155e75; border: 1px solid #a5f3fc;
    }
    .previa-note { color: #64748b; font-size: .85rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
RISK_COLORS = {"low": "#0e7490", "moderate": "#d97706", "high": "#be123c"}
GAP_COLORS = {
    C.CARE_GAP_STATUS["UP_TO_DATE"]: "#0f766e",
    C.CARE_GAP_STATUS["DUE_SOON"]: "#d97706",
    C.CARE_GAP_STATUS["OVERDUE"]: "#be123c",
    C.CARE_GAP_STATUS["UNKNOWN"]: "#64748b",
}


def bar(counts: dict, title: str, color_map: dict | None = None, horizontal: bool = False):
    if not counts:
        st.caption("No data.")
        return
    frame = pd.DataFrame({"category": list(counts.keys()), "count": list(counts.values())})
    frame = frame.sort_values("count", ascending=horizontal)
    if horizontal:
        fig = px.bar(frame, x="count", y="category", orientation="h", title=title)
    else:
        fig = px.bar(frame, x="category", y="count", title=title, color="category")
    if color_map:
        fig.update_traces(marker_color=[color_map.get(c, "#0f766e") for c in frame["category"]])
    fig.update_layout(
        showlegend=False,
        height=330,
        margin=dict(l=10, r=10, t=45, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, width="stretch")


def short_feature(name: str) -> str:
    for prefix in ("numeric__", "categorical__", "boolean__"):
        name = name.replace(prefix, "")
    return name.replace("_", " ")


def status_badge(status: str) -> str:
    return {"pass": "✅ PASS", "warn": "⚠️ WARN", "fail": "❌ FAIL"}.get(
        str(status).lower(), str(status)
    )


def check_status(value: str) -> str:
    return "✅" if value == "pass" else ("⚠️" if value == "warn" else "❌")


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
health = data.health()
options = data.filter_options()

with st.sidebar:
    st.markdown("### Previa ML")
    st.caption("Explainable prevention · synthetic data only")
    st.markdown(
        f"<span class='previa-pill'>{health['status'].upper()}</span>"
        f"<span class='previa-pill'>{health['active_model']}</span>",
        unsafe_allow_html=True,
    )
    if health.get("errors"):
        st.error("; ".join(health["errors"]))
    st.divider()
    st.markdown("#### Population sample")
    sample_size = st.slider("Rows to score", 250, 5000, 1500, step=250)
    st.caption("Rule engine + engagement model are run on a deterministic sample.")

    st.markdown("#### Filters")
    filters: dict[str, list[str]] = {}
    for key, label in [
        ("age_band", "Age band"),
        ("sex", "Sex"),
        ("language", "Preferred language"),
        ("settlement", "Settlement"),
        ("nationality", "Nationality group"),
        ("consent", "Outreach consent"),
    ]:
        values = st.multiselect(label, options.get(key, []))
        if values:
            filters[key] = values

    st.divider()
    if st.button("↻ Refresh cached data", width="stretch"):
        data.clear_caches()
        st.rerun()
    st.caption("Model artifacts and reports are read from disk.")

filters_key = json.dumps(filters, sort_keys=True)
summary = data.population(filters_key, sample_size)
scan = data.scan(filters_key, sample_size)
kpis = summary["kpis"]

# --------------------------------------------------------------------------- #
# Header + KPIs
# --------------------------------------------------------------------------- #
st.markdown(
    """
    <div class="previa-hero">
      <h1>Previa ML — Model Studio</h1>
      <p>Population prioritisation, engagement prediction, calibration and
      safeguards in one place. All data is synthetic; outcomes are simulated.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if summary.get("small_cohort"):
    st.warning(
        "Small filtered cohort: segment rates are unstable. Increase the sample or "
        "loosen filters before drawing conclusions."
    )

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Matching people", f"{summary['total_individuals']:,}")
k2.metric("Scored sample", f"{summary['sampled_individuals']:,}")
k3.metric("High priority", f"{kpis['high_priority_pct']}%", f"{kpis['high_priority']:,} people")
k4.metric("Overdue care", f"{kpis['care_gaps_pct']}%", f"{kpis['care_gaps']:,} people")
k5.metric("Well-Child candidates", f"{kpis['well_child_candidates']:,}")
k6.metric("Adult screening candidates", f"{kpis['adult_screening_candidates']:,}")

st.caption(summary["sample_note"])

(
    tab_overview,
    tab_model,
    tab_data,
    tab_cases,
    tab_safeguards,
    tab_evals,
    tab_admin,
) = st.tabs(
    [
        "Overview",
        "Model",
        "Data",
        "Case explorer",
        "Safeguards",
        "Evals",
        "DB / Admin",
    ]
)

# --------------------------------------------------------------------------- #
# Overview
# --------------------------------------------------------------------------- #
with tab_overview:
    left, right = st.columns(2)
    with left:
        bar(summary["risk_distribution"], "Priority band distribution", RISK_COLORS)
    with right:
        bar(summary["care_gap_distribution"], "Care-gap status", GAP_COLORS)

    left, right = st.columns(2)
    with left:
        bar(summary["pathway_distribution"], "Recommended pathway", horizontal=True)
    with right:
        bar(
            summary["engagement_distribution"],
            "Simulated engagement probability band",
            {"low": "#be123c", "moderate": "#d97706", "high": "#0f766e", "unknown": "#64748b"},
        )

    st.markdown("#### Segment reach")
    segment_frames = []
    for label, rows in summary["segments"].items():
        frame = pd.DataFrame(rows)
        if frame.empty:
            continue
        frame.insert(0, "segment_by", label)
        segment_frames.append(frame)
    if segment_frames:
        st.dataframe(
            pd.concat(segment_frames, ignore_index=True),
            width="stretch",
            hide_index=True,
        )
    st.info(
        "Priority is a deterministic ranking weight. Engagement probability is a "
        "separate simulated prediction and never lowers preventive priority."
    )

# --------------------------------------------------------------------------- #
# Model
# --------------------------------------------------------------------------- #
metrics = data.model_metrics()
model_importance = data.feature_importance(metrics.get("active_model"))

with tab_model:
    info = data.model_info()
    a, b, c, d = st.columns(4)
    a.metric("Active model", info.get("model_name") or "n/a")
    a.caption(f"version {info.get('model_version') or 'n/a'}")
    b.metric("Target", "Engagement")
    b.caption(str(info.get("target") or "n/a"))
    c.metric("Feature set", str(info.get("feature_set_version") or "n/a"))
    d.metric("Training rows", f"{info.get('training_rows') or 0:,}")
    st.warning(info.get("synthetic_data_warning") or "Synthetic data only.")

    rows = []
    for name, payload in (metrics.get("models") or {}).items():
        for split_name in ("validation", "test"):
            overall = (payload.get(split_name) or {}).get("overall") or {}
            if not overall:
                continue
            rows.append(
                {
                    "model": name,
                    "split": split_name,
                    "n": overall.get("n"),
                    "ROC-AUC": round(overall.get("roc_auc") or 0, 3),
                    "PR-AUC": round(overall.get("pr_auc") or 0, 3),
                    "Brier": round(overall.get("brier_score") or 0, 3),
                    "ECE": round(overall.get("calibration_error") or 0, 3),
                    "Precision": round(overall.get("precision") or 0, 3),
                    "Recall": round(overall.get("recall") or 0, 3),
                    "F1": round(overall.get("f1") or 0, 3),
                }
            )
    if rows:
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    left, right = st.columns(2)
    with left:
        for name, payload in (metrics.get("models") or {}).items():
            curve = ((payload.get("test") or {}).get("overall") or {}).get(
                "calibration_curve"
            ) or []
            if not curve:
                continue
            frame = pd.DataFrame(curve)
            fig = px.line(
                frame,
                x="mean_predicted",
                y="actual_rate",
                markers=True,
                title=f"Calibration — {name} (test)",
            )
            fig.add_shape(type="line", x0=0, y0=0, x1=1, y1=1, line=dict(dash="dash"))
            fig.update_layout(
                height=330,
                margin=dict(l=10, r=10, t=45, b=10),
                xaxis_title="Mean predicted probability",
                yaxis_title="Observed engagement rate",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, width="stretch")
    with right:
        for name, payload in (metrics.get("models") or {}).items():
            overall = ((payload.get("test") or {}).get("overall") or {})
            matrix = overall.get("confusion_matrix")
            if not matrix:
                continue
            frame = pd.DataFrame(matrix, index=["actual 0", "actual 1"], columns=["pred 0", "pred 1"])
            fig = px.imshow(
                frame,
                text_auto=True,
                color_continuous_scale="Teal",
                title=f"Confusion matrix — {name} (test)",
            )
            fig.update_layout(height=330, margin=dict(l=10, r=10, t=45, b=10))
            st.plotly_chart(fig, width="stretch")

    st.markdown("#### Operational capacity")
    capacity_rows = []
    for name, payload in (metrics.get("models") or {}).items():
        overall = (payload.get("test") or {}).get("overall") or {}
        for item in overall.get("top_k") or []:
            capacity_rows.append(
                {
                    "model": name,
                    "capacity": f"top {int(item['fraction'] * 100)}%",
                    "k": item["k"],
                    "precision@k": round(item["precision_at_k"], 3),
                    "recall@k": round(item["recall_at_k"] or 0, 3),
                }
            )
    if capacity_rows:
        st.dataframe(pd.DataFrame(capacity_rows), width="stretch", hide_index=True)

    importance_rows = (model_importance or {}).get("global") or []
    if importance_rows:
        frame = pd.DataFrame(importance_rows[:15])
        value_column = "coefficient" if "coefficient" in frame else "importance"
        frame["feature"] = frame["feature"].map(short_feature)
        frame["abs"] = frame[value_column].abs()
        frame = frame.sort_values("abs")
        fig = px.bar(
            frame,
            x="abs",
            y="feature",
            orientation="h",
            title="Global feature importance (top 15)",
        )
        fig.update_layout(
            height=420,
            margin=dict(l=10, r=10, t=45, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, width="stretch")

    with st.expander("Model limitations"):
        for item in metrics.get("limitations") or []:
            st.write(f"- {item}")
        st.caption(metrics.get("synthetic_data_caveat") or "")

# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #
with tab_data:
    st.markdown("#### Data profile")
    st.markdown(data.data_profile_markdown())

    checks = pd.DataFrame(data.validation_checks())
    if not checks.empty:
        st.markdown("#### Validation checks")
        checks["status"] = checks["status"].map(lambda v: f"{check_status(v)} {v}")
        st.dataframe(checks, width="stretch", hide_index=True)

    st.markdown("#### Scored sample")
    st.caption("Filtered, deterministic sample with rule-engine and ML outputs.")
    st.dataframe(scan.head(500), width="stretch", hide_index=True)
    st.download_button(
        "Download scored sample (CSV)",
        scan.to_csv(index=False).encode("utf-8"),
        file_name="previa_scored_sample.csv",
        mime="text/csv",
    )

# --------------------------------------------------------------------------- #
# Case explorer
# --------------------------------------------------------------------------- #
with tab_cases:
    st.markdown("#### Individual case explorer")
    left, right = st.columns([2, 1])
    with left:
        query = st.text_input("Search person_id", value="P000001", placeholder="P000001")
    with right:
        language = st.selectbox("Message language", list({"en": "English", "hi": "हिन्दी (Hindi)"}.items()), format_func=lambda item: item[1])[0]

    matches = data.search(query, 15) if query else []
    if matches:
        chosen = st.selectbox(
            "Matching people",
            [item["person_id"] for item in matches],
            format_func=lambda pid: next(
                (
                    f"{item['person_id']} · {item['age_years']:.0f}y · {item['sex']} · "
                    f"{item['settlement_type']}"
                    for item in matches
                    if item["person_id"] == pid
                ),
                pid,
            ),
        )
        result = data.assess(chosen, language)
        if result is None:
            st.error("Assessment unavailable for this person.")
        else:
            person = result["person"]
            priority = result["priority"]
            engagement = result["engagement"]
            rule = result["rule_engine"]

            a, b, c, d = st.columns(4)
            a.metric("Priority score", f"{priority['score']}/100", priority["band"])
            b.metric("Care gap", priority["care_gap"])
            c.metric(
                "Engagement probability",
                f"{(engagement['probability'] or 0):.1%}"
                if engagement["probability"] is not None
                else "n/a",
            )
            d.metric("Diet diversity", f"{rule['dds_score']}/{rule['dds_max']}", rule["dds_status"])

            if engagement["probability"] is not None:
                st.progress(min(max(float(engagement["probability"]), 0.0), 1.0))
                st.caption(
                    f"{engagement['model_name']} v{engagement['model_version']} · "
                    "simulated engagement, not clinical risk."
                )

            left, right = st.columns(2)
            with left:
                st.markdown("#### Priority factors")
                if rule["factors"]:
                    st.dataframe(
                        pd.DataFrame(
                            [
                                {
                                    "factor": f["label"],
                                    "points": f"+{f['weight']}",
                                    "explanation": f["detail"],
                                }
                                for f in rule["factors"]
                            ]
                        ),
                        width="stretch",
                        hide_index=True,
                    )
                else:
                    st.info("No elevated factors detected.")

                st.markdown("#### Recommended pathway")
                pathway = rule.get("pathway") or {}
                st.success(f"**{pathway.get('label')}** — {pathway.get('timing')}")
                for action in pathway.get("actions") or []:
                    st.write(f"- {action}")
                st.caption(pathway.get("recall") or "")
                st.caption(pathway.get("follow_up") or "")

            with right:
                st.markdown("#### Engagement explanation")
                if engagement["top_factors"]:
                    frame = pd.DataFrame(engagement["top_factors"])
                    frame["feature"] = frame["feature"].map(short_feature)
                    value = "contribution"
                    frame["direction"] = frame[value].map(lambda v: "↑" if v >= 0 else "↓")
                    st.dataframe(
                        frame[["feature", value, "direction"]],
                        width="stretch",
                        hide_index=True,
                    )
                else:
                    st.caption("Explanation unavailable.")

                st.markdown("#### Suggested message")
                message = result["message"]
                st.info(message["text"])
                st.caption(message["note"])

            with st.expander("Measurements, screening history and safeguards"):
                st.json(
                    {
                        "person": person,
                        "measurements": result["measurements"],
                        "screening_history": result["screening_history"],
                        "data_quality_notes": rule["data_quality_notes"],
                        "safeguards_notes": rule["safeguards_notes"],
                    }
                )
            st.warning(result["disclaimer"])

            st.divider()
            with st.form("create-case-from-assessment"):
                st.markdown("##### Create a tracking case for this person")
                title = st.text_input("Case title", value=f"Review {chosen}")
                c1, c2 = st.columns(2)
                case_status = c1.selectbox("Status", ["open", "in_review", "scheduled", "closed"])
                case_priority = c2.selectbox(
                    "Priority",
                    ["low", "moderate", "high"],
                    index=["low", "moderate", "high"].index(str(priority["band"]).lower())
                    if str(priority["band"]).lower() in {"low", "moderate", "high"}
                    else 1,
                )
                summary_text = st.text_area("Summary", value=rule.get("care_gap_reason") or "")
                if st.form_submit_button("Create case"):
                    db.create_case(
                        person_id=chosen,
                        title=title,
                        status=case_status,
                        priority=case_priority,
                        pathway=priority.get("pathway"),
                        summary=summary_text,
                    )
                    data.clear_caches()
                    st.success("Case created.")
    else:
        st.info("No matching people.")

# --------------------------------------------------------------------------- #
# Safeguards
# --------------------------------------------------------------------------- #
with tab_safeguards:
    st.markdown("#### Subgroup diagnostics")
    st.caption(
        "Cells below 100 test rows are suppressed. Absence of a warning does not "
        "establish fairness."
    )
    subgroup = data.subgroup_report()
    models = subgroup.get("models") or {}
    if models:
        selected_model = st.selectbox("Model", list(models.keys()))
        blocks = models[selected_model] or {}
        for column, payload in blocks.items():
            groups = (payload or {}).get("groups") or []
            if not groups:
                continue
            st.markdown(f"##### {column.replace('_', ' ').title()}")
            st.dataframe(pd.DataFrame(groups), width="stretch", hide_index=True)
            suppressed = (payload or {}).get("suppressed_cells", 0)
            if suppressed:
                st.warning(f"{suppressed} small cell(s) suppressed for this subgroup.")
        st.caption(f"Minimum cell size: {subgroup.get('minimum_cell_size', config.MIN_SUBGROUP_SIZE)}")
        st.info(subgroup.get("note") or "")
    else:
        st.info("Run `python -m core.train` to generate subgroup diagnostics.")

    st.markdown("#### Missingness and record quality")
    checks = pd.DataFrame(data.validation_checks())
    if not checks.empty:
        warnings = checks[checks["status"] != "pass"]
        if warnings.empty:
            st.success("All structural data checks passed.")
        else:
            st.dataframe(warnings, width="stretch", hide_index=True)

# --------------------------------------------------------------------------- #
# Evals
# --------------------------------------------------------------------------- #
with tab_evals:
    st.markdown("#### ML evaluation gates")
    report = data.ml_evals()
    if not report:
        st.info("No eval report yet. Run the command below or use the button.")
    else:
        status = report.get("status", "unknown")
        st.markdown(f"### {status_badge(status)}")
        g = report.get("gate_summary", {})
        a, b, c = st.columns(3)
        a.metric("Gates passed", g.get("pass", 0))
        b.metric("Warnings", g.get("warn", 0))
        c.metric("Failures", g.get("fail", 0))
        st.caption(f"Generated: {report.get('generated_at_utc')} · synthetic data only")

        rows = []
        for name, payload in (report.get("models") or {}).items():
            overall = (payload.get("test") or {}).get("overall") or {}
            top20 = next(
                (row for row in overall.get("top_k") or [] if row.get("fraction") == 0.2),
                {},
            )
            rows.append(
                {
                    "model": name,
                    "active": payload.get("active_model"),
                    "ROC-AUC": overall.get("roc_auc"),
                    "PR-AUC": overall.get("pr_auc"),
                    "Brier": overall.get("brier_score"),
                    "ECE": overall.get("calibration_error"),
                    "precision@20%": top20.get("precision_at_k"),
                    "recall@20%": top20.get("recall_at_k"),
                }
            )
        if rows:
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

        gates = report.get("dataset_gates", []) + report.get("artifact_gates", [])
        for payload in (report.get("models") or {}).values():
            gates.extend(payload.get("gates") or [])
        if gates:
            frame = pd.DataFrame(gates)
            frame["status"] = frame["status"].map(lambda v: f"{check_status(v)} {v}")
            frame["value"] = frame["value"].map(lambda v: json.dumps(v, default=str) if isinstance(v, (dict, list)) else str(v))
            frame["threshold"] = frame["threshold"].map(
                lambda v: json.dumps(v, default=str) if isinstance(v, (dict, list)) else str(v)
            )
            st.dataframe(
                frame[["name", "status", "value", "threshold", "detail"]],
                width="stretch",
                hide_index=True,
            )

        st.markdown("#### Robustness")
        for name, payload in (report.get("models") or {}).items():
            stress = payload.get("robustness") or {}
            st.write(
                f"**{name}** — ROC-AUC {stress.get('baseline_roc_auc')} → "
                f"{stress.get('stressed_roc_auc')} after masking "
                f"{float(stress.get('missing_fraction') or 0):.0%} of numeric inputs."
            )

        with st.expander("Raw eval report"):
            st.json(report)

    st.divider()
    if st.button("Run ML eval suite now", type="primary"):
        with st.spinner("Rebuilding split and evaluating saved artifacts..."):
            completed = subprocess.run(
                [sys.executable, "-m", "evals.ml_evals"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                timeout=600,
            )
        if completed.returncode == 0:
            st.success(completed.stdout.strip().splitlines()[0] if completed.stdout else "Eval complete.")
            st.code(completed.stdout[-4000:])
            data.clear_caches()
        else:
            st.error("Eval failed.")
            st.code((completed.stderr or completed.stdout)[-4000:])

    st.markdown("#### Reproduce")
    st.code(
        "python -m core.data\n"
        "python -m core.train\n"
        "python -m evals.ml_evals\n"
        "python -m evals.run_evals",
        language="bash",
    )

# --------------------------------------------------------------------------- #
# DB / Admin
# --------------------------------------------------------------------------- #
with tab_admin:
    st.markdown("#### Operational store (SQLite)")
    st.caption(f"Database: `{config.DB_PATH}`")

    if st.button("Seed demo users and cases"):
        created = db.seed_demo()
        data.clear_caches()
        st.success(f"Seed complete: {created}")

    stats = db.stats()
    a, b, c = st.columns(3)
    a.metric("Users", stats["users"])
    b.metric("Cases", stats["cases"])
    c.metric("Notes", stats["notes"])

    cases = db.list_cases()
    st.markdown("##### Cases")
    if cases:
        st.dataframe(pd.DataFrame(cases), width="stretch", hide_index=True)
    else:
        st.info("No cases yet. Create one below or seed the demo.")

    left, right = st.columns(2)
    with left:
        st.markdown("##### Create case")
        with st.form("admin-create-case", clear_on_submit=True):
            person_id = st.text_input("Person id", value="P000001")
            title = st.text_input("Title", value="Manual review")
            status = st.selectbox("Status", ["open", "in_review", "scheduled", "closed"])
            priority = st.selectbox("Priority", ["low", "moderate", "high"], index=1)
            summary_text = st.text_area("Summary")
            if st.form_submit_button("Create"):
                case = db.create_case(person_id, title, status, priority, summary=summary_text)
                data.clear_caches()
                st.success(f"Created case #{case['id']}")
    with right:
        st.markdown("##### Add note / delete case")
        with st.form("admin-add-note", clear_on_submit=True):
            case_id = st.number_input("Case id", min_value=1, step=1, value=1)
            author = st.text_input("Author", value="Reviewer")
            body = st.text_area("Note")
            if st.form_submit_button("Add note"):
                try:
                    db.add_note(int(case_id), author, body)
                    data.clear_caches()
                    st.success("Note added.")
                except Exception as exc:
                    st.error(str(exc))
        with st.form("admin-delete-case"):
            delete_id = st.number_input("Case id to delete", min_value=1, step=1, value=1)
            if st.form_submit_button("Delete case"):
                deleted = db.delete_case(int(delete_id))
                data.clear_caches()
                st.success("Deleted." if deleted else "Case not found.")

    st.markdown("##### Users")
    users = db.list_users()
    if users:
        st.dataframe(pd.DataFrame(users), width="stretch", hide_index=True)
    with st.form("admin-create-user", clear_on_submit=True):
        name = st.text_input("Name")
        email = st.text_input("Email")
        role = st.selectbox("Role", ["viewer", "practitioner", "admin"])
        if st.form_submit_button("Create user"):
            try:
                db.create_user(name, email, role)
                data.clear_caches()
                st.success("User created.")
            except Exception as exc:
                st.error(str(exc))

st.divider()
st.caption(
    "Previa ML is prioritisation and engagement-support software. It is not a "
    "diagnosis. All records and outcomes are synthetic."
)
st.caption(f"Dataset as-of date: {config.AS_OF_DATE.isoformat()} · sample size {sample_size:,}")
