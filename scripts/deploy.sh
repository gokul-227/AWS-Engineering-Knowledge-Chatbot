#!/bin/bash
set -e
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║         EngineerGPT — Deployment Script                      ║"
echo "╚══════════════════════════════════════════════════════════════╝"

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$PROJECT_ROOT"

for cmd in docker aws terraform; do
  if ! command -v $cmd &>/dev/null; then echo "❌ $cmd is required."; exit 1; fi
done

# Check for email argument
ALERT_EMAIL=$1
if [ -z "$ALERT_EMAIL" ]; then
    read -p "Enter your email for notifications and admin account: " ALERT_EMAIL
fi

echo "🔍 [0/6] Fetching Network Configuration..."
VPC_ID=$(aws ec2 describe-vpcs --filters "Name=is-default,Values=true" --query "Vpcs[0].VpcId" --output text)
SUBNET_IDS=$(aws ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC_ID" --query "Subnets[*].SubnetId" --output text | tr '\t' ',')

echo "📦 [1/6] Building and pushing Lambda Docker image..."
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGION="${AWS_REGION:-us-east-1}"
ECR_REPO="engineergpt-api-repo"

aws ecr describe-repositories --repository-names ${ECR_REPO} >/dev/null 2>&1 || aws ecr create-repository --repository-name ${ECR_REPO} >/dev/null
aws ecr get-login-password --region ${REGION} | docker login --username AWS --password-stdin ${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com

IMAGE_TAG=$(date +%s)
IMAGE_URI="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/${ECR_REPO}:${IMAGE_TAG}"

docker build --platform linux/arm64 -t ${IMAGE_URI} -f backend/Dockerfile backend/
docker push ${IMAGE_URI}

echo "🏗️  [2/6] Provisioning infrastructure..."
cd infra
terraform init -input=false
terraform apply -auto-approve -input=false \
  -var="lambda_image_uri=${IMAGE_URI}" \
  -var="alert_email=${ALERT_EMAIL}" \
  -var="vpc_id=${VPC_ID}" \
  -var="subnet_ids=[\"$(echo $SUBNET_IDS | sed 's/,/\",\"/g')\"]"

# Get Outputs
API_URL=$(terraform output -raw api_gateway_url)
FRONTEND_URL=$(terraform output -raw cloudfront_url)
DOCS_BUCKET=$(terraform output -raw documents_bucket)
FRONTEND_BUCKET=$(terraform output -raw frontend_bucket_name)
USER_POOL_ID=$(terraform output -raw cognito_user_pool_id)
CLIENT_ID=$(terraform output -raw cognito_client_id)
DIST_ID=$(terraform output -raw cloudfront_distribution_id)

cd "$PROJECT_ROOT"

# Create a temporary password for the initial user
TEMP_PASSWORD="Password123!"
echo "👤 [3/6] Creating Cognito admin user..."
aws cognito-idp admin-create-user \
    --user-pool-id "$USER_POOL_ID" \
    --username "$ALERT_EMAIL" \
    --user-attributes Name=email,Value="$ALERT_EMAIL" Name=email_verified,Value=true \
    --temporary-password "$TEMP_PASSWORD" \
    --message-action SUPPRESS || echo "User might already exist"

echo "🔨 [4/6] Building frontend with Docker..."
# Create .env for frontend
cat > frontend/.env << EOF
VITE_API_URL=/api
VITE_COGNITO_USER_POOL_ID=$USER_POOL_ID
VITE_COGNITO_CLIENT_ID=$CLIENT_ID
EOF
docker run --rm -v "$PROJECT_ROOT/frontend":/app -w /app node:18-alpine sh -c "npm install && npm run build"

echo "🚀 [5/6] Deploying frontend..."
aws s3 sync frontend/dist "s3://${FRONTEND_BUCKET}" --delete --quiet

echo "🧹 Invalidating CloudFront cache..."
if [ -n "$DIST_ID" ] && [ "$DIST_ID" != "None" ]; then
    aws cloudfront create-invalidation --distribution-id $DIST_ID --paths "/*" > /dev/null
    echo "✅ Invalidation triggered for $DIST_ID"
else
    echo "⚠️ Distribution ID not found. Invalidation skipped."
fi

echo "📚 [6/6] Uploading sample docs..."
[ -d "data" ] && aws s3 sync data "s3://${DOCS_BUCKET}/sample-docs/" --quiet

echo ""
echo "✅ Deployment Complete!"
echo "   Frontend URL:  $FRONTEND_URL"
echo "   API Base URL:  $API_URL"
echo "   Admin User:    $ALERT_EMAIL"
echo "   Temp Password: $TEMP_PASSWORD"
echo "   Note: You will receive an SNS confirmation email at $ALERT_EMAIL. Please confirm it."

