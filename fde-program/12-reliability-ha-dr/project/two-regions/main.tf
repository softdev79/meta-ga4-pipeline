# The order desk of Meridian in two regions at the same time.
# Cost: nothing runs when nobody calls. One drill has about 700 requests, that is less than one cent.
#
#   terraform init && terraform apply
#   python drill.py
#   terraform destroy

terraform {
  required_version = ">= 1.11"
  required_providers {
    aws     = { source = "hashicorp/aws", version = "~> 6.75" }
    archive = { source = "hashicorp/archive", version = "~> 2.7" }
  }
}

provider "aws" {
  region = var.regions[0]
  default_tags { tags = { Project = "fde-program", Lab = "m12-two-regions" } }
}

variable "regions" {
  description = "The first one is the normal one, the second one takes over"
  type        = list(string)
  default     = ["us-east-1", "us-west-2"]
  validation {
    condition     = length(distinct(var.regions)) == 2
    error_message = "Give two different regions, for example [\"us-east-1\", \"us-west-2\"]."
  }
}

variable "page" {
  description = "Also make a CloudFront address where customers look at their orders. It takes about five minutes to build"
  type        = bool
  default     = false
}

locals { name = "meridian-two-regions" }

# ---- one table, a copy in each region ----

resource "aws_dynamodb_table" "orders" {
  name             = local.name
  billing_mode     = "PAY_PER_REQUEST" # a table with copies cannot use the 25 free units of the other labs. We pay per request: a fraction of a cent
  hash_key         = "id"
  stream_enabled   = true # the copies are made from this stream of changes
  stream_view_type = "NEW_AND_OLD_IMAGES"

  attribute {
    name = "id"
    type = "S"
  }
  replica { region_name = var.regions[1] }
}

# ---- one function per region. "region = each.key" builds the same thing somewhere else ----

data "archive_file" "code" {
  type        = "zip"
  source_file = "${path.module}/handler.py"
  output_path = "${path.module}/build/handler.zip"
}

data "aws_caller_identity" "me" {}

resource "aws_iam_role" "desk" {
  name = local.name # roles belong to the whole account, so one is enough
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "lambda.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}

resource "aws_iam_role_policy" "desk" {
  name = "only-its-own-table"
  role = aws_iam_role.desk.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:Scan"],
      Resource = [for region in var.regions : "arn:aws:dynamodb:${region}:${data.aws_caller_identity.me.account_id}:table/${local.name}"] },
      { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = [for group in aws_cloudwatch_log_group.desk : "${group.arn}:*"] },
    ]
  })
}

resource "aws_cloudwatch_log_group" "desk" {
  for_each          = toset(var.regions)
  region            = each.key
  name              = "/aws/lambda/${local.name}"
  retention_in_days = 3
}

resource "aws_lambda_function" "desk" {
  for_each         = toset(var.regions)
  region           = each.key
  function_name    = local.name
  role             = aws_iam_role.desk.arn
  runtime          = "python3.13"
  architectures    = ["arm64"]
  handler          = "handler.main"
  memory_size      = 512
  timeout          = 10
  filename         = data.archive_file.code.output_path
  source_code_hash = data.archive_file.code.output_base64sha256
  environment { variables = { TABLE = local.name, BROKEN = "no" } }

  lifecycle { ignore_changes = [environment[0].variables["BROKEN"]] } # the drill switches this
  depends_on = [aws_dynamodb_table.orders, aws_iam_role_policy.desk]
}

resource "aws_lambda_function_url" "desk" {
  for_each           = toset(var.regions)
  region             = each.key
  function_name      = aws_lambda_function.desk[each.key].function_name
  authorization_type = "AWS_IAM" # not open to the internet. drill.py signs every request with your own key
}

# ---- optional: one public address for looking at an order. CloudFront goes to the second region by itself ----

resource "aws_cloudfront_origin_access_control" "desk" {
  count                             = var.page ? 1 : 0
  name                              = local.name
  origin_access_control_origin_type = "lambda"
  signing_behavior                  = "always"
  signing_protocol                  = "sigv4"
}

resource "aws_cloudfront_distribution" "page" {
  count       = var.page ? 1 : 0
  enabled     = true
  comment     = local.name
  price_class = "PriceClass_200" # with India

  dynamic "origin" {
    for_each = var.regions
    content {
      origin_id                = origin.value
      domain_name              = trimsuffix(trimprefix(aws_lambda_function_url.desk[origin.value].function_url, "https://"), "/")
      origin_access_control_id = aws_cloudfront_origin_access_control.desk[0].id
      connection_attempts      = 1
      connection_timeout       = 3
      custom_origin_config {
        http_port              = 80
        https_port             = 443
        origin_protocol_policy = "https-only"
        origin_ssl_protocols   = ["TLSv1.2"]
        origin_read_timeout    = 5
      }
    }
  }

  origin_group {
    origin_id = "first-then-second"
    failover_criteria { status_codes = [500, 502, 503, 504] }
    member { origin_id = var.regions[0] }
    member { origin_id = var.regions[1] }
  }

  default_cache_behavior {
    target_origin_id         = "first-then-second"
    viewer_protocol_policy   = "redirect-to-https"
    allowed_methods          = ["GET", "HEAD"] # looking only. CloudFront never sends an order a second time, that is the job of the app
    cached_methods           = ["GET", "HEAD"]
    cache_policy_id          = "4135ea2d-6df8-44a3-9df3-4b5a84be39ad" # Amazon's ready-made "CachingDisabled"
    origin_request_policy_id = "b689b0a8-53d0-40ab-baf2-68738e2966ac" # "AllViewerExceptHostHeader"
  }

  restrictions {
    geo_restriction { restriction_type = "none" }
  }
  viewer_certificate { cloudfront_default_certificate = true }
}

resource "aws_lambda_permission" "page" {
  for_each      = var.page ? { for pair in setproduct(var.regions, ["InvokeFunctionUrl", "InvokeFunction"]) : join("-", pair) => pair } : {}
  region        = each.value[0]
  statement_id  = "cloudfront-${each.value[1]}"
  action        = "lambda:${each.value[1]}"
  function_name = aws_lambda_function.desk[each.value[0]].function_name
  principal     = "cloudfront.amazonaws.com"
  source_arn    = aws_cloudfront_distribution.page[0].arn

  invoked_via_function_url = each.value[1] == "InvokeFunction" ? true : null
}

output "regions" {
  value = { for region in var.regions : region => { url = aws_lambda_function_url.desk[region].function_url, function = aws_lambda_function.desk[region].function_name } }
}
output "page" { value = var.page ? "https://${aws_cloudfront_distribution.page[0].domain_name}/orders/ORDER-ID" : "switched off. terraform apply -var page=true" }
