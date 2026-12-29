# GitHub Actions may bring releases to our server, without any password or key in GitHub.
# GitHub gives every run a signed letter that says which repository it is. AWS checks the letter and lends out rights for one hour.

variable "name" { type = string }

variable "github" {
  description = "Your repository. The two numbers: curl -s https://api.github.com/repos/OWNER/REPOSITORY  (id, and owner.id)"
  type        = object({ owner = string, repository = string, owner_id = number, repository_id = number })
}

variable "environment" {
  description = "The GitHub environment that a run must use. In GitHub you decide who has to say yes before it starts"
  type        = string
  default     = "live"
}

variable "provider_arn" {
  description = "An AWS account can know GitHub only once. Does yours already? Then its ARN, otherwise leave it empty"
  type        = string
  default     = ""
}

variable "repository_arns" { type = list(string) }
variable "releases_bucket_arn" { type = string }
variable "release_document_arn" { type = string }
variable "server_name" { type = string }

data "aws_region" "here" {}
data "aws_caller_identity" "me" {}

resource "aws_iam_openid_connect_provider" "github" {
  count          = var.provider_arn == "" ? 1 : 0
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

locals {
  letter = "token.actions.githubusercontent.com"
  g      = var.github
  who = [ # since the summer of 2026, new repositories sign with their numbers too. A name can be given to somebody else, a number never
    "repo:${local.g.owner}@${local.g.owner_id}/${local.g.repository}@${local.g.repository_id}:environment:${var.environment}",
    "repo:${local.g.owner}/${local.g.repository}:environment:${var.environment}",
  ]
}

resource "aws_iam_role" "this" {
  name                 = "${var.name}-release-robot"
  description          = "GitHub Actions of ${local.g.owner}/${local.g.repository}"
  max_session_duration = 3600
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = var.provider_arn == "" ? aws_iam_openid_connect_provider.github[0].arn : var.provider_arn }
      Condition = { StringEquals = { "${local.letter}:aud" = "sts.amazonaws.com", "${local.letter}:sub" = local.who } } # never StringLike with a *
    }]
  })
}

resource "aws_iam_role_policy" "this" {
  name = "send-a-release-and-nothing-else"
  role = aws_iam_role.this.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Login", Effect = "Allow", Action = "ecr:GetAuthorizationToken", Resource = "*" },
      { Sid = "SendImages", Effect = "Allow", Resource = var.repository_arns
        Action = ["ecr:BatchCheckLayerAvailability", "ecr:InitiateLayerUpload", "ecr:UploadLayerPart", "ecr:CompleteLayerUpload", "ecr:PutImage",
      "ecr:BatchGetImage", "ecr:DescribeImages"] },
      { Sid = "SendTheRelease", Effect = "Allow", Action = ["s3:PutObject", "s3:GetObject"], Resource = "${var.releases_bucket_arn}/releases/*" },
      { Sid = "StartThisOneScript", Effect = "Allow", Action = "ssm:SendCommand", Resource = var.release_document_arn },
      { Sid      = "OnThisOneServer", Effect = "Allow", Action = "ssm:SendCommand"
        Resource = "arn:aws:ec2:${data.aws_region.here.region}:${data.aws_caller_identity.me.account_id}:instance/*"
      Condition = { StringEquals = { "aws:ResourceTag/Name" = var.server_name } } },
      { Sid = "SeeHowItWent", Effect = "Allow", Action = "ssm:ListCommandInvocations", Resource = "*" },
    ]
  })
}

output "role_arn" { value = aws_iam_role.this.arn }
