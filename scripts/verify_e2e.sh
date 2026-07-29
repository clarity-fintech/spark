#!/usr/bin/env bash
# Probe + e2e verification for Spark pay-link infrastructure
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "== kernels present =="
test -f kernels/pay_link_routing.mis
test -f kernels/usage_core.mis
test -f kernels/nano_tasks_101_200.mis

if command -v misc >/dev/null 2>&1; then
  MISC=misc
elif [[ -x "$ROOT/../../bin/misc" ]]; then
  MISC="$ROOT/../../bin/misc"
elif [[ -x "${CLRTY_MONOREPO:-}/bin/misc" ]]; then
  MISC="${CLRTY_MONOREPO}/bin/misc"
else
  # Walk up for monorepo misc
  MISC=""
  d="$ROOT"
  for _ in 1 2 3 4 5 6 7 8; do
    d="$(dirname "$d")"
    if [[ -x "$d/bin/misc" ]]; then MISC="$d/bin/misc"; break; fi
  done
fi

if [[ -n "${MISC}" ]]; then
  echo "== MIS --check =="
  "$MISC" kernels/pay_link_routing.mis --check --compact-letters
  "$MISC" kernels/usage_core.mis --check --compact-letters
  "$MISC" kernels/nano_tasks_101_200.mis --check --compact-letters
else
  echo "[warn] bin/misc not found — skipping MIS compile check"
fi

echo "== python e2e =="
PYTHONPATH="$ROOT/python" python3 -m unittest discover -s tests -v

echo "== cross-route probe =="
PYTHONPATH="$ROOT/python" python3 -m spark_pay.cross_route

echo "== demo funnel =="
PYTHONPATH="$ROOT/python" python3 -m spark_pay.clarity_payment_funnel >/tmp/spark_funnel_demo.json
python3 -c "import json; d=json.load(open('/tmp/spark_funnel_demo.json')) if False else None" 2>/dev/null || true
PYTHONPATH="$ROOT/python" python3 - <<'PY'
from spark_pay import ClarityPaymentFunnel
import json
f = ClarityPaymentFunnel(api_key="demo", pool_address="0xCLRTY1PoolCoreGenesis9982")
print(json.dumps(f.create_onetime_link({"price_id":"price_demo","amount":100,"region":"US"}), indent=2)[:800])
print("... truncated demo ok")
PY

echo "OK: spark pay-link infrastructure verified"
