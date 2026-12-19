
output "environment_network" {
  description = "Private network belonging to this environment"
  value       = docker_network.environment.name
}

output "proxy_container" {
  description = "Environment proxy container name"
  value       = docker_container.proxy.name
}

output "application_containers" {
  description = "Application replica container names"
  value       = docker_container.application[*].name
}
