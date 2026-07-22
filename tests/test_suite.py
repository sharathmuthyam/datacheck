from pathlib import Path

from datacheck.suite import run_from_files

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


def test_sample_data_has_expected_failures():
    result = run_from_files(str(SAMPLE_DIR / "orders.csv"), str(SAMPLE_DIR / "checks.yaml"))

    assert not result.passed
    failed_checks = {(r.check_name, r.column) for r in result.failures}
    assert ("not_null", "customer_email") in failed_checks
    assert ("in_range", "quantity") in failed_checks
    assert ("allowed_values", "status") in failed_checks
    assert ("matches_regex", "customer_email") in failed_checks


def test_unique_order_id_passes():
    result = run_from_files(str(SAMPLE_DIR / "orders.csv"), str(SAMPLE_DIR / "checks.yaml"))
    order_id_result = next(r for r in result.results if r.column == "order_id")
    assert order_id_result.passed


def test_quantity_range_failure_count():
    result = run_from_files(str(SAMPLE_DIR / "orders.csv"), str(SAMPLE_DIR / "checks.yaml"))
    quantity_result = next(r for r in result.results if r.column == "quantity")
    assert quantity_result.failing_row_count == 3  # -1, 0, 150
