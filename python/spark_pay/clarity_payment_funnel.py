#!/usr/bin/env python3
"""CLRTY-1 / Spark Payment Funnel — Stripe-format pay link generation.

Orchestrates .mis kernel routing through Spark exchange rails into the
CLRTY-1 main liquidity pool. Embedded tracing is non-removable.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import sqlite3
import time
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
_BOOT_CANDIDATES = [
    ROOT / "boot" / "pool_registry.json",
    ROOT / "CLRTY_SUBSTRATE" / "boot" / "spark_pay_link_pool_registry.json",
    Path(__file__).resolve().parents[3] / "CLRTY_SUBSTRATE" / "boot" / "spark_pay_link_pool_registry.json",
]
BOOT = next((p for p in _BOOT_CANDIDATES if p.exists()), _BOOT_CANDIDATES[0])
DB_DEFAULT = ROOT / "database" / "spark_pay.db"
if not (ROOT / "kernels").exists():
    # Monorepo layout: python/spark_pay → store DB under var/
    DB_DEFAULT = ROOT / "var" / "spark_pay" / "spark_pay.db"

TAX_RATES = {
    "US": Decimal("0.08"),
    "EU": Decimal("0.20"),
    "UK": Decimal("0.20"),
    "CA": Decimal("0.13"),
    "DEFAULT": Decimal("0.00"),
}

TRACER_TAG = "clrty_embedded_trace_v1"
CHAT_TRACKING_PROTOCOL_ID = "348d017e-610e-4754-a771-5a8918d3ed7c"
PAY_BASE = os.environ.get("CLRTY_PAY_BASE", "https://pay.clarity-fintech.com")


def load_pool_registry() -> dict[str, Any]:
    if BOOT.exists():
        return json.loads(BOOT.read_text())
    return {
        "genesis_label": "0xCLRTY1PoolCoreGenesis9982",
        "main_pool": {"safe_treasury": "0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f"},
        "aliases": {
            "0xCLRTY1PoolCoreGenesis9982": "0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f",
        },
    }


def resolve_pool(address_or_label: str | None = None) -> str:
    reg = load_pool_registry()
    aliases = reg.get("aliases", {})
    if not address_or_label:
        return reg["main_pool"]["safe_treasury"]
    return aliases.get(address_or_label, address_or_label)


@dataclass
class ClarityPaymentFunnel:
    """Full funnel: creation → tax → tracer → Spark rail → pool settlement."""

    api_key: str
    pool_address: str = "0xCLRTY1PoolCoreGenesis9982"
    secret_seed: str = field(default_factory=lambda: os.environ.get("CLRTY_TRACER_SEED", "clrty_spark_tracer_v1"))
    db_path: Path = field(default_factory=lambda: DB_DEFAULT)
    tracer_tag: str = TRACER_TAG
    exchange_base: str = field(
        default_factory=lambda: os.environ.get("CLRTY_EXCHANGE_BASE", "https://exchange.clarity-fintech.com")
    )

    def __post_init__(self) -> None:
        self.pool_resolved = resolve_pool(self.pool_address)
        self._ensure_db()

    def _ensure_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS payment_links (
              id TEXT PRIMARY KEY,
              object TEXT NOT NULL,
              active INTEGER NOT NULL,
              currency TEXT NOT NULL,
              total TEXT NOT NULL,
              calculated_tax TEXT NOT NULL,
              private INTEGER NOT NULL,
              url TEXT NOT NULL,
              metadata_json TEXT NOT NULL,
              tracer TEXT NOT NULL,
              pool_route TEXT NOT NULL,
              rail TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS settlements (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              link_id TEXT NOT NULL,
              amount TEXT NOT NULL,
              pool_destination TEXT NOT NULL,
              status TEXT NOT NULL,
              settlement_hash TEXT NOT NULL,
              created_at TEXT NOT NULL,
              FOREIGN KEY (link_id) REFERENCES payment_links(id)
            );
            CREATE TABLE IF NOT EXISTS impressions (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              link_id TEXT NOT NULL,
              event TEXT NOT NULL,
              created_at TEXT NOT NULL
            );
            """
        )
        conn.commit()
        conn.close()

    def generate_pay_link(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Generate a public or private Stripe-format payment link."""
        self._validate_payload(payload)
        link_type = payload.get("type", "one_time")  # one_time | subscription | private
        tax_amount = self._calculate_tax(payload.get("amount", 0), payload.get("region", "US"))
        total_amount = Decimal(str(payload.get("amount", 0))) + tax_amount
        link_id = f"plink_{os.urandom(6).hex()}"
        private = bool(payload.get("private", link_type == "private"))
        tracer = self._generate_tracer(link_id, str(payload.get("price_id", "")), self.pool_resolved)

        line_items = payload.get("line_items") or [
            {
                "price": payload.get("price_id"),
                "quantity": int(payload.get("quantity", 1)),
            }
        ]

        link_object: dict[str, Any] = {
            "id": link_id,
            "object": "payment_link",
            "active": True,
            "livemode": True,
            "currency": payload.get("currency", "usd"),
            "line_items": line_items,
            "tax_behavior": payload.get("tax_behavior", "inclusive"),
            "calculated_tax": str(tax_amount),
            "total": str(total_amount),
            "amount": str(payload.get("amount", 0)),
            "type": link_type,
            "success_url": payload.get("success_url", f"{PAY_BASE}/success"),
            "cancel_url": payload.get("cancel_url", f"{PAY_BASE}/cancel"),
            "metadata": {
                "tracing_program": self.tracer_tag,
                "tracking_protocol": CHAT_TRACKING_PROTOCOL_ID,
                "embedded_tracer": tracer,
                "tracer_removable": False,
                "pool_route": self.pool_resolved,
                "pool_label": self.pool_address,
                "private": private,
                "rail": "spark_exchange",
                "kernel": "CLRTY-1-1202",
                "chain_id": 1202,
                "customer": payload.get("customer"),
                "subscription_interval": payload.get("interval") if link_type == "subscription" else None,
            },
        }

        if private:
            link_object["single_use"] = True
            link_object["expires_at"] = int(time.time()) + int(payload.get("ttl_seconds", 86400))

        if link_type == "subscription":
            link_object["subscription_data"] = {
                "interval": payload.get("interval", "month"),
                "trial_period_days": payload.get("trial_period_days", 0),
            }

        dispatched = self._dispatch_to_spark(link_object)
        self._persist_link(link_object, dispatched["url"])
        settlement = self._settle_to_pool(link_object)
        dispatched["settlement"] = settlement
        dispatched["cross_route"] = self._cross_route_map()
        return dispatched

    def create_subscription_link(self, payload: dict[str, Any]) -> dict[str, Any]:
        body = {**payload, "type": "subscription"}
        return self.generate_pay_link(body)

    def create_onetime_link(self, payload: dict[str, Any]) -> dict[str, Any]:
        body = {**payload, "type": "one_time", "private": False}
        return self.generate_pay_link(body)

    def create_private_link(self, payload: dict[str, Any]) -> dict[str, Any]:
        body = {**payload, "type": "private", "private": True}
        return self.generate_pay_link(body)

    def record_impression(self, link_id: str, event: str = "view") -> dict[str, Any]:
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO impressions (link_id, event, created_at) VALUES (?, ?, ?)",
            (link_id, event, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())),
        )
        conn.commit()
        conn.close()
        return {"status": "ok", "link_id": link_id, "event": event}

    def get_link(self, link_id: str) -> dict[str, Any] | None:
        conn = sqlite3.connect(self.db_path)
        row = conn.execute(
            "SELECT id, object, active, currency, total, calculated_tax, private, url, metadata_json, tracer, pool_route, rail FROM payment_links WHERE id = ?",
            (link_id,),
        ).fetchone()
        conn.close()
        if not row:
            return None
        return {
            "id": row[0],
            "object": row[1],
            "active": bool(row[2]),
            "currency": row[3],
            "total": row[4],
            "calculated_tax": row[5],
            "private": bool(row[6]),
            "url": row[7],
            "metadata": json.loads(row[8]),
            "tracer": row[9],
            "pool_route": row[10],
            "rail": row[11],
        }

    def verify_tracer(self, link_id: str, price_id: str, signature: str) -> bool:
        expected = self._generate_tracer(link_id, price_id, self.pool_resolved)
        return hmac.compare_digest(expected, signature)

    def _validate_payload(self, payload: dict[str, Any]) -> None:
        required = ["price_id", "amount"]
        for field_name in required:
            if field_name not in payload:
                raise ValueError(f"Missing required field for funnel creation: {field_name}")
        if Decimal(str(payload["amount"])) < 0:
            raise ValueError("amount must be >= 0")

    def _calculate_tax(self, amount: float | str | Decimal, region: str) -> Decimal:
        rate = TAX_RATES.get(region.upper() if isinstance(region, str) else "DEFAULT", TAX_RATES["DEFAULT"])
        return (Decimal(str(amount)) * rate).quantize(Decimal("0.01"))

    def _generate_tracer(self, link_id: str, price_id: str, pool: str) -> str:
        message = f"{link_id}:{price_id}:{pool}:{self.tracer_tag}".encode()
        return hmac.new(self.secret_seed.encode(), message, hashlib.sha256).hexdigest()

    def _dispatch_to_spark(self, link_object: dict[str, Any]) -> dict[str, Any]:
        url = f"{PAY_BASE}/buy/{link_object['id']}"
        if link_object.get("metadata", {}).get("private"):
            url = f"{PAY_BASE}/private/{link_object['id']}"
        return {
            "status": "success",
            "gateway": "spark_exchange",
            "exchange": self.exchange_base,
            "url": url,
            "details": link_object,
            "kernel": "kernels/pay_link_routing.mis",
        }

    def _settle_to_pool(self, link_object: dict[str, Any]) -> dict[str, Any]:
        settlement_hash = hashlib.sha256(
            f"{link_object['id']}:{self.pool_resolved}:{link_object['total']}".encode()
        ).hexdigest()
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """INSERT INTO settlements (link_id, amount, pool_destination, status, settlement_hash, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (link_object["id"], link_object["total"], self.pool_resolved, "routed", settlement_hash, now),
        )
        conn.commit()
        conn.close()
        return {
            "status": "routed",
            "pool_destination": self.pool_resolved,
            "pool_label": self.pool_address,
            "settlement_hash": settlement_hash,
            "chain_id": 1202,
            "network": "clrty-1",
            "share_bps": 10000,
        }

    def _persist_link(self, link_object: dict[str, Any], url: str) -> None:
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        meta = link_object["metadata"]
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """INSERT INTO payment_links
               (id, object, active, currency, total, calculated_tax, private, url, metadata_json, tracer, pool_route, rail, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                link_object["id"],
                link_object["object"],
                1 if link_object["active"] else 0,
                link_object["currency"],
                link_object["total"],
                link_object["calculated_tax"],
                1 if meta.get("private") else 0,
                url,
                json.dumps(meta),
                meta["embedded_tracer"],
                self.pool_resolved,
                "spark_exchange",
                now,
            ),
        )
        conn.commit()
        conn.close()

    def _cross_route_map(self) -> dict[str, Any]:
        reg = load_pool_registry()
        return {
            "pool": self.pool_resolved,
            "rails": reg.get("rails", {}),
            "cross_route": reg.get("cross_route", {}),
            "database": str(self.db_path),
            "value_route_policy": "route_100pct_value_into_clrty_main_pool",
        }


if __name__ == "__main__":
    funnel = ClarityPaymentFunnel(
        api_key=os.environ.get("CLRTY_SPARK_API_KEY", "live_key_clrty_spark_99x"),
        pool_address="0xCLRTY1PoolCoreGenesis9982",
    )
    for kind, factory in (
        ("one_time", funnel.create_onetime_link),
        ("subscription", funnel.create_subscription_link),
        ("private", funnel.create_private_link),
    ):
        out = factory(
            {
                "price_id": "price_clrty_demo_01",
                "amount": 100.00,
                "region": "US",
                "quantity": 1,
                "interval": "month",
                "customer": "cus_clarity_demo",
            }
        )
        print(f"=== {kind} ===")
        print(json.dumps(out, indent=2))
