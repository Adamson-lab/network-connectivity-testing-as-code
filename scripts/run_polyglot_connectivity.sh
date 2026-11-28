#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/src"

python3 -m nettestctl.cli validate
python3 -m nettestctl.cli compile
python3 scripts/doctor.py
python3 -m unittest discover -s tests -p "test_*.py" -v

if command -v go >/dev/null 2>&1; then
  go run src/go_prober/prober.go 127.0.0.1 80 || true
fi
if command -v rustc >/dev/null 2>&1; then
  rustc src/rust_socket_checker/socket_check.rs -o /tmp/net_sock_check && /tmp/net_sock_check 127.0.0.1:443 && rm -f /tmp/net_sock_check
fi
if command -v node >/dev/null 2>&1; then
  node --experimental-strip-types src/ts_assertion_runner/runner.ts || true
fi
