#!/usr/bin/env python3
"""
Traffic & Fault Injection Generator for Week 2 Component Testing.

Invokes the deployed AWS Lambda sample application sequentially (stays well below
the AWS Learner Lab limit of 10 concurrent Lambda executions) using either boto3
or AWS CLI fallback.

Usage examples (in AWS Academy Learner Lab terminal or local PowerShell with AWS creds):
  python3 src/traffic_generator.py --scenario normal --count 20
  python3 src/traffic_generator.py --scenario error --count 20 --error-ratio 0.25
  python3 src/traffic_generator.py --scenario latency --count 20 --slow-ratio 0.50 --latency-ms 750
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def invoke_via_aws_cli(function_name: str, region: str, payload: dict) -> tuple[bool, str]:
    with tempfile.NamedTemporaryFile(mode="w+", suffix=".json", delete=False) as out_file:
        out_path = Path(out_file.name)

    try:
        cmd = [
            "aws",
            "lambda",
            "invoke",
            "--region",
            region,
            "--function-name",
            function_name,
            "--cli-binary-format",
            "raw-in-base64-out",
            "--payload",
            json.dumps(payload),
            str(out_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        body = out_path.read_text(encoding="utf-8", errors="replace").strip() if out_path.exists() else ""
        if proc.returncode != 0:
            return False, f"CLI_ERROR: {proc.stderr.strip()}"
        meta = json.loads(proc.stdout) if proc.stdout.strip() else {}
        if meta.get("FunctionError"):
            return False, f"FunctionError={meta['FunctionError']} | {body[:120]}"
        return True, body[:120]
    finally:
        out_path.unlink(missing_ok=True)


def invoke_via_boto3(client, function_name: str, payload: dict) -> tuple[bool, str]:
    resp = client.invoke(
        FunctionName=function_name,
        InvocationType="RequestResponse",
        Payload=json.dumps(payload).encode("utf-8"),
    )
    body = resp["Payload"].read().decode("utf-8", errors="replace").strip()
    if resp.get("FunctionError"):
        return False, f"FunctionError={resp['FunctionError']} | {body[:120]}"
    return True, body[:120]


def build_plan(args: argparse.Namespace) -> list[dict]:
    plan: list[dict] = []
    for i in range(args.count):
        if args.scenario == "normal":
            plan.append({"mode": "normal", "latency_ms": 60})
        elif args.scenario == "error":
            err_n = max(1, round(args.count * args.error_ratio))
            if i < err_n:
                plan.append({"mode": "error", "raise_exception": True})
            else:
                plan.append({"mode": "normal", "latency_ms": 60})
        elif args.scenario == "latency":
            slow_n = max(1, round(args.count * args.slow_ratio))
            if i < slow_n:
                plan.append({"mode": "latency", "latency_ms": args.latency_ms})
            else:
                plan.append({"mode": "normal", "latency_ms": 60})
    return plan


def main() -> int:
    parser = argparse.ArgumentParser(description="SRE SLO Lambda Traffic Generator")
    parser.add_argument(
        "--function-name",
        default="sre-slo-monitoring-sample-app-dev",
        help="Target Lambda function name",
    )
    parser.add_argument("--region", default="us-east-1", help="AWS Region (default: us-east-1)")
    parser.add_argument(
        "--scenario",
        choices=["normal", "error", "latency"],
        required=True,
        help="Test scenario: normal | error (Availability Fast Burn) | latency (Latency Fast Burn)",
    )
    parser.add_argument("--count", type=int, default=20, help="Total sequential invocations (default: 20)")
    parser.add_argument("--error-ratio", type=float, default=0.25, help="Fraction of error requests (default: 0.25)")
    parser.add_argument("--slow-ratio", type=float, default=0.50, help="Fraction of slow requests (default: 0.50)")
    parser.add_argument("--latency-ms", type=int, default=750, help="Injected latency in ms (>500ms, default: 750)")
    parser.add_argument("--delay", type=float, default=0.2, help="Pause between requests in seconds (default: 0.2)")
    args = parser.parse_args()

    plan = build_plan(args)
    boto3_client = None
    try:
        import boto3  # type: ignore

        boto3_client = boto3.client("lambda", region_name=args.region)
        transport = "boto3"
    except Exception:
        transport = "aws-cli"

    print(
        f"=== Running scenario='{args.scenario}' | count={args.count} | "
        f"function='{args.function_name}' | region='{args.region}' | transport={transport} ==="
    )

    ok_count = 0
    err_count = 0
    for idx, payload in enumerate(plan, start=1):
        if boto3_client is not None:
            ok, info = invoke_via_boto3(boto3_client, args.function_name, payload)
        else:
            ok, info = invoke_via_aws_cli(args.function_name, args.region, payload)

        if ok:
            ok_count += 1
            tag = "OK "
        else:
            err_count += 1
            tag = "ERR"
        print(f"[{idx:02d}/{args.count:02d}] {tag} mode={payload['mode']:<7} -> {info}")
        if args.delay > 0 and idx < args.count:
            time.sleep(args.delay)

    print(
        f"=== Summary: total={args.count}, success={ok_count}, errors={err_count} "
        f"({(err_count / args.count) * 100:.1f}% error rate) ==="
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
