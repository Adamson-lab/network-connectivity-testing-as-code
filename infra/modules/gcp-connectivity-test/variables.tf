variable "test_group_id" {
  type        = string
  description = "GCP Network Intelligence Connectivity Test group identifier"
}

variable "gcp_region" {
  type        = string
  description = "GCP region for VPC/PSC connectivity probes"
}

variable "max_loss_pct" {
  type        = number
  description = "Maximum permitted packet loss percentage"
  default     = 0.1
}
