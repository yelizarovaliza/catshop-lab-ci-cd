variable "docker_host" {
  description = "Docker engine endpoint"
  type        = string
}

variable "image" {
  description = "Application image pinned by digest"
  type        = string
}

variable "git_sha" {
  description = "Git commit SHA baked into the image"
  type        = string
}

variable "image_digest" {
  description = "Immutable image digest"
  type        = string
}

variable "db_password" {
  description = "Integration database password"
  type        = string
  sensitive   = true
}

variable "app_secret" {
  description = "Integration application secret"
  type        = string
  sensitive   = true
}

variable "cat_greeting" {
  description = "Integration-specific cat greeting"
  type        = string
}

variable "edge_network_name" {
  description = "Shared network created by the edge root"
  type        = string
  default     = "catshop-edge-network"
}

variable "public_url" {
  description = "Public integration URL"
  type        = string
}

variable "port" {
  description = "Port supplied by the deployment helper"
  type        = number
  default     = 0
}

variable "bind_ip" {
  description = "Bind IP supplied by the deployment helper"
  type        = string
  default     = "127.0.0.1"
}