#!/usr/bin/env python3
"""Spark pay-per-usage metering engine — Stripe-metered invoices → pool."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import sqlite3
import time
from decimal import Decimal
from pathlib import Path
from typing import Any

from .clarity_payment_funnel import resolve_pool, load_pool_registry, PAY_BASE

ROOT = Path(__file__).resolve().parents[2]
DB_DEFAULT = ROOT / "database" / "spark_pay.db"


class SparkUsageBillingEngine:
    def __init__(
        self,
        api_key: str,
        pool_address: str = "0xCLRTY1PoolCoreGenesis9982",
        secret_seed: str | None = None,
        db_path: Path | None = None,
    ):
        self.api_key = api_key
        self.pool_address = pool_address
        self.pool_resolved = resolve_pool(pool_address)
        self.secret_seed = (secret_seed or os.environ.get("CLRTY_TRACER_SEED", "clrty_spark_tracer_v1")).encode()
        self.version = "1.0.0"
        self.db_path = Path(db_path) if db_path else DB_DEFAULT
        self._ensure_db()

    def _ensure_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS usage_events (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              customer_id TEXT NOT NULL,
              units TEXT NOT NULL,
              timestamp TEXT NOT NULL,
              meta_json TEXT
            );
            CREATE TABLE IF NOT EXISTS metered_invoices (
              id TEXT PRIMARY KEY,
              customer_id TEXT NOT NULL,
              subtotal TEXT NOT NULL,
              tax TEXT NOT NULL,
              total TEXT NOT NULL,
              tracer TEXT NOT NULL,
              pool_route TEXT NOT NULL,
              payload_json TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            """
        )
        conn.commit()
        conn.close()

    def record_and_generate_invoice(
        self,
        customer_id: str,
        usage_records: list[dict[str, Any]],
        unit_price: float,
        region: str = "US",
    ) -> dict[str, Any]:
        total_units = sum(Decimal(str(record.get("units", 0))) for record in usage_records)
        rate = Decimal(str(unit_price))
        subtotal = (total_units * rate).quantize(Decimal("0.01"))
        tax_rates = {"US": Decimal("0.0725"), "EU": Decimal("0.20"), "DEFAULT": Decimal("0.00")}
        tax_rate = tax_rates.get(region.upper(), tax_rates["DEFAULT"])
        tax_amount = (subtotal * tax_rate).quantize(Decimal("0.01"))
        total_due = subtotal + tax_amount

        invoice_id = f"inv_metered_{os.urandom(8).hex()}"
        tracing_signature = self._generate_tracer(invoice_id, customer_id, self.pool_resolved)

        stripe_metered_invoice = {
            "id": invoice_id,
            "object": "invoice",
            "customer": customer_id,
            "status": "draft",
            "currency": "usd",
            "livemode": True,
            "lines": {
                "object": "list",
                "data": [
                    {
                        "id": f"il_{os.urandom(6).hex()}",
                        "object": "line_item",
                        "amount": int(subtotal * 100),
                        "currency": "usd",
                        "description": f"Pay-per-usage billing: {total_units} units consumed",
                        "quantity": int(total_units) if total_units == total_units.to_integral_value() else float(total_units),
                        "proration": False,
                        "price": {
                            "id": "price_metered_tier_01",
                            "object": "price",
                            "billing_scheme": "per_unit",
                            "recurring": {"usage_type": "metered", "interval": "month"},
                        },
                    }
                ],
            },
            "subtotal": str(subtotal),
            "tax": str(tax_amount),
            "total": str(total_due),
            "metadata": {
                "clrty_pool": self.pool_resolved,
                "pool_label": self.pool_address,
                "embedded_tracer": tracing_signature,
                "tracer_removable": False,
                "routing_rail": "spark_exchange_metered",
                "kernel": "kernels/usage_core.mis",
                "chain_id": 1202,
                "units": str(total_units),
            },
            "hosted_invoice_url": f"{PAY_BASE}/invoice/{invoice_id}",
        }

        self._persist_usage(customer_id, usage_records)
        self._persist_invoice(stripe_metered_invoice)
        return self._dispatch_to_pool(stripe_metered_invoice)

    def _generate_tracer(self, inv_id: str, cust: str, pool: str) -> str:
        message = f"{inv_id}:{cust}:{pool}:{self.version}".encode()
        return hmac.new(self.secret_seed, message, hashlib.sha256).hexdigest()

    def _persist_usage(self, customer_id: str, records: list[dict[str, Any]]) -> None:
        conn = sqlite3.connect(self.db_path)
        for record in records:
            conn.execute(
                "INSERT INTO usage_events (customer_id, units, timestamp, meta_json) VALUES (?, ?, ?, ?)",
                (
                    customer_id,
                    str(record.get("units", 0)),
                    record.get("timestamp", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())),
                    json.dumps({k: v for k, v in record.items() if k not in ("units", "timestamp")}),
                ),
            )
        conn.commit()
        conn.close()

    def _persist_invoice(self, invoice: dict[str, Any]) -> None:
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """INSERT INTO metered_invoices
               (id, customer_id, subtotal, tax, total, tracer, pool_route, payload_json, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                invoice["id"],
                invoice["customer"],
                invoice["subtotal"],
                invoice["tax"],
                invoice["total"],
                invoice["metadata"]["embedded_tracer"],
                self.pool_resolved,
                json.dumps(invoice),
                now,
            ),
        )
        conn.commit()
        conn.close()

    def _dispatch_to_pool(self, invoice_data: dict[str, Any]) -> dict[str, Any]:
        reg = load_pool_registry()
        return {
            "status": "success",
            "gateway": "spark_rails_metered",
            "pool_destination": self.pool_resolved,
            "pool_label": self.pool_address,
            "invoice_payload": invoice_data,
            "cross_route": reg.get("cross_route", {}),
            "kernel": "kernels/usage_core.mis",
        }


if __name__ == "__main__":
    billing_engine = SparkUsageBillingEngine(
        api_key="live_key_clrty_spark_99x",
        pool_address="0xCLRTY1PoolCoreGenesis9982",
        secret_seed="secure_hashing_salt_string",
    )
    telemetry_logs = [
        {"timestamp": "2026-07-29T10:00:00Z", "units": 1450.5},
        {"timestamp": "2026-07-29T18:30:00Z", "units": 820.0},
    ]
    metered_output = billing_engine.record_and_generate_invoice(
        customer_id="cus_clarity_enterprise_01",
        usage_records=telemetry_logs,
        unit_price=0.05,
    )
    print(json.dumps(metered_output, indent=4))
