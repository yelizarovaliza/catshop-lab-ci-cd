
variable "docker_host" {
  type = string
}

variable "port" {
  type    = number
  default = 8080
}

variable "bind_ip" {
  type    = string
  default = "0.0.0.0"
}

variable "public_url" {
  type = string
}
