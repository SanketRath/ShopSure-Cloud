provider "aws" {
  region = var.aws_region
}

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
  filter {
    name   = "architecture"
    values = ["x86_64"]
  }
  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
}

resource "tls_private_key" "shopsure" {
  algorithm = "RSA"
  rsa_bits  = 4096
}

resource "aws_key_pair" "shopsure" {
  key_name   = "shopsure-jenkins-demo"
  public_key = tls_private_key.shopsure.public_key_openssh
}

resource "local_sensitive_file" "ssh_key" {
  content         = tls_private_key.shopsure.private_key_pem
  filename        = "${path.module}/shopsure-jenkins-demo.pem"
  file_permission = "0600"
}

resource "aws_security_group" "shopsure" {
  name        = "shopsure-jenkins-demo"
  description = "Temporary ShopSure Jenkins demonstration access"

  ingress {
    description = "SSH from your current IP"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }
  ingress {
    description = "Jenkins UI from your current IP"
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }
  ingress {
    description = "ShopSure web application"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "shopsure" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  key_name                    = aws_key_pair.shopsure.key_name
  vpc_security_group_ids      = [aws_security_group.shopsure.id]
  user_data                   = file("${path.module}/scripts/user_data.sh")
  user_data_replace_on_change = true

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
  }

  tags = { Name = "ShopSure-Jenkins-Demo", Project = "ShopSure-Cloud" }
}
