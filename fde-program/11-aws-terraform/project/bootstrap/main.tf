# Lab 2. Terraform writes down everything it built in a file, the "state". On your laptop that file can get lost, and two people
# would each have their own. So the first thing we build is a safe place for it: a bucket that keeps old versions.
# This small project itself keeps its state on your laptop. Somebody has to be first.

terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.75" }
  }
}

provider "aws" {
  region = var.region
  default_tags { tags = { Project = "fde-program", Lab = "m11-state" } }
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "delete_with_content" {
  description = "Say true only when you are finished with the whole module and want to delete the bucket"
  type        = bool
  default     = false
}

data "aws_caller_identity" "me" {}

resource "aws_s3_bucket" "state" {
  bucket        = "meridian-terraform-state-${data.aws_caller_identity.me.account_id}-${var.region}"
  force_destroy = var.delete_with_content
}

resource "aws_s3_bucket_versioning" "state" {
  bucket = aws_s3_bucket.state.id
  versioning_configuration { status = "Enabled" } # a damaged state can be taken back
}

resource "aws_s3_bucket_lifecycle_configuration" "state" {
  bucket = aws_s3_bucket_versioning.state.bucket
  rule {
    id     = "old-versions"
    status = "Enabled"
    filter {}
    noncurrent_version_expiration { noncurrent_days = 60 }
  }
}

resource "aws_s3_bucket_public_access_block" "state" {
  bucket                  = aws_s3_bucket.state.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "state" {
  bucket     = aws_s3_bucket.state.id
  policy     = data.aws_iam_policy_document.only_encrypted.json
  depends_on = [aws_s3_bucket_public_access_block.state] # S3 does not like two changes to the locks at the same time
}

data "aws_iam_policy_document" "only_encrypted" {
  statement {
    sid       = "NeverWithoutEncryption"
    effect    = "Deny"
    actions   = ["s3:*"]
    resources = [aws_s3_bucket.state.arn, "${aws_s3_bucket.state.arn}/*"]
    principals {
      type        = "*"
      identifiers = ["*"]
    }
    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }
}

output "backend" {
  description = "terraform output -raw backend > ../live/backend.hcl"
  value       = <<-EOT
    bucket       = "${aws_s3_bucket.state.id}"
    region       = "${var.region}"
    use_lockfile = true
  EOT
}
