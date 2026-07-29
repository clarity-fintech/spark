# SPARK PAY API

Developer-facing Stripe/Solana-inspired API documentation.

**Tracking protocol:** `348d017e-610e-4754-a771-5a8918d3ed7c`

Base: `https://api.clarity-fintech.com/v1/spark`

Merchant UI docs: `/docs/api`

```http
Authorization: Bearer {API_KEY}
X-CLRTY-Tracking-Protocol: 348d017e-610e-4754-a771-5a8918d3ed7c
X-CLRTY-Tracer: clrty_embedded_trace_v1
X-CLRTY-Tracer-Removable: false
```

Endpoints: `POST /v1/payments`, `GET /v1/payments/{id}`, `POST /v1/wallets/connect`, `POST /v1/settlements`, webhooks.
