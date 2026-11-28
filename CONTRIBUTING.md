# Contributing

1. Add or update connectivity test YAML files under `test-suites/*.yaml`.
2. Validate against `schema/connectivity_test.schema.json` and `config/connectivity_defaults.json`.
3. Run `PYTHONPATH=src python3 -m nettestctl.cli validate`, `PYTHONPATH=src python3 -m nettestctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` before submitting a pull request.
