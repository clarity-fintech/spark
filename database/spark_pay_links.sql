-- Spark Pay Links + Metering schema (CLRTY-1 cross-route)
-- Settlement: clrty-1 / chain 1202
-- Pool: 0xCLRTY1PoolCoreGenesis9982 → 0x91ba6194e3d48017f1fC002407ebF8796Ec72f8f

CREATE TABLE IF NOT EXISTS payment_links (
  id TEXT PRIMARY KEY,
  object TEXT NOT NULL DEFAULT 'payment_link',
  active INTEGER NOT NULL DEFAULT 1,
  currency TEXT NOT NULL DEFAULT 'usd',
  total TEXT NOT NULL,
  calculated_tax TEXT NOT NULL,
  private INTEGER NOT NULL DEFAULT 0,
  url TEXT NOT NULL,
  metadata_json TEXT NOT NULL,
  tracer TEXT NOT NULL,
  pool_route TEXT NOT NULL,
  rail TEXT NOT NULL DEFAULT 'spark_exchange',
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

CREATE INDEX IF NOT EXISTS idx_pay_links_pool ON payment_links(pool_route);
CREATE INDEX IF NOT EXISTS idx_settlements_link ON settlements(link_id);
CREATE INDEX IF NOT EXISTS idx_usage_customer ON usage_events(customer_id);
CREATE INDEX IF NOT EXISTS idx_metered_customer ON metered_invoices(customer_id);
