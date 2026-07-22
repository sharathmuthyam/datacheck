"""Individual data quality checks.

Each check inspects one column of a pandas DataFrame and returns a
CheckResult describing whether it passed, and which rows failed if not.
Checks are intentionally dumb and composable -- the Suite in suite.py
decides what to run and how to report on them.
"""

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class CheckResult:
    check_name: str
    column: str
    passed: bool
    failing_row_count: int
    total_row_count: int
    failing_sample: list = field(default_factory=list)

    @property
    def failure_rate(self) -> float:
        if self.total_row_count == 0:
            return 0.0
        return self.failing_row_count / self.total_row_count


def _result(name: str, column: str, df: pd.DataFrame, failing_mask: pd.Series) -> CheckResult:
    failing = df[failing_mask]
    return CheckResult(
        check_name=name,
        column=column,
        passed=failing.empty,
        failing_row_count=len(failing),
        total_row_count=len(df),
        failing_sample=failing[column].head(5).tolist(),
    )


def not_null(df: pd.DataFrame, column: str) -> CheckResult:
    return _result("not_null", column, df, df[column].isna())


def unique(df: pd.DataFrame, column: str) -> CheckResult:
    return _result("unique", column, df, df[column].duplicated(keep=False))


def in_range(df: pd.DataFrame, column: str, min_value: float | None = None, max_value: float | None = None) -> CheckResult:
    series = df[column]
    mask = pd.Series(False, index=df.index)
    if min_value is not None:
        mask |= series < min_value
    if max_value is not None:
        mask |= series > max_value
    return _result("in_range", column, df, mask.fillna(False))


def allowed_values(df: pd.DataFrame, column: str, values: list) -> CheckResult:
    allowed = set(values)
    mask = ~df[column].isin(allowed) & df[column].notna()
    return _result("allowed_values", column, df, mask)


def matches_regex(df: pd.DataFrame, column: str, pattern: str) -> CheckResult:
    mask = ~df[column].astype(str).str.match(pattern) & df[column].notna()
    return _result("matches_regex", column, df, mask)
