output "edge_network_name" {
  description = "Shared Docker network for environment proxies"
  value       = docker_network.edge.name
}

output "edge_container_name" {
  description = "Edge reverse proxy container"
  value       = docker_container.edge.name
}

output "public_url" {
  description = "Public base URL"
  value       = var.public_url
}