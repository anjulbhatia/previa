"""Root-level tests for the offline evaluation harness."""

from evals.run_evals import run


def test_eval_artifact_structure():
    art = run()
    assert art["cohort_size"] == 12
    assert sum(art["risk_distribution"].values()) == art["cohort_size"]
    assert set(art["segments"]) == {"age_group", "sex", "location"}


def test_calibration_not_claimed_without_outcomes():
    art = run()
    assert art["calibration"]["status"].startswith("not computed")
    assert art["calibration"]["brier"]["brier"] is None
