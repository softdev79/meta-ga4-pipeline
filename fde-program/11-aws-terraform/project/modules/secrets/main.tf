# Passwords that nobody ever sees, not even Terraform's state file. AWS keeps them in Parameter Store, encrypted.
# "ephemeral" values and the "_wo" (write only) arguments never land in the state or in a plan.

variable "prefix" { type = string }

variable "names" { type = set(string) }

variable "generation" {
  description = "Add one, and all passwords are made new"
  type        = number
  default     = 1
}

ephemeral "random_password" "new" {
  for_each = var.names
  length   = 40
  special  = false # letters and numbers only: signs like @ or / break a database address
}

resource "aws_ssm_parameter" "this" {
  for_each         = var.names
  name             = "${var.prefix}/${each.key}"
  type             = "SecureString"
  value_wo         = ephemeral.random_password.new[each.key].result
  value_wo_version = var.generation
}

output "arns" { value = { for name, p in aws_ssm_parameter.this : name => p.arn } }
