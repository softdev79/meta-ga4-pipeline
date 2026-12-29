# Lab 1. The smallest useful Terraform project: one private bucket and one note for every warehouse. It costs nothing.
#
#   terraform init        fetch the plugin that knows AWS
#   terraform plan        show what would change. Nothing happens yet
#   terraform apply       do it, after you typed "yes"
#   terraform destroy     take everything away again

terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.75" } # 6.75 or newer, but never 7: a new first number may break things
  }
}

provider "aws" {
  region = var.region
  default_tags { tags = { Project = "fde-program", Lab = "m11-first-steps" } } # every resource gets these, so nothing gets lost
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "warehouses" {
  description = "Code and city of every Meridian warehouse"
  type        = map(string)
  default     = { BLR = "Bengaluru", BHI = "Bhiwandi", GGN = "Gurugram" }

  validation {
    condition     = alltrue([for code in keys(var.warehouses) : can(regex("^[A-Z]{3}$", code))])
    error_message = "A warehouse code has exactly three capital letters, for example BLR."
  }
}

data "aws_caller_identity" "me" {} # "data" asks AWS something. "resource" builds something

resource "aws_s3_bucket" "notes" {
  bucket        = "meridian-first-steps-${data.aws_caller_identity.me.account_id}" # bucket names are unique in the whole world
  force_destroy = true                                                             # a lab bucket may be deleted with its files. Never write this for real data
}

resource "aws_s3_bucket_public_access_block" "notes" {
  bucket                  = aws_s3_bucket.notes.id # this line is also the order: first the bucket, then its lock
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_ssm_parameter" "warehouse" {
  for_each       = var.warehouses # one resource for every line of the list
  name           = "/meridian/first-steps/warehouse/${each.key}"
  type           = "String"
  insecure_value = each.value # "insecure" only means that Terraform may show it on the screen. A password goes into value_wo (Module 11, "live")
}

resource "aws_s3_object" "welcome" {
  bucket       = aws_s3_bucket.notes.id
  key          = "welcome.txt"
  content_type = "text/plain"
  content      = "Meridian has ${length(var.warehouses)} warehouses: ${join(", ", values(var.warehouses))}.\n"
}

output "bucket" { value = aws_s3_bucket.notes.id }
output "read_the_note" { value = "aws s3 cp s3://${aws_s3_bucket.notes.id}/${aws_s3_object.welcome.key} -" }
