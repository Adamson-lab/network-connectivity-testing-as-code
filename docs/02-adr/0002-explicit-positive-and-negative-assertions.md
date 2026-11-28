# ADR 0002: Explicit Positive and Negative Assertions

Supports both `expected_reachable: true` (allow/SLA) and `expected_reachable: false` (firewall/NACL deny verification) as first-class outcomes.

## Operational Reference

- Connectivity test specifications live in `test-suites/*.yaml` and are checked against `schema/connectivity_test.schema.json`.
- Default thresholds and allowlists live in `config/connectivity_defaults.json`.
- Run `PYTHONPATH=src python3 -m nettestctl.cli validate`, `PYTHONPATH=src python3 -m nettestctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
