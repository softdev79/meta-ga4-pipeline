# What must always be true for our server, whoever changes the code next year.

mock_provider "aws" {
  mock_data "aws_region" {
    defaults = { region = "us-east-1" }
  }
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012" }
  }
  mock_data "aws_ec2_managed_prefix_list" {
    defaults = { id = "pl-12345678" }
  }
  mock_data "aws_ssm_parameter" {
    defaults = { insecure_value = "ami-0123456789abcdef0" }
  }
}

variables {
  name                = "test"
  prefix              = "/meridian/test"
  vpc_id              = "vpc-1"
  subnet_id           = "subnet-1"
  private_cidrs       = ["10.70.11.0/24", "10.70.12.0/24"]
  releases_bucket_arn = "arn:aws:s3:::releases"
  repository_arns     = ["arn:aws:ecr:us-east-1:123456789012:repository/test/backend"]
}

run "only_cloudfront_may_come_in" {
  command = plan

  assert {
    condition     = aws_vpc_security_group_ingress_rule.cloudfront.prefix_list_id == "pl-12345678" && aws_vpc_security_group_ingress_rule.cloudfront.cidr_ipv4 == null
    error_message = "The door must be open for CloudFront only."
  }
}

run "containers_cannot_borrow_the_rights_of_the_server" {
  command = plan

  assert {
    condition     = aws_instance.this.metadata_options[0].http_tokens == "required" && aws_instance.this.metadata_options[0].http_put_response_hop_limit == 1
    error_message = "The metadata service must ask for a token and must not answer containers."
  }
}

run "a_strange_release_number_is_refused" {
  command = plan

  assert {
    condition     = length(regexall(jsondecode(aws_ssm_document.release.content).parameters.Tag.allowedPattern, "v1'; rm -rf / #")) == 0
    error_message = "Somebody could send commands to our server inside the number of a release."
  }
  assert {
    condition     = length(regexall(jsondecode(aws_ssm_document.release.content).parameters.Tag.allowedPattern, "3f2a9c01be")) == 1
    error_message = "A normal release number must be allowed."
  }
}

run "it_switches_itself_off" {
  command = plan

  assert {
    condition     = strcontains(aws_instance.this.user_data, "shutdown -h +240")
    error_message = "Nobody wants to pay for a forgotten lab."
  }
}

run "but_not_when_it_should_run_for_ever" {
  command = plan
  variables { hours_until_off = 0 }

  assert {
    condition     = !strcontains(aws_instance.this.user_data, "shutdown")
    error_message = "With 0 hours the server must stay on."
  }
}
