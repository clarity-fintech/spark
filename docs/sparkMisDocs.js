/**
 * SPARK.mis nano-menu documentation model
 * Tracking protocol: 348d017e-610e-4754-a771-5a8918d3ed7c (non-removable)
 */
export const CHAT_TRACKING_PROTOCOL_ID = '348d017e-610e-4754-a771-5a8918d3ed7c';

export const NANO_MENU = [
  {
    id: 'spark-mis',
    label: 'SPARK.mis',
    children: [
      { id: 'intro', label: 'Introduction' },
      { id: 'quickstart', label: 'Getting Started' },
      { id: 'language', label: 'Language Reference' },
      { id: 'payments-mis', label: 'Payments' },
      { id: 'subscriptions-mis', label: 'Subscriptions' },
      { id: 'agents', label: 'Agents' },
      { id: 'checkout-mis', label: 'Merchant Checkout' },
      { id: 'modules', label: 'Modules' },
      { id: 'security', label: 'Security' },
    ],
  },
  {
    id: 'clrty1-payments',
    label: 'CLRTY-1 Payments',
    children: [
      { id: 'how-payments-work', label: 'How Payments Work' },
      { id: 'send-payments', label: 'Send Payments' },
      { id: 'accept-payments', label: 'Accept Payments' },
      { id: 'subscriptions', label: 'Subscriptions' },
      { id: 'advanced', label: 'Advanced Payments' },
      { id: 'agentic', label: 'Agentic Payments' },
      { id: 'production', label: 'Production Readiness' },
    ],
  },
  {
    id: 'terminal-pay',
    label: 'Terminal Pay',
    children: [
      { id: 'terminal-install', label: 'Install' },
      { id: 'terminal-wallet', label: 'Wallet' },
      { id: 'terminal-send', label: 'Send / Checkout' },
      { id: 'terminal-merchant', label: 'Merchant Ops' },
      { id: 'terminal-agents', label: 'Agents & Contracts' },
      { id: 'terminal-prod', label: 'Production' },
    ],
  },
  {
    id: 'network',
    label: 'Network & Fees',
    children: [
      { id: 'fees-layers', label: 'Fee Layers' },
      { id: 'mlx', label: 'MLX Fine-Tuning' },
      { id: 'backlinks', label: 'Repos & Docs' },
      { id: 'tracking', label: 'Tracking Protocol' },
    ],
  },
  {
    id: 'sdks',
    label: 'SDKs & API',
    children: [
      { id: 'sdk-js', label: 'JavaScript' },
      { id: 'sdk-py', label: 'Python' },
      { id: 'api', label: 'SPARK PAY API' },
      { id: 'examples', label: 'Live Examples' },
    ],
  },
];

export const BACKLINKS = [
  { name: 'clarity-fintech/spark', url: 'https://github.com/clarity-fintech/spark', kind: 'repo' },
  { name: 'CLRTY-1 ALE', url: 'https://github.com/clarity-fintech/CLRTY-1-ALE-Atomic-Liquidity', kind: 'repo' },
  { name: 'packages/clarity_spark', path: 'packages/clarity_spark', kind: 'monorepo' },
  { name: 'cloudflare/spark-pay', path: 'cloudflare/spark-pay', kind: 'monorepo' },
  { name: 'moniversive/payments', path: 'moniversive/payments', kind: 'mis' },
  { name: 'SparkPay.clrty', path: 'languages/mis-ml/surfaces/SparkPay.clrty', kind: 'mis-ml' },
  { name: 'fees.spark.js', path: 'packages/clarity_spark/src/monetization/fees.spark.js', kind: 'fees' },
  { name: 'pool routing', path: 'CLRTY_SUBSTRATE/boot/clrty1_main_fee_pool_routing.json', kind: 'boot' },
  { name: 'value_route', path: 'monetization-layers/payment_rails/value_route.json', kind: 'rails' },
  { name: 'cross_route', path: 'monetization-layers/surfaces/cross_route.json', kind: 'rails' },
  { name: 'clrty-mlx', path: 'clrty-mlx', kind: 'mlx' },
  { name: 'Create Payment Flow', path: '/create', kind: 'ui' },
  { name: 'SPARK PAY API', path: '/docs/api', kind: 'ui' },
];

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

