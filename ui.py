"""
NutriRisk Bridge - Streamlit UI.

Imported by `app.py`, which is the Streamlit entry point.

Tabs
----
1. Assess          - individual intake, risk + care-gap, pathway, message.
2. Cohort          - run all simulated cases through the engine.
3. Safeguards      - segment reach, small-cell suppression, warnings.
4. Outcomes        - mocked outcome metrics + calibration notes.
5. About           - sources, limitations, screening vs diagnosis.
"""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from core import constants as C
from core import messages
from core.analysis.segments import cohort_is_small, segment_table
from core.data.simulated_cases import get_cases
from core.engine import Individual, RiskResult, assess


# --------------------------------------------------------------------------- #
# Shared UI helpers
# --------------------------------------------------------------------------- #
def risk_badge(level: str) -> str:
    return {"high": "🔴 High", "moderate": "🟠 Moderate", "low": "🟢 Low"}.get(level, level)


def render_disclaimer() -> None:
    st.warning(C.DISCLAIMER)


def reason_codes(result: RiskResult) -> list[str]:
    """Map engine factors onto message reason snippets."""
    codes: list[str] = []
    labels = " ".join(f.label.lower() for f in result.factors)
    if "diet diversity" in labels:
        codes.append("low_dds")
    if "overdue" in labels:
        codes.append("overdue")
    if "obesity" in labels or "overweight" in labels or "underweight" in labels:
        codes.append("weight")
    if "family history" in labels:
        codes.append("family_history")
    return codes


def render_result(result: RiskResult, person: Individual) -> None:
    st.subheader(f"Assessment: {person.name}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Risk level", risk_badge(result.risk_level))
    c2.metric("Priority score", f"{result.risk_score}/100")
    c3.metric("Care gap", result.care_gap_status)
    c4.metric(
        "Diet diversity",
        f"{result.dds_score}/{result.dds_max}" if result.dds_score is not None else "n/a",
        result.dds_status,
    )

    if result.bmi is not None:
        st.caption(
            f"BMI {result.bmi} kg/m²"
            + (f" · {result.bmi_category}" if result.bmi_category else "")
            + (" · waist elevated" if result.waist_elevated else "")
        )

    st.markdown("#### Why this person was flagged")
    if result.factors:
        df = pd.DataFrame(
            [{"Factor": f.label, "Points": f"+{f.weight}", "Explanation": f.detail}
             for f in result.factors]
        )
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("No elevated risk factors detected.")

    if result.care_gap_reason:
        st.caption(f"Care gap: {result.care_gap_reason}")
    if result.next_due_date:
        st.caption(f"Next due: {result.next_due_date:%d %b %Y}")

    st.markdown("#### Recommended preventive pathway")
    pw = result.pathway
    st.success(f"**{pw.label}** — {pw.timing}")
    for a in pw.actions:
        st.markdown(f"- {a}")
    st.caption(f"Recall: {pw.recall}")
    st.caption(f"Follow-up: {pw.follow_up}")

    st.markdown("#### Culturally appropriate, choice-based message")
    lang = st.radio(
        "Language", options=list(messages.LANGUAGES.keys()),
        format_func=lambda k: messages.LANGUAGES[k], horizontal=True,
        key=f"lang_{person.name}",
    )
    audience = "caregiver" if person.is_child else "adult"
    snippet = messages.reasons_for(reason_codes(result), lang)
    msg = messages.build_message(audience, result.risk_level, lang, person.name, snippet)
    st.info(msg)

    if result.safeguards_notes or result.data_quality_notes:
        with st.expander("Safeguards & data-quality notes"):
            for n in result.data_quality_notes:
                st.write(f"- {n}")
            for n in result.safeguards_notes:
                st.write(f"- {n}")

    render_disclaimer()


