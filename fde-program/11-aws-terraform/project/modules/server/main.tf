# One server with Kubernetes (k3s). It keeps nothing that we could not lose: the data is in the database, the releases are in the registry.
# So whenever something in here changes, Terraform may throw the server away and make a new one. The new one starts the same release again.

variable "name" { type = string }
variable "vpc_id" { type = string }
variable "subnet_id" { type = string }
variable "private_cidrs" { type = list(string) }
variable "releases_bucket_arn" { type = string }
variable "repository_arns" { type = list(string) }

variable "prefix" {
  description = "Where in Parameter Store the settings of this place are, for example /meridian/live"
  type        = string
}

variable "type" {
  description = "m7i-flex.large and c7i-flex.large work on the Free plan"
  type        = string
  default     = "m7i-flex.large"
}

variable "ami" {
  description = "Leave it empty: then it is the newest Ubuntu 24.04"
  type        = string
  default     = ""
}

variable "k3s_version" {
  type    = string
  default = "v1.37.4+k3s1"
}

variable "hours_until_off" {
  description = "The server switches itself off after so many hours. 0 means never"
  type        = number
  default     = 4
}

data "aws_region" "here" {}
data "aws_caller_identity" "me" {}

data "aws_ssm_parameter" "ubuntu" {
  count = var.ami == "" ? 1 : 0
  name  = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

data "aws_ec2_managed_prefix_list" "cloudfront" {
  name = "com.amazonaws.global.cloudfront.origin-facing" # the addresses from which CloudFront visits servers. AWS keeps the list up to date
}

resource "aws_security_group" "this" {
  name        = "${var.name}-server"
  description = "Server of ${var.name}: only CloudFront may come in"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "cloudfront" {
  security_group_id = aws_security_group.this.id
  prefix_list_id    = data.aws_ec2_managed_prefix_list.cloudfront.id
  description       = "Visitors, through CloudFront"
  ip_protocol       = "tcp"
  from_port         = 80
  to_port           = 80
}

locals {
  ways_out = merge(
    { https = { port = 443, cidr = "0.0.0.0/0" }, packages = { port = 80, cidr = "0.0.0.0/0" } },
    { for c in var.private_cidrs : "database-${c}" => { port = 5432, cidr = c } },
    { for c in var.private_cidrs : "cache-${c}" => { port = 6379, cidr = c } },
  )
}

resource "aws_vpc_security_group_egress_rule" "out" {
  for_each          = local.ways_out
  security_group_id = aws_security_group.this.id
  cidr_ipv4         = each.value.cidr
  description       = each.key
  ip_protocol       = "tcp"
  from_port         = each.value.port
  to_port           = each.value.port
}

resource "aws_iam_role" "this" {
  name = "${var.name}-server"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "ec2.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}

resource "aws_iam_role_policy_attachment" "session_manager" {
  role       = aws_iam_role.this.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

locals {
  parameters = "arn:aws:ssm:${data.aws_region.here.region}:${data.aws_caller_identity.me.account_id}:parameter${var.prefix}"
}

resource "aws_iam_role_policy" "this" {
  name = "read-releases-and-settings"
  role = aws_iam_role.this.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Sid = "Login", Effect = "Allow", Action = "ecr:GetAuthorizationToken", Resource = "*" },
      { Sid = "Images", Effect = "Allow", Action = ["ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer", "ecr:BatchCheckLayerAvailability"], Resource = var.repository_arns },
      { Sid = "Releases", Effect = "Allow", Action = "s3:GetObject", Resource = "${var.releases_bucket_arn}/releases/*" },
      { Sid = "ListReleases", Effect = "Allow", Action = "s3:ListBucket", Resource = var.releases_bucket_arn },
      { Sid = "Settings", Effect = "Allow", Action = ["ssm:GetParameter", "ssm:GetParametersByPath"], Resource = [local.parameters, "${local.parameters}/*"] },
      { Sid = "WriteDownTheCurrentRelease", Effect = "Allow", Action = "ssm:PutParameter", Resource = "${local.parameters}/current-release" },
    ]
  })
}

resource "aws_iam_instance_profile" "this" {
  name = "${var.name}-server"
  role = aws_iam_role.this.name
}

resource "aws_instance" "this" {
  ami                                  = var.ami == "" ? data.aws_ssm_parameter.ubuntu[0].insecure_value : var.ami
  instance_type                        = var.type
  subnet_id                            = var.subnet_id
  vpc_security_group_ids               = [aws_security_group.this.id]
  iam_instance_profile                 = aws_iam_instance_profile.this.name
  instance_initiated_shutdown_behavior = "stop"

  user_data_replace_on_change = true # another boot script means another server
  user_data = templatefile("${path.module}/boot.sh.tftpl", {
    region          = data.aws_region.here.region
    prefix          = var.prefix
    k3s_version     = var.k3s_version
    hours_until_off = var.hours_until_off
    release_script  = filebase64("${path.module}/release.py")
  })

  metadata_options {
    http_tokens                 = "required"
    http_put_response_hop_limit = 1 # a container is one step further away, so it cannot ask for the server's AWS rights
  }

  root_block_device {
    volume_size = 24
    volume_type = "gp3"
    encrypted   = true
  }

  lifecycle {
    ignore_changes = [ami] # Ubuntu brings out a new image every few weeks. Without this line, that day would replace our server
  }

  depends_on = [aws_iam_role_policy.this, aws_iam_role_policy_attachment.session_manager] # the boot script needs these rights
  tags       = { Name = var.name }
}

resource "aws_eip" "this" { # an address that stays the same when the server stops, or is replaced
  domain = "vpc"
  tags   = { Name = var.name }
}

resource "aws_eip_association" "this" {
  instance_id   = aws_instance.this.id
  allocation_id = aws_eip.this.id
}

# The only thing that a pipeline may start on this server. The number of the release is checked before it gets near a shell.
resource "aws_ssm_document" "release" {
  name            = "${var.name}-release"
  document_type   = "Command"
  document_format = "JSON"
  target_type     = "/AWS::EC2::Instance"
  content = jsonencode({
    schemaVersion = "2.2"
    description   = "Bring a release of Meridian to the server"
    parameters    = { Tag = { type = "String", description = "Number of the release", allowedPattern = "^[A-Za-z0-9][A-Za-z0-9._-]{0,39}$" } }
    mainSteps = [{
      action = "aws:runShellScript"
      name   = "release"
      inputs = { timeoutSeconds = "900", runCommand = ["/opt/meridian/release.sh '{{ Tag }}'"] }
    }]
  })
}

output "id" { value = aws_instance.this.id }
output "public_dns" { value = aws_eip.this.public_dns }
output "security_group_id" { value = aws_security_group.this.id }
output "release_document" { value = aws_ssm_document.release.name }
output "release_document_arn" { value = aws_ssm_document.release.arn }
