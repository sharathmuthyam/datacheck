# datacheck — declarative data quality checks

Validates a CSV against a YAML rule file and reports exactly which rows fail
which checks. The kind of thing you'd wire into an ingestion pipeline right
before loading data into a warehouse — catch bad data before it lands, not
after a dashboard shows a weird number.

## Why declarative rules

Data quality checks (not-null, uniqueness, valid ranges, allowed value sets)
are almost always the same handful of patterns applied to different columns.
Writing custom validation code per dataset doesn't scale and drifts out of
sync with the data. A YAML rule file makes the checks reviewable in a PR,
reusable across datasets, and independent of pipeline code.

## Example

```yaml
# checks.yaml
checks:
  - type: not_null
    column: customer_email

  - type: unique
    column: order_id

  - type: in_range
    column: quantity
    min_value: 1
    max_value: 100

  - type: allowed_values
    column: status
    values: [shipped, pending, cancelled]

  - type: matches_regex
    column: customer_email
    pattern: '^[\w.+-]+@[\w-]+\.[\w.-]+$'
```

```bash
python -m datacheck.cli --csv orders.csv --config checks.yaml
```

```
[FAIL] not_null(customer_email) -- 1/10 failing rows
         sample failing values: [nan]
[PASS] unique(order_id) -- 0/10 failing rows
[FAIL] in_range(quantity) -- 3/10 failing rows
         sample failing values: [-1, 0, 150]
[FAIL] allowed_values(status) -- 1/10 failing rows
         sample failing values: ['unknown_status']
[FAIL] matches_regex(customer_email) -- 1/10 failing rows
         sample failing values: ['frank@example']

4 check(s) failed.
```

Exit code is `1` when any check fails, `0` when all pass — designed to drop
straight into a CI job or pipeline step as a gate.

## Running it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

python -m datacheck.cli --csv sample_data/orders.csv --config sample_data/checks.yaml
```

## Tests

```bash
python -m pytest -v
```

## Check types

| Type | Params | Catches |
|---|---|---|
| `not_null` | — | missing values |
| `unique` | — | duplicate values |
| `in_range` | `min_value`, `max_value` | out-of-bounds numbers |
| `allowed_values` | `values` | values outside a fixed set |
| `matches_regex` | `pattern` | values that don't match a format |

## Layout

```
src/datacheck/
  checks.py   # individual check functions, each returns a CheckResult
  suite.py    # loads YAML rules, runs them against a DataFrame
  cli.py      # CLI entrypoint
sample_data/
  orders.csv    # synthetic data with intentional violations
  checks.yaml   # the rule file that catches them
tests/
```

## License

MIT
