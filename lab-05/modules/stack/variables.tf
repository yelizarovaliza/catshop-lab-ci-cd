
variable "environment" {
  description = "Environment name: integration or prod"
  type        = string
}

variable "image" {
  description = "Immutable application image reference by digest"
  type        = string

  validation {
    condition     = can(regex("@sha256:[0-9a-f]{64}$", var.image))
    error_message = "The application image must be pinned by a sha256 digest."
  }
}

variable "git_sha" {
  description = "Git commit SHA baked into the image"
  type        = string
}

variable "image_digest" {
  description = "Digest of the deployed application image"
  type        = string
}

variable "db_password" {
  description = "Environment-specific PostgreSQL password"
  type        = string
  sensitive   = true
}

variable "app_secret" {
  description = "Environment-specific application secret"
  type        = string
  sensitive   = true
}

variable "cat_greeting" {
  description = "Environment-specific cat greeting"
  type        = string
}

variable "edge_network_name" {
  description = "Shared network created by the edge Terraform root"
  type        = string
}

variable "app_replicas" {
  description = "Number of application containers"
  type        = number
  default     = 2
}