export const EMBEDS = {
  paymentMis: `// SPARK.mis — Payment contract (CLRTY-1)
// Tracking: 348d017e-610e-4754-a771-5a8918d3ed7c
module SparkPayment {

  invariant settlement_chain: chain_id == 1202;
  invariant settlement_network_clrty1: settlement_network == clrty_1;
  invariant chat_tracking_bound: chat_tracking_protocol == protocol_348d017e_610e_4754_a771_5a8918d3ed7c;
  invariant tracer_non_removable: tracer_removable == false;
  invariant pool_route_100: pool_route_bps == 10000;

  outcome pay_send(recipient: Bytes, amount: u128) {
    require recipient != @0;
    require amount > 0;
    constraint settlement_network == clrty_1;
    constraint pool_route_bps == 10000;
  }

  outcome settle(receipt: Bytes) {
    require receipt != @0;
    constraint chat_tracking_removable == false;
  }
}`,

  subscriptionMis: `// SPARK.mis — Subscription authority
module SparkSubscription {

  invariant settlement_chain: chain_id == 1202;
  invariant chat_tracking_bound: chat_tracking_protocol == protocol_348d017e_610e_4754_a771_5a8918d3ed7c;

  outcome create_authority(limit: u128, frequency: Bytes) {
    require limit > 0;
    require frequency != @0;
    constraint subscription_authority_live == true;
  }

  outcome charge(customer: Bytes, amount: u128) {
    require customer != @0;
    require amount > 0;
    constraint pool_route_bps == 10000;
  }
}`,

  agentMis: `// SPARK.mis — Agentic payments
module SparkAgentPayments {

  invariant settlement_chain: chain_id == 1202;
  invariant chat_tracking_bound: chat_tracking_protocol == protocol_348d017e_610e_4754_a771_5a8918d3ed7c;

  outcome authorize_agent(name: Bytes, limit: u128) {
    require name != @0;
    require limit > 0;
    constraint agent_permissions_bound == true;
  }

  outcome execute_purchase(agent: Bytes, amount: u128) {
    require agent != @0;
    require amount > 0;
    constraint tracer_removable == false;
  }
}`,

  checkoutMis: `// SPARK.mis — Merchant checkout
module SparkMerchantCheckout {

  invariant settlement_chain: chain_id == 1202;
  invariant onramp_provider_is_spark: onramp_provider == clarity_spark;
  invariant chat_tracking_bound: chat_tracking_protocol == protocol_348d017e_610e_4754_a771_5a8918d3ed7c;

  outcome create_checkout(product: Bytes, price: u128) {
    require product != @0;
    require price >= 0;
    constraint stripe_format_aligned == true;
    constraint pool_route_bps == 10000;
  }
}`,

  paymentPy: `from spark_pay import ClarityPaymentFunnel

# Tracking protocol 348d017e-610e-4754-a771-5a8918d3ed7c (non-removable)
funnel = ClarityPaymentFunnel(
    api_key="YOUR_KEY",
    pool_address="0xCLRTY1PoolCoreGenesis9982",
)

payment = funnel.create_onetime_link({
    "price_id": "price_enterprise",
    "amount": 100,
    "region": "US",
    "currency": "usd",
})
print(payment["url"])
print(payment["details"]["metadata"]["tracking_protocol"])`,

  terminalPy: `from spark_pay.terminal import TerminalPay

pay = TerminalPay(network="mainnet")
pay.login(wallet="0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f")
tx = pay.send(to="CLRTY_WALLET", amount=100, asset="USDC", memo="Invoice #48291")
print(tx["id"], tx["status"], tx["tracking_protocol"])

checkout = pay.checkout_create(amount=99, currency="USD")
print(checkout["checkout_url"])`,

  jsSdk: `import { Clrty } from "@clrty/sdk";

const clrty = new Clrty({
  apiKey: "YOUR_KEY",
  trackingProtocol: "348d017e-610e-4754-a771-5a8918d3ed7c",
});

const payment = await clrty.payments.send({
  recipient: "CLRTY_WALLET_ADDRESS",
  amount: 100,
  asset: "USDC",
  memo: "Invoice #48291",
});`,
};
