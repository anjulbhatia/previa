"""Unit tests for the core risk engine (no Streamlit)."""

from datetime import date

from core import constants as C
from core.engine import (
    Individual,
    adult_bmi_category,
    assess,
    diet_diversity,
    screening_status,
    waist_is_elevated,
)


def _adult(**kw) -> Individual:
    base = dict(
        name="unit-adult",
        age_years=40,
        sex="male",
        height_cm=170,
        weight_kg=70,
        as_of=date(2026, 11, 20),
    )
    base.update(kw)
    return Individual(**base)


def _child(**kw) -> Individual:
    base = dict(
        name="unit-child",
        age_years=8,
        sex="female",
        height_cm=120,
        weight_kg=22,
        as_of=date(2026, 11, 20),
    )
    base.update(kw)
    return Individual(**base)


# --- BMI / waist ----------------------------------------------------------- #
def test_adult_bmi_category_boundaries():
    assert adult_bmi_category(18.4) == "Underweight"
    assert adult_bmi_category(18.5) == "Normal"
    assert adult_bmi_category(22.9) == "Normal"
    assert adult_bmi_category(23.0) == "Overweight"
    assert adult_bmi_category(24.9) == "Overweight"
    assert adult_bmi_category(25.0) == "Obese"


def test_waist_cutoffs_by_sex():
    assert waist_is_elevated("male", 90) is True
    assert waist_is_elevated("male", 89.9) is False
    assert waist_is_elevated("female", 80) is True
    assert waist_is_elevated("female", 79.9) is False


# --- Diet diversity -------------------------------------------------------- #
def test_child_dds_thresholds():
    low = _child(diet_groups={g: 10 for g in C.CHILD_DDS_GROUPS[:3]})
    score, maximum, status = diet_diversity(low)
    assert (score, maximum, status) == (3, 13, "Low")

    good = _child(diet_groups={g: 10 for g in C.CHILD_DDS_GROUPS[:10]})
    assert diet_diversity(good) == (10, 13, "Adequate")

    moderate = _child(diet_groups={g: 10 for g in C.CHILD_DDS_GROUPS[:6]})
    assert diet_diversity(moderate)[2] == "Moderate"


def test_below_minimum_gram_threshold_not_counted():
    person = _adult(diet_groups={g: 4.9 for g in C.ADULT_DDS_GROUPS[:9]})
    assert diet_diversity(person)[0] == 0


# --- Screening / care gap -------------------------------------------------- #
def test_screening_unknown_when_no_date():
    status, reason, nxt = screening_status(_adult(last_visit_date=None))
    assert status == C.CARE_GAP_STATUS["UNKNOWN"]
    assert nxt is None


def test_adult_screening_overdue():
    status, _, nxt = screening_status(
        _adult(last_visit_date=date(2019, 1, 1), family_history=["diabetes"])
    )
    assert status == C.CARE_GAP_STATUS["OVERDUE"]
    assert nxt is not None


def test_adult_screening_up_to_date():
    status, _, _ = screening_status(
        _adult(last_visit_date=date(2026, 9, 1), family_history=[])
    )
    assert status == C.CARE_GAP_STATUS["UP_TO_DATE"]


# --- Full assessment ------------------------------------------------------- #
def test_high_risk_adult_profile():
    person = _adult(
        height_cm=170, weight_kg=78, waist_cm=96,
        diet_groups={g: 10 for g in C.ADULT_DDS_GROUPS[:3]},
        family_history=["diabetes"],
        last_visit_date=date(2021, 1, 1),
    )
    result = assess(person)
    assert result.risk_level == "high"
    assert result.risk_score <= 100
    assert result.care_gap_status == C.CARE_GAP_STATUS["OVERDUE"]
    assert result.pathway.label.startswith("Adult comprehensive screening")
    labels = " ".join(f.label.lower() for f in result.factors)
    assert "obesity" in labels and "overdue" in labels


def test_low_risk_child_profile():
    person = _child(
        diet_groups={g: 10 for g in C.CHILD_DDS_GROUPS},
        last_visit_date=date(2026, 9, 1),
    )
    result = assess(person)
    assert result.risk_level == "low"
    assert result.care_gap_status == C.CARE_GAP_STATUS["UP_TO_DATE"]
    assert result.pathway.label.startswith("Well-Child Visit")


def test_child_bmi_not_classified():
    result = assess(_child())
    assert result.bmi is not None
    assert result.bmi_category is None
    assert any("growth charts" in n for n in result.data_quality_notes)


def test_score_is_capped_at_100():
    person = _adult(
        weight_kg=120, waist_cm=130,
        diet_groups={},
        family_history=["diabetes", "hypertension", "anaemia"],
        last_visit_date=date(2015, 1, 1),
    )
    assert assess(person).risk_score == 100


def test_missing_diet_is_flagged_not_scored():
    result = assess(_adult(diet_groups={}))
    assert result.dds_score == 0
    assert any("No diet data" in n for n in result.safeguards_notes)


def test_disclaimer_present_in_constants():
    assert "not a diagnosis" in C.DISCLAIMER.lower()
