#!/bin/bash
# apply each mutant alone at the head worktree, run features_surface.py, restore
cd "$1"
MP=custom_components/heatpump_optimizer/manual_plan.py
SV=custom_components/heatpump_optimizer/services.py
run() { name=$1; file=$2; from=$3; to=$4
  python3 - "$file" "$from" "$to" <<'PY'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,(p,a,s.count(a)); open(p,'w').write(s.replace(a,b))
PY
  timeout 1800 env PYTHONPATH=tests/hastub python3 tests/features_surface.py > /tmp/mut_$name.log 2>&1; rc=$?
  git checkout -q -- "$file"
  echo "MUTANT $name rc=$rc $( [ $rc -ne 0 ] && echo KILLED || echo SURVIVED )"
  grep -m3 'FAIL' /tmp/mut_$name.log | cut -c1-400
}
run mp_overlap_next_start $MP 'next_start=next_start.isoformat()' 'next_start=prev_start.isoformat()'
run mp_beyond_window_first_slot $MP 'reason="slot_beyond_window", start=_slots[-1][0].isoformat()' 'reason="slot_beyond_window", start=_slots[0][0].isoformat()'
run mp_nonstr_value_blank $MP 'reason="invalid_datetime", value=str(value)' 'reason="invalid_datetime", value=""'
run svc_no_prices_as_no_plan $SV 'translation_key="simulate_plan_no_prices"' 'translation_key="simulate_plan_no_plan"'
run null_comment $SV 'translation_key="simulate_plan_no_prices"' 'translation_key="simulate_plan_no_prices",  # null control'
git status --porcelain
