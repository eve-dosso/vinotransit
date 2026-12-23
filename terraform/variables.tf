variable "aws_region" {
  type        = string
  description = "AWS deployment region"
}

variable "project_name" {
  type        = string
  description = "Name of the project"
}


variable "allowed_cidr" {
  type        = string
  description = "IP address range allowed to access the application"

}

variable "container_port" {
  type        = number
  description = "Port used by the application container"
}

variable "cpu" {
  type        = number
  description = "CPU units allocated to the Fargate task"
}

variable "memory" {
  type        = number
  description = "Memory allocated to the Fargate task in MiB"
}

variable "desired_count" {
  type        = number
  description = "Desired number of running ECS tasks"
}

variable "image_tag" {
  type        = string
  description = "Docker image version to deploy"
}

variable "github_repository" {
  type        = string
  description = "GitHub repository authorized for deployment"

}
