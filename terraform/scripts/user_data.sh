#!/bin/bash
set -euxo pipefail
exec > >(tee /var/log/shopsure-bootstrap.log | logger -t shopsure-bootstrap -s 2>/dev/console) 2>&1

apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl fontconfig openjdk-21-jre docker.io

install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key -o /etc/apt/keyrings/jenkins-keyring.asc
echo "deb [signed-by=/etc/apt/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" > /etc/apt/sources.list.d/jenkins.list
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y jenkins

usermod -aG docker jenkins
systemctl enable docker
systemctl restart docker
systemctl enable jenkins
systemctl restart jenkins
