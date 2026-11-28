output "azure_connection_monitor_descriptor" {
  value = {
    monitor_id = var.monitor_id
    location   = var.azure_location
    max_rtt_ms = var.max_rtt_ms
    managed_by = "nettestctl"
  }
}
