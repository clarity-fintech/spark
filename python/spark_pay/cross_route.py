#!/usr/bin/env python3
"""Cross-route Spark pay links through CLRTY monorepo database + rails maps."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def discover_monorepo_root(start: Path | None = None) -> Path | None:
    here = start or Path(__file__).resolve()
    for parent in [here, *here.parents]:
        if (parent / "CLRTY_SUBSTRATE" / "boot" / "clrty1_main_fee_pool_routing.json").exists():
            return parent
        if (parent / "monetization-layers" / "payment_rails" / "value_route.json").exists():
            return parent
    return None


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text()) if path.exists() else {}


def build_cross_route_index(monorepo: Path | None = None) -> dict[str, Any]:
    mono = monorepo or discover_monorepo_root()
    local_boot = load_json(ROOT / "boot" / "pool_registry.json")
    index: dict[str, Any] = {
        "schema": "clrty.spark.cross_route/v1",
        "spark_root": str(ROOT),
        "monorepo": str(mono) if mono else None,
        "pool": local_boot.get("main_pool", {}),
        "genesis_label": local_boot.get("genesis_label"),
        "linked_files": {},
        "status": "ok",
    }

    if not mono:
        index["status"] = "spark_standalone"
        index["linked_files"] = {
            "pool_registry": str(ROOT / "boot" / "pool_registry.json"),
            "pay_link_kernel": str(ROOT / "kernels" / "pay_link_routing.mis"),
            "usage_kernel": str(ROOT / "kernels" / "usage_core.mis"),
            "nano_tasks": str(ROOT / "kernels" / "nano_tasks_101_200.mis"),
            "database": str(ROOT / "database" / "spark_pay_links.sql"),
        }
        return index

    paths = {
        "value_route": mono / "monetization-layers" / "payment_rails" / "value_route.json",
        "cross_route": mono / "monetization-layers" / "surfaces" / "cross_route.json",
        "pool_boot": mono / "CLRTY_SUBSTRATE" / "boot" / "clrty1_main_fee_pool_routing.json",
        "spark_fees": mono / "monetization-layers" / "surfaces" / "fees.spark.json",
        "payment_rails_boot": mono / "CLRTY_SUBSTRATE" / "boot" / "full_e2e_payment_rails_crypto_card_matrix.json",
        "clrty1_schema": mono / "clrty-1" / "database" / "schema.sql",
        "mis_onramp": mono / "moniversive" / "payments" / "MisSparkMultiCoinOnramp.mis",
        "mis_pay_link": mono / "moniversive" / "payments" / "MisSparkPayLinkRouting.mis",
        "mis_usage": mono / "moniversive" / "payments" / "MisSparkUsageMetering.mis",
        "mis_nano": mono / "moniversive" / "nanotasks" / "spark_pay_nano_101_200.mis",
        "clarity_spark_pkg": mono / "packages" / "clarity_spark" / "src" / "link-api.js",
        "spark_pay_worker": mono / "cloudflare" / "spark-pay",
    }
    linked = {}
    missing = []
    for key, path in paths.items():
        exists = path.exists()
        linked[key] = {"path": str(path), "exists": exists}
        if not exists:
            missing.append(key)
    index["linked_files"] = linked
    index["missing"] = missing
    index["status"] = "fully_linked" if not missing else "partial"
    return index


def verify_all_routes() -> dict[str, Any]:
    idx = build_cross_route_index()
    # Spark repo layout OR CLRTY monorepo layout
    spark_layout = [
        ROOT / "kernels" / "pay_link_routing.mis",
        ROOT / "kernels" / "usage_core.mis",
        ROOT / "kernels" / "nano_tasks_101_200.mis",
        ROOT / "python" / "spark_pay" / "clarity_payment_funnel.py",
        ROOT / "boot" / "pool_registry.json",
    ]
    mono = discover_monorepo_root()
    mono_layout = []
    if mono:
        mono_layout = [
            mono / "moniversive" / "payments" / "MisSparkPayLinkRouting.mis",
            mono / "moniversive" / "payments" / "MisSparkUsageMetering.mis",
            mono / "moniversive" / "nanotasks" / "spark_pay_nano_101_200.mis",
            mono / "python" / "spark_pay" / "clarity_payment_funnel.py",
            mono / "CLRTY_SUBSTRATE" / "boot" / "spark_pay_link_pool_registry.json",
        ]
    local_ok = all(p.exists() for p in spark_layout) or (
        bool(mono_layout) and all(p.exists() for p in mono_layout)
    )
    return {
        "local_kernels_and_engines": local_ok,
        "cross_route": idx,
        "ready": local_ok and idx["status"] in ("fully_linked", "partial", "spark_standalone"),
    }


if __name__ == "__main__":
    print(json.dumps(verify_all_routes(), indent=2))
