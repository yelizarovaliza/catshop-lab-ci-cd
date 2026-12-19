resource "docker_network" "edge" {
  name = "catshop-edge-network"
}

resource "docker_image" "nginx" {
  name         = "nginx:1.27-alpine"
  keep_locally = true
}

resource "docker_container" "edge" {
  name  = "catshop-edge"
  image = docker_image.nginx.image_id

  ports {
    internal = 80
    external = var.port
    ip       = var.bind_ip
  }

  upload {
    content = file("${path.module}/nginx.tftpl")
    file    = "/etc/nginx/conf.d/default.conf"
  }

  networks_advanced {
    name = docker_network.edge.name
  }

  restart = "unless-stopped"
}