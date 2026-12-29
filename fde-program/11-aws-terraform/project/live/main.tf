# The whole live environment on one page. Every "module" is a folder next door with one job.

terraform {
  required_version = ">= 1.11"
  required_providers {
    aws    = { source = "hashicorp/aws", version = "~> 6.75" }
    random = { source = "hashicorp/random", version = "~> 3.9" }
  }
  backend "s3" { key = "live.tfstate" } # the rest is in backend.hcl:  terraform init -backend-config=backend.hcl
}

provider "aws" {
  region = var.region
  default_tags { tags = { Project = "fde-program", Environment = "live" } }
}

locals {
  name   = "meridian-live"
  prefix = "/meridian/live"
}

module "network" {
  source = "../modules/network"
  name   = local.name
}

module "secrets" {
  source     = "../modules/secrets"
  prefix     = local.prefix
  names      = ["database-password", "jwt-secret", "webhook-secret", "demo-password", "swiftship-key", "deskpoint-secret"]
  generation = var.secret_generation
}

module "registry" {
  source = "../modules/registry"
  name   = local.name
}

module "database" {
  source      = "../modules/database"
  name        = local.name
  vpc_id      = module.network.vpc_id
  subnet_ids  = module.network.private_subnet_ids
  allowed     = { server = module.server.security_group_id }
  password    = { arn = module.secrets.arns["database-password"], generation = var.secret_generation }
  second_copy = var.database_second_copy
  backup_days = var.backup_days
  protect     = var.protect_data
}

module "cache" {
  source     = "../modules/cache"
  count      = var.cache ? 1 : 0
  name       = local.name
  vpc_id     = module.network.vpc_id
  subnet_ids = module.network.private_subnet_ids
  allowed    = { server = module.server.security_group_id }
}

module "server" {
  source              = "../modules/server"
  name                = local.name
  prefix              = local.prefix
  vpc_id              = module.network.vpc_id
  subnet_id           = module.network.public_subnet_ids[0]
  private_cidrs       = module.network.private_cidrs
  releases_bucket_arn = module.registry.bucket_arn
  repository_arns     = module.registry.repository_arns
  type                = var.server_type
  ami                 = var.server_ami
  hours_until_off     = var.hours_until_off
}

# What a release has to know about this place. The server reads it (modules/server/release.py).
resource "aws_ssm_parameter" "place" {
  for_each = {
    database-host   = module.database.host
    cache-url       = var.cache ? module.cache[0].url : "none"
    registry        = module.registry.registry
    releases-bucket = module.registry.bucket
  }
  name           = "${local.prefix}/${each.key}"
  type           = "String"
  insecure_value = each.value
}

module "edge" {
  source  = "../modules/edge"
  name    = local.name
  origin  = module.server.public_dns
  domain  = var.domain
  zone_id = var.zone_id
}

module "watch" {
  source          = "../modules/watch"
  name            = local.name
  email           = var.alert_email
  budget_usd      = var.budget_usd
  distribution_id = module.edge.distribution_id
  database_id     = module.database.id
  server_id       = module.server.id
}

module "pipeline" {
  source               = "../modules/pipeline"
  count                = var.github == null ? 0 : 1
  name                 = local.name
  github               = var.github
  provider_arn         = var.github_provider_arn
  repository_arns      = module.registry.repository_arns
  releases_bucket_arn  = module.registry.bucket_arn
  release_document_arn = module.server.release_document_arn
  server_name          = local.name
}
