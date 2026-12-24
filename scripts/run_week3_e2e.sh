#!/usr/bin/env bash
# Week 3 End-to-End Integration & Recovery (ALARM -> OK) Test Script.
#
# Usage (in AWS CloudShell at us-east-1):
#   bash scripts/run_week3_e2e.sh status   # Show live table of all 9 CloudWatch Alarms
#   bash scripts/run_week3_e2e.sh trigger  # Run error + latency burst to trigger ALARM
#   bash scripts/run_week3_e2e.sh recover  # Send clean normal traffic to help verify ALARM -> OK recovery

set -euo pipefail

ACTION="${1:-status}"
REGION="${AWS_REGION:-us-east-1}"
PROJECT_NAME="${PROJECT_NAME:-sre-slo-monitoring}"
FUNCTION_NAME="${2:-${PROJECT_NAME}-sample-app-dev}"

show_alarms() {
  echo "=== CloudWatch Alarm States ($(date -u '+%Y-%m-%d %H:%M:%S UTC')) ==="
  aws cloudwatch describe-alarms \
    --region "${REGION}" \
    --alarm-name-prefix "${PROJECT_NAME}-" \
    --alarm-types CompositeAlarm MetricAlarm \
    --query 'sort_by([MetricAlarms[*].{Name:AlarmName,Type:`Metric`,State:StateValue,Updated:StateUpdatedTimestamp}, CompositeAlarms[*].{Name:AlarmName,Type:`Composite`,State:StateValue,Updated:StateUpdatedTimestamp}][], &Name)' \
    --output table
}

case "${ACTION}" in
  status)
    aws sts get-caller-identity
    show_alarms
    ;;
  trigger)
    echo "=== Step 1: Triggering Availability & Latency Fast Burn ==="
    bash scripts/run_week2_tests.sh error "${FUNCTION_NAME}"
    bash scripts/run_week2_tests.sh latency "${FUNCTION_NAME}"
    show_alarms
    echo "Wait 2-4 minutes, then run: bash scripts/run_week3_e2e.sh status"
    ;;
  recover)
    echo "=== Step 2: Sending Clean Baseline Traffic for Recovery (ALARM -> OK) ==="
    aws sts get-caller-identity
    echo "Timestamp (UTC): $(date -u '+%Y-%m-%d %H:%M:%S UTC')"
    for i in $(seq 1 30); do
      aws lambda invoke \
        --region "${REGION}" \
        --function-name "${FUNCTION_NAME}" \
        --cli-binary-format raw-in-base64-out \
        --payload '{"mode":"normal","latency_ms":60}' \
        /tmp/recover_out.json >/dev/null
      printf "[%02d/30] normal -> %s\n" "$i" "$(cat /tmp/recover_out.json)"
    done
    rm -f /tmp/recover_out.json
    echo ""
    show_alarms
    echo "Wait ~5-6 minutes (after 5m short window clears errors/slow requests), then check:"
    echo "  1) bash scripts/run_week3_e2e.sh status (Composite Alarms return to OK)"
    echo "  2) Gmail inbox for recovery notification: OK: \"sre-slo-monitoring-...\""
    ;;
  *)
    echo "Usage: bash scripts/run_week3_e2e.sh [status|trigger|recover]" >&2
    exit 1
    ;;
esac
