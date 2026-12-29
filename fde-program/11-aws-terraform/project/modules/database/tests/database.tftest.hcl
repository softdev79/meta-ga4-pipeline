mock_provider "aws" {}

variables {
  name       = "test"
  vpc_id     = "vpc-1"
  subnet_ids = ["subnet-1", "subnet-2"]
  allowed    = { server = "sg-server" }
  password   = { arn = "arn:aws:ssm:us-east-1:123456789012:parameter/test/database-password", generation = 1 }
}

run "nobody_reaches_it_from_the_internet" {
  command = plan

  assert {
    condition     = aws_db_instance.this.publicly_accessible == false && aws_db_instance.this.storage_encrypted == true
    error_message = "The database must be private and encrypted."
  }
  assert {
    condition     = length(aws_vpc_security_group_ingress_rule.postgres) == 1 && aws_vpc_security_group_ingress_rule.postgres["server"].cidr_ipv4 == null
    error_message = "Only the server may connect, not a range of addresses."
  }
}

run "real_data_cannot_be_deleted_by_accident" {
  command = plan
  variables { protect = true }

  assert {
    condition     = aws_db_instance.this.deletion_protection && !aws_db_instance.this.skip_final_snapshot && aws_db_instance.this.final_snapshot_identifier == "test-last"
    error_message = "With protect = true there must be a lock and a last snapshot."
  }
}

run "a_database_without_backup_is_refused" {
  command         = plan
  expect_failures = [var.backup_days]
  variables { backup_days = 0 }
}
