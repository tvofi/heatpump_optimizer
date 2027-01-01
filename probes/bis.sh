#!/bin/bash
[ -f custom_components/heatpump_optimizer/valve_store.py ] || exit 125
out=$(python3 "$(dirname "$0")/p5138.py" 2>&1); rc=$?
echo "$out" | grep -q 'manual' || exit 125
# only the broadcast failure is this defect; any other refusal is skipped
if echo "$out" | grep -q 'broadcast'; then exit 1; fi
echo "$out" | grep -q 'NO PLAN' && exit 125; exit 0
