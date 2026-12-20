"""Unit tests for Week 2 Sample Lambda Application (src/sample_app.py)."""

from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

import sample_app  # noqa: E402


class TestSampleApp(unittest.TestCase):
    def setUp(self) -> None:
        self.ctx = SimpleNamespace(aws_request_id="unit-test-req-001")

    def test_normal_mode_emits_good_and_fast_emf_metrics(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            resp = sample_app.lambda_handler({"mode": "normal", "latency_ms": 10}, self.ctx)

        self.assertEqual(resp["statusCode"], 200)
        body = json.loads(resp["body"])
        self.assertEqual(body["status"], "ok")
        self.assertTrue(body["within_slo"])

        emf = json.loads(buf.getvalue().strip())
        self.assertEqual(emf["_aws"]["CloudWatchMetrics"][0]["Namespace"], "SRE/SampleApp")
        self.assertEqual(emf["TotalRequests"], 1)
        self.assertEqual(emf["GoodRequests"], 1)
        self.assertEqual(emf["BadRequests"], 0)
        self.assertEqual(emf["FastRequests"], 1)
        self.assertEqual(emf["SlowRequests"], 0)

    def test_error_mode_emits_bad_request_and_raises_runtime_error(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            with self.assertRaises(RuntimeError):
                sample_app.lambda_handler({"mode": "error", "raise_exception": True}, self.ctx)

        emf = json.loads(buf.getvalue().strip())
        self.assertEqual(emf["TotalRequests"], 1)
        self.assertEqual(emf["GoodRequests"], 0)
        self.assertEqual(emf["BadRequests"], 1)
        self.assertEqual(emf["FastRequests"], 0)
        self.assertEqual(emf["SlowRequests"], 0)

    def test_error_mode_without_exception_returns_http_500(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            resp = sample_app.lambda_handler({"mode": "error", "raise_exception": False}, self.ctx)

        self.assertEqual(resp["statusCode"], 500)
        emf = json.loads(buf.getvalue().strip())
        self.assertEqual(emf["BadRequests"], 1)

    def test_latency_mode_exceeds_500ms_and_marks_slow_request(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            resp = sample_app.lambda_handler({"mode": "latency", "latency_ms": 600}, self.ctx)

        self.assertEqual(resp["statusCode"], 200)
        body = json.loads(resp["body"])
        self.assertFalse(body["within_slo"])
        self.assertGreaterEqual(body["latency_ms"], 500)

        emf = json.loads(buf.getvalue().strip())
        self.assertEqual(emf["TotalRequests"], 1)
        self.assertEqual(emf["GoodRequests"], 1)
        self.assertEqual(emf["FastRequests"], 0)
        self.assertEqual(emf["SlowRequests"], 1)


if __name__ == "__main__":
    unittest.main()
