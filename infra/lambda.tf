resource "aws_lambda_function" "api" {
  function_name    = "${var.project_prefix}-api"
  role             = aws_iam_role.lambda.arn
  package_type     = "Image"
  image_uri        = var.lambda_image_uri
  architectures    = ["arm64"]
  timeout          = 120
  memory_size      = 2048 # Increased for embeddings

  dynamic "vpc_config" {
    for_each = var.vpc_id != "" ? [1] : []
    content {
      subnet_ids         = var.subnet_ids
      security_group_ids = [aws_security_group.lambda[0].id]
    }
  }

  environment {
    variables = {
      ENVIRONMENT            = var.environment
      S3_BUCKET_NAME         = aws_s3_bucket.documents.id
      COGNITO_USER_POOL_ID   = aws_cognito_user_pool.main.id
      COGNITO_CLIENT_ID       = aws_cognito_user_pool_client.main.id
      DYNAMODB_LOG_TABLE     = aws_dynamodb_table.logs.name
      SNS_TOPIC_ARN          = aws_sns_topic.alerts.arn
      EMBEDDING_MODEL        = "all-MiniLM-L6-v2"
      CHUNK_SIZE             = "500"
      CHUNK_OVERLAP          = "50"
    }
  }
  tags = local.tags
}

resource "aws_security_group" "lambda" {
  count       = var.vpc_id != "" ? 1 : 0
  name        = "${var.project_prefix}-lambda-sg"
  description = "Security group for EngineerGPT Lambda"
  vpc_id      = var.vpc_id

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = local.tags
}
