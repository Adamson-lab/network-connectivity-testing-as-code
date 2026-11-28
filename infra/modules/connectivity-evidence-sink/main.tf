output "connectivity_evidence_sink_descriptor" {
  value = {
    retention_days = var.retention_days
    worm_locked    = true
  }
}
