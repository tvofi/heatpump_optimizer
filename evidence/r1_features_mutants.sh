#!/bin/bash
set -u; R=/Users/timmalmstrom/hpo-seats/r11/rev-4009; EV=$R/ev; PY=$HOME/venv-ci/bin/python3; [ -x $PY ] || PY=python3
cd $R/wt && git worktree add --detach $R/mut2 HEAD >/dev/null 2>&1
( cd $R/mut && $PY - <<'EOF'
F="custom_components/heatpump_optimizer/sysid.py"; s=open(F).read()
o="read_var = max(float(np.var(error)), quantum_var)"; assert s.count(o)==1
open(F,"w").write(s.replace(o,"read_var = quantum_var"))
EOF
)
( cd $R/mut2 && $PY - <<'EOF'
F="custom_components/heatpump_optimizer/sysid.py"; s=open(F).read()
o='if spread > 0.0 else float("inf")'; assert s.count(o)==1
open(F,"w").write(s.replace(o,'if spread > 0.0 else 0.0'))
EOF
)
( cd $R/mut && git diff --stat ); ( cd $R/mut2 && git diff --stat )
( cd $R/mut && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub $PY tests/features.py > $EV/features_mut_residual.txt 2>&1; echo rc=$? >> $EV/features_mut_residual.txt ) &
( cd $R/mut2 && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub $PY tests/features.py > $EV/features_mut_spreadinf.txt 2>&1; echo rc=$? >> $EV/features_mut_spreadinf.txt ) &
wait
for f in residual spreadinf; do echo "-- $f"; grep -E "FAIL|rc=|PASSED" $EV/features_mut_$f.txt | tail -8; done
( cd $R/mut && git checkout -- . ); ( cd $R/mut2 && git checkout -- . )
