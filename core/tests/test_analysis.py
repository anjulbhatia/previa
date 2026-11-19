"""Unit tests for segment safeguards and calibration helpers."""

from core import constants as C
from core.analysis.ml.calibration import brier_score, reliability_table
from core.analysis.segments import cohort_is_small, segment_table


def _records(n_high: int, n_total: int) -> list[dict]:
    recs = []
    for i in range(n_total):
        recs.append({
            "risk": "high" if i < n_high else "low",
            "care_gap": C.CARE_GAP_STATUS["OVERDUE"] if i == 0 else C.CARE_GAP_STATUS["UP_TO_DATE"],
        })
    return recs


def test_small_cell_suppression():
    rows = segment_table(_records(1, 3), lambda r: "single")
    assert rows[0]["n"] == 3
    assert rows[0]["high"] == "suppressed"
    assert rows[0]["high_rate"] == "suppressed"


def test_large_cell_reported():
    rows = segment_table(_records(4, 10), lambda r: "big")
    assert rows[0]["n"] == 10
    assert rows[0]["high"] == 4
    assert rows[0]["high_rate"] == 40.0


def test_cohort_is_small_threshold():
    assert cohort_is_small(C.SMALL_CELL_THRESHOLD * 3 - 1) is True
    assert cohort_is_small(C.SMALL_CELL_THRESHOLD * 3) is False


def test_brier_score_empty_and_values():
    assert brier_score([])["brier"] is None
    # confident and correct -> 0; confident and wrong -> 1
    assert brier_score([{"score": 100, "outcome": True}])["brier"] == 0.0
    assert brier_score([{"score": 100, "outcome": False}])["brier"] == 1.0


def test_reliability_table_bins():
    records = [{"score": 10, "outcome": False}, {"score": 90, "outcome": True}]
    table = reliability_table(records, bins=2)
    assert len(table) == 2
    assert table[0]["observed_rate"] == 0.0
    assert table[1]["observed_rate"] == 1.0
