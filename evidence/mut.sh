#!/bin/bash
# Hand mutants over the production lines the added check rests on; run features_actuation only.
cd "$1"
PA=custom_components/heatpump_optimizer/pump_arbiter.py
run() { name=$1; file=$2; old=$3; new=$4
  python3 - "$file" "$old" "$new" <<'PY' || { echo "$name NOAPPLY"; return; }
import sys; p,o,n=sys.argv[1:]; s=open(p).read(); assert s.count(o)==1, s.count(o); open(p,'w').write(s.replace(o,n))
PY
  out=$(PYTHONPATH=tests/hastub timeout 230 python3 tests/features_actuation.py 2>&1); rc=$?
  git checkout -q -- "$file"
  if [ $rc -ne 0 ]; then echo "$name KILLED rc=$rc"; echo "$out" | grep -i 'FAIL' | grep -i 'resume' | head -3; else echo "$name SURVIVED"; fi
}
run below_plan_no_roomk $PA 'float(room) < float(planned) + room_k' 'float(room) < float(planned)'
run below_plan_unknown_false $PA 'return room is None or planned is None or' 'return planned is None or room is not None and'
run room_c_standin $PA 'return getattr(self.state, "room_temperature", None) if self.house_measured else None' 'return getattr(self.state, "room_temperature", None)'
git status --porcelain
