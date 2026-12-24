#!/usr/bin/env bash
# Live AWS Security & Learner Lab Compliance Audit Script (Week 3).
# Verifies encryption, TLS-only S3 policy, Public Access Block, LabRole reuse,
# CloudWatch Logs retention, SSM Parameter Store config, and mandatory Tags.
#
# Usage (in AWS CloudShell at us-east-1):
#   bash scripts/security_audit.sh

set -euo pipefail

REGION="${AWS_REGION:-us-east-1}"
PROJECT_NAME="${PROJECT_NAME:-sre-slo-monitoring}"
ENVIRONMENT="${ENVIRONMENT:-dev}"
FUNCTION_NAME="${PROJECT_NAME}-sample-app-${ENVIRONMENT}"
LOG_GROUP="/aws/lambda/${FUNCTION_NAME}"
SSM_PARAM="/${PROJECT_NAME}/${ENVIRONMENT}/slo-config"

ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET_NAME="${PROJECT_NAME}-artifacts-${ACCOUNT_ID}-${REGION}"

echo "============================================================"
echo " Week 3 Security & AWS Learner Lab Compliance Audit"
echo "============================================================"
aws sts get-caller-identity
echo "Timestamp (UTC): $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "Account: ${ACCOUNT_ID} | Region: ${REGION}"
echo "------------------------------------------------------------"

PASS=0
FAIL=0
check() {
  local label="$1"
  local ok="$2"
  local detail="$3"
  if [[ "${ok}" == "1" ]]; then
    echo "[PASS] ${label}: ${detail}"
    PASS=$((PASS + 1))
  else
    echo "[FAIL] ${label}: ${detail}"
    FAIL=$((FAIL + 1))
  fi
}

# 1. S3 Encryption (AES256)
ENC=$(aws s3api get-bucket-encryption --bucket "${BUCKET_NAME}" --region "${REGION}" \
  --query 'ServerSideEncryptionConfiguration.Rules[0].ApplyServerSideEncryptionByDefault.SSEAlgorithm' --output text 2>/dev/null || echo "NONE")
check "S3 Encryption at Rest" "$([[ "${ENC}" == "AES256" ]] && echo 1 || echo 0)" "SSEAlgorithm=${ENC}"

# 2. S3 Block All Public Access
PAB=$(aws s3api get-public-access-block --bucket "${BUCKET_NAME}" --region "${REGION}" \
  --query 'PublicAccessBlockConfiguration.[BlockPublicAcls,IgnorePublicAcls,BlockPublicPolicy,RestrictPublicBuckets]' --output text 2>/dev/null || echo "NONE")
check "S3 Block All Public Access" "$([[ "${PAB}" == "True	True	True	True" ]] && echo 1 || echo 0)" "Flags=${PAB}"

# 3. S3 TLS-only Bucket Policy (DenyInsecureTransport)
POL=$(aws s3api get-bucket-policy --bucket "${BUCKET_NAME}" --region "${REGION}" --query 'Policy' --output text 2>/dev/null || echo "")
check "S3 HTTPS/TLS-only Policy" "$(echo "${POL}" | grep -q 'aws:SecureTransport' && echo 1 || echo 0)" "DenyInsecureTransport present"

# 4. S3 Versioning
VER=$(aws s3api get-bucket-versioning --bucket "${BUCKET_NAME}" --region "${REGION}" --query 'Status' --output text 2>/dev/null || echo "NONE")
check "S3 Versioning" "$([[ "${VER}" == "Enabled" ]] && echo 1 || echo 0)" "Status=${VER}"

# 5. Lambda Execution Role = LabRole (No custom IAM Role)
ROLE=$(aws lambda get-function-configuration --function-name "${FUNCTION_NAME}" --region "${REGION}" --query 'Role' --output text 2>/dev/null || echo "NONE")
check "Lambda IAM LabRole Reuse" "$(echo "${ROLE}" | grep -q ':role/LabRole$' && echo 1 || echo 0)" "Role=${ROLE}"

# 6. CloudWatch LogGroup Retention (7 days)
RET=$(aws logs describe-log-groups --log-group-name-prefix "${LOG_GROUP}" --region "${REGION}" \
  --query "logGroups[?logGroupName=='${LOG_GROUP}'].retentionInDays | [0]" --output text 2>/dev/null || echo "NONE")
check "CloudWatch Log Retention" "$([[ "${RET}" == "7" ]] && echo 1 || echo 0)" "RetentionInDays=${RET}"

# 7. SSM Parameter Store Centralized SLO Config
SSM_VAL=$(aws ssm get-parameter --name "${SSM_PARAM}" --region "${REGION}" --query 'Parameter.Value' --output text 2>/dev/null || echo "")
check "SSM Parameter Store Config" "$(echo "${SSM_VAL}" | grep -q 'availability_slo' && echo 1 || echo 0)" "Param=${SSM_PARAM}"

# 8. Mandatory Stack Tags (Project & Owner)
TAGS=$(aws cloudformation describe-stacks --stack-name sre-slo-monitoring --region "${REGION}" \
  --query 'Stacks[0].Tags[*].Key' --output text 2>/dev/null || echo "")
HAS_TAGS=$(echo "${TAGS}" | grep -q 'Project' && echo "${TAGS}" | grep -q 'Owner' && echo 1 || echo 0)
check "Mandatory Stack Tags" "${HAS_TAGS}" "Keys=[${TAGS}]"

echo "------------------------------------------------------------"
echo "Audit Summary: ${PASS} PASSED, ${FAIL} FAILED"
if [[ "${FAIL}" -gt 0 ]]; then
  exit 1
fi
