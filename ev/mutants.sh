#!/bin/bash
# Reviewer mutants at edbd6ac42c: each one production edit in optimizer.py, run features_plan, restore.
cd ~/wt; F=custom_components/heatpump_optimizer/optimizer.py; export PYTHONPATH=tests/hastub
run() { name=$1; python3 - "$F" "$2" "$3" "$4" <<'PY'
import sys; p,old,new,occ=sys.argv[1:5]; s=open(p).read(); n=s.count(old); assert n>=1,(old,n)
i=-1
for _ in range(int(occ)): i=s.index(old,i+1)
open(p,'w').write(s[:i]+new+s[i+len(old):])
PY
  python3 tests/features_plan.py > /tmp/mut_$name.log 2>&1; rc=$?; git checkout -q -- $F
  if [ $rc -ne 0 ]; then echo "KILLED $name rc=$rc $(grep -c FAIL /tmp/mut_$name.log) FAIL lines"; else echo "SURVIVED $name"; fi; }
run NULL "        fuel_cost = _planned_fuel_sek(h)" "        fuel_cost = _planned_fuel_sek(h)  # null" 1
run space_site_no_fuel "savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())" "savings = baseline_cost - predicted_cost - deferred_cost" 1
run dhw_site_no_fuel "savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())" "savings = baseline_cost - predicted_cost - deferred_cost" 2
run space_result_no_fuel "            fuel_cost=fuel_cost,
            baseline_power=baseline_power," "            fuel_cost={},
            baseline_power=baseline_power," 1
run dhw_result_no_fuel "            fuel_cost=fuel_cost,
            baseline_power=baseline_power + baseline_dhw," "            fuel_cost={},
            baseline_power=baseline_power + baseline_dhw," 1
run horizon_no_price "fuel_sek_per_kwh=series.fuel_sek_per_kwh," "fuel_sek_per_kwh=None," 1
git status --short | head
