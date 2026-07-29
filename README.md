# Clarity Spark — Payment Links & CLRTY-1 Settlement

Stripe-format payment links, subscriptions, private single-use links, and
pay-per-usage metering — built on **`.mis` kernels** with optional **`.py`**
orchestration — routing all cleared value into the CLRTY-1 main liquidity pool
via Spark exchange rails.

**Repo:** [clarity-fintech/spark](https://github.com/clarity-fintech/spark)

## Tracking protocol

**THIS CHAT'S TRACKING PROTOCOL:** `348d017e-610e-4754-a771-5a8918d3ed7c`

Embedded non-removably in merchant Create Payment Flow, SPARK PAY API docs, and Python/MIS payloads.

- Merchant UI: `cloudflare/spark-pay/merchant` → `/create`, `/docs/api`
- Spec docs: [`docs/CREATE_PAYMENT_FLOW.md`](docs/CREATE_PAYMENT_FLOW.md) · [`docs/SPARK_PAY_API.md`](docs/SPARK_PAY_API.md)
- Boot: [`boot/chat_tracking_protocol.json`](boot/chat_tracking_protocol.json)

## Architecture

```
Funnel Creation (.mis / .py)
        │
        ▼
Stripe-Style API Layer  (subscriptions · one-time · private · metered)
        │
        ▼
Spark Exchange + Tax + Embedded Tracing
        │
        ▼
CLRTY-1 Settlement → Main Pool (100%)
```

| Surface | Path |
|---------|------|
| Pay-link kernel | `kernels/pay_link_routing.mis` |
| Usage metering kernel | `kernels/usage_core.mis` |
| Nano-tasks 101–200 | `kernels/nano_tasks_101_200.mis` + `boot/nano_tasks_101_200.json` |
| Funnel engine | `python/spark_pay/clarity_payment_funnel.py` |
| Usage engine | `python/spark_pay/spark_usage.py` |
| Cross-route | `python/spark_pay/cross_route.py` |
| Pool registry | `boot/pool_registry.json` |
| Rails | `rails/value_route.json` |
| Database | `database/spark_pay_links.sql` |

## Pool

| Label | Address |
|-------|---------|
| Genesis | `0xCLRTY1PoolCoreGenesis9982` |
| Safe treasury | `0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f` |
| Chain | CLRTY-1 / `1202` |
| Route | **100%** to main pool (`share_bps: 10000`) |

## Quick start

```bash
# Verify kernels + e2e
bash scripts/verify_e2e.sh

# Create links
PYTHONPATH=python python3 - <<'PY'
from spark_pay import ClarityPaymentFunnel
f = ClarityPaymentFunnel(api_key="live_key", pool_address="0xCLRTY1PoolCoreGenesis9982")
print(f.create_onetime_link({"price_id": "price_x", "amount": 100, "region": "US"}))
print(f.create_subscription_link({"price_id": "price_s", "amount": 49, "interval": "month"}))
print(f.create_private_link({"price_id": "price_p", "amount": 200, "ttl_seconds": 3600}))
PY

# Metered invoice
PYTHONPATH=python python3 -m spark_pay.spark_usage
```

## MIS compile

```bash
# From CLRTY monorepo (bin/misc)
bin/misc kernels/pay_link_routing.mis --check --compact-letters
bin/misc kernels/usage_core.mis --check --compact-letters
bin/misc kernels/nano_tasks_101_200.mis --check --compact-letters
```

## Payment types

- **One-time** — Stripe `payment_link` → Spark rail → pool
- **Subscription** — recurring interval + dunning hooks (nano 151–175)
- **Private** — single-use, TTL, non-removable HMAC tracer (nano 176–200)
- **Metered** — usage aggregation → Stripe invoice → streaming settle

Tracing program `clrty_embedded_trace_v1` is embedded in every payload
(`tracer_removable: false`).

## Cross-route (CLRTY monorepo)

When cloned beside / inside the CLRTY monorepo, `cross_route.py` links:

- `monetization-layers/payment_rails/value_route.json`
- `CLRTY_SUBSTRATE/boot/clrty1_main_fee_pool_routing.json`
- `moniversive/payments/MisSparkPayLinkRouting.mis`
- `packages/clarity_spark` + `cloudflare/spark-pay`
- `clrty-1/database`

## License

Proprietary — Clarity Fintech.

## SPARK.mis Docs (nano menu)

Merchant page: `/docs/spark.mis` · Terminal Pay · CLRTY-1 Payments · fee layers · MLX backlinks

```bash
# Terminal Pay — completed payment + traces
PYTHONPATH=python python3 -m spark_pay.terminal send --to CLRTY_DEMO --amount 25 --asset USDC
PYTHONPATH=python python3 -m unittest tests.test_terminal_pay_e2e -v
```

Modules: `kernels/modules/*.mis` · Docs: `docs/SPARK_MIS.md`

## Live SPARK.mis nano-menu (Tailwind + React)

- Page: https://exchange.clarity-fintech.com/merchant/docs/spark.mis
- Registry: `boot/spark_mis_nano_docs_live.json` (13 pages · 44 section anchors)
- Protocol: `348d017e-610e-4754-a771-5a8918d3ed7c` (locked)

