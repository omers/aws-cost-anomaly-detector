terraform {
  required_version = ">= 1.3.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
  backend "s3" {}
}


provider "aws" {
  region = var.region
  default_tags {
    tags = var.resource_tags
  }
}
