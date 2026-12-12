
terraform {
  required_version = ">= 1.9.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "3.6.2"
    }

    random = {
      source  = "hashicorp/random"
      version = "3.7.2"
    }
  }
}

provider "docker" {
  host = var.docker_host
}

locals {
  web_count = 3
}

resource "random_password" "database" {
  length  = 24
  special = false
}

resource "docker_network" "app" {
  name = "catshop-network"
}

resource "docker_volume" "postgres_data" {
  name = "catshop-postgres-data"
}

resource "docker_image" "postgres" {
  name         = "postgres:16-alpine"
  keep_locally = true
}

resource "docker_image" "nginx" {
  name         = "nginx:1.27-alpine"
  keep_locally = true
}

resource "docker_container" "database" {
  name  = "catshop-db"
  image = docker_image.postgres.image_id

  env = [
    "POSTGRES_DB=catshop",
    "POSTGRES_USER=catshop",
    "POSTGRES_PASSWORD=${random_password.database.result}"
  ]

  networks_advanced {
    name = docker_network.app.name
  }

  volumes {
    volume_name    = docker_volume.postgres_data.name
    container_path = "/var/lib/postgresql/data"
  }

  restart = "unless-stopped"
}

resource "docker_container" "web" {
  count = local.web_count

  name  = "web-${count.index}"
  image = docker_image.nginx.image_id

  command = [
    "sh",
    "-c",
    "printf 'server {\\n  listen 80;\\n  location = /whoami { return 200 \"$hostname\\\\n\"; }\\n}\\n' > /etc/nginx/conf.d/default.conf && nginx -g 'daemon off;'"
  ]

  networks_advanced {
    name = docker_network.app.name
  }

  restart = "unless-stopped"
}

resource "docker_container" "proxy" {
  name  = "catshop-proxy"
  image = docker_image.nginx.image_id

  ports {
    internal = 80
    external = var.port
    ip       = var.bind_ip
  }

  networks_advanced {
    name = docker_network.app.name
  }

  upload {
    content = templatefile("${path.module}/nginx.conf.tftpl", {
      web_count = local.web_count
    })
    file = "/etc/nginx/nginx.conf"
  }

  depends_on = [
    docker_container.web
  ]

  restart = "unless-stopped"
}
