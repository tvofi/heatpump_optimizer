#!/usr/bin/env bash
# Null control for R11-D12-card-buffer-label: renders the setup page of every
# row of tests/card.mjs's buffer matrix under the card at BASE and at HEAD and
# prints one sha256 prefix of the rendered page text per row. Store rows must
# read identical; non-store rows must differ (the control that the hash sees
# the change at all).
# Usage, from a checkout root at HEAD with tests/plan_view.py already run:
#   bash null_control.sh <base-sha> <plandata.json>
set -euo pipefail
base=$1; plan=$2; out=$(mktemp -d)
card=custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
start=$(grep -n '^// --- Scenario 1:' tests/card.mjs | cut -d: -f1)
scen=$(grep -n '^// --- Scenario: a buffer that is not a store' tests/card.mjs | cut -d: -f1)
end=$(awk -v s="$scen" 'NR>s && /^\/\/ --- Scenario/{print NR; exit}' tests/card.mjs)
{ head -n $((start-1)) tests/card.mjs
  sed -n "${scen},$((end-1))p" tests/card.mjs \
  | sed -e 's#^    const bad = Object.keys(want)#    console.log("ROW " + JSON.stringify(r) + " " + crypto.createHash("sha256").update(page).digest("hex").slice(0, 16));\n&#'
} > tests/zz_null_control_probe.mjs
trap 'rm -f tests/zz_null_control_probe.mjs; git checkout -q -- "$card"' EXIT
node tests/zz_null_control_probe.mjs "$plan" | grep '^ROW' > "$out/head.txt"
git show "$base:$card" > "$card"
node tests/zz_null_control_probe.mjs "$plan" | grep '^ROW' > "$out/base.txt"
echo "rows: $(wc -l < "$out/head.txt") head, $(wc -l < "$out/base.txt") base"
if diff <(grep '"store":true' "$out/base.txt") <(grep '"store":true' "$out/head.txt") >/dev/null; then
  echo "store rows: IDENTICAL ($(grep -c '"store":true' "$out/head.txt"))"
else echo "store rows: DIFFER"; fi
echo "non-store rows differing: $(diff <(grep '"store":false' "$out/base.txt") <(grep '"store":false' "$out/head.txt") | grep -c '^<' || true) of $(grep -c '"store":false' "$out/head.txt")"
