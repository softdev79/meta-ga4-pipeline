# The most dangerous file of this module: it lets somebody outside of AWS in. So here we are strict.

mock_provider "aws" {
  mock_data "aws_region" {
    defaults = { region = "us-east-1" }
  }
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012" }
  }
  mock_resource "aws_iam_openid_connect_provider" {
    defaults = { arn = "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com" }
  }
}

variables {
  name                 = "test"
  github               = { owner = "you", repository = "your-repo", owner_id = 11, repository_id = 22 }
  repository_arns      = ["arn:aws:ecr:us-east-1:123456789012:repository/test/backend"]
  releases_bucket_arn  = "arn:aws:s3:::releases"
  release_document_arn = "arn:aws:ssm:us-east-1:123456789012:document/test-release"
  server_name          = "test"
}

run "only_one_repository_and_one_environment" {
  command = apply

  assert {
    condition = jsondecode(aws_iam_role.this.assume_role_policy).Statement[0].Condition.StringEquals["token.actions.githubusercontent.com:sub"] == [
      "repo:you@11/your-repo@22:environment:live",
      "repo:you/your-repo:environment:live",
    ]
    error_message = "Another repository, a pull request or another environment could bring out releases."
  }
  assert {
    condition     = !strcontains(aws_iam_role.this.assume_role_policy, "*") && !strcontains(aws_iam_role.this.assume_role_policy, "StringLike")
    error_message = "A star in the trust policy lets strangers in."
  }
}

run "it_cannot_change_anything_else" {
  command = apply

  assert {
    condition = alltrue([for s in jsondecode(aws_iam_role_policy.this.policy).Statement :
      alltrue([for a in flatten([s.Action]) : contains(["ecr", "s3", "ssm"], split(":", a)[0]) && !strcontains(a, "*")])
    ])
    error_message = "The robot may use only the registry, the releases and one script. No stars."
  }
  assert {
    condition     = alltrue([for s in jsondecode(aws_iam_role_policy.this.policy).Statement : s.Resource != "*" || contains(["Login", "SeeHowItWent"], s.Sid)])
    error_message = "Only two harmless rights may be for all resources, because AWS offers no other way."
  }
}

run "an_account_that_already_knows_github" {
  command = apply
  variables { provider_arn = "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com" }

  assert {
    condition     = length(aws_iam_openid_connect_provider.github) == 0
    error_message = "A second provider for the same address is refused by AWS."
  }
}
