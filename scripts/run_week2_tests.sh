#!/usr/bin/env bash
# Helper script for AWS Academy Learner Lab browser terminal (us-east-1).
# Runs sequential Lambda invocations without requiring any extra pip packages.
# Usage:
#   bash scripts/run_week2_tests.sh normal
#   bash scripts/run_week2_tests.sh error
#   bash scripts/run_week2_tests.sh latency

set -euo pipefail

SCENARIO="${1:-normal}"
FUNCTION_NAME="${2:-sre-slo-monitoring-sample-app-dev}"
REGION="${AWS_REGION:-us-east-1}"

echo "=== AWS Identity Check ==="
aws sts get-caller-identity
echo "Timestamp (UTC): $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
echo "Running scenario='${SCENARIO}' on function='${FUNCTION_NAME}' in '${REGION}'"

invoke_one() {
  local payload="$1"
  local idx="$2"
  local total="$3"
  local out_file="/tmp/lambda_out_${idx}.json"
  local meta
  meta=$(aws lambda invoke \
    --region "${REGION}" \
    --function-name "${FUNCTION_NAME}" \
    --cli-binary-format raw-in-base64-out \
    --payload "${payload}" \
    "${out_file}")
  local status_err
  status_err=$(echo "${meta}" | grep -o '"FunctionError": "[^"]*"' || true)
  echo "[${idx}/${total}] payload=${payload} ${status_err:-OK} -> $(cat "${out_file}")"
  rm -f "${out_file}"
}

case "${SCENARIO}" in
  normal)
    for i in $(seq 1 20); do
      invoke_one '{"mode":"normal","latency_ms":60}' "$i" 20
    done
    ;;
  error)
    # 5 error requests + 15 normal requests = 25% error rate -> Burn-rate = 250x (>> 14.4x Fast Burn)
    for i in $(seq 1 5); do
      invoke_one '{"mode":"error","raise_exception":true}' "$i" 20
    done
    for i in $(seq 6 20); do
      invoke_one '{"mode":"normal","latency_ms":60}' "$i" 20
    done
    ;;
  latency)
    # 10 slow requests (750ms > 500ms) + 10 normal requests = 50% slow -> Burn-rate = 50x (>> 14.4x Fast Burn)
    for i in $(seq 1 10); do
      invoke_one '{"mode":"latency","latency_ms":750}' "$i" 20
    done
    for i in $(seq 11 20); do
      invoke_one '{"mode":"normal","latency_ms":60}' "$i" 20
    done
    ;;
  *)
    echo "Unknown scenario '${SCENARIO}'. Use: normal | error | latency" >&2
    exit 1
    ;;
esac

echo "Done! Wait 2-5 minutes and check CloudWatch Alarms, Dashboard, and SNS Email."
