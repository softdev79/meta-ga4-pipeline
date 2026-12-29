# terraform -chdir=modules/network init && terraform -chdir=modules/network test
# "mock_provider" is a pretend AWS inside Terraform. The tests need no account and take a second.

mock_provider "aws" {
  mock_data "aws_availability_zones" {
    defaults = { names = ["us-east-1a", "us-east-1b", "us-east-1c"] }
  }
  mock_data "aws_region" {
    defaults = { region = "us-east-1" }
  }
}

variables { name = "test" }

run "two_zones_and_four_subnets" {
  command = apply

  assert {
    condition     = join(" ", sort([for s in aws_subnet.public : s.cidr_block])) == "10.70.1.0/24 10.70.2.0/24" && join(" ", sort([for s in aws_subnet.private : s.cidr_block])) == "10.70.11.0/24 10.70.12.0/24"
    error_message = "The subnets have other addresses than expected. The firewall of the server and the network rules of Kubernetes count on these."
  }
  assert {
    condition     = length(distinct([for s in aws_subnet.private : s.availability_zone])) == 2
    error_message = "Both private subnets are in the same zone. Then a second copy of the database would not help."
  }
  assert {
    condition     = alltrue([for s in aws_subnet.private : s.map_public_ip_on_launch != true])
    error_message = "A private subnet hands out public addresses."
  }
}

run "private_means_no_way_to_the_internet" {
  command = apply

  assert {
    condition     = aws_route.to_the_internet.route_table_id == aws_route_table.public.id && alltrue([for a in aws_route_table_association.private : a.route_table_id == aws_route_table.private.id])
    error_message = "The private subnets use a route table that leads to the internet."
  }
}
