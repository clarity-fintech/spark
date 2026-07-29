# Create Payment Flow

Merchant-facing Stripe Checkout–inspired builder for **SPARK (PAY)**.

**THIS CHAT'S TRACKING PROTOCOL:** `348d017e-610e-4754-a771-5a8918d3ed7c` (non-removable)

Live UI: Spark Merchant → `/create` · Success → `/create/success` · Analytics → link analytics

---

## Accept payments in seconds

Create a payment experience customers can use anywhere.

Generate payment links, checkout pages, invoices, and embedded payment flows powered by SPARK (PAY).

No complex setup. No custom infrastructure required. Just create, share, and receive payments.

---

## New Payment — What are you creating?

| Experience | Use for | CTA |
|------------|---------|-----|
| **Payment Link** | Direct sales, invoices, social commerce, customer requests, online payments | Create Payment Link |
| **Checkout Page** | Product details, pricing, methods, customer info, settlement prefs | Create Checkout |
| **Subscription** | Billing frequency, renewals, methods, customer access | Create Subscription |
| **Invoice** | Customer details, itemized products, terms, automatic reminders | Create Invoice |

---

## Wizard steps

1. **Experience** — choose link / checkout / subscription / invoice  
2. **Product** — name, description, price, currency, payment type  
3. **Methods** — Card · Bank · Digital Assets · Wallet · SPARK Network  
4. **Routing** — Recommended Optimization · Merchant Controlled · Custom Rules  
5. **Settlement** — wallet, asset (USD / USDC / CLRTY / Multi-Asset), frequency  
6. **Brand** — logo, primary color, payment message  
7. **Advanced** — webhooks, API tracking, metadata, customer records  
8. **Review** → **Create Payment**

Every create embeds:

```http
X-CLRTY-Tracking-Protocol: 348d017e-610e-4754-a771-5a8918d3ed7c
X-CLRTY-Tracer: clrty_embedded_trace_v1
X-CLRTY-Tracer-Removable: false
```

---

## Payment Created Successfully

Share link shape:

```
https://pay.clarity-fintech.com/buy/{plink_id}
https://pay.clarity.network/{short}
```

Actions: Copy Link · View Checkout · Create Another Payment · Open analytics

Analytics tracks: attempts, successful transactions, conversion rate, settlement status, customer activity.

---

## Implementation map

| Surface | Path |
|---------|------|
| Merchant wizard | `cloudflare/spark-pay/merchant/src/pages/CreateFlow.jsx` |
| Success | `…/LinkSuccess.jsx` |
| Protocol util | `…/utils/trackingProtocol.js` |
| Create API | `…/utils/sparkMerchantApi.js` → `POST /v1/spark/links` |
| Kernel | `kernels/pay_link_routing.mis` |
| Python funnel | `python/spark_pay/clarity_payment_funnel.py` |
| Boot | `boot/chat_tracking_protocol.json` |
