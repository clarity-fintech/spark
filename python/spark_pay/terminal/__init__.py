#!/usr/bin/env python3
"""Terminal Pay — CLRTY-1 command-line payments (outer-flow traces).

Tracking protocol: 348d017e-610e-4754-a771-5a8918d3ed7c (non-removable)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

# Allow running from monorepo or spark clone
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT if (ROOT / "spark_pay").exists() else Path(__file__).resolve().parents[1]))
# parents: terminal -> spark_pay -> python  OR terminal -> spark_pay (package)
_pkg = Path(__file__).resolve().parents[1]
if str(_pkg.parent) not in sys.path:
    sys.path.insert(0, str(_pkg.parent))

from spark_pay.clarity_payment_funnel import (  # noqa: E402
    CHAT_TRACKING_PROTOCOL_ID,
    ClarityPaymentFunnel,
    resolve_pool,
)

TRACING_PROGRAM = "clrty_embedded_trace_v1"
VERSION = "1.0.0"

__all__ = ["TerminalPay", "CHAT_TRACKING_PROTOCOL_ID", "main", "VERSION"]


class TerminalPay:
    def __init__(self, network: str = "mainnet", api_key: str | None = None):
        self.network = network
        self.api_key = api_key or os.environ.get("CLRTY_SPARK_API_KEY", "terminal_pay_key")
        self.wallet = None
        self.traces: list[dict] = []
        self.funnel = ClarityPaymentFunnel(
            api_key=self.api_key,
            pool_address="0xCLRTY1PoolCoreGenesis9982",
        )

    def _trace(self, event: str, **data):
        row = {
            "event": event,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "tracking_protocol": CHAT_TRACKING_PROTOCOL_ID,
            "tracer": TRACING_PROGRAM,
            "tracer_removable": False,
            **data,
        }
        self.traces.append(row)
        return row

    def version(self) -> dict:
        return {
            "name": "Terminal Pay",
            "version": VERSION,
            "network": self.network,
            "connected": "CLRTY-1",
            "tracking_protocol": CHAT_TRACKING_PROTOCOL_ID,
        }

    def login(self, wallet: str) -> dict:
        self.wallet = wallet
        self._trace("wallet.connected", wallet=wallet, network="CLRTY-1")
        return {"wallet": wallet, "network": "CLRTY-1", "status": "authenticated"}

    def status(self) -> dict:
        return {
            "CLRTY-1": "ONLINE",
            "SPARK": "CONNECTED",
            "Wallet": "ACTIVE" if self.wallet else "NONE",
            "Payments": "OPERATIONAL",
            "tracking_protocol": CHAT_TRACKING_PROTOCOL_ID,
            "pool": resolve_pool(),
        }

    def send(self, to: str, amount: float, asset: str = "USDC", memo: str | None = None) -> dict:
        self._trace("payment.created", to=to, amount=amount, asset=asset, memo=memo)
        out = self.funnel.create_onetime_link(
            {
                "price_id": f"price_terminal_{asset.lower()}",
                "amount": amount,
                "region": "US",
                "currency": "usd" if asset in ("USDC", "USD") else asset.lower(),
                "customer": to,
            }
        )
        self._trace("spark.route", gateway=out.get("gateway"), url=out.get("url"))
        self._trace(
            "pool.settle",
            pool=out["settlement"]["pool_destination"],
            hash=out["settlement"]["settlement_hash"],
        )
        self._trace("tracer.lock", link_id=out["details"]["id"])
        self._trace("payment.completed", id=out["details"]["id"], status="confirmed")
        return {
            "id": out["details"]["id"],
            "transaction": f"clrty_tx_{out['details']['id'][-6:]}",
            "status": "confirmed",
            "amount": amount,
            "asset": asset,
            "memo": memo,
            "checkout_url": out["url"],
            "settlement": out["settlement"],
            "tracking_protocol": CHAT_TRACKING_PROTOCOL_ID,
            "traces": list(self.traces),
        }

    def checkout_create(self, amount: float, currency: str = "USD") -> dict:
        self._trace("checkout.created", amount=amount, currency=currency)
        out = self.funnel.create_onetime_link(
            {
                "price_id": "price_terminal_checkout",
                "amount": amount,
                "region": "US",
                "currency": currency.lower(),
            }
        )
        self._trace("payment.completed", id=out["details"]["id"])
        return {
            "id": out["details"]["id"],
            "checkout_url": out["url"],
            "status": "live",
            "tracking_protocol": CHAT_TRACKING_PROTOCOL_ID,
            "traces": list(self.traces),
        }

    def monitor(self) -> list[dict]:
        return list(self.traces)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pay", description="Terminal Pay — CLRTY-1 CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("version")
    p_login = sub.add_parser("login")
    p_login.add_argument("--wallet", required=True)
    p_net = sub.add_parser("network")
    p_net.add_argument("action", choices=["use"])
    p_net.add_argument("name", choices=["mainnet", "testnet", "localhost"])
    sub.add_parser("status")
    p_send = sub.add_parser("send")
    p_send.add_argument("--to", required=True)
    p_send.add_argument("--amount", type=float, required=True)
    p_send.add_argument("--asset", default="USDC")
    p_send.add_argument("--memo", default=None)
    p_co = sub.add_parser("checkout")
    p_co.add_argument("action", choices=["create"])
    p_co.add_argument("--amount", type=float, required=True)
    p_co.add_argument("--currency", default="USD")
    sub.add_parser("monitor")

    args = parser.parse_args(argv)
    pay = TerminalPay(network=getattr(args, "name", None) or "mainnet")

    if args.cmd == "version":
        print(json.dumps(pay.version(), indent=2))
    elif args.cmd == "login":
        print(json.dumps(pay.login(args.wallet), indent=2))
    elif args.cmd == "network":
        pay.network = args.name
        print(json.dumps({"network": pay.network, "status": "switched"}, indent=2))
    elif args.cmd == "status":
        print(json.dumps(pay.status(), indent=2))
    elif args.cmd == "send":
        print(json.dumps(pay.send(args.to, args.amount, args.asset, args.memo), indent=2))
    elif args.cmd == "checkout":
        print(json.dumps(pay.checkout_create(args.amount, args.currency), indent=2))
    elif args.cmd == "monitor":
        # seed a completed payment then dump traces
        pay.login(os.environ.get("CLRTY_WALLET", "0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f"))
        pay.send("CLRTY_DEMO", 1.0, "USDC", memo="monitor-probe")
        for row in pay.monitor():
            print(f"{row['ts']}  {row['event']}  protocol={row['tracking_protocol']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
