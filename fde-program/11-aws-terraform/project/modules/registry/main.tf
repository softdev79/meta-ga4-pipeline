# What a release leaves behind: the images, and one file that says how Kubernetes should run them. Old releases stay, so we can go back.

variable "name" { type = string }

variable "images" {
  type    = set(string)
  default = ["backend", "dashboard", "copilot", "agent", "gateway"]
}

data "aws_caller_identity" "me" {}
data "aws_region" "here" {}

resource "aws_ecr_repository" "this" {
  for_each             = var.images
  name                 = "${var.name}/${each.key}"
  image_tag_mutability = "IMMUTABLE" # release 4711 is release 4711 for ever. Nobody can put something else under the same number
  force_delete         = true

  image_scanning_configuration { scan_on_push = true } # AWS looks for known security holes, free of charge
}

resource "aws_ecr_lifecycle_policy" "keep_five" {
  for_each   = aws_ecr_repository.this
  repository = each.value.name
  policy = jsonencode({ rules = [{
    rulePriority = 1
    description  = "Keep the newest five"
    selection    = { tagStatus = "any", countType = "imageCountMoreThan", countNumber = 5 }
    action       = { type = "expire" }
  }] })
}

resource "aws_s3_bucket" "releases" {
  bucket        = "${var.name}-releases-${data.aws_caller_identity.me.account_id}-${data.aws_region.here.region}"
  force_destroy = true
}

resource "aws_s3_bucket_public_access_block" "releases" {
  bucket                  = aws_s3_bucket.releases.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "releases" {
  bucket = aws_s3_bucket.releases.id
  versioning_configuration { status = "Enabled" }
}

output "registry" { value = "${data.aws_caller_identity.me.account_id}.dkr.ecr.${data.aws_region.here.region}.amazonaws.com" }
output "repository_arns" { value = [for r in aws_ecr_repository.this : r.arn] }
output "bucket" { value = aws_s3_bucket.releases.id }
output "bucket_arn" { value = aws_s3_bucket.releases.arn }
