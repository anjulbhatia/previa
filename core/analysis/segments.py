"""Population segment analysis and small-cell safeguards.

Used by the Safeguards tab and the offline eval harness. Kept separate from the
risk engine so that engine logic stays individual-level and pure.
"""

from __future__ import annotations

from typing import Callable, Iterable

from core import constants as C


def _suppress(value: object, n: int) -> object:
    return "suppressed" if n < C.SMALL_CELL_THRESHOLD else value


def segment_table(
    records: Iterable[dict],
    segment_by: Callable[[dict], str],
    risk_key: str = "risk",
    gap_key: str = "care_gap",
) -> list[dict]:
    """Summarise a cohort by a segment key with small-cell suppression.

    Parameters
    ----------
    records: iterable of dicts, each with a risk level and care-gap status.
    segment_by: function mapping a record to its segment label.
    """
    buckets: dict[str, dict] = {}
    for rec in records:
        seg = segment_by(rec)
        b = buckets.setdefault(seg, {"segment": seg, "n": 0, "high": 0, "overdue": 0})
        b["n"] += 1
        if rec.get(risk_key) == "high":
            b["high"] += 1
        if rec.get(gap_key) == C.CARE_GAP_STATUS["OVERDUE"]:
            b["overdue"] += 1

    rows: list[dict] = []
    for seg, b in sorted(buckets.items()):
        n = b["n"]
        rows.append({
            "segment": seg,
            "n": n,
            "high": _suppress(b["high"], n),
            "overdue": _suppress(b["overdue"], n),
            "high_rate": _suppress(round(b["high"] / n * 100, 1) if n else None, n),
            "overdue_rate": _suppress(round(b["overdue"] / n * 100, 1) if n else None, n),
        })
    return rows


def cohort_is_small(n: int) -> bool:
    """Return True when a cohort is too small for stable segment rates."""
    return n < C.SMALL_CELL_THRESHOLD * 3
