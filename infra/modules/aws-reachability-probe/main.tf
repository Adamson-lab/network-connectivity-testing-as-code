output "aws_reachability_probe_descriptor" {
  value = {
    probe_suite_id = var.probe_suite_id
    region         = var.aws_region
    mtu_bytes      = var.mtu_bytes
    managed_by     = "nettestctl"
  }
}
