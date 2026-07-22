"""CLI: run a check suite against a CSV and report pass/fail.

Usage:
    python -m datacheck.cli --csv data.csv --config checks.yaml
"""

import argparse
import sys

from .suite import run_from_files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, help="Path to the CSV file to validate")
    parser.add_argument("--config", required=True, help="Path to the YAML rule config")
    args = parser.parse_args()

    result = run_from_files(args.csv, args.config)

    for r in result.results:
        status = "PASS" if r.passed else "FAIL"
        print(f"[{status}] {r.check_name}({r.column}) -- {r.failing_row_count}/{r.total_row_count} failing rows")
        if not r.passed:
            print(f"         sample failing values: {r.failing_sample}")

    if result.passed:
        print("\nAll checks passed.")
        sys.exit(0)
    else:
        print(f"\n{len(result.failures)} check(s) failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
