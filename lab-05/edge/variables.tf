variable "docker_host" {
  description = "Docker engine endpoint"
  type        = string
}

variable "port" {
  description = "Host port assigned to the edge"
  type        = number
}

variable "bind_ip" {
  description = "Host IP address for the published port"
  type        = string
  default     = "127.0.0.1"
}

variable "public_url" {
  description = "Public base URL for this deployment"
  type        = string
}