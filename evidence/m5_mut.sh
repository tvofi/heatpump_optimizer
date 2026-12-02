#!/bin/bash
R=/Users/timmalmstrom/hpo-seats/r11/rev-4009; EV=$R/ev; PY=$HOME/venv-ci/bin/python3; [ -x $PY ] || PY=python3
( cd $R/mut && git diff --quiet && { echo "mut not mutated"; exit 1; }; grep -q "read_var = quantum_var" custom_components/heatpump_optimizer/sysid.py || exit 1
  cp $R/m5_sysid_head.py dev/audit/rounds/round11/D2/s3/_rev_m5.py && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub $PY dev/audit/rounds/round11/D2/s3/_rev_m5.py > $EV/m5_sysid_mut_residual.txt 2>&1; echo rc=$? >> $EV/m5_sysid_mut_residual.txt; rm -f dev/audit/rounds/round11/D2/s3/_rev_m5.py ) &
( cd $R/wt && git worktree add --detach $R/mut3 HEAD >/dev/null 2>&1; cd $R/mut3 && $PY - <<'EOF'
F="custom_components/heatpump_optimizer/sysid.py"; s=open(F).read()
o="quantum_var = float(steps.min()) ** 2 / 12.0 if steps.size else 0.0"; assert s.count(o)==1
open(F,"w").write(s.replace(o,"quantum_var = 0.0"))
EOF
  cp $R/m5_sysid_head.py dev/audit/rounds/round11/D2/s3/_rev_m5.py && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub $PY dev/audit/rounds/round11/D2/s3/_rev_m5.py > $EV/m5_sysid_mut_nofloor.txt 2>&1; echo rc=$? >> $EV/m5_sysid_mut_nofloor.txt; rm -f dev/audit/rounds/round11/D2/s3/_rev_m5.py; git checkout -- . ) &
wait
for f in mut_residual mut_nofloor; do echo "-- $f"; grep -E 'admitted=|misses=|rc=' $EV/m5_sysid_$f.txt; done
