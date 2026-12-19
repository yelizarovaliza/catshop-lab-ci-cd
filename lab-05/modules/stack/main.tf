
locals {
  network_name  = "catshop-${var.environment}-network"
  database_name = "catshop"
}

resource "docker_network" "environment" {
  name = local.network_name
}

resource "docker_image" "postgres" {
  name         = "postgres:16-alpine"
  keep_locally = true
}

resource "docker_container" "database" {
  name  = "catshop-${var.environment}-postgres"
  image = docker_image.postgres.image_id

  env = [
    "POSTGRES_DB=${local.database_name}",
    "POSTGRES_USER=catshop",
    "POSTGRES_PASSWORD=${var.db_password}"
  ]

  networks_advanced {
    name = docker_network.environment.name
  }

  restart = "unless-stopped"
}

resource "docker_image" "application" {
  name         = var.image
  keep_locally = true
}

resource "docker_container" "application" {
  count = var.app_replicas

  name  = "catshop-${var.environment}-app-${count.index}"
  image = docker_image.application.image_id

  env = [
    "APP_ENV=${var.environment}",
    "CAT_GREETING=${var.cat_greeting}",
    "APP_SECRET=${var.app_secret}",
    "DATABASE_URL=postgresql://catshop:${var.db_password}@${docker_container.database.name}:5432/${local.database_name}",
    "GIT_SHA=${var.git_sha}",
    "IMAGE_DIGEST=${var.image_digest}",
    "INSTANCE_ID=${var.environment}-app-${count.index}"
  ]

  networks_advanced {
    name    = docker_network.environment.name
    aliases = ["app"]
  }

  restart = "unless-stopped"

  depends_on = [docker_container.database]
}

resource "docker_image" "nginx" {
  name         = "nginx:1.27-alpine"
  keep_locally = true
}

resource "docker_container" "proxy" {
  name  = "catshop-${var.environment}-proxy"
  image = docker_image.nginx.image_id

  upload {
    content = templatefile("${path.module}/nginx.conf.tftpl", {
      environment  = var.environment
      app_replicas = var.app_replicas
    })
    file = "/etc/nginx/conf.d/default.conf"
  }

  networks_advanced {
    name = docker_network.environment.name
  }

  networks_advanced {
    name    = var.edge_network_name
    aliases = ["${var.environment}-proxy"]
  }

  restart = "unless-stopped"

  depends_on = [docker_container.application]
}
