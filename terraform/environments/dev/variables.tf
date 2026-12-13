variable "aws_region" {
  description = "The AWS region to deploy resources in"
  type        = string
  default     = "ap-south-1"
}

variable "environment" {
  description = "The environment name "
  type        = string
  default     = "Dev"
}

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "devops-task-dashboard"
}

variable "aws_region" {
  description = "AWS region for the infrastructure"
  type        = string
  default     = "ap-south-1"
}