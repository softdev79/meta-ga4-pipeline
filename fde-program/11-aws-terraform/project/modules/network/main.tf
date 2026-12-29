# Our own piece of network: two zones, and in each zone a public and a private part.
# There is no NAT gateway. It costs about 33 dollars a month, and nothing in our private part needs the internet.

variable "name" { type = string }

variable "cidr" {
  description = "The addresses of this network. Choose others than your customer uses, or you can never connect the two"
  type        = string
  default     = "10.70.0.0/16"
}

data "aws_availability_zones" "here" {
  state            = "available"
  exclude_zone_ids = ["use1-az3"] # an old zone in us-east-1 without modern servers and without EKS
}

locals {
  zones = { for i, zone in slice(data.aws_availability_zones.here.names, 0, 2) : zone => i }
}

resource "aws_vpc" "this" {
  cidr_block           = var.cidr
  enable_dns_support   = true
  enable_dns_hostnames = true
  tags                 = { Name = var.name }
}

resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id
  tags   = { Name = var.name }
}

resource "aws_subnet" "public" {
  for_each                = local.zones
  vpc_id                  = aws_vpc.this.id
  availability_zone       = each.key
  cidr_block              = cidrsubnet(var.cidr, 8, 1 + each.value) # 10.70.1.0/24 and 10.70.2.0/24
  map_public_ip_on_launch = true
  tags                    = { Name = "${var.name}-public-${each.key}" }
}

resource "aws_subnet" "private" {
  for_each          = local.zones
  vpc_id            = aws_vpc.this.id
  availability_zone = each.key
  cidr_block        = cidrsubnet(var.cidr, 8, 11 + each.value) # 10.70.11.0/24 and 10.70.12.0/24
  tags              = { Name = "${var.name}-private-${each.key}" }
}

# "Public" means exactly this: the route table has a way to the internet. "Private" means: it has none.
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.this.id
  tags   = { Name = "${var.name}-public" }
}

resource "aws_route" "to_the_internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.this.id
}

resource "aws_route_table_association" "public" {
  for_each       = aws_subnet.public
  subnet_id      = each.value.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table" "private" {
  vpc_id = aws_vpc.this.id
  tags   = { Name = "${var.name}-private" }
}

resource "aws_route_table_association" "private" {
  for_each       = aws_subnet.private
  subnet_id      = each.value.id
  route_table_id = aws_route_table.private.id
}

data "aws_region" "here" {}

resource "aws_vpc_endpoint" "s3" { # a free private door to S3
  vpc_id            = aws_vpc.this.id
  service_name      = "com.amazonaws.${data.aws_region.here.region}.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = [aws_route_table.public.id, aws_route_table.private.id]
  tags              = { Name = "${var.name}-s3" }
}

# Every network comes with a "default" firewall in which everything may talk to everything. Without rules nobody can use it by accident.
resource "aws_default_security_group" "nobody" {
  vpc_id = aws_vpc.this.id
}

output "vpc_id" { value = aws_vpc.this.id }
output "public_subnet_ids" { value = [for s in aws_subnet.public : s.id] }
output "private_subnet_ids" { value = [for s in aws_subnet.private : s.id] }
output "private_cidrs" { value = [for s in aws_subnet.private : s.cidr_block] }
