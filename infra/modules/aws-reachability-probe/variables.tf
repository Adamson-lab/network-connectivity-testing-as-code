variable "probe_suite_id" {
  type        = string
  description = "Identifier for AWS VPC Reachability Analyzer and synthetic probe suite"
}

variable "aws_region" {
  type        = string
  description = "AWS region hosting source and target ENIs or Transit Gateway"
}

variable "mtu_bytes" {
  type        = number
  description = "Expected path MTU in bytes (jumbo frame up to 9001)"
  default     = 9001
  validation {
    condition     = var.mtu_bytes >= 1280 && var.mtu_bytes <= 9001
    error_message = "mtu_bytes must be between 1280 and 9001."
  }
}