# --------------------------------------------------------------------------- #
# Tab 1: Assess
# --------------------------------------------------------------------------- #
def tab_assess() -> None:
    st.header("Individual risk & care-gap assessment")
    st.caption("Low-friction intake. All inputs are optional except age and sex.")

    with st.form("intake"):
        col1, col2, col3 = st.columns(3)
        name = col1.text_input("Name / reference", value="New person")
        age = col2.number_input("Age (years)", min_value=0.0, max_value=120.0, value=30.0, step=0.5)
        sex = col3.selectbox("Sex", options=["male", "female"])

        col1, col2, col3 = st.columns(3)
        height = col1.number_input("Height (cm)", min_value=0.0, max_value=250.0, value=165.0)
        weight = col2.number_input("Weight (kg)", min_value=0.0, max_value=300.0, value=60.0)
        waist_in = col3.number_input("Waist (cm, adults)", min_value=0.0, max_value=200.0, value=0.0,
                                     help="Leave 0 if not measured.")
        waist = waist_in if waist_in > 0 else None

        is_child = age < 18
        groups = C.CHILD_DDS_GROUPS if is_child else C.ADULT_DDS_GROUPS
        consumed = st.multiselect(
            "Diet diversity checklist - tick groups eaten (>=5 g) in a typical day",
            options=groups,
        )

        family_history = st.multiselect(
            "Family history",
            options=["diabetes", "hypertension", "anaemia"],
        )

        col1, col2 = st.columns(2)
        have_last = col1.checkbox("I know the last visit date", value=True)
        last_visit = col2.date_input("Last Well-Child / screening visit", value=date(2024, 1, 1))
        location = st.selectbox("Location type", options=["urban", "rural"])

        submitted = st.form_submit_button("Assess", type="primary")

    if submitted:
        person = Individual(
            name=name or "New person",
            age_years=float(age),
            sex=sex,
            height_cm=height or None,
            weight_kg=weight or None,
            waist_cm=None if is_child else waist,
            diet_groups={g: 10.0 for g in consumed},
            family_history=family_history,
            last_visit_date=last_visit if have_last else None,
            location_type=location,
            as_of=date.today(),
        )
        st.session_state["last_person"] = person
        st.session_state["last_result"] = assess(person)

    if "last_result" in st.session_state:
        render_result(st.session_state["last_result"], st.session_state["last_person"])


# --------------------------------------------------------------------------- #
# Tab 2: Cohort
# --------------------------------------------------------------------------- #
def run_cohort() -> list[tuple[Individual, RiskResult]]:
    return [(c, assess(c)) for c in get_cases()]


def tab_cohort() -> None:
    st.header("Simulated cohort")
    st.caption("12 hand-crafted profiles exercising different engine branches. Not real patients.")

    cohort = run_cohort()
    rows = []
    for person, result in cohort:
        rows.append({
            "Name": person.name,
            "Age": person.age_years,
            "Sex": person.sex,
            "Location": person.location_type,
            "Risk": result.risk_level,
            "Score": result.risk_score,
            "Care gap": result.care_gap_status,
            "Diet DDS": f"{result.dds_score}/{result.dds_max}",
            "Pathway": result.pathway.label,
        })
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    st.markdown("#### Drill into a case")
    names = [p.name for p, _ in cohort]
    pick = st.selectbox("Case", options=names)
    for person, result in cohort:
        if person.name == pick:
            render_result(result, person)
            break


# --------------------------------------------------------------------------- #
# Tab 3: Safeguards
# --------------------------------------------------------------------------- #
def tab_safeguards() -> None:
    st.header("Local population safeguards")
    st.caption(
        "Reach, recommendation rates and segment behaviour. Small cells are "
        f"suppressed below {C.SMALL_CELL_THRESHOLD} individuals."
    )

    cohort = run_cohort()
    records = [{
        "age_group": "child" if p.is_child else "adult",
        "sex": p.sex,
        "location": p.location_type,
        "risk": r.risk_level,
        "care_gap": r.care_gap_status,
    } for p, r in cohort]

    st.markdown("#### Segment reach & recommendation rates")
    for key, title in [("age_group", "Age group"), ("sex", "Sex"), ("location", "Urban / rural")]:
        rows = segment_table(records, lambda rec, k=key: rec[k])
        df = pd.DataFrame(rows).rename(columns={"segment": title})
        st.write(f"**{title}**")
        st.dataframe(df, width="stretch", hide_index=True)

    if cohort_is_small(len(records)):
        st.warning(
            "Cohort is small. Segment rates may be unstable and should not be "
            "used to judge programme performance until more data is captured."
        )

    st.markdown("#### False-positive / false-negative thinking")
    st.markdown(
        "- **False positive risk**: a universal rule (e.g. age-only recall) can flag "
        "people who are already up to date. This engine reduces that by using the "
        "recorded last-visit date and diet/growth inputs, but missing records can "
        "still over-flag (see care-gap 'Unknown').\n"
        "- **False negative risk**: people with normal BMI but poor diet diversity or "
        "strong family history can be missed by weight-only rules. Diet diversity and "
        "family history are explicit inputs to catch them.\n"
        "- **Mitigation**: every factor is shown, so a clinician can override quickly; "
        "missing-data cases are labelled rather than silently scored."
    )


