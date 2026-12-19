module "stack" {
  source = "../../modules/stack"

  environment       = "integration"
  image             = var.image
  git_sha           = var.git_sha
  image_digest      = var.image_digest
  db_password       = var.db_password
  app_secret        = var.app_secret
  cat_greeting      = var.cat_greeting
  edge_network_name = var.edge_network_name
}