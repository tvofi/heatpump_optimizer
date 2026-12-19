#!/usr/bin/env bash
# Counts README.md/docs/*.md sentences saying the (monthly) saving does NOT subtract
# firewood's cost, while the code subtracts it (ledger.py: saved = baseline - actual - fuel_sek;
# wood_fuel.saving_wood_cost returns "estimated" when priced). Usage: wood_cost.sh ROOT
set -eu; R=$1
code=$(cat "$R/custom_components/heatpump_optimizer/ledger.py" "$R/custom_components/heatpump_optimizer/optimizer.py" | grep -cE "saved = round\(baseline_sek - actual_sek - fuel_sek|savings = baseline_cost - predicted_cost - deferred_cost - sum\(fuel_cost" || true)
echo "code_subtracts_fuel=$code"
hits=$(cd "$R" && grep -nE "does not deduct what the firewood cost|not firewood's cost|firewood's cost does not" README.md docs/*.md || true)
[ -n "$hits" ] && echo "$hits" | cut -c1-160
n=0; [ "$code" -ge 1 ] && n=$(printf '%s' "$hits" | grep -c . || true)
echo "RESULT stale_no_deduction_sentences=$n"
