"""Load a YAML rule config and run it against a DataFrame as a Suite."""

from dataclasses import dataclass

import pandas as pd
import yaml

from . import checks

CHECK_FUNCS = {
    "not_null": checks.not_null,
    "unique": checks.unique,
    "in_range": checks.in_range,
    "allowed_values": checks.allowed_values,
    "matches_regex": checks.matches_regex,
}


@dataclass
class SuiteResult:
    results: list[checks.CheckResult]

    @property
    def passed(self) -> bool:
        return all(r.passed for r in self.results)

    @property
    def failures(self) -> list[checks.CheckResult]:
        return [r for r in self.results if not r.passed]


def load_rules(config_path: str) -> list[dict]:
    with open(config_path) as f:
        config = yaml.safe_load(f)
    return config.get("checks", [])


def run_suite(df: pd.DataFrame, rules: list[dict]) -> SuiteResult:
    results = []
    for rule in rules:
        rule = dict(rule)
        check_type = rule.pop("type")
        column = rule.pop("column")
        func = CHECK_FUNCS.get(check_type)
        if func is None:
            raise ValueError(f"Unknown check type: {check_type}")
        results.append(func(df, column, **rule))
    return SuiteResult(results=results)


def run_from_files(csv_path: str, config_path: str) -> SuiteResult:
    df = pd.read_csv(csv_path)
    rules = load_rules(config_path)
    return run_suite(df, rules)
