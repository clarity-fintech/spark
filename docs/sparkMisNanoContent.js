/**
 * SPARK.mis GitBook/Pyth-style nano-menu — full live data registry
 * Protocol: 348d017e-610e-4754-a771-5a8918d3ed7c (non-removable)
 * Page: /docs/spark.mis (full-bleed Tailwind React)
 */
export const PROTOCOL = '348d017e-610e-4754-a771-5a8918d3ed7c';
export const TRACER = 'clrty_embedded_trace_v1';
export const POOL = '0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f';
export const POOL_LABEL = '0xCLRTY1PoolCoreGenesis9982';
export const CHAIN_ID = 1202;

export const LIVE = {
  merchant: 'https://exchange.clarity-fintech.com/merchant',
  sparkHost: 'https://spark.clarity-fintech.com',
  pay: 'https://pay.clarity-fintech.com',
  share: 'https://pay.clarity.network',
  api: 'https://api.clarity-fintech.com',
  github: 'https://github.com/clarity-fintech/spark',
};

export const NANO_MENU = [
  {
    id: 'spark-mis',
    label: 'SPARK.mis',
    items: [
      { id: 'intro', label: 'Introduction' },
      { id: 'quickstart', label: 'Getting Started' },
      { id: 'language', label: 'Language Reference' },
      { id: 'payments-mis', label: 'Payments' },
      { id: 'conditional', label: 'Conditional & Time' },
      { id: 'subscriptions-mis', label: 'Subscriptions' },
      { id: 'agents', label: 'Agents' },
      { id: 'checkout-mis', label: 'Merchant Checkout' },
      { id: 'routing-mis', label: 'Routing & Engine' },
      { id: 'events', label: 'Events & Webhooks' },
      { id: 'security', label: 'Security' },
      { id: 'modules', label: 'Modules' },
      { id: 'testing', label: 'Testing & Deploy' },
    ],
  },
  {
    id: 'clrty1',
    label: 'CLRTY-1 Payments',
    items: [
      { id: 'how-payments-work', label: 'How Payments Work' },
      { id: 'interacting', label: 'Interacting with CLRTY-1' },
      { id: 'send-payments', label: 'Send Payments' },
      { id: 'processing', label: 'Payment Processing' },
      { id: 'accept-payments', label: 'Accept Payments' },
      { id: 'subscriptions', label: 'Subscriptions' },
      { id: 'pay-sh', label: 'With Pay.sh' },
      { id: 'advanced', label: 'Advanced Payments' },
      { id: 'agentic', label: 'Agentic Payments' },
      { id: 'devtools', label: 'Developer Tools' },
      { id: 'production', label: 'Production Readiness' },
    ],
  },
  {
    id: 'terminal',
    label: 'Terminal Pay',
    items: [
      { id: 'terminal-intro', label: 'Overview' },
      { id: 'terminal-install', label: 'Install' },
      { id: 'terminal-connect', label: 'Connect & Networks' },
      { id: 'terminal-wallet', label: 'Wallet Management' },
      { id: 'terminal-send', label: 'Send & Checkout' },
      { id: 'terminal-routing', label: 'SPARK Routing' },
      { id: 'terminal-merchant', label: 'Merchant Ops' },
      { id: 'terminal-subs', label: 'Subscriptions' },
      { id: 'terminal-agents', label: 'Agents & Contracts' },
      { id: 'terminal-webhooks', label: 'Webhooks & Enterprise' },
      { id: 'terminal-prod', label: 'Production Commands' },
    ],
  },
  {
    id: 'network',
    label: 'Network & Fees',
    items: [
      { id: 'fees-layers', label: 'Fee Layers' },
      { id: 'mlx', label: 'MLX Fine-Tuning' },
      { id: 'backlinks', label: 'Repos & Docs' },
      { id: 'tracking', label: 'Tracking Protocol' },
      { id: 'live-links', label: 'Live Pages' },
    ],
  },
  {
    id: 'sdks',
    label: 'SDKs & Live',
    items: [
      { id: 'sdk-js', label: 'JavaScript' },
      { id: 'sdk-py', label: 'Python' },
      { id: 'api', label: 'SPARK PAY API' },
      { id: 'examples', label: 'Live Payment Probe' },
    ],
  },
];

