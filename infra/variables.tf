variable "aws_region" { default = "us-east-1" }
variable "project_prefix" { default = "engineer-gpt" }
variable "environment" { default = "dev" }
variable "lambda_image_uri" { type = string }
variable "alert_email" { type = string }

variable "vpc_id" {
  description = "VPC ID for Lambda"
  type        = string
  default     = ""
}

variable "subnet_ids" {
  description = "Subnet IDs for Lambda"
  type        = list(string)
  default     = []
}
