# Posture Tags and Classification

Explains `prod_path`, `nonprod_path`, `negative_deny_assertion`, `positive_allow_assertion`, `tls_enforced`, and `jumbo_mtu_9000`.

## Operational Reference

- Connectivity test specifications live in `test-suites/*.yaml` and are checked against `schema/connectivity_test.schema.json`.
- Default thresholds and allowlists live in `config/connectivity_defaults.json`.
- Run `PYTHONPATH=src python3 -m nettestctl.cli validate`, `PYTHONPATH=src python3 -m nettestctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
