# Hybrid VPN and BGP Probe Guide

Covers `providers/hybrid-vpn-bgp/adapter.yaml`, 1400-byte MTU, BGP/NTP session assertions, and `infra/modules/hybrid-bgp-synthetic-agent`.

## Operational Reference

- Connectivity test specifications live in `test-suites/*.yaml` and are checked against `schema/connectivity_test.schema.json`.
- Default thresholds and allowlists live in `config/connectivity_defaults.json`.
- Run `PYTHONPATH=src python3 -m nettestctl.cli validate`, `PYTHONPATH=src python3 -m nettestctl.cli compile`, and `python3 -m unittest discover -s tests -p "test_*.py" -v` to verify.
