variable "session_group_id" {
  type        = string
  description = "Hybrid site-to-site IPsec / Direct Connect / ExpressRoute BGP probe group"
}

variable "site_code" {
  type        = string
  description = "Datacenter site identifier"
}

variable "mtu_bytes" {
  type        = number
  description = "Path MTU across encrypted tunnel"
  default     = 1400
}
