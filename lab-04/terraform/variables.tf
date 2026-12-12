
variable "docker_host" {
  description = "Docker daemon endpoint supplied by the execution environment."
  type        = string
}

variable "port" {
  description = "Host port exposed by the reverse proxy."
  type        = number
  default     = 8080
}

variable "bind_ip" {
  description = "Host IP address used by the reverse proxy."
  type        = string
  default     = "0.0.0.0"
}
