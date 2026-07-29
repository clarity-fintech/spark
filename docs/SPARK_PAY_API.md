# SPARK PAY API

Developer-facing Stripe / Solana–inspired API documentation.

**THIS CHAT'S TRACKING PROTOCOL:** `348d017e-610e-4754-a771-5a8918d3ed7c` (non-removable)

Merchant UI: `/docs/api` · `/developer/docs`  
Base: `https://api.clarity-fintech.com`

---

## Programmable payments for the next generation of commerce

Build payment experiences using CLARITY infrastructure.

SPARK PAY provides APIs for:

- payments
- settlements
- wallets
- transactions
- subscriptions
- merchant operations

---

## Getting Started

```bash
curl https://api.clarity-fintech.com/v1/spark/payments \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "X-CLRTY-Tracking-Protocol: 348d017e-610e-4754-a771-5a8918d3ed7c" \
  -H "X-CLRTY-Tracer: clrty_embedded_trace_v1" \
  -H "X-CLRTY-Tracer-Removable: false"
```

---

## Authentication

```http
Authorization: Bearer {API_KEY}
X-CLRTY-Tracking-Protocol: 348d017e-610e-4754-a771-5a8918d3ed7c
X-CLRTY-Tracer: clrty_embedded_trace_v1
X-CLRTY-Tracer-Removable: false
```

---

## Create Payment

```http
POST /v1/payments
POST /v1/spark/links
```

### Request

```json
{
  "amount": 100,
  "currency": "USD",
  "description": "Premium Subscription",
  "payment_methods": ["card", "usdc", "wallet"],
  "settlement_asset": "USDC",
  "metadata": {
    "tracking_protocol": "348d017e-610e-4754-a771-5a8918d3ed7c",
    "tracing_program": "clrty_embedded_trace_v1",
    "tracer_removable": false
  }
}
```

### Response

```json
{
  "id": "pay_82jd92",
  "status": "pending",
  "checkout_url": "https://pay.clarity-fintech.com/checkout",
  "tracking_protocol": "348d017e-610e-4754-a771-5a8918d3ed7c"
}
```

---

## Payment Status

```http
GET /v1/payments/{payment_id}
```

```json
{
  "id": "pay_82jd92",
  "status": "completed",
  "amount": 100,
  "settlement": "USDC",
  "tracking_protocol": "348d017e-610e-4754-a771-5a8918d3ed7c"
}
```

---

## Wallet Infrastructure

```http
POST /v1/wallets/connect
```

```json
{
  "wallet_address": "0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f",
  "network": "CLRTY-1",
  "tracking_protocol": "348d017e-610e-4754-a771-5a8918d3ed7c"
}
```

---

## Settlement API

```http
POST /v1/settlements
```

```json
{
  "frequency": "instant",
  "asset": "USDC",
  "destination": "wallet",
  "pool_route": "0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f",
  "tracking_protocol": "348d017e-610e-4754-a771-5a8918d3ed7c"
}
```

---

## SPARK Routing Engine

```json
{
  "routing": "optimized",
  "priority": "speed",
  "tracking_protocol": "348d017e-610e-4754-a771-5a8918d3ed7c"
}
```

Analyzes: liquidity pathways · network conditions · settlement requirements · merchant preferences.

---

## Webhooks

Events:

- `payment.created`
- `payment.completed`
- `payment.failed`
- `settlement.completed`
- `refund.created`

```json
{
  "type": "payment.completed",
  "data": {
    "id": "pay_82jd92",
    "tracking_protocol": "348d017e-610e-4754-a771-5a8918d3ed7c"
  }
}
```

---

## SDKs

### JavaScript

```bash
npm install @sparkpay/sdk
```

```javascript
import Spark from "@sparkpay/sdk";

const spark = new Spark({
  apiKey: "YOUR_KEY",
  trackingProtocol: "348d017e-610e-4754-a771-5a8918d3ed7c"
});

await spark.payment.create({
  amount: 100,
  currency: "USD"
});
```

### Python

```bash
pip install sparkpay
```

```python
from sparkpay import Spark

client = Spark(
    api_key="YOUR_KEY",
    tracking_protocol="348d017e-610e-4754-a771-5a8918d3ed7c"
)

client.payments.create(
    amount=100,
    currency="USD"
)
```

Or use this repo's funnel:

```python
from spark_pay import ClarityPaymentFunnel
f = ClarityPaymentFunnel(api_key="YOUR_KEY", pool_address="0xCLRTY1PoolCoreGenesis9982")
f.create_onetime_link({"price_id": "price_x", "amount": 100, "region": "US"})
```

---

## Developer Tools

- API Explorer
- Sandbox Environment
- Webhook Simulator
- Full documentation

Merchant routes: `/docs/api` · `/developer` · `/webhooks` · `/create`

---

## Enterprise

- custom payment routing
- dedicated settlement infrastructure
- enterprise APIs
- private execution environments
- institutional payment flows

Payments are programmable financial operations. Build on CLARITY.
