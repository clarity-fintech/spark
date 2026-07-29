#!/usr/bin/env python3
"""E2E: Terminal Pay completed payment + outer-flow tracking traces."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Monorepo layout: e2e/spark_pay_links → parents[2] is repo root
if not (ROOT / "kernels").exists() and not (ROOT / "python" / "spark_pay").exists():
    ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))
if not (ROOT / "python").exists():
    # spark clone: python/ at ROOT
    sys.path.insert(0, str(ROOT / "python"))

from spark_pay.terminal import TerminalPay, CHAT_TRACKING_PROTOCOL_ID  # noqa: E402
from spark_pay.clarity_payment_funnel import ClarityPaymentFunnel  # noqa: E402


class TestTerminalPayCompletedFlow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "term.db"
        self.pay = TerminalPay(network="mainnet", api_key="e2e_key")
        self.pay.funnel = ClarityPaymentFunnel(
            api_key="e2e_key",
            pool_address="0xCLRTY1PoolCoreGenesis9982",
            secret_seed="e2e_seed",
            db_path=self.db,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_version_and_status(self):
        v = self.pay.version()
        self.assertEqual(v["connected"], "CLRTY-1")
        self.assertEqual(v["tracking_protocol"], CHAT_TRACKING_PROTOCOL_ID)
        st = self.pay.status()
        self.assertEqual(st["SPARK"], "CONNECTED")

    def test_send_completed_with_traces(self):
        self.pay.login("0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f")
        tx = self.pay.send(
            to="CLRTY_WALLET_DEMO",
            amount=100,
            asset="USDC",
            memo="Invoice #48291",
        )
        self.assertEqual(tx["status"], "confirmed")
        self.assertEqual(tx["tracking_protocol"], CHAT_TRACKING_PROTOCOL_ID)
        self.assertTrue(tx["checkout_url"].startswith("https://pay.clarity-fintech.com/"))
        self.assertEqual(tx["settlement"]["share_bps"], 10000)

        events = [t["event"] for t in tx["traces"]]
        for required in (
            "wallet.connected",
            "payment.created",
            "spark.route",
            "pool.settle",
            "tracer.lock",
            "payment.completed",
        ):
            self.assertIn(required, events, required)

        # Every trace row binds protocol + non-removable tracer
        for row in tx["traces"]:
            self.assertEqual(row["tracking_protocol"], CHAT_TRACKING_PROTOCOL_ID)
            self.assertFalse(row["tracer_removable"])

    def test_checkout_create(self):
        out = self.pay.checkout_create(amount=99, currency="USD")
        self.assertEqual(out["status"], "live")
        self.assertIn("checkout_url", out)
        self.assertEqual(out["tracking_protocol"], CHAT_TRACKING_PROTOCOL_ID)

    def test_cli_monitor_stream(self):
        from spark_pay.terminal import main
        # Ensure CLI entry does not crash
        rc = main(["version"])
        self.assertEqual(rc, 0)


class TestMisModulesPresent(unittest.TestCase):
    def test_modules_exist(self):
        candidates = [
            ROOT / "moniversive" / "payments" / "spark_mis",
            ROOT / "kernels" / "modules",
        ]
        base = next((p for p in candidates if p.exists()), None)
        self.assertIsNotNone(base, "spark_mis modules directory missing")
        for name in ("payments.mis", "subscription.mis", "agent.mis", "commerce.mis"):
            self.assertTrue((base / name).exists(), name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
