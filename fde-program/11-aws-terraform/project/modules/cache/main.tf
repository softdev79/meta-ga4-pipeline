# A shared notepad for all copies of the backend: Valkey, on Amazon ElastiCache. The shop also works without it (see app/cache.py in Module 3).

variable "name" { type = string }
variable "vpc_id" { type = string }
variable "subnet_ids" { type = list(string) }
variable "allowed" { type = map(string) }

variable "size" {
  type    = string
  default = "cache.t4g.micro"
}

variable "copies" {
  description = "With 2, the second takes over when the first dies"
  type        = number
  default     = 1
}

resource "aws_elasticache_subnet_group" "this" {
  name       = var.name
  subnet_ids = var.subnet_ids
}

resource "aws_security_group" "this" {
  name        = "${var.name}-cache"
  description = "Cache of ${var.name}"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "valkey" {
  for_each                     = var.allowed
  security_group_id            = aws_security_group.this.id
  referenced_security_group_id = each.value
  description                  = each.key
  ip_protocol                  = "tcp"
  from_port                    = 6379
  to_port                      = 6379
}

resource "aws_elasticache_replication_group" "this" {
  replication_group_id       = var.name
  description                = "Cache of ${var.name}"
  engine                     = "valkey"
  engine_version             = "8.0"
  node_type                  = var.size
  num_cache_clusters         = var.copies
  automatic_failover_enabled = var.copies > 1
  multi_az_enabled           = var.copies > 1
  subnet_group_name          = aws_elasticache_subnet_group.this.name
  security_group_ids         = [aws_security_group.this.id]
  at_rest_encryption_enabled = true
  transit_encryption_enabled = true
  apply_immediately          = true
}

output "url" { value = "rediss://${aws_elasticache_replication_group.this.primary_endpoint_address}:6379/0" } # two s: encrypted
