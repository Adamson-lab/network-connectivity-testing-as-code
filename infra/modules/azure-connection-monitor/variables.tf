variable "monitor_id" {
  type        = string
  description = "Azure Network Watcher Connection Monitor identifier"
}

variable "azure_location" {
  type        = string
  description = "Azure region for connection test endpoint"
}

variable "max_rtt_ms" {
  type        = number
  description = "Maximum allowed round-trip latency threshold in milliseconds"
  default     = 25.0
}
