output "gcp_connectivity_test_descriptor" {
  value = {
    test_group_id = var.test_group_id
    region        = var.gcp_region
    max_loss_pct  = var.max_loss_pct
    managed_by    = "nettestctl"
  }
}
