output "hybrid_bgp_probe_descriptor" {
  value = {
    session_group_id = var.session_group_id
    site_code        = var.site_code
    mtu_bytes        = var.mtu_bytes
    managed_by       = "nettestctl"
  }
}
