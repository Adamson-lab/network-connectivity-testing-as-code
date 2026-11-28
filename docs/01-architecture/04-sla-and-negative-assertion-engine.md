# SLA and Negative Assertion Engine

Details how `src/nettestctl/evaluator.py` evaluates `expected_reachable`, `max_rtt_ms`, `max_loss_pct`, `mtu_bytes`, and `tls_required`.

## Operational Reference

- Connectivity test specifications live in `test-suites/*.yaml` and are checked against `schema/connectivity_test.schema.json`.
- Default thresholds and allowlists live in `config/connectivity_defaults.json`.
- Run `PYTHONPATH=src python3 -m nettestctl.cli validate`, `PYTHONPATH=src python3 -m nettestctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
