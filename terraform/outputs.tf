output "aws_ecr_repository" {
  value = aws_ecr_repository.app.repository_url
}

output "aws_ecs_cluster" {
  value = aws_ecs_cluster.main.name
}

output "aws_ecs_service" {
  value = aws_ecs_service.app.name
}

output "task_definition_arn" {
  value = aws_ecs_task_definition.app.arn
}

output "security_groups_id" {
  value = aws_security_group.app.id
}

output "log_group_name" {
  value = aws_cloudwatch_log_group.app.name

}

output "github_role_arn" {
  value = aws_iam_role.github.arn
}