/** Absolute live URLs for every core page + every nano-menu section anchor */
export const LIVE_PAGES = [
  { label: 'Create Payment Flow', path: '/create', url: `${LIVE.merchant}/create` },
  { label: 'Payment Success', path: '/create/success', url: `${LIVE.merchant}/create/success` },
  { label: 'SPARK.mis Docs', path: '/docs/spark.mis', url: `${LIVE.merchant}/docs/spark.mis` },
  { label: 'SPARK.mis (alias)', path: '/docs/spark-mis', url: `${LIVE.merchant}/docs/spark-mis` },
  { label: 'CLRTY-1 Payments', path: '/docs/payments', url: `${LIVE.merchant}/docs/payments` },
  { label: 'Terminal Pay', path: '/docs/terminal-pay', url: `${LIVE.merchant}/docs/terminal-pay` },
  { label: 'SPARK PAY API', path: '/docs/api', url: `${LIVE.merchant}/docs/api` },
  { label: 'Developer Hub', path: '/developer', url: `${LIVE.merchant}/developer` },
  { label: 'Developer Docs', path: '/developer/docs', url: `${LIVE.merchant}/developer/docs` },
  { label: 'Payment Links', path: '/links', url: `${LIVE.merchant}/links` },
  { label: 'Webhooks', path: '/webhooks', url: `${LIVE.merchant}/webhooks` },
  { label: 'Payment Rails', path: '/rails', url: `${LIVE.merchant}/rails` },
  { label: 'Overview', path: '/', url: `${LIVE.merchant}/` },
];

export const SECTION_ANCHORS = NANO_MENU.flatMap((g) =>
  g.items.map((item) => ({
    group: g.label,
    id: item.id,
    label: item.label,
    url: `${LIVE.merchant}/docs/spark.mis#${item.id}`,
  })),
);

export const FEE_LAYERS = [
  { layer: 'spark.checkout', bps: 100, sink: 'treasury:clrty-1' },
  { layer: 'spark.platform_fee', bps: 100, sink: 'treasury:clrty-1' },
  { layer: 'spark.url_execution', bps: 100, sink: 'treasury:clrty-1' },
  { layer: 'payflow.subscription', bps: 50, sink: 'treasury:clrty-1' },
  { layer: 'payflow.api_payments', bps: 50, sink: 'treasury:clrty-1' },
  { layer: 'payflow.instant_settle', bps: 75, sink: 'treasury:clrty-1' },
  { layer: 'payflow.p2p_escrow', bps: 100, sink: 'treasury:clrty-1' },
  { layer: 'payflow.stablecoin', bps: 10, sink: 'treasury:clrty-1' },
];

export const BACKLINKS = [
  { name: 'clarity-fintech/spark', href: 'https://github.com/clarity-fintech/spark', kind: 'repo' },
  { name: 'CLRTY-1 ALE', href: 'https://github.com/clarity-fintech/CLRTY-1-ALE-Atomic-Liquidity', kind: 'repo' },
  { name: 'CREATE_PAYMENT_FLOW.md', href: 'https://github.com/clarity-fintech/spark/blob/main/docs/CREATE_PAYMENT_FLOW.md', kind: 'docs' },
  { name: 'SPARK_PAY_API.md', href: 'https://github.com/clarity-fintech/spark/blob/main/docs/SPARK_PAY_API.md', kind: 'docs' },
  { name: 'SPARK_MIS.md', href: 'https://github.com/clarity-fintech/spark/blob/main/docs/SPARK_MIS.md', kind: 'docs' },
  { name: 'pay_link_routing.mis', href: 'https://github.com/clarity-fintech/spark/blob/main/kernels/pay_link_routing.mis', kind: 'mis' },
  { name: 'kernels/modules', href: 'https://github.com/clarity-fintech/spark/tree/main/kernels/modules', kind: 'mis' },
  { name: 'Create Payment', href: '/create', kind: 'ui', local: true },
  { name: 'SPARK PAY API', href: '/docs/api', kind: 'ui', local: true },
  { name: 'packages/clarity_spark', path: 'packages/clarity_spark', kind: 'monorepo' },
  { name: 'cloudflare/spark-pay', path: 'cloudflare/spark-pay', kind: 'monorepo' },
  { name: 'SparkPay.clrty', path: 'languages/mis-ml/surfaces/SparkPay.clrty', kind: 'mis-ml' },
  { name: 'fees.spark.js', path: 'packages/clarity_spark/src/monetization/fees.spark.js', kind: 'fees' },
  { name: 'pool routing', path: 'CLRTY_SUBSTRATE/boot/clrty1_main_fee_pool_routing.json', kind: 'boot' },
  { name: 'value_route', path: 'monetization-layers/payment_rails/value_route.json', kind: 'rails' },
  { name: 'cross_route', path: 'monetization-layers/surfaces/cross_route.json', kind: 'rails' },
  { name: 'clrty-mlx', path: 'clrty-mlx', kind: 'mlx' },
];

