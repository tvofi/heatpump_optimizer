#!/bin/bash
# driver: apply one sed mutant to config_flow.py in the head worktree, run a check script, restore
cd $HOME/wt
F=custom_components/heatpump_optimizer/config_flow.py
run() { name=$1; expr=$2; script=${3:-tests/config_flow_steps.py}
  cp $F /tmp/cf.bak; sed -i "$expr" $F
  if cmp -s $F /tmp/cf.bak; then echo "MUTANT $name: NOT-APPLIED"; return; fi
  out=$(PYTHONPATH=tests/hastub timeout 900 python3 $script 2>&1); rc=$?
  cp /tmp/cf.bak $F
  echo "MUTANT $name script=$script rc=$rc"; echo "$out" | grep -E 'FAIL|PASSED|checks' | head -8
}
echo BASELINE; PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py 2>&1 | tail -2
run zones_row '4060s/"thermal_model_zones": _thermal_save/"thermal_model_zones": _registry_save/'
run combi_stored_empty '3815s/, stored)$/, {})/'
run wood_flag_skipped '3815s/HeatPumpOptimizerOptionsFlow._building_wood_flag(cleaned, merged)/cleaned/'
run combi_skip_fill '3815s/return _combi_preset_fill(\(.*\), stored)$/return \1/'
run combi_merged '3815s/, stored)$/, merged)/'
