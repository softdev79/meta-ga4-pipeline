# The address that the world sees: encryption, a cache close to the visitor, and the only door to our server.

variable "name" { type = string }

variable "origin" {
  description = "Public DNS name of the server"
  type        = string
}

variable "domain" {
  description = "Your own name, for example ops.example.com. Empty: you get a free name from CloudFront"
  type        = string
  default     = ""
}

variable "zone_id" {
  description = "The Route 53 zone of your domain"
  type        = string
  default     = ""
}

locals {
  own_name   = var.domain != ""
  everything = ["GET", "HEAD", "OPTIONS", "PUT", "PATCH", "POST", "DELETE"]
  ready_made = {                                                 # rules that Amazon wrote. Their numbers are the same in every account
    cache_long          = "658327ea-f89d-4fab-a63d-7e88639e58f6" # CachingOptimized
    cache_as_we_say     = "83da9c7e-98b4-4e11-a168-04f0df8e2c65" # UseOriginCacheControlHeaders
    cache_never         = "4135ea2d-6df8-44a3-9df3-4b5a84be39ad" # CachingDisabled
    pass_on_all_no_host = "b689b0a8-53d0-40ab-baf2-68738e2966ac" # AllViewerExceptHostHeader
  }
}


resource "aws_cloudfront_response_headers_policy" "safe" {
  name = "${var.name}-safe-headers"
  security_headers_config {
    content_security_policy {
      content_security_policy = "default-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
      override                = true
    }
    strict_transport_security {
      access_control_max_age_sec = 31536000
      override                   = true
    }
    content_type_options { override = true }
    frame_options {
      frame_option = "DENY"
      override     = true
    }
    referrer_policy {
      referrer_policy = "same-origin"
      override        = true
    }
  }
}

resource "aws_cloudfront_distribution" "this" {
  enabled             = true
  comment             = var.name
  http_version        = "http2and3"
  is_ipv6_enabled     = true
  price_class         = "PriceClass_200" # includes India
  aliases             = local.own_name ? [var.domain] : []
  wait_for_deployment = true

  origin {
    origin_id   = "server"
    domain_name = var.origin
    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "http-only" # between CloudFront and our server. What it would take to encrypt this part too: Module 13
      origin_ssl_protocols   = ["TLSv1.2"]
      origin_read_timeout    = 30
    }
  }

  default_cache_behavior { # the pages. nginx says how long each file may be kept
    target_origin_id           = "server"
    viewer_protocol_policy     = "redirect-to-https"
    allowed_methods            = ["GET", "HEAD"]
    cached_methods             = ["GET", "HEAD"]
    compress                   = true
    cache_policy_id            = local.ready_made.cache_as_we_say
    response_headers_policy_id = aws_cloudfront_response_headers_policy.safe.id
  }

  ordered_cache_behavior { # files with a hash in their name never change
    path_pattern               = "/assets/*"
    target_origin_id           = "server"
    viewer_protocol_policy     = "redirect-to-https"
    allowed_methods            = ["GET", "HEAD"]
    cached_methods             = ["GET", "HEAD"]
    compress                   = true
    cache_policy_id            = local.ready_made.cache_long
    response_headers_policy_id = aws_cloudfront_response_headers_policy.safe.id
  }

  dynamic "ordered_cache_behavior" { # answers for one person must never be kept for another
    for_each = ["/api/*", "/copilot/*", "/agent/*"]
    content {
      path_pattern               = ordered_cache_behavior.value
      target_origin_id           = "server"
      viewer_protocol_policy     = "https-only" # a password must never travel unencrypted, not even once
      allowed_methods            = local.everything
      cached_methods             = ["GET", "HEAD"]
      cache_policy_id            = local.ready_made.cache_never
      origin_request_policy_id   = local.ready_made.pass_on_all_no_host
      response_headers_policy_id = aws_cloudfront_response_headers_policy.safe.id
    }
  }

  restrictions {
    geo_restriction { restriction_type = "none" }
  }

  viewer_certificate {
    cloudfront_default_certificate = !local.own_name
    acm_certificate_arn            = local.own_name ? aws_acm_certificate_validation.this[0].certificate_arn : null
    ssl_support_method             = local.own_name ? "sni-only" : null
    minimum_protocol_version       = local.own_name ? "TLSv1.2_2021" : "TLSv1"
  }
}

# ---- only with your own domain: a certificate, the proof that the name is yours, and the entry in the phone book of the internet ----

resource "aws_acm_certificate" "this" {
  count             = local.own_name ? 1 : 0
  region            = "us-east-1" # CloudFront reads certificates only there
  domain_name       = var.domain
  validation_method = "DNS"
  lifecycle { create_before_destroy = true }
}

resource "aws_route53_record" "proof" {
  count           = local.own_name ? 1 : 0
  zone_id         = var.zone_id
  name            = tolist(aws_acm_certificate.this[0].domain_validation_options)[0].resource_record_name
  type            = tolist(aws_acm_certificate.this[0].domain_validation_options)[0].resource_record_type
  records         = [tolist(aws_acm_certificate.this[0].domain_validation_options)[0].resource_record_value]
  ttl             = 60
  allow_overwrite = true
}

resource "aws_acm_certificate_validation" "this" {
  count                   = local.own_name ? 1 : 0
  region                  = "us-east-1"
  certificate_arn         = aws_acm_certificate.this[0].arn
  validation_record_fqdns = [aws_route53_record.proof[0].fqdn]
}

resource "aws_route53_record" "website" {
  for_each = local.own_name ? toset(["A", "AAAA"]) : [] # the old and the new kind of internet address
  zone_id  = var.zone_id
  name     = var.domain
  type     = each.key
  alias {
    name                   = aws_cloudfront_distribution.this.domain_name
    zone_id                = aws_cloudfront_distribution.this.hosted_zone_id
    evaluate_target_health = false
  }
}

output "url" { value = "https://${local.own_name ? var.domain : aws_cloudfront_distribution.this.domain_name}" }
output "distribution_id" { value = aws_cloudfront_distribution.this.id }
