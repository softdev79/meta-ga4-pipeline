# Lab 5, for one afternoon: the same Meridian on Amazon EKS, Kubernetes that AWS looks after.
# It costs about 20 cents an hour with one server: 10 for the control plane, 10 for the server. "terraform destroy" when you are finished!

terraform {
  required_version = ">= 1.11"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.75" }
  }
  backend "s3" { key = "eks-sprint.tfstate" }
}

provider "aws" {
  region = var.region
  default_tags { tags = { Project = "fde-program", Environment = "eks-sprint" } }
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "my_address" {
  description = "Only this address may talk to the control plane. Yours: echo $(curl -s https://checkip.amazonaws.com)/32"
  type        = string
  validation {
    condition     = can(cidrhost(var.my_address, 0)) && var.my_address != "0.0.0.0/0"
    error_message = "Give one address with /32 at the end, for example 203.0.113.7/32. Not the whole internet."
  }
}

variable "nodes" {
  description = "How many servers. With 2 you can switch one off and watch what happens"
  type        = number
  default     = 1
}

variable "node_type" {
  description = "On the Free plan: m7i-flex.large or c7i-flex.large"
  type        = string
  default     = "m7i-flex.large"
}

variable "kubernetes_version" {
  description = "Empty: the version that AWS recommends today"
  type        = string
  default     = null
}

locals { name = "meridian-eks" }

module "network" {
  source = "../modules/network"
  name   = local.name
  cidr   = "10.71.0.0/16" # not the same addresses as "live", so that the two could be connected
}

# ---- the control plane: AWS runs it in three zones, and you never see its servers ----

resource "aws_iam_role" "cluster" {
  name = "${local.name}-control-plane"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "eks.amazonaws.com" }, Action = ["sts:AssumeRole", "sts:TagSession"] }]
  })
}

resource "aws_iam_role_policy_attachment" "cluster" {
  role       = aws_iam_role.cluster.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
}

resource "aws_eks_cluster" "this" {
  name                          = local.name
  role_arn                      = aws_iam_role.cluster.arn
  version                       = var.kubernetes_version
  bootstrap_self_managed_addons = false # we list every part ourselves, below

  access_config {
    authentication_mode                         = "API" # who may do what is decided by AWS rights, not by a file in the cluster
    bootstrap_cluster_creator_admin_permissions = true
  }

  vpc_config {
    subnet_ids              = module.network.private_subnet_ids
    endpoint_private_access = true
    endpoint_public_access  = true
    public_access_cidrs     = [var.my_address]
  }

  upgrade_policy { support_type = "STANDARD" } # an old version is upgraded by AWS. "EXTENDED" would keep it, for six times the price

  depends_on = [aws_iam_role_policy_attachment.cluster]
}

# ---- the parts that k3s had built in ----

resource "aws_eks_addon" "before_the_servers" {
  for_each = {
    vpc-cni                = jsonencode({ enableNetworkPolicy = "true" }) # without this, every NetworkPolicy is only a wish
    kube-proxy             = null
    eks-pod-identity-agent = null
  }
  cluster_name         = aws_eks_cluster.this.name
  addon_name           = each.key
  configuration_values = each.value
}

resource "aws_eks_addon" "after_the_servers" {
  for_each     = toset(["coredns", "metrics-server", "aws-ebs-csi-driver"]) # names, numbers for the autoscaler, disks
  cluster_name = aws_eks_cluster.this.name
  addon_name   = each.key
  depends_on   = [aws_eks_node_group.this, aws_eks_pod_identity_association.disks]
}

# ---- the servers ----

resource "aws_iam_role" "node" {
  name = "${local.name}-server"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "ec2.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}

resource "aws_iam_role_policy_attachment" "node" {
  for_each   = toset(["AmazonEKSWorkerNodePolicy", "AmazonEKS_CNI_Policy", "AmazonEC2ContainerRegistryPullOnly", "AmazonSSMManagedInstanceCore"])
  role       = aws_iam_role.node.name
  policy_arn = "arn:aws:iam::aws:policy/${each.key}"
}

resource "aws_launch_template" "node" {
  name_prefix = "${local.name}-"
  metadata_options {
    http_tokens                 = "required"
    http_put_response_hop_limit = 1 # containers cannot ask for the rights of the server
  }
  block_device_mappings {
    device_name = "/dev/xvda"
    ebs {
      volume_size = 20
      volume_type = "gp3"
      encrypted   = true
    }
  }
  tag_specifications {
    resource_type = "instance"
    tags          = { Name = local.name, Project = "fde-program" }
  }
}

resource "aws_eks_node_group" "this" {
  cluster_name    = aws_eks_cluster.this.name
  node_group_name = "servers"
  node_role_arn   = aws_iam_role.node.arn
  subnet_ids      = module.network.public_subnet_ids # they need the internet for their images. In private subnets we would need a NAT gateway
  instance_types  = [var.node_type]
  ami_type        = "AL2023_x86_64_STANDARD"

  scaling_config {
    min_size     = 1
    desired_size = var.nodes
    max_size     = 3
  }

  launch_template {
    id      = aws_launch_template.node.id
    version = aws_launch_template.node.latest_version
  }

  depends_on = [aws_iam_role_policy_attachment.node, aws_eks_addon.before_the_servers] # without the network plugin, a server never becomes "Ready"
}

# ---- one pod gets AWS rights, and only that one: the driver that makes disks ----

resource "aws_iam_role" "disks" {
  name = "${local.name}-disks"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "pods.eks.amazonaws.com" }, Action = ["sts:AssumeRole", "sts:TagSession"] }]
  })
}

resource "aws_iam_role_policy_attachment" "disks" {
  role       = aws_iam_role.disks.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonEBSCSIDriverPolicy"
}

resource "aws_eks_pod_identity_association" "disks" {
  cluster_name    = aws_eks_cluster.this.name
  namespace       = "kube-system"
  service_account = "ebs-csi-controller-sa"
  role_arn        = aws_iam_role.disks.arn
}

output "cluster" { value = aws_eks_cluster.this.name }
output "version" { value = aws_eks_cluster.this.version }
output "next" { value = "./deploy.sh up" }
