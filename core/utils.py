"""Small, dependency-free helpers shared across the core package and app."""

from __future__ import annotations

import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

# --------------------------------------------------------------------------- #
# Date helpers
# --------------------------------------------------------------------------- #

def months_between(start: date, end: date) -> float:
    """Approximate whole months between two dates."""
    return (end - start).days / 30.4375


def years_between(start: date, end: date) -> float:
    """Approximate years between two dates (leap-year aware)."""
    return (end - start).days / 365.25


def add_months(d: date, months: int) -> date:
    """Add an approximate number of months to a date."""
    return d + timedelta(days=int(months * 30.4375))


def utc_now_iso() -> str:
    """Current UTC time as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat()


# --------------------------------------------------------------------------- #
# Numeric / boolean coercion (tolerant of missing values and NaN)
# --------------------------------------------------------------------------- #

def is_missing(value: Any) -> bool:
    """True for None, NaN, NaT, pandas.NA and similar missing sentinels."""
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    if isinstance(value, str) and value.strip().lower() in {"", "nan", "nat", "none", "<na>", "null"}:
        return True
    try:
        return bool(value != value)  # NaN-like sentinels are not equal to themselves
    except Exception:
        return True  # indeterminate comparisons are treated as missing


def to_bool(value: Any) -> bool:
    """Coerce loosely-typed values to bool; missing -> False."""
    if is_missing(value):
        return False
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes", "y"}
    return bool(value)


def to_number(value: Any) -> float | int | None:
    """Coerce to int/float; missing or unparseable -> None."""
    if is_missing(value):
        return None
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return value
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def to_date(value: Any) -> date | None:
    """Coerce loosely-typed values to ``datetime.date``; missing -> None."""
    if is_missing(value):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        pass
    for fmt in ("%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def bmi_from(height_cm: float | None, weight_kg: float | None) -> float | None:
    """Return BMI (kg/m^2) rounded to 1 dp, or None if inputs are missing."""
    if not height_cm or not weight_kg:
        return None
    h_m = height_cm / 100.0
    if h_m <= 0:
        return None
    return round(weight_kg / (h_m * h_m), 1)


def safe_pct(numerator: float, denominator: float, digits: int = 1) -> float | None:
    """Percentage that returns None instead of dividing by zero."""
    if not denominator:
        return None
    return round(numerator / denominator * 100, digits)


def format_date(d: date | None, fmt: str = "%d %b %Y") -> str:
    """Format a date, returning a stable placeholder when absent."""
    return d.strftime(fmt) if d else "—"


# --------------------------------------------------------------------------- #
# JSON helpers
# --------------------------------------------------------------------------- #

def read_json(path: Path | str, default: Any = None) -> Any:
    """Read a JSON file; return ``default`` on any error."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return {} if default is None else default


def json_safe(value: Any) -> Any:
    """Recursively convert numpy scalars and non-finite floats to JSON-safe values."""
    try:
        import numpy as np
    except ImportError:  # pragma: no cover - numpy is a hard dep in practice
        np = None

    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [json_safe(v) for v in value]
    if np is not None and isinstance(value, np.integer):
        return int(value)
    if np is not None and isinstance(value, np.floating):
        value = float(value)
    if isinstance(value, float):
        return None if math.isnan(value) or math.isinf(value) else value
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if np is not None and isinstance(value, np.ndarray):
        return json_safe(value.tolist())
    return value
