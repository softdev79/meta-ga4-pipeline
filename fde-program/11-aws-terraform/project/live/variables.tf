variable "region" {
  type    = string
  default = "us-east-1"
}

variable "alert_email" {
  description = "Alarms and budget warnings go here"
  type        = string
  validation {
    condition     = can(regex("^[^@ ]+@[^@ ]+\\.[^@ ]+$", var.alert_email))
    error_message = "This does not look like an e-mail address."
  }
}

variable "budget_usd" {
  description = "You get a warning when half of it is spent"
  type        = number
  default     = 10
}

variable "server_type" {
  description = "On the Free plan: m7i-flex.large or c7i-flex.large. Accounts from before July 2025 can take t3.medium"
  type        = string
  default     = "m7i-flex.large"
}

variable "server_ami" {
  description = "Empty: the newest Ubuntu 24.04"
  type        = string
  default     = ""
}

variable "hours_until_off" {
  description = "The server switches itself off after so many hours. 0 means never"
  type        = number
  default     = 4
}

variable "cache" {
  description = "Amazon ElastiCache. About 1.3 cents an hour, so switch it on when you need it"
  type        = bool
  default     = false
}

variable "database_second_copy" {
  description = "A second database in another zone that takes over by itself. Twice the price"
  type        = bool
  default     = false
}

variable "backup_days" {
  type    = number
  default = 1
}

variable "protect_data" {
  description = "true: the database cannot be deleted by accident. A lab wants false, a customer wants true"
  type        = bool
  default     = false
}

variable "secret_generation" {
  description = "Add one, and every password is made new. Then bring the current release out again"
  type        = number
  default     = 1
}

variable "domain" {
  description = "Your own name, for example ops.example.com. Empty: a free name from CloudFront"
  type        = string
  default     = ""
}

variable "zone_id" {
  description = "The Route 53 zone of your domain"
  type        = string
  default     = ""
  validation {
    condition     = (var.domain == "") == (var.zone_id == "")
    error_message = "domain and zone_id belong together: give both or none."
  }
}

variable "github" {
  description = "Your repository, when GitHub Actions should bring out releases"
  type        = object({ owner = string, repository = string, owner_id = number, repository_id = number })
  default     = null
}

variable "github_provider_arn" {
  description = "Only when your AWS account already knows GitHub"
  type        = string
  default     = ""
}
