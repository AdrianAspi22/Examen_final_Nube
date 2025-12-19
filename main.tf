terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

# ---------------------------
# RED
# ---------------------------
resource "docker_network" "dojo_net" {
  name = "dojo_network"
}

# ---------------------------
# POSTGRES
# ---------------------------
resource "docker_image" "postgres" {
  name = "postgres:15"
}

resource "docker_container" "postgres" {
  name  = "dojo-postgres"
  image = docker_image.postgres.image_id

  env = [
    "POSTGRES_USER=postgres",
    "POSTGRES_PASSWORD=postgres",
    "POSTGRES_DB=auth_db"
  ]

  ports {
    internal = 5432
    external = 5432
  }

  networks_advanced {
    name = docker_network.dojo_net.name
  }
}

# ---------------------------
# AUTH SERVICE
# ---------------------------
resource "docker_image" "auth_service" {
  name = "auth-service"
  build {
    context = "${path.module}/auth-service"
  }
}

resource "docker_container" "auth_service" {
  name  = "auth-service"
  image = docker_image.auth_service.image_id

  ports {
    internal = 5000
    external = 5000
  }

  depends_on = [docker_container.postgres]

  networks_advanced {
    name = docker_network.dojo_net.name
  }
}

# ---------------------------
# PROMOTION SERVICE
# ---------------------------
resource "docker_image" "promotion_service" {
  name = "promotion-service"
  build {
    context = "${path.module}/promotion-service"
  }
}

resource "docker_container" "promotion_service" {
  name  = "promotion-service"
  image = docker_image.promotion_service.image_id

  ports {
    internal = 5001
    external = 5001
  }

  depends_on = [docker_container.postgres]

  networks_advanced {
    name = docker_network.dojo_net.name
  }
}
