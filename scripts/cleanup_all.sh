#!/usr/bin/env bash
# Safe Reverse-Dependency Cleanup Script (Week 3 Automation).
# Always deletes sre-slo-monitoring FIRST because it imports SNS Topic ARN from sre-slo-foundation.
#
# Usage:
#   bash scripts/cleanup_all.sh                      # Delete monitoring stack only (keep $0 foundation)
#   bash scripts/cleanup_all.sh --include-foundation # Delete BOTH stacks cleanly

set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
FOUNDATION_STACK="${FOUNDATION_STACK:-sre-slo-foundation}"
MONITORING_STACK="${MONITORING_STACK:-sre-slo-monitoring}"
INCLUDE_FOUNDATION="${1:-}"

echo "============================================================"
echo " Observability-as-Code: Safe Cleanup"
echo "============================================================"
aws sts get-caller-identity
echo "Timestamp (UTC): $(date -u '+%Y-%m-%d %H:%M:%S UTC')"

if aws cloudformation describe-stacks --region "${REGION}" --stack-name "${MONITORING_STACK}" >/dev/null 2>&1; then
  echo "[1/2] Deleting stack '${MONITORING_STACK}' ..."
  aws cloudformation delete-stack --region "${REGION}" --stack-name "${MONITORING_STACK}"
  aws cloudformation wait stack-delete-complete --region "${REGION}" --stack-name "${MONITORING_STACK}"
  echo "[OK] Stack '${MONITORING_STACK}' deleted."
else
  echo "[SKIP] Stack '${MONITORING_STACK}' does not exist."
fi

if [[ "${INCLUDE_FOUNDATION}" == "--include-foundation" ]]; then
  if aws cloudformation describe-stacks --region "${REGION}" --stack-name "${FOUNDATION_STACK}" >/dev/null 2>&1; then
    BUCKET_NAME=$(aws cloudformation describe-stacks \
      --region "${REGION}" \
      --stack-name "${FOUNDATION_STACK}" \
      --query "Stacks[0].Outputs[?OutputKey=='ArtifactsBucketName'].OutputValue" \
      --output text)
    if [[ -n "${BUCKET_NAME}" && "${BUCKET_NAME}" != "None" ]]; then
      echo "Emptying S3 bucket '${BUCKET_NAME}' (including object versions if any) ..."
      aws s3 rm "s3://${BUCKET_NAME}" --recursive --region "${REGION}" || true
    fi
    echo "[2/2] Deleting stack '${FOUNDATION_STACK}' ..."
    aws cloudformation delete-stack --region "${REGION}" --stack-name "${FOUNDATION_STACK}"
    aws cloudformation wait stack-delete-complete --region "${REGION}" --stack-name "${FOUNDATION_STACK}"
    echo "[OK] Stack '${FOUNDATION_STACK}' deleted."
  else
    echo "[SKIP] Stack '${FOUNDATION_STACK}' does not exist."
  fi
else
  echo "[INFO] Foundation stack '${FOUNDATION_STACK}' kept (empty S3 + SNS = \$0/hour). Pass --include-foundation to remove it too."
fi

echo "Cleanup finished at $(date -u '+%Y-%m-%d %H:%M:%S UTC')."
