
variable "docker_host" {
  type = string
}

variable "port" {
  type    = number
  default = 8080
}

variable "bind_ip" {
  type    = string
  default = "127.0.0.1"
}

variable "public_url" {
  type = string
}

variable "web_count" {
  type    = number
  default = 3

  validation {
    condition     = var.web_count >= 1 && floor(var.web_count) == var.web_count
    error_message = "web_count must be a positive integer."
  }
}
