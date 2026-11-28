from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ConnectivityAssertionResult:
    test_id: str
    provider: str
    environment: str
    source_endpoint: str
    target_endpoint: str
    protocol: str
    target_port: int
    expected_reachable: bool
    simulated_reachable: bool
    reachability_matched: bool
    max_rtt_ms: float
    simulated_rtt_ms: float
    rtt_within_sla: bool
    max_loss_pct: float
    simulated_loss_pct: float
    loss_within_sla: bool
    mtu_bytes: int
    tls_required: bool
    status: str
    failure_reasons: list[str]
    posture_tags: list[str]
    owner_team: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "test_id": self.test_id,
            "provider": self.provider,
            "environment": self.environment,
            "source_endpoint": self.source_endpoint,
            "target_endpoint": self.target_endpoint,
            "protocol": self.protocol,
            "target_port": self.target_port,
            "expected_reachable": self.expected_reachable,
            "simulated_reachable": self.simulated_reachable,
            "reachability_matched": self.reachability_matched,
            "max_rtt_ms": self.max_rtt_ms,
            "simulated_rtt_ms": self.simulated_rtt_ms,
            "rtt_within_sla": self.rtt_within_sla,
            "max_loss_pct": self.max_loss_pct,
            "simulated_loss_pct": self.simulated_loss_pct,
            "loss_within_sla": self.loss_within_sla,
            "mtu_bytes": self.mtu_bytes,
            "tls_required": self.tls_required,
            "status": self.status,
            "failure_reasons": list(self.failure_reasons),
            "posture_tags": list(self.posture_tags),
            "owner_team": self.owner_team,
        }


def _derive_posture_tags(spec: dict[str, Any], rtt_ok: bool, loss_ok: bool) -> list[str]:
    tags: list[str] = []
    if spec.get("environment") == "prod":
        tags.append("prod_path")
    else:
        tags.append("nonprod_path")
    if spec.get("expected_reachable") is False:
        tags.append("negative_deny_assertion")
    else:
        tags.append("positive_allow_assertion")
    if spec.get("tls_required") is True:
        tags.append("tls_enforced")
    if int(spec.get("mtu_bytes", 1500)) >= 9000:
        tags.append("jumbo_mtu_9000")
    if rtt_ok and loss_ok:
        tags.append("sla_latency_loss_compliant")
    return tags


def evaluate_connectivity_test(spec: dict[str, Any]) -> ConnectivityAssertionResult:
    """Evaluate reachability expectation, RTT latency budget, and packet loss threshold for one test."""
    expected_reach = bool(spec["expected_reachable"])
    sim_reach = bool(spec["simulated_reachable"])
    max_rtt = float(spec["max_rtt_ms"])
    sim_rtt = float(spec["simulated_rtt_ms"])
    max_loss = float(spec["max_loss_pct"])
    sim_loss = float(spec["simulated_loss_pct"])

    reachability_matched = expected_reach == sim_reach
    if expected_reach is True:
        rtt_within_sla = sim_reach and (sim_rtt <= max_rtt)
        loss_within_sla = sim_reach and (sim_loss <= max_loss)
    else:
        rtt_within_sla = True
        loss_within_sla = (not sim_reach) or (sim_loss <= max_loss)

    reasons: list[str] = []
    if not reachability_matched:
        reasons.append(
            f"reachability mismatch: expected={expected_reach} got={sim_reach}"
        )
    if expected_reach is True and not sim_reach:
        reasons.append(f"target {spec['target_endpoint']}:{spec['target_port']} unreachable")
    if not rtt_within_sla:
        reasons.append(f"RTT SLA violated: simulated={sim_rtt}ms > max={max_rtt}ms")
    if not loss_within_sla:
        reasons.append(f"packet loss SLA violated: simulated={sim_loss}% > max={max_loss}%")

    passed = len(reasons) == 0
    status = "PASS" if passed else "FAIL"
    posture_tags = _derive_posture_tags(spec, rtt_within_sla, loss_within_sla)

    return ConnectivityAssertionResult(
        test_id=str(spec["test_id"]),
        provider=str(spec["provider"]),
        environment=str(spec["environment"]),
        source_endpoint=str(spec["source_endpoint"]),
        target_endpoint=str(spec["target_endpoint"]),
        protocol=str(spec["protocol"]),
        target_port=int(spec["target_port"]),
        expected_reachable=expected_reach,
        simulated_reachable=sim_reach,
        reachability_matched=reachability_matched,
        max_rtt_ms=max_rtt,
        simulated_rtt_ms=sim_rtt,
        rtt_within_sla=rtt_within_sla,
        max_loss_pct=max_loss,
        simulated_loss_pct=sim_loss,
        loss_within_sla=loss_within_sla,
        mtu_bytes=int(spec["mtu_bytes"]),
        tls_required=bool(spec["tls_required"]),
        status=status,
        failure_reasons=reasons,
        posture_tags=posture_tags,
        owner_team=str(spec["owner_team"]),
    )


def evaluate_all_tests(specs: list[dict[str, Any]]) -> list[ConnectivityAssertionResult]:
    results = [evaluate_connectivity_test(s) for s in specs]
    results.sort(key=lambda r: r.test_id)
    return results
