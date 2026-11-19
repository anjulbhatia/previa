"""Offline evaluation harness.

Runs the risk engine over the bundled simulated cohort and reports:

- risk distribution (low / moderate / high),
- care-gap distribution,
- segment reach with small-cell suppression,
- calibration diagnostics (empty until labelled outcomes exist).

This is separate from `core/tests/` (unit tests) and root `tests/`
(app/integration tests): it produces evaluation *artefacts*, not pass/fail.

Usage
-----
    python -m evals.run_evals          # JSON to stdout
    python evals/run_evals.py          # same, direct
"""

from __future__ import annotations

import json
from collections import Counter

from core import constants as C
from core.analysis.ml.calibration import brier_score, reliability_table
from core.analysis.segments import cohort_is_small, segment_table
from core.data.simulated_cases import get_cases
from core.engine import assess


def _records() -> list[dict]:
    records = []
    for person in get_cases():
        result = assess(person)
        records.append({
            "name": person.name,
            "age_group": "child" if person.is_child else "adult",
            "sex": person.sex,
            "location": person.location_type,
            "risk": result.risk_level,
            "score": result.risk_score,
            "care_gap": result.care_gap_status,
            "outcome": None,   # no labelled outcomes in the prototype
        })
    return records


def run() -> dict:
    """Compute and return the evaluation artefact as a dict."""
    records = _records()
    n = len(records)

    risk_dist = Counter(r["risk"] for r in records)
    gap_dist = Counter(r["care_gap"] for r in records)

    segments = {
        "age_group": segment_table(records, lambda r: r["age_group"]),
        "sex": segment_table(records, lambda r: r["sex"]),
        "location": segment_table(records, lambda r: r["location"]),
    }

    # Calibration is only meaningful with labelled outcomes.
    labelled = [r for r in records if r["outcome"] is not None]
    calibration = {
        "brier": brier_score(labelled),
        "reliability": reliability_table(labelled),
        "status": (
            "computed"
            if labelled
            else "not computed - no labelled outcomes in prototype (mocked design only)"
        ),
    }

    return {
        "cohort_size": n,
        "small_cohort": cohort_is_small(n),
        "risk_distribution": dict(risk_dist),
        "care_gap_distribution": dict(gap_dist),
        "recommended_rate_pct": round(
            sum(1 for r in records if r["risk"] == "high"
                or r["care_gap"] == C.CARE_GAP_STATUS["OVERDUE"]) / max(n, 1) * 100,
            1,
        ),
        "segments": segments,
        "calibration": calibration,
    }


def main() -> None:
    print(json.dumps(run(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
