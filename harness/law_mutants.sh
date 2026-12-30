#!/bin/bash
# law_mutants.sh <scratch dir>: three breaks of _step_series_lift on main; do features_model.py and guard_pins.py notice?
S=$1; M=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
one() { local n=$1; git worktree add -q --detach $S/mut-$n $M; cd $S/mut-$n || exit 1
python3 - $n <<'P'
import sys
p="custom_components/heatpump_optimizer/valve_store.py";t=open(p).read();n=sys.argv[1]
if n=="oldlaw":
    a="    spread = source.design_spread_k / design_dt_k\n    lift_c = flow_c if source.hold_temp_c is None"
    i=t.index(a,t.index("def _step_series_lift("))
    t=t[:i]+"    return series_lift(circuits, flow_c, tank_c, lambda d: tank_bounded_draw(d, thermal_power, q_buf_loss, c_buf, tank_c, floor_c, dt_hours), source, design_dt_k)\n"+t[i:]
elif n=="onestep":
    assert t.count("n_sub, dt = 8, dt_hours / 8")==1; t=t.replace("n_sub, dt = 8, dt_hours / 8","n_sub, dt = 1, dt_hours")
elif n=="noloss":
    a="net0 = thermal_power - circuit_total(st0) - q_buf_loss"; assert t.count(a)==1; t=t.replace(a,"net0 = -circuit_total(st0)")
open(p,"w").write(t)
P
git diff --stat; for f in features_model guard_pins; do timeout 1500 python3 tests/$f.py > $S/mut-$n-$f.txt 2>&1; echo "$n $f rc=$?"; done; }
(one clean) & (one oldlaw) & (one onestep) & wait; one noloss
touch $HOME/done-mut
