"""
Sample Serverless Application for SRE SLO Monitoring (Week 2).

Supports 3 execution modes for SLO & Multi-Window Burn-rate testing:
  - "normal":  Healthy request (~60ms latency), HTTP 200.
  - "error":   Simulated 5xx server failure (emits BadRequests=1 via CloudWatch EMF
               and optionally raises RuntimeError so AWS/Lambda Errors also increments).
  - "latency": Simulated slow request (> 500ms SLO threshold, e.g., 700ms) emitting
               SlowRequests=1 via CloudWatch EMF.

Also supports probabilistic fault/latency injection via `error_rate` and `slow_rate`
(0.0 - 1.0) for realistic load testing.
"""

from __future__ import annotations

import json
import os
import random
import time
from typing import Any


SLO_LATENCY_THRESHOLD_MS = int(os.environ.get("SLO_LATENCY_THRESHOLD_MS", "500"))
SERVICE_NAME = os.environ.get("SERVICE_NAME", "sre-slo-monitoring-sample-app")
ENVIRONMENT = os.environ.get("ENVIRONMENT", "dev")
EMF_NAMESPACE = os.environ.get("EMF_NAMESPACE", "SRE/SampleApp")


def emit_emf_metrics(
    *,
    is_good: bool,
    latency_ms: float,
    mode: str,
    request_id: str,
) -> dict[str, Any]:
    """Build and print a CloudWatch Embedded Metric Format (EMF) JSON log event."""
    is_fast = is_good and (latency_ms <= SLO_LATENCY_THRESHOLD_MS)
    is_slow = is_good and (latency_ms > SLO_LATENCY_THRESHOLD_MS)

    emf_payload: dict[str, Any] = {
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [
                {
                    "Namespace": EMF_NAMESPACE,
                    "Dimensions": [["Service", "Environment"]],
                    "Metrics": [
                        {"Name": "TotalRequests", "Unit": "Count"},
                        {"Name": "GoodRequests", "Unit": "Count"},
                        {"Name": "BadRequests", "Unit": "Count"},
                        {"Name": "FastRequests", "Unit": "Count"},
                        {"Name": "SlowRequests", "Unit": "Count"},
                        {"Name": "RequestLatencyMs", "Unit": "Milliseconds"},
                    ],
                }
            ],
        },
        "Service": SERVICE_NAME,
        "Environment": ENVIRONMENT,
        "RequestId": request_id,
        "Mode": mode,
        "TotalRequests": 1,
        "GoodRequests": 1 if is_good else 0,
        "BadRequests": 0 if is_good else 1,
        "FastRequests": 1 if is_fast else 0,
        "SlowRequests": 1 if is_slow else 0,
        "RequestLatencyMs": round(latency_ms, 2),
    }
    print(json.dumps(emf_payload), flush=True)
    return emf_payload


def lambda_handler(event: dict[str, Any] | None, context: Any = None) -> dict[str, Any]:
    """AWS Lambda entrypoint supporting normal, error, and latency injection modes."""
    start = time.perf_counter()
    payload = event if isinstance(event, dict) else {}
    request_id = getattr(context, "aws_request_id", "local-test")

    mode = str(payload.get("mode", os.environ.get("DEFAULT_MODE", "normal"))).lower()
    error_rate = float(payload.get("error_rate", os.environ.get("DEFAULT_ERROR_RATE", "0.0")))
    slow_rate = float(payload.get("slow_rate", os.environ.get("DEFAULT_SLOW_RATE", "0.0")))
    default_latency = int(payload.get("latency_ms", os.environ.get("DEFAULT_LATENCY_MS", "60")))
    raise_on_error = bool(payload.get("raise_exception", True))

    should_fail = (mode == "error") or (error_rate > 0.0 and random.random() < error_rate)
    should_be_slow = (not should_fail) and (
        (mode == "latency") or (slow_rate > 0.0 and random.random() < slow_rate)
    )

    if should_be_slow:
        target_ms = max(int(payload.get("latency_ms", 700)), SLO_LATENCY_THRESHOLD_MS + 100)
        time.sleep(target_ms / 1000.0)
    elif not should_fail and default_latency > 0:
        time.sleep(min(default_latency, 400) / 1000.0)

    elapsed_ms = (time.perf_counter() - start) * 1000.0

    if should_fail:
        emit_emf_metrics(
            is_good=False,
            latency_ms=elapsed_ms,
            mode="error",
            request_id=request_id,
        )
        if raise_on_error:
            raise RuntimeError("Simulated 5xx error for SRE Availability SLO Burn-rate test")
        return {
            "statusCode": 500,
            "body": json.dumps(
                {
                    "status": "error",
                    "service": SERVICE_NAME,
                    "environment": ENVIRONMENT,
                    "latency_ms": round(elapsed_ms, 2),
                }
            ),
        }

    emit_emf_metrics(
        is_good=True,
        latency_ms=elapsed_ms,
        mode="latency" if should_be_slow else "normal",
        request_id=request_id,
    )
    return {
        "statusCode": 200,
        "body": json.dumps(
            {
                "status": "ok",
                "mode": "latency" if should_be_slow else "normal",
                "service": SERVICE_NAME,
                "environment": ENVIRONMENT,
                "latency_ms": round(elapsed_ms, 2),
                "within_slo": elapsed_ms <= SLO_LATENCY_THRESHOLD_MS,
            }
        ),
    }
