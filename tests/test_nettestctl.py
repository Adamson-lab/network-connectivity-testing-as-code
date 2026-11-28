from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ledger.connectivity_chain import ConnectivityAuditLedger
from nettestctl.cli import (
    compile_connectivity_artifacts,
    parse_flat_yaml,
    run_validate,
    validate_connectivity_test,
)
from nettestctl.evaluator import evaluate_all_tests, evaluate_connectivity_test
from scripts.doctor import run_doctor


class TestNetworkConnectivityAsCode(unittest.TestCase):
    def test_validation_positive_and_negative_cases(self) -> None:
        valid = {
            "test_id": "net-test-001",
            "provider": "aws-reachability",
            "environment": "prod",
            "source_endpoint": "10.0.1.10:443",
            "target_endpoint": "10.0.2.20:5432",
            "protocol": "TCP",
            "target_port": 5432,
            "expected_reachable": True,
            "max_rtt_ms": 10.0,
            "max_loss_pct": 0.1,
            "mtu_bytes": 9001,
            "tls_required": True,
            "simulated_rtt_ms": 2.5,
            "simulated_loss_pct": 0.0,
            "simulated_reachable": True,
            "owner_team": "net-ops",
        }
        ok, errs = validate_connectivity_test(valid)
        self.assertTrue(ok, errs)

        invalid = {
            "test_id": "x",
            "provider": "unknown-cloud",
            "environment": "lab",
            "source_endpoint": "a",
            "target_endpoint": "b",
            "protocol": "SCTP",
            "target_port": 70000,
            "expected_reachable": "yes",
            "max_rtt_ms": -1,
            "max_loss_pct": 150,
            "mtu_bytes": 500,
            "tls_required": 1,
            "simulated_rtt_ms": -5,
            "simulated_loss_pct": 120,
            "simulated_reachable": "no",
            "owner_team": "a",
        }
        bad_ok, bad_errs = validate_connectivity_test(invalid)
        self.assertFalse(bad_ok)
        self.assertGreaterEqual(len(bad_errs), 10)

    def test_positive_negative_and_sla_evaluation(self) -> None:
        deny_spec = {
            "test_id": "net-deny-001",
            "provider": "aws-reachability",
            "environment": "prod",
            "source_endpoint": "10.10.9.50:443",
            "target_endpoint": "10.10.4.12:5432",
            "protocol": "TCP",
            "target_port": 5432,
            "expected_reachable": False,
            "max_rtt_ms": 20.0,
            "max_loss_pct": 100.0,
            "mtu_bytes": 9001,
            "tls_required": False,
            "simulated_rtt_ms": 0.0,
            "simulated_loss_pct": 100.0,
            "simulated_reachable": False,
            "owner_team": "sec-ops",
        }
        res_deny = evaluate_connectivity_test(deny_spec)
        self.assertEqual(res_deny.status, "PASS")

        slow_spec = {
            "test_id": "net-slow-001",
            "provider": "azure-connectivity",
            "environment": "prod",
            "source_endpoint": "10.20.1.15:443",
            "target_endpoint": "10.20.8.9:443",
            "protocol": "HTTPS",
            "target_port": 443,
            "expected_reachable": True,
            "max_rtt_ms": 10.0,
            "max_loss_pct": 0.1,
            "mtu_bytes": 1500,
            "tls_required": True,
            "simulated_rtt_ms": 48.0,
            "simulated_loss_pct": 0.0,
            "simulated_reachable": True,
            "owner_team": "platform",
        }
        res_slow = evaluate_connectivity_test(slow_spec)
        self.assertEqual(res_slow.status, "FAIL")
        self.assertFalse(res_slow.rtt_within_sla)

    def test_compile_and_ledger_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "test-suites").mkdir()
            (root / "test-suites" / "t1.yaml").write_text(
                "test_id: net-tmp-001\n"
                "provider: gcp-network-intelligence\n"
                "environment: prod\n"
                "source_endpoint: 10.30.1.5:443\n"
                "target_endpoint: 10.30.2.5:443\n"
                "protocol: HTTPS\n"
                "target_port: 443\n"
                "expected_reachable: true\n"
                "max_rtt_ms: 20.0\n"
                "max_loss_pct: 0.1\n"
                "mtu_bytes: 1460\n"
                "tls_required: true\n"
                "simulated_rtt_ms: 4.2\n"
                "simulated_loss_pct: 0.0\n"
                "simulated_reachable: true\n"
                "owner_team: net-core\n",
                encoding="utf-8",
            )
            summary = compile_connectivity_artifacts(root)
            self.assertEqual(summary["total_tests"], 1)
            self.assertEqual(summary["passed_count"], 1)
            self.assertTrue(summary["chain_valid"])
            self.assertTrue((root / summary["matrix_csv"]).exists())
            self.assertTrue((root / summary["junit_xml"]).exists())
            self.assertTrue((root / summary["summary_txt"]).exists())
            junit_text = (root / summary["junit_xml"]).read_text(encoding="utf-8")
            self.assertIn('tests="1" failures="0"', junit_text)

        ledger = ConnectivityAuditLedger()
        ledger.append("evaluated_connectivity_test", "net-tmp-001", {"status": "PASS"})
        self.assertTrue(ledger.verify()[0])

        ledger._entries[0] = ledger._entries[0].__class__(
            seq=1,
            prev_hash="0" * 64,
            operation="evaluated_connectivity_test",
            test_id="net-tmp-001",
            payload_json='{"status":"FAIL"}',
            entry_hash=ledger._entries[0].entry_hash,
        )
        ok, _ = ledger.verify()
        self.assertFalse(ok)

    def test_doctor_validate_and_bench(self) -> None:
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(run_doctor(root), 0)
        self.assertEqual(run_validate(root), 0)
        parsed = parse_flat_yaml("tls_required: true\ntarget_port: 443\nmax_rtt_ms: 12.5\n")
        self.assertEqual(parsed, {"tls_required": True, "target_port": 443, "max_rtt_ms": 12.5})

        sample = {
            "test_id": "net-bench-001",
            "provider": "aws-reachability",
            "environment": "prod",
            "source_endpoint": "10.10.1.24:443",
            "target_endpoint": "10.10.4.12:5432",
            "protocol": "TCP",
            "target_port": 5432,
            "expected_reachable": True,
            "max_rtt_ms": 15.0,
            "max_loss_pct": 0.1,
            "mtu_bytes": 9001,
            "tls_required": True,
            "simulated_rtt_ms": 3.4,
            "simulated_loss_pct": 0.0,
            "simulated_reachable": True,
            "owner_team": "data-platform",
        }
        iters = 1000
        t0 = time.perf_counter()
        for _ in range(iters):
            out = evaluate_all_tests([sample])
            self.assertEqual(out[0].status, "PASS")
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        print(f"BENCH evaluate_all_tests ({iters} ops): {elapsed_ms:.2f} ms ({(elapsed_ms / iters) * 1000:.2f} us/op)")


if __name__ == "__main__":
    unittest.main()
