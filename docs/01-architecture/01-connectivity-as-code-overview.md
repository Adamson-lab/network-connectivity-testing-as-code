# Connectivity Testing as Code Overview

Explains how declarative connectivity assertions in `test-suites/*.yaml` are validated, evaluated against reachability and RTT/packet-loss SLAs, compiled into JSON/CSV/JUnit/TXT reports, and attested via a SHA-256 hash chain.

## Operational Reference

- Connectivity test specifications live in `test-suites/*.yaml` and are checked against `schema/connectivity_test.schema.json`.
- Default thresholds and allowlists live in `config/connectivity_defaults.json`.
- Run `PYTHONPATH=src python3 -m nettestctl.cli validate`, `PYTHONPATH=src python3 -m nettestctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
