# Connectivity Evidence Sink Module

Documents `infra/modules/connectivity-evidence-sink` with minimum 90-day (default 365-day) retention.

## Operational Reference

- Connectivity test specifications live in `test-suites/*.yaml` and are checked against `schema/connectivity_test.schema.json`.
- Default thresholds and allowlists live in `config/connectivity_defaults.json`.
- Run `PYTHONPATH=src python3 -m nettestctl.cli validate`, `PYTHONPATH=src python3 -m nettestctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
