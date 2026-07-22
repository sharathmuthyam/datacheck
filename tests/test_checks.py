import pandas as pd

from datacheck import checks


def test_not_null_catches_missing_value():
    df = pd.DataFrame({"email": ["a@x.com", None, "c@x.com"]})
    result = checks.not_null(df, "email")
    assert not result.passed
    assert result.failing_row_count == 1


def test_not_null_passes_when_no_nulls():
    df = pd.DataFrame({"email": ["a@x.com", "b@x.com"]})
    result = checks.not_null(df, "email")
    assert result.passed


def test_unique_catches_duplicates():
    df = pd.DataFrame({"id": [1, 2, 2, 3]})
    result = checks.unique(df, "id")
    assert not result.passed
    assert result.failing_row_count == 2


def test_in_range_catches_below_min_and_above_max():
    df = pd.DataFrame({"qty": [-1, 5, 50, 150]})
    result = checks.in_range(df, "qty", min_value=1, max_value=100)
    assert not result.passed
    assert result.failing_row_count == 2


def test_in_range_ignores_nan():
    df = pd.DataFrame({"qty": [5, None, 50]})
    result = checks.in_range(df, "qty", min_value=1, max_value=100)
    assert result.passed


def test_allowed_values_catches_unexpected_value():
    df = pd.DataFrame({"status": ["shipped", "pending", "bogus"]})
    result = checks.allowed_values(df, "status", values=["shipped", "pending", "cancelled"])
    assert not result.passed
    assert result.failing_row_count == 1


def test_matches_regex_catches_malformed_email():
    df = pd.DataFrame({"email": ["a@x.com", "not-an-email"]})
    result = checks.matches_regex(df, "email", pattern=r"^[\w.+-]+@[\w-]+\.[\w.-]+$")
    assert not result.passed
    assert result.failing_row_count == 1


def test_failure_rate_computed_correctly():
    df = pd.DataFrame({"qty": [-1, 5, 50, 150]})
    result = checks.in_range(df, "qty", min_value=1, max_value=100)
    assert result.failure_rate == 0.5
