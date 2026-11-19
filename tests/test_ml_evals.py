"""Fast tests for the ML evaluation harness helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd

from evals.ml_evals import (
    _json_safe,
    _overall_status,
    _suppression_selftest,
    capacity_table,
    missingness_stress,
)


def test_capacity_table_reports_coverage_and_recall():
    y = np.array([1, 1, 0, 1, 0, 0, 1, 0])
    p = np.array([0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2])
    table = capacity_table(y, p, thresholds=(0.5, 0.7))
    at_half = next(row for row in table if row["threshold"] == 0.5)
    assert at_half["coverage"] == 0.625
    assert at_half["precision"] == 0.6
    assert at_half["recall"] == 0.75


def test_small_cell_suppression_selftest():
    assert _suppression_selftest() is True


class _FakeModel:
    def predict_proba(self, frame):
        signal = pd.to_numeric(frame["age_years"], errors="coerce").fillna(0)
        p = (signal / 100.0).clip(0, 1).to_numpy()
        return np.column_stack([1 - p, p])


def test_missingness_stress_returns_degradation_fields():
    rng = np.random.default_rng(0)
    frame = pd.DataFrame(
        {
            "age_years": rng.integers(18, 80, size=200),
            "bmi_kg_m2": rng.normal(25, 4, size=200),
            "waist_circumference_cm": rng.normal(85, 10, size=200),
        }
    )
    target = pd.Series(frame["age_years"] > 50, index=frame.index)
    result = missingness_stress(frame, target, _FakeModel(), rows=100)
    assert result["n"] == 100
    assert result["stressed_roc_auc"] <= result["baseline_roc_auc"] + 0.01
    assert "mean_prediction_shift" in result


def test_overall_status_prefers_failure():
    assert _overall_status([{"status": "pass"}]) == "pass"
    assert _overall_status([{"status": "pass"}, {"status": "warn"}]) == "warn"
    assert _overall_status([{"status": "warn"}, {"status": "fail"}]) == "fail"


def test_json_safe_converts_numpy_types():
    payload = _json_safe({"a": np.int64(2), "b": np.float64(1.5), "c": [np.float64(0.2)]})
    assert payload == {"a": 2, "b": 1.5, "c": [0.2]}
