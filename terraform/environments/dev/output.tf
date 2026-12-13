output "project_name" {
  description = "The name of the project"
  value       = var.project_name
}

output "environment" {
  description = "Name of the environment"
  value       = var.environment
}

output "aws_region" {
  description = "The AWS region for the infrastructure"
  value       = var.aws_region
}