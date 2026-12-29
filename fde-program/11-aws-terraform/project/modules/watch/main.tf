# Who tells you when something is wrong? These alarms, by e-mail. And a budget that warns you before the bill does.

variable "name" { type = string }
variable "email" { type = string }
variable "budget_usd" { type = number }
variable "distribution_id" { type = string }
variable "database_id" { type = string }
variable "server_id" { type = string }

data "aws_region" "here" {}

resource "aws_sns_topic" "alarms" { name = "${var.name}-alarms" }

resource "aws_sns_topic_subscription" "you" {
  topic_arn = aws_sns_topic.alarms.arn
  protocol  = "email"
  endpoint  = var.email # AWS sends you a mail with a link. Without your click, no alarm ever arrives
}

locals {
  alarms = { # what customers feel first, then what will soon become a problem
    visitors-see-errors = { namespace = "AWS/CloudFront", metric = "5xxErrorRate", statistic = "Average", above = true, limit = 5, minutes = 5, unit = "percent of all requests fail"
    dimensions = { DistributionId = var.distribution_id, Region = "Global" } }
    database-disk-nearly-full = { namespace = "AWS/RDS", metric = "FreeStorageSpace", statistic = "Minimum", above = false, limit = 2 * 1024 * 1024 * 1024, minutes = 15, unit = "bytes are left"
    dimensions = { DBInstanceIdentifier = var.database_id } }
    database-very-busy = { namespace = "AWS/RDS", metric = "CPUUtilization", statistic = "Average", above = true, limit = 85, minutes = 15, unit = "percent"
    dimensions = { DBInstanceIdentifier = var.database_id } }
    server-does-not-answer = { namespace = "AWS/EC2", metric = "StatusCheckFailed", statistic = "Maximum", above = true, limit = 0, minutes = 5, unit = "failed checks"
    dimensions = { InstanceId = var.server_id } }
  }
}

resource "aws_cloudwatch_metric_alarm" "this" {
  for_each            = local.alarms
  alarm_name          = "${var.name}-${each.key}"
  alarm_description   = "${each.value.above ? "More" : "Less"} than ${each.value.limit} ${each.value.unit}, for ${each.value.minutes} minutes"
  region              = each.value.namespace == "AWS/CloudFront" ? "us-east-1" : data.aws_region.here.region # CloudFront reports only there
  namespace           = each.value.namespace
  metric_name         = each.value.metric
  statistic           = each.value.statistic
  dimensions          = each.value.dimensions
  comparison_operator = each.value.above ? "GreaterThanThreshold" : "LessThanThreshold"
  threshold           = each.value.limit
  period              = 60
  evaluation_periods  = each.value.minutes
  treat_missing_data  = "notBreaching" # a server that you switched off on purpose is no emergency
  alarm_actions       = data.aws_region.here.region == "us-east-1" || each.value.namespace != "AWS/CloudFront" ? [aws_sns_topic.alarms.arn] : []
  ok_actions          = data.aws_region.here.region == "us-east-1" || each.value.namespace != "AWS/CloudFront" ? [aws_sns_topic.alarms.arn] : []
}

resource "aws_budgets_budget" "month" {
  name         = "${var.name}-month"
  budget_type  = "COST"
  limit_amount = var.budget_usd
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  dynamic "notification" {
    for_each = { ACTUAL = 50, FORECASTED = 100 } # half is gone, or it will not be enough
    content {
      notification_type          = notification.key
      comparison_operator        = "GREATER_THAN"
      threshold                  = notification.value
      threshold_type             = "PERCENTAGE"
      subscriber_email_addresses = [var.email]
    }
  }
}

output "topic_arn" { value = aws_sns_topic.alarms.arn }
