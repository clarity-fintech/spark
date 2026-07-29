#!/usr/bin/env python3
"""End-to-end tests for Spark pay links, metering, tracers, and pool routing."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from spark_pay import (  # noqa: E402
    ClarityPaymentFunnel,
    SparkUsageBillingEngine,
    build_cross_route_index,
    resolve_pool,
    verify_all_routes,
)


class TestPoolResolution(unittest.TestCase):
    def test_genesis_alias(self):
        addr = resolve_pool("0xCLRTY1PoolCoreGenesis9982")
        self.assertEqual(addr, "0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f")

    def test_default_pool(self):
        self.assertTrue(resolve_pool().startswith("0x"))


class TestPaymentFunnel(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.db"
        self.funnel = ClarityPaymentFunnel(
            api_key="test_key",
            pool_address="0xCLRTY1PoolCoreGenesis9982",
            secret_seed="test_seed",
            db_path=self.db,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_onetime_link(self):
        out = self.funnel.create_onetime_link(
            {"price_id": "price_test", "amount": 100, "region": "US"}
        )
        self.assertEqual(out["status"], "success")
        self.assertTrue(out["url"].startswith("https://pay.clarity-fintech.com/buy/plink_"))
        details = out["details"]
        self.assertEqual(details["object"], "payment_link")
        self.assertEqual(details["calculated_tax"], "8.00")
        self.assertEqual(details["total"], "108.00")
        self.assertFalse(details["metadata"]["tracer_removable"])
        self.assertEqual(out["settlement"]["share_bps"], 10000)
        self.assertEqual(out["settlement"]["pool_destination"], "0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f")

        stored = self.funnel.get_link(details["id"])
        self.assertIsNotNone(stored)
        self.assertEqual(stored["id"], details["id"])

    def test_subscription_link(self):
        out = self.funnel.create_subscription_link(
            {"price_id": "price_sub", "amount": 50, "region": "EU", "interval": "month"}
        )
        self.assertEqual(out["details"]["type"], "subscription")
        self.assertEqual(out["details"]["subscription_data"]["interval"], "month")
        self.assertEqual(out["details"]["calculated_tax"], "10.00")

    def test_private_link(self):
        out = self.funnel.create_private_link(
            {"price_id": "price_priv", "amount": 25, "region": "US", "ttl_seconds": 3600}
        )
        self.assertTrue(out["details"]["metadata"]["private"])
        self.assertTrue(out["details"]["single_use"])
        self.assertIn("/private/", out["url"])

    def test_missing_fields(self):
        with self.assertRaises(ValueError):
            self.funnel.generate_pay_link({"amount": 10})

    def test_tracer_verify(self):
        out = self.funnel.create_onetime_link({"price_id": "price_t", "amount": 10})
        link_id = out["details"]["id"]
        sig = out["details"]["metadata"]["embedded_tracer"]
        self.assertTrue(self.funnel.verify_tracer(link_id, "price_t", sig))
        self.assertFalse(self.funnel.verify_tracer(link_id, "price_t", "deadbeef"))

    def test_impression(self):
        out = self.funnel.create_onetime_link({"price_id": "price_i", "amount": 5})
        r = self.funnel.record_impression(out["details"]["id"], "click")
        self.assertEqual(r["status"], "ok")


class TestUsageBilling(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "usage.db"
        self.engine = SparkUsageBillingEngine(
            api_key="test_key",
            pool_address="0xCLRTY1PoolCoreGenesis9982",
            secret_seed="secure_hashing_salt_string",
            db_path=self.db,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_metered_invoice(self):
        out = self.engine.record_and_generate_invoice(
            customer_id="cus_test",
            usage_records=[
                {"timestamp": "2026-07-29T10:00:00Z", "units": 1450.5},
                {"timestamp": "2026-07-29T18:30:00Z", "units": 820.0},
            ],
            unit_price=0.05,
            region="US",
        )
        self.assertEqual(out["status"], "success")
        inv = out["invoice_payload"]
        self.assertEqual(inv["object"], "invoice")
        # 2270.5 * 0.05 = 113.525 → Decimal ROUND_HALF_EVEN → 113.52
        self.assertEqual(inv["subtotal"], "113.52")
        self.assertEqual(Decimal(inv["tax"]), Decimal("8.23"))
        self.assertFalse(inv["metadata"]["tracer_removable"])
        self.assertEqual(out["pool_destination"], "0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f")


class TestCrossRouteAndKernels(unittest.TestCase):
    def test_verify_routes(self):
        result = verify_all_routes()
        self.assertTrue(result["local_kernels_and_engines"])
        self.assertTrue(result["ready"])

    def test_cross_route_index(self):
        idx = build_cross_route_index()
        self.assertIn(idx["status"], ("fully_linked", "partial", "spark_standalone"))
        self.assertEqual(idx["genesis_label"], "0xCLRTY1PoolCoreGenesis9982")

    def test_nano_task_registry(self):
        path = ROOT / "boot" / "nano_tasks_101_200.json"
        data = json.loads(path.read_text())
        self.assertEqual(data["task_count"], 100)
        self.assertEqual(len(data["tasks"]), 100)
        ids = [t["id"] for t in data["tasks"]]
        self.assertEqual(ids, list(range(101, 201)))

    def test_kernels_exist(self):
        for name in ("pay_link_routing.mis", "usage_core.mis", "nano_tasks_101_200.mis"):
            self.assertTrue((ROOT / "kernels" / name).exists(), name)


class TestFullFunnelMatrix(unittest.TestCase):
    """Creation → checkout payload → pool for all payment types."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "matrix.db"
        self.funnel = ClarityPaymentFunnel(
            api_key="live_test",
            pool_address="0xCLRTY1PoolCoreGenesis9982",
            secret_seed="matrix_seed",
            db_path=self.db,
        )
        self.usage = SparkUsageBillingEngine(
            api_key="live_test",
            pool_address="0xCLRTY1PoolCoreGenesis9982",
            secret_seed="matrix_seed",
            db_path=self.db,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_full_matrix(self):
        results = []
        results.append(self.funnel.create_onetime_link({"price_id": "p1", "amount": 10, "region": "US"}))
        results.append(self.funnel.create_subscription_link({"price_id": "p2", "amount": 20, "region": "US", "interval": "year"}))
        results.append(self.funnel.create_private_link({"price_id": "p3", "amount": 30, "region": "CA"}))
        results.append(
            self.usage.record_and_generate_invoice(
                "cus_matrix",
                [{"units": 100, "timestamp": "2026-07-29T12:00:00Z"}],
                unit_price=0.10,
            )
        )
        for r in results:
            self.assertEqual(r["status"], "success")
        # All share same resolved pool
        pools = {
            results[0]["settlement"]["pool_destination"],
            results[1]["settlement"]["pool_destination"],
            results[2]["settlement"]["pool_destination"],
            results[3]["pool_destination"],
        }
        self.assertEqual(pools, {"0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
