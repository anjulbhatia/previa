"""
NutriRisk Bridge - risk and care-gap engine.

Rule-based, transparent and testable. No machine learning, no hidden weights.
Every flag emitted carries a human-readable reason so the UI can explain
*why* an individual was prioritised.

Design contract
---------------
- `assess(individual) -> RiskResult` is a pure function.
- Scores are prioritisation weights, NOT probabilities or diagnoses.
- Cutoffs live in `constants.py` and can be replaced with authoritative tables.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional

from core import constants as C
from core.utils import add_months as _add_months
from core.utils import bmi_from, months_between as _months_between, years_between as _years_between


# --------------------------------------------------------------------------- #
# Input model
# --------------------------------------------------------------------------- #
@dataclass
class Individual:
    """Minimal, low-friction intake for one person."""

    name: str
    age_years: float
    sex: str                                   # "male" or "female"
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    waist_cm: Optional[float] = None
    diet_groups: dict[str, float] = field(default_factory=dict)  # group -> grams/day
    family_history: list[str] = field(default_factory=list)      # diabetes/hypertension/anaemia
    last_visit_date: Optional[date] = None   # last WCV (child) or comprehensive screen (adult)
    location_type: str = "urban"             # urban / rural, optional
    as_of: date = field(default_factory=date.today)

    @property
    def is_child(self) -> bool:
        return self.age_years < 18

    @property
    def is_adult(self) -> bool:
        return self.age_years >= 18

    @property
    def bmi(self) -> Optional[float]:
        return bmi_from(self.height_cm, self.weight_kg)


# --------------------------------------------------------------------------- #
# Output model
# --------------------------------------------------------------------------- #
@dataclass
class Factor:
    """A single contributing factor, shown to the user in plain language."""

    label: str
    detail: str
    weight: int
    direction: str = "risk"   # "risk" | "protective" | "info"


@dataclass
class Pathway:
    """Recommended preventive pathway with timing and follow-up."""

    label: str
    timing: str
    actions: list[str] = field(default_factory=list)
    recall: str = ""
    follow_up: str = ""


@dataclass
class RiskResult:
    age_group: str                    # "child" | "adult"
    risk_score: int
    risk_level: str                   # "low" | "moderate" | "high"
    bmi: Optional[float] = None
    bmi_category: Optional[str] = None
    waist_elevated: Optional[bool] = None
    dds_score: Optional[int] = None
    dds_max: Optional[int] = None
    dds_status: Optional[str] = None
    care_gap_status: str = "Unknown (no date)"
    care_gap_reason: str = ""
    next_due_date: Optional[date] = None
    factors: list[Factor] = field(default_factory=list)
    pathway: Optional[Pathway] = None
    safeguards_notes: list[str] = field(default_factory=list)
    data_quality_notes: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def adult_bmi_category(bmi: float) -> str:
    if bmi < C.ADULT_BMI_CUTOFFS["underweight_max"]:
        return "Underweight"
    if bmi <= C.ADULT_BMI_CUTOFFS["normal_max"]:
        return "Normal"
    if bmi < C.ADULT_BMI_CUTOFFS["obese_min"]:
        return "Overweight"
    return "Obese"


def waist_is_elevated(sex: str, waist_cm: float) -> bool:
    cutoff = C.ADULT_WAIST_CUTOFFS.get(sex)
    return cutoff is not None and waist_cm >= cutoff


def diet_diversity(individual: Individual) -> tuple[int, int, str]:
    """Return (score, max_groups, status) using the right group set for age."""
    if individual.is_child:
        groups = C.CHILD_DDS_GROUPS
        good, low = C.CHILD_DDS_THRESHOLD_GOOD, C.CHILD_DDS_THRESHOLD_LOW
    else:
        groups = C.ADULT_DDS_GROUPS
        good, low = C.ADULT_DDS_THRESHOLD_GOOD, C.ADULT_DDS_THRESHOLD_LOW

    score = sum(
        1
        for g in groups
        if individual.diet_groups.get(g, 0) >= C.DDS_MIN_INTAKE_G
    )
    maximum = len(groups)
    if score >= good:
        status = "Adequate"
    elif score > low:
        status = "Moderate"
    else:
        status = "Low"
    return score, maximum, status


def _child_interval_months(age_months: float) -> int:
    for max_age, interval in C.CHILD_VISIT_INTERVALS_MONTHS:
        if age_months <= max_age:
            return interval
    return C.CHILD_VISIT_INTERVALS_MONTHS[-1][1]


def screening_status(individual: Individual) -> tuple[str, str, Optional[date]]:
    """Return (status, reason, next_due_date) for the age-appropriate screen."""
    if individual.last_visit_date is None:
        return (
            C.CARE_GAP_STATUS["UNKNOWN"],
            "No previous visit date recorded - cannot confirm care is up to date.",
            None,
        )

    if individual.is_child:
        age_months = individual.age_years * 12.0
        interval_months = _child_interval_months(age_months)
        elapsed = _months_between(individual.last_visit_date, individual.as_of)
        next_due = _add_months(individual.last_visit_date, interval_months)
        if elapsed > interval_months:
            return (
                C.CARE_GAP_STATUS["OVERDUE"],
                f"Well-Child Visit overdue by ~{elapsed - interval_months:.0f} month(s).",
                next_due,
            )
        if elapsed > interval_months - 1:
            return (
                C.CARE_GAP_STATUS["DUE_SOON"],
                "Well-Child Visit due within the next month.",
                next_due,
            )
        return (
            C.CARE_GAP_STATUS["UP_TO_DATE"],
            f"Well-Child Visit up to date (recall every {interval_months} month(s)).",
            next_due,
        )

    # Adult comprehensive screening cadence
    high_priority = (
        bool(individual.family_history)
        or (individual.bmi is not None and individual.bmi >= C.ADULT_BMI_CUTOFFS["overweight_min"])
        or (individual.waist_cm is not None and waist_is_elevated(individual.sex, individual.waist_cm))
    )
    interval_years = 1 if high_priority else C.ADULT_SCREENING["diabetes_interval_years"]
    if individual.age_years < C.ADULT_SCREENING["diabetes_start_age"]:
        interval_years = C.ADULT_SCREENING["bp_every_years"]

    elapsed = _years_between(individual.last_visit_date, individual.as_of)
    next_due = individual.last_visit_date + timedelta(days=int(interval_years * 365.25))
    if elapsed > interval_years:
        return (
            C.CARE_GAP_STATUS["OVERDUE"],
            f"Comprehensive screening overdue by ~{elapsed - interval_years:.1f} year(s).",
            next_due,
        )
    if elapsed > interval_years - 0.25:
        return (
            C.CARE_GAP_STATUS["DUE_SOON"],
            "Comprehensive screening due within the next 3 months.",
            next_due,
        )
    return (
        C.CARE_GAP_STATUS["UP_TO_DATE"],
        f"Comprehensive screening up to date (recall every {interval_years} year(s)).",
        next_due,
    )


def _risk_level(score: int) -> str:
    if score >= C.RISK_LEVEL_THRESHOLDS["high"]:
        return "high"
    if score >= C.RISK_LEVEL_THRESHOLDS["moderate"]:
        return "moderate"
    return "low"


# --------------------------------------------------------------------------- #
# Pathway builders
# --------------------------------------------------------------------------- #
def _child_pathway(result: RiskResult, individual: Individual) -> Pathway:
    overdue = result.care_gap_status == C.CARE_GAP_STATUS["OVERDUE"]
    high = result.risk_level == "high"

    if overdue:
        timing = "Book within the next 2 weeks."
    elif high:
        timing = "Book within the next 2-4 weeks."
    else:
        timing = "Attend at the next scheduled Well-Child Visit."

    actions = [
        "Well-Child Visit: growth monitoring (weight, height, MUAC) and development check.",
        "Diet diversity counselling using the 13 food-group checklist.",
    ]
    if result.dds_status in ("Low", "Moderate"):
        actions.append("Nutrition counselling to add missing food groups (pulses, GLV, fruits, milk, eggs).")
    if result.factors and any("anaemia" in f.label.lower() for f in result.factors):
        actions.append("Screen for anaemia and provide IFA supplementation if indicated.")
    if high or overdue:
        actions.append("Caregiver counselling on danger signs and next review date.")

    return Pathway(
        label="Well-Child Visit + growth & micronutrient focus",
        timing=timing,
        actions=actions,
        recall="Recall in the age-appropriate interval (see care-gap panel).",
        follow_up="Confirm attendance within 2 weeks and log diet-diversity change at next visit.",
    )


def _adult_pathway(result: RiskResult, individual: Individual) -> Pathway:
    overdue = result.care_gap_status == C.CARE_GAP_STATUS["OVERDUE"]
    high = result.risk_level == "high"

    if overdue:
        timing = "Book the comprehensive screening within 2 weeks."
    elif high:
        timing = "Book the comprehensive screening within 4 weeks."
    else:
        timing = "Attend at the next scheduled screening."

    actions = [
        "Adult comprehensive screening: blood pressure, fasting glucose/diabetes risk, lipids, weight/BMI and waist.",
    ]
    if result.bmi_category in ("Overweight", "Obese"):
        actions.append("Weight-management and physical-activity counselling (Indian BMI cutoffs).")
    if result.waist_elevated:
        actions.append("Central-obesity counselling (waist above Indian cutoff).")
    if result.factors and any("anaemia" in f.label.lower() for f in result.factors):
        actions.append("Screen for anaemia; treat per Anaemia Mukt Bharat.")
    if "diabetes" in individual.family_history:
        actions.append("Prioritise diabetes screening (family history of diabetes).")

    age = individual.age_years
    lo, hi = C.ADULT_SCREENING["cervical_screening_age_range"]
    if individual.sex == "female" and lo <= age <= hi:
        actions.append("Offer cervical cancer screening (per national programme interval).")
    blo, bhi = C.ADULT_SCREENING["breast_screening_age_range"]
    if individual.sex == "female" and blo <= age <= bhi:
        actions.append("Offer breast screening (per national programme interval).")

    return Pathway(
        label="Adult comprehensive screening + preventive actions",
        timing=timing,
        actions=actions,
        recall="Recall per comprehensive screening interval (1-3 years per risk).",
        follow_up="Log screening completion and follow-up of any abnormal result within 4 weeks.",
    )


# --------------------------------------------------------------------------- #
# Main entry point
# --------------------------------------------------------------------------- #
def assess(individual: Individual) -> RiskResult:
    """Run the rule engine for one individual and return an explained result."""
    result = RiskResult(
        age_group="child" if individual.is_child else "adult",
        risk_score=0,
        risk_level="low",
    )
    factors: list[Factor] = []
    score = 0

    # --- Data quality ------------------------------------------------------ #
    if individual.bmi is None and individual.is_adult:
        result.data_quality_notes.append(
            "Height/weight missing - BMI-based factors not evaluated."
        )

    # --- Diet diversity ---------------------------------------------------- #
    dds_score, dds_max, dds_status = diet_diversity(individual)
    result.dds_score, result.dds_max, result.dds_status = dds_score, dds_max, dds_status

    if individual.is_child:
        if dds_status == "Low":
            score += C.RISK_WEIGHTS["child_low_dds"]
            factors.append(Factor(
                "Low diet diversity",
                f"Only {dds_score}/{dds_max} food groups consumed (score < {C.CHILD_DDS_THRESHOLD_LOW}). "
                "Linked to micronutrient inadequacy in children 6-10 y.",
                C.RISK_WEIGHTS["child_low_dds"],
            ))
        elif dds_status == "Moderate":
            score += C.RISK_WEIGHTS["child_moderate_dds"]
            factors.append(Factor(
                "Moderate diet diversity",
                f"{dds_score}/{dds_max} food groups consumed - below the >=10 adequacy threshold.",
                C.RISK_WEIGHTS["child_moderate_dds"],
            ))
    else:
        if dds_status == "Low":
            score += C.RISK_WEIGHTS["adult_low_dds"]
            factors.append(Factor(
                "Low diet diversity",
                f"Only {dds_score}/{dds_max} food groups consumed.",
                C.RISK_WEIGHTS["adult_low_dds"],
            ))
        elif dds_status == "Moderate":
            score += C.RISK_WEIGHTS["adult_moderate_dds"]
            factors.append(Factor(
                "Moderate diet diversity",
                f"{dds_score}/{dds_max} food groups consumed.",
                C.RISK_WEIGHTS["adult_moderate_dds"],
            ))

    # --- Anthropometry ----------------------------------------------------- #
    if individual.is_adult:
        if individual.bmi is not None:
            result.bmi = individual.bmi
            result.bmi_category = adult_bmi_category(individual.bmi)
            if result.bmi_category == "Obese":
                score += C.RISK_WEIGHTS["adult_bmi_obese"]
                factors.append(Factor(
                    "Obesity (Indian BMI cutoff)",
                    f"BMI {individual.bmi} >= 25 kg/m2 (Indian obese cutoff).",
                    C.RISK_WEIGHTS["adult_bmi_obese"],
                ))
            elif result.bmi_category == "Overweight":
                score += C.RISK_WEIGHTS["adult_bmi_overweight"]
                factors.append(Factor(
                    "Overweight (Indian BMI cutoff)",
                    f"BMI {individual.bmi} between 23 and 24.9 kg/m2 (Indian overweight cutoff).",
                    C.RISK_WEIGHTS["adult_bmi_overweight"],
                ))
            elif result.bmi_category == "Underweight":
                score += C.RISK_WEIGHTS["adult_bmi_underweight"]
                factors.append(Factor(
                    "Underweight",
                    f"BMI {individual.bmi} < 18.5 kg/m2.",
                    C.RISK_WEIGHTS["adult_bmi_underweight"],
                ))

        if individual.waist_cm is not None:
            result.waist_elevated = waist_is_elevated(individual.sex, individual.waist_cm)
            if result.waist_elevated:
                cutoff = C.ADULT_WAIST_CUTOFFS[individual.sex]
                score += C.RISK_WEIGHTS["adult_waist_elevated"]
                factors.append(Factor(
                    "Central obesity (waist)",
                    f"Waist {individual.waist_cm} cm >= {cutoff} cm Indian cutoff.",
                    C.RISK_WEIGHTS["adult_waist_elevated"],
                ))
    else:
        # Children: BMI-for-age needs growth charts; we surface BMI but do not
        # classify it, to avoid inventing a cutoff.
        if individual.bmi is not None:
            result.bmi = individual.bmi
            result.data_quality_notes.append(
                "Child BMI recorded; BMI-for-age classification requires WHO/IAP growth charts and is not applied."
            )

    # --- Family history ---------------------------------------------------- #
    if individual.family_history:
        if individual.is_child:
            fh_weight = min(len(individual.family_history) * C.RISK_WEIGHTS["child_family_history"], 24)
        else:
            fh_weight = min(len(individual.family_history) * C.RISK_WEIGHTS["adult_family_history"], 30)
        score += fh_weight
        factors.append(Factor(
            "Family history",
            f"Family history of {', '.join(individual.family_history)}.",
            fh_weight,
        ))

    # --- Anaemia risk ------------------------------------------------------ #
    if individual.is_adult and individual.sex == "female":
        lo, hi = C.ADULT_SCREENING["anaemia_women_age_range"]
        if lo <= individual.age_years <= hi:
            score += C.RISK_WEIGHTS["adult_anaemia_risk"]
            factors.append(Factor(
                "Anaemia risk (reproductive-age woman)",
                "Women 15-49 y are prioritised for anaemia screening (Anaemia Mukt Bharat).",
                C.RISK_WEIGHTS["adult_anaemia_risk"],
            ))
    if individual.is_child and "anaemia" in individual.family_history:
        score += C.RISK_WEIGHTS["child_anaemia_risk"]
        factors.append(Factor(
            "Anaemia risk (family history)",
            "Family history of anaemia - screen child for anaemia.",
            C.RISK_WEIGHTS["child_anaemia_risk"],
        ))

    # --- Care gap ---------------------------------------------------------- #
    status, reason, next_due = screening_status(individual)
    result.care_gap_status = status
    result.care_gap_reason = reason
    result.next_due_date = next_due
    if status == C.CARE_GAP_STATUS["OVERDUE"]:
        key = "child_overdue_wcv" if individual.is_child else "adult_overdue_screen"
        score += C.RISK_WEIGHTS[key]
        factors.append(Factor("Overdue preventive care", reason, C.RISK_WEIGHTS[key]))

    # --- Finalise ---------------------------------------------------------- #
    result.factors = sorted(factors, key=lambda f: f.weight, reverse=True)
    result.risk_score = min(score, 100)
    result.risk_level = _risk_level(result.risk_score)

    if individual.is_child:
        result.pathway = _child_pathway(result, individual)
    else:
        result.pathway = _adult_pathway(result, individual)

    # --- Safeguards notes -------------------------------------------------- #
    if status == C.CARE_GAP_STATUS["UNKNOWN"]:
        result.safeguards_notes.append(
            "Screening history missing - flag may be inflated. Confirm with record before outreach."
        )
    if len(individual.diet_groups) == 0:
        result.safeguards_notes.append(
            "No diet data - diet-diversity factors not evaluated."
        )
    result.safeguards_notes.append(
        "Prioritisation score is not a probability of disease and must not be used as a diagnosis."
    )

    return result


# --------------------------------------------------------------------------- #
# Manual smoke test
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    demo = Individual(
        name="Demo adult",
        age_years=42,
        sex="male",
        height_cm=170,
        weight_kg=78,
        waist_cm=96,
        diet_groups={
            "Cereals & millets": 300,
            "Pulses & legumes": 60,
            "Vegetables": 100,
            "Sugar & jaggery": 20,
        },
        family_history=["diabetes"],
        last_visit_date=date(2021, 1, 15),
        location_type="urban",
        as_of=date(2026, 11, 20),
    )
    r = assess(demo)
    print(f"{demo.name}: risk={r.risk_level} ({r.risk_score}), gap={r.care_gap_status}")
    for f in r.factors:
        print(f"  - {f.label} (+{f.weight}): {f.detail}")
    print(f"  Pathway: {r.pathway.label} | {r.pathway.timing}")
