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

output "vpc_id" {
  description = "ID of the dev VPC"
  value       = module.vpc.vpc_id
}

output "public_subnet_ids" {
  description = "IDs of the public subnets"
  value       = module.vpc.public_subnet_ids
}

output "private_subnet_ids" {
  description = "IDs of the private subnets"
  value       = module.vpc.private_subnet_ids
}