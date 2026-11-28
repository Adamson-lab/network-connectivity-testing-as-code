terraform {
  required_version = ">= 1.6.0"
}

module "aws_probe" {
  source         = "../../modules/aws-reachability-probe"
  probe_suite_id = "aws-prod-reachability"
  aws_region     = "us-east-1"
  mtu_bytes      = 9001
}

module "azure_monitor" {
  source         = "../../modules/azure-connection-monitor"
  monitor_id     = "az-weu-connmon"
  azure_location = "westeurope"
  max_rtt_ms     = 25.0
}

module "gcp_test" {
  source        = "../../modules/gcp-connectivity-test"
  test_group_id = "gcp-usc1-netintel"
  gcp_region    = "us-central1"
  max_loss_pct  = 0.1
}

module "hybrid_bgp" {
  source           = "../../modules/hybrid-bgp-synthetic-agent"
  session_group_id = "dc1-lagos-bgp-probe"
  site_code        = "dc1-lagos"
  mtu_bytes        = 1400
}

module "evidence_sink" {
  source         = "../../modules/connectivity-evidence-sink"
  retention_days = 365
}

output "enterprise_connectivity_topology" {
  value = {
    aws      = module.aws_probe.aws_reachability_probe_descriptor
    azure    = module.azure_monitor.azure_connection_monitor_descriptor
    gcp      = module.gcp_test.gcp_connectivity_test_descriptor
    hybrid   = module.hybrid_bgp.hybrid_bgp_probe_descriptor
    evidence = module.evidence_sink.connectivity_evidence_sink_descriptor
  }
}
