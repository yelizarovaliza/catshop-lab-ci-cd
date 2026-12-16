output "environment" {
  description = "Deployed environment"
  value       = "prod"
}

output "public_url" {
  description = "Public production URL"
  value       = var.public_url
}