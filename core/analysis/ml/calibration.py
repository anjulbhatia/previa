"""Calibration and discrimination metrics for prioritisation scores.

IMPORTANT
---------
The NutriRisk Bridge priority score is a *ranking weight*, not a calibrated
probability. These helpers treat `score / 100` as a nominal predicted
probability only so that, once real labelled outcomes exist, calibration can be
measured. Until then they return diagnostics with an explicit caveat.

Each record is a dict with at least:
    {"score": int 0-100, "outcome": bool}
"""

from __future__ import annotations

from typing import Iterable


def _clean(records: Iterable[dict]) -> list[tuple[float, bool]]:
    out: list[tuple[float, bool]] = []
    for r in records:
        score = r.get("score")
        outcome = r.get("outcome")
        if score is None or outcome is None:
            continue
        p = max(0.0, min(1.0, float(score) / 100.0))
        out.append((p, bool(outcome)))
    return out


def brier_score(records: Iterable[dict]) -> dict:
    """Brier score (lower is better) with a sample-size caveat."""
    data = _clean(records)
    if not data:
        return {"n": 0, "brier": None, "note": "No labelled records."}
    value = sum((p - (1.0 if y else 0.0)) ** 2 for p, y in data) / len(data)
    note = (
        "Score used as nominal probability; not clinically calibrated."
        if len(data) < 30 else ""
    )
    return {"n": len(data), "brier": round(value, 4), "note": note}


def reliability_table(records: Iterable[dict], bins: int = 5) -> list[dict]:
    """Group records into score bins and compare predicted vs observed rate."""
    data = _clean(records)
    if not data:
        return []
    bins = max(1, bins)
    width = 1.0 / bins
    table: list[dict] = []
    for i in range(bins):
        lo, hi = i * width, (i + 1) * width
        bucket = [(p, y) for p, y in data if lo <= p < hi or (i == bins - 1 and p == 1.0)]
        if not bucket:
            continue
        mean_pred = sum(p for p, _ in bucket) / len(bucket)
        observed = sum(1 for _, y in bucket if y) / len(bucket)
        table.append({
            "bin": f"{lo:.1f}-{hi:.1f}",
            "n": len(bucket),
            "predicted_rate": round(mean_pred, 3),
            "observed_rate": round(observed, 3),
            "gap": round(observed - mean_pred, 3),
        })
    return table
