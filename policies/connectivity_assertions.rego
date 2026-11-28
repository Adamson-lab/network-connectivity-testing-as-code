package connectivity.assertions

import rego.v1

default allow_assertion := false

allow_assertion if {
	input.provider in {"aws-reachability", "azure-connectivity", "gcp-network-intelligence", "hybrid-vpn-bgp"}
	input.protocol in {"TCP", "UDP", "HTTPS", "DNS", "BGP", "ICMP"}
	input.target_port >= 1
	input.target_port <= 65535
	input.mtu_bytes >= 1280
	input.mtu_bytes <= 9001
	input.max_rtt_ms > 0
	input.max_loss_pct >= 0
	input.max_loss_pct <= 100
	is_boolean(input.expected_reachable)
	is_boolean(input.tls_required)
}
