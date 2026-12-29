output "url" {
  description = "Open this. Before the first release there is only an error page"
  value       = module.edge.url
}

output "read_the_password" {
  description = "Users: priya, arjun, sofia"
  value       = "aws ssm get-parameter --region ${var.region} --name ${local.prefix}/demo-password --with-decryption --query Parameter.Value --output text"
}

output "open_a_shell" { value = "aws ssm start-session --region ${var.region} --target ${module.server.id}" }
output "start_the_server_again" { value = "aws ec2 start-instances --region ${var.region} --instance-ids ${module.server.id}" }

output "release" { # release.sh reads this. For GitHub Actions, copy the four values into the variables of your repository
  value = {
    REGISTRY = module.registry.registry
    BUCKET   = module.registry.bucket
    DOCUMENT = module.server.release_document
    SERVER   = local.name
    ROLE     = one(module.pipeline[*].role_arn)
    REGION   = var.region
  }
}