export const CODE = {
  firstMis: `contract Payment {
    asset USDC;

    payment send(
        address recipient,
        amount value
    ) {
        transfer(
            asset,
            recipient,
            value
        );
    }
}`,
  paymentMisKernel: `// SPARK.mis — payments.mis (CLRTY-1)
// Tracking: ${PROTOCOL}
module SparkMisPayments {
  invariant settlement_chain: chain_id == 1202;
  invariant chat_tracking_bound: chat_tracking_protocol == protocol_348d017e_610e_4754_a771_5a8918d3ed7c;
  invariant tracer_non_removable: tracer_removable == false;
  invariant pool_route_100: pool_route_bps == 10000;

  outcome pay_send(recipient: Bytes, amount: u128) {
    require recipient != @0;
    require amount > 0;
    constraint pool_route_bps == 10000;
  }
}`,
  subscriptionMis: `subscription Premium {
    price 99 USDC;
    period monthly;
    merchant CLRTY_ADDRESS;
}

authority {
    customer approves;
    merchant charges;
    limit 500 USDC;
}`,
  agentMis: `agent PaymentAgent {
    permission {
        purchase;
        subscribe;
        settle;
    }
    limit 5000 USDC;
}`,
  checkoutMis: `checkout {
    product "Enterprise Plan";
    price 499 USD;
    methods [ USDC, CARD, CLRTY ];
    settlement SPARK;
}`,
  conditionalMis: `payment {
    if (order.completed == true) {
        release payment;
    }
}

schedule monthly {
    pay merchant;
    amount 49 USDC;
}`,
  routeMis: `route {
    optimize:
        speed;
        liquidity;
        cost;
}`,
  delegateMis: `delegate {
    agent CommerceAI;
    limit 1000 USDC;
    expires 30 days;
}`,
  jsSend: `import { Clrty } from "@clrty/sdk";

const clrty = new Clrty({
  apiKey: "YOUR_KEY",
  trackingProtocol: "${PROTOCOL}",
});

const payment = await clrty.payments.send({
  recipient: "CLRTY_WALLET_ADDRESS",
  amount: 100,
  asset: "USDC",
});`,
  jsMemo: `await clrty.payments.send({
  recipient: "wallet_address",
  amount: 250,
  asset: "USDC",
  memo: "Invoice #48291",
});`,
  jsResponse: `{
  "transaction": "clrty_tx_82jd92",
  "status": "confirmed",
  "amount": 100,
  "asset": "USDC",
  "tracking_protocol": "${PROTOCOL}"
}`,
  jsVerify: `const verified = await clrty.wallet.verify({
  address: "CLRTY_ADDRESS",
});
// { "valid": true, "network": "CLRTY-1" }`,
  jsSub: `await spark.subscription.createAuthority({
  asset: "USDC",
  limit: 50,
  frequency: "monthly",
});

await spark.subscription.createPlan({
  name: "Enterprise Pro",
  price: 499,
  interval: "monthly",
});`,
  pyFunnel: `from spark_pay import ClarityPaymentFunnel

funnel = ClarityPaymentFunnel(
    api_key="YOUR_KEY",
    pool_address="${POOL_LABEL}",
)

payment = funnel.create_onetime_link({
    "price_id": "price_enterprise",
    "amount": 100,
    "region": "US",
})
print(payment["url"])
print(payment["details"]["metadata"]["tracking_protocol"])
# ${PROTOCOL}`,
  terminalPy: `from spark_pay.terminal import TerminalPay

pay = TerminalPay(network="mainnet")
pay.login(wallet="${POOL}")
tx = pay.send(to="CLRTY_WALLET", amount=100, asset="USDC", memo="Invoice #48291")
# traces: payment.created → spark.route → pool.settle → tracer.lock → payment.completed
print(tx["status"], tx["tracking_protocol"])`,
  paySh: `pay.sh send \\
  --to CLRTY_ADDRESS \\
  --amount 100 \\
  --asset USDC

pay.sh checkout create --amount 250 --currency USD
pay.sh payments status PAYMENT_ID`,
  terminalInstall: `npm install -g @clrty/terminal-pay
# or: brew install clrty-terminal-pay

pay --version
# Terminal Pay v1.0.0
# Connected to CLRTY-1`,
  terminalSend: `pay send \\
  --to CLRTY_ADDRESS \\
  --amount 100 \\
  --asset USDC \\
  --memo "Invoice-49291"

pay checkout create --amount 99 --currency USD
# Checkout: ${LIVE.pay}/buy/{plink_id}`,
  agentJson: `{
  "agent": "commerce_agent",
  "limit": 500,
  "asset": "USDC",
  "permissions": ["purchase", "subscribe"],
  "tracking_protocol": "${PROTOCOL}"
}`,
};
