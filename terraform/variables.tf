variable "aws_region" {
  description = "AWS region for the temporary assignment server."
  type        = string
  default     = "ap-south-1"
}

variable "instance_type" {
  description = "EC2 size for the Jenkins and ShopSure demonstration."
  type        = string
  default     = "t3.small"
}

variable "admin_cidr" {
  description = "Your public IPv4 address with /32, used to restrict SSH and Jenkins access."
  type        = string
}
