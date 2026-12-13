terraform {
  backend "s3" {
    bucket    = "devops-task-dashboard-tf-state"
    key       = "Dev/terraform.tfstate"
    region    = "ap-south-1"
    encrypt   = true
    lock_file = true
  }
}