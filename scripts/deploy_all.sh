#!/usr/bin/env bash
# Automated End-to-End IaC Deploy / Rebuild Script (Week 3 Automation).
# Deploys or updates both CloudFormation stacks in dependency order:
#   1. sre-slo-foundation  (infra/foundation.yaml: S3 + TLS Policy + SNS + Exports)
#   2. sre-slo-monitoring  (infra/monitoring.yaml: SSM Config + Lambda + 9 Alarms + Dashboard v2)
#
# Usage (in AWS CloudShell at us-east-1):
#   bash scripts/deploy_all.sh
#   ALERT_EMAIL="hien05082006@gmail.com" bash scripts/deploy_all.sh

set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
PROJECT_NAME="${PROJECT_NAME:-sre-slo-monitoring}"
OWNER="${OWNER:-NguyenLeMinhHien-24110015}"
ENVIRONMENT="${ENVIRONMENT:-dev}"
ALERT_EMAIL="${ALERT_EMAIL:-hien05082006@gmail.com}"

FOUNDATION_STACK="${FOUNDATION_STACK:-sre-slo-foundation}"
MONITORING_STACK="${MONITORING_STACK:-sre-slo-monitoring}"

echo "============================================================"
echo " Observability-as-Code: Full IaC Deploy / Rebuild (Week 3)"
echo "============================================================"
aws sts get-caller-identity
echo "Timestamp (UTC): $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "Region: ${REGION} | Project: ${PROJECT_NAME} | Env: ${ENVIRONMENT}"

echo ""
echo "[1/2] Deploying/Updating Foundation Stack: ${FOUNDATION_STACK} ..."
aws cloudformation deploy \
  --region "${REGION}" \
  --stack-name "${FOUNDATION_STACK}" \
  --template-file infra/foundation.yaml \
  --no-fail-on-empty-changeset \
  --parameter-overrides \
    ProjectName="${PROJECT_NAME}" \
    Owner="${OWNER}" \
    Environment="${ENVIRONMENT}" \
    AlertEmail="${ALERT_EMAIL}" \
  --tags Project="${PROJECT_NAME}" Owner="${OWNER}" Environment="${ENVIRONMENT}"

echo ""
echo "[2/2] Deploying/Updating Monitoring Stack: ${MONITORING_STACK} ..."
aws cloudformation deploy \
  --region "${REGION}" \
  --stack-name "${MONITORING_STACK}" \
  --template-file infra/monitoring.yaml \
  --no-fail-on-empty-changeset \
  --parameter-overrides \
    ProjectName="${PROJECT_NAME}" \
    Owner="${OWNER}" \
    Environment="${ENVIRONMENT}" \
  --tags Project="${PROJECT_NAME}" Owner="${OWNER}" Environment="${ENVIRONMENT}"

echo ""
echo "=== Stack Outputs Summary ==="
aws cloudformation describe-stacks \
  --region "${REGION}" \
  --stack-name "${MONITORING_STACK}" \
  --query 'Stacks[0].Outputs[*].[OutputKey,OutputValue]' \
  --output table

echo ""
echo "Full IaC deployment completed cleanly!"
