output "jenkins_url" {
  value       = "http://${aws_instance.shopsure.public_ip}:8080"
  description = "Jenkins setup page (after cloud-init finishes)."
}

output "shopsure_url" {
  value       = "http://${aws_instance.shopsure.public_ip}"
  description = "ShopSure frontend URL after a successful Jenkins deployment."
}

output "public_ip" { value = aws_instance.shopsure.public_ip }
output "ssh_key_file" { value = local_sensitive_file.ssh_key.filename }
