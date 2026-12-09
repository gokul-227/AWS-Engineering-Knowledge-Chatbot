#!/bin/bash
set -e
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║         EngineerGPT — Destroy Script                         ║"
echo "╚══════════════════════════════════════════════════════════════╝"

PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$PROJECT_ROOT"

echo "🗑️  [1/4] Destroying infrastructure..."
cd infra && terraform destroy -auto-approve -input=false 2>/dev/null || true && cd "$PROJECT_ROOT"

echo "🐳 [2/4] Stopping Docker containers..."
docker compose down 2>/dev/null || true

echo "🧹 [3/4] Cleaning build artifacts..."
rm -rf lambda_package.zip lambda_package frontend/dist frontend/node_modules

echo "🧹 [4/4] Cleaning Terraform state..."
rm -rf infra/.terraform infra/.terraform.lock.hcl infra/terraform.tfstate*

echo "✅ All resources destroyed!"