# --------------------------------------------------------------------------- #
# Tab 4: Outcomes
# --------------------------------------------------------------------------- #
def tab_outcomes() -> None:
    st.header("Outcome-based evaluation")
    st.error(
        "**MOCKED METRICS.** These figures are illustrative only - no real "
        "completion or clinical outcome data exists in this prototype. They show "
        "the measurement design evaluators would track in a live pilot."
    )

    cohort = run_cohort()
    n = len(cohort)
    high = sum(1 for _, r in cohort if r.risk_level == "high")
    overdue = sum(1 for _, r in cohort if r.care_gap_status == C.CARE_GAP_STATUS["OVERDUE"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Cohort size", n)
    c2.metric("Prioritised (high)", high)
    c3.metric("Care-gap (overdue)", overdue)
    c4.metric("Recommended rate", f"{round((high + overdue) / max(n, 1) * 100)}%")

    st.markdown("#### Intended outcome measures (to be populated in a pilot)")
    metrics = pd.DataFrame([
        {"Metric": "Completed Well-Child Visits", "Target definition": "% of invited children who attended within 30 days"},
        {"Metric": "Completed adult screenings", "Target definition": "% of invited adults who completed comprehensive screening"},
        {"Metric": "Timely attendance", "Target definition": "Median days from flag to attendance"},
        {"Metric": "Recall completion", "Target definition": "% returning for the next recommended recall"},
        {"Metric": "Diet diversity change", "Target definition": "Mean DDS change between visits"},
        {"Metric": "Model calibration", "Target definition": "Observed vs predicted risk by decile (once outcomes exist)"},
        {"Metric": "Downstream clinical value", "Target definition": "% of screens detecting a treatable condition early"},
    ])
    st.dataframe(metrics, width="stretch", hide_index=True)

    st.markdown("#### Calibration notes")
    st.markdown(
        "The priority score is a **ranking weight, not a probability**, so classical "
        "calibration is not computed here. In a pilot, calibration would be assessed "
        "by binning individuals into risk deciles and comparing observed event rates "
        "with predicted rates, reporting a reliability curve and Brier score. Until "
        "labelled outcome data is available, no calibration claim is made."
    )


# --------------------------------------------------------------------------- #
# Tab 5: About
# --------------------------------------------------------------------------- #
def tab_about() -> None:
    st.header("About NutriRisk Bridge")
    st.markdown(
        "**Pitch:** From ICMR-NIN evidence to the right preventive visit, at the right "
        "time, for the right child or adult - an explainable risk-to-pathway engine."
    )
    st.markdown(
        "#### What it is\n"
        "A transparent, rule-based decision-support prototype for precision prevention "
        "and screening. It ingests simple, low-friction inputs, applies Indian public "
        "health cutoffs, and outputs explained risk flags, care-gap status, a recommended "
        "preventive pathway with timing, and culturally appropriate choice-based messaging."
    )
    st.markdown(
        "#### Primary sources\n"
        "- ICMR-NIN Nutrient Requirements for Indians 2020 (RDA/EAR)\n"
        "- ICMR-NIN Dietary Guidelines for Indians 2024\n"
        "- ICMR-NIN Diet Diversity Score for children 6-10 y (13 groups, >=5 g, score >=10)\n"
        "- Indian-specific BMI cutoffs (overweight >=23, obese >=25 kg/m2)\n"
        "- Waist circumference cutoffs (men >=90 cm, women >=80 cm)\n"
        "- Anaemia Mukt Bharat / NIN screen-and-treat evidence\n"
        "- ICMR-INDIAB metabolic risk patterns\n"
    )
    st.markdown(
        "#### Screening vs diagnosis\n"
        "This tool **prioritises** who may benefit from a preventive visit and **why**. "
        "It does not diagnose disease. Final clinical decisions rest with a qualified "
        "healthcare provider."
    )
    st.markdown("#### Limitations")
    st.markdown(
        "- No real patient or genomic data; all cases are simulated.\n"
        "- Child BMI-for-age classification requires WHO/IAP growth charts and is not applied.\n"
        "- Adult diet diversity is a simplified proxy, not a published score.\n"
        "- Screening cadence is a configurable prototype approximation.\n"
        "- Priority score is a ranking weight, not a calibrated probability."
    )
    render_disclaimer()


# --------------------------------------------------------------------------- #
# Entry point (called by app.py)
# --------------------------------------------------------------------------- #
def main() -> None:
    st.set_page_config(page_title="NutriRisk Bridge", page_icon="🩺", layout="wide")
    st.title("🩺 NutriRisk Bridge")
    st.caption("Precision prevention & screening · Population Health · Challenge 04")

    tabs = st.tabs(["Assess", "Cohort", "Safeguards", "Outcomes", "About"])
    with tabs[0]:
        tab_assess()
    with tabs[1]:
        tab_cohort()
    with tabs[2]:
        tab_safeguards()
    with tabs[3]:
        tab_outcomes()
    with tabs[4]:
        tab_about()
