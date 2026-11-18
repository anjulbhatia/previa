"""Unit tests for shared core utilities."""

from datetime import date

from core.utils import add_months, bmi_from, format_date, months_between, safe_pct, years_between


def test_bmi_from_valid_and_missing():
    assert bmi_from(170, 70) == 24.2
    assert bmi_from(None, 70) is None
    assert bmi_from(170, None) is None
    assert bmi_from(0, 70) is None


def test_months_and_years_between():
    assert round(months_between(date(2026, 1, 1), date(2026, 7, 1))) == 6
    assert round(years_between(date(2020, 1, 1), date(2026, 1, 1))) == 6


def test_add_months_approximate():
    result = add_months(date(2026, 1, 1), 1)
    assert 28 <= (result - date(2026, 1, 1)).days <= 31


def test_safe_pct_no_zero_division():
    assert safe_pct(1, 2) == 50.0
    assert safe_pct(1, 0) is None


def test_format_date_placeholder():
    assert format_date(None) == "—"
    assert format_date(date(2026, 11, 20)) == "20 Nov 2026"
