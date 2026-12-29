# PostgreSQL that AWS looks after: backups, updates, a new disk when the old one dies.

variable "name" { type = string }
variable "vpc_id" { type = string }
variable "subnet_ids" { type = list(string) }

variable "allowed" {
  description = "Who may connect: a name, and the security group of that server"
  type        = map(string)
}

variable "password" {
  description = "The Parameter Store entry with the password, and its generation"
  type        = object({ arn = string, generation = number })
}

variable "size" {
  description = "db.t4g.micro works on the Free plan"
  type        = string
  default     = "db.t4g.micro"
}

variable "storage_gb" {
  type    = number
  default = 20
}

variable "second_copy" {
  description = "A second copy in another zone that takes over by itself. Doubles the price"
  type        = bool
  default     = false
}

variable "backup_days" {
  description = "You can go back to every minute of so many days. AWS may refuse more than 1 on the Free plan"
  type        = number
  default     = 1

  validation {
    condition     = var.backup_days >= 1 && var.backup_days <= 35
    error_message = "Between 1 and 35. With 0 there would be no backup at all."
  }
}

variable "protect" {
  description = "For real data say true: nobody can delete it by accident, and a last snapshot is taken"
  type        = bool
  default     = false
}

ephemeral "aws_ssm_parameter" "password" {
  arn = var.password.arn
}

resource "aws_db_subnet_group" "this" {
  name       = var.name
  subnet_ids = var.subnet_ids
}

resource "aws_security_group" "this" {
  name        = "${var.name}-database"
  description = "Database of ${var.name}"
  vpc_id      = var.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "postgres" {
  for_each                     = var.allowed
  security_group_id            = aws_security_group.this.id
  referenced_security_group_id = each.value
  description                  = each.key
  ip_protocol                  = "tcp"
  from_port                    = 5432
  to_port                      = 5432
}

resource "aws_db_parameter_group" "this" {
  name_prefix = "${var.name}-"
  family      = "postgres17"

  parameter {
    name  = "log_min_duration_statement"
    value = "500" # every question that takes longer than half a second is written down
  }

  lifecycle { create_before_destroy = true }
}

resource "aws_db_instance" "this" {
  identifier           = var.name
  engine               = "postgres"
  engine_version       = "17" # AWS chooses the newest 17.x
  instance_class       = var.size
  allocated_storage    = var.storage_gb
  storage_type         = "gp3"
  storage_encrypted    = true
  parameter_group_name = aws_db_parameter_group.this.name

  db_name             = "meridian"
  username            = "meridian"
  password_wo         = ephemeral.aws_ssm_parameter.password.value
  password_wo_version = var.password.generation

  db_subnet_group_name   = aws_db_subnet_group.this.name
  vpc_security_group_ids = [aws_security_group.this.id]
  publicly_accessible    = false
  multi_az               = var.second_copy

  backup_retention_period = var.backup_days
  backup_window           = "19:30-20:00"         # UTC. In India that is 01:00 to 01:30 at night
  maintenance_window      = "sun:20:30-sun:21:00" # Monday, 02:00 to 02:30 in India
  copy_tags_to_snapshot   = true

  deletion_protection       = var.protect
  skip_final_snapshot       = !var.protect
  final_snapshot_identifier = var.protect ? "${var.name}-last" : null
}

output "host" { value = aws_db_instance.this.address }
output "id" { value = aws_db_instance.this.identifier }
