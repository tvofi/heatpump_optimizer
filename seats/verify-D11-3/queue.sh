#!/bin/bash
# The seat's run queue: each stage starts when the one before is done, so at most about four jobs share the four cores.
V=$HOME/verify-D11-3; W=$HOME/work; D=dev/audit/rounds/round13/D11; export PYTHONPATH=tests/hastub
q(){ n=$1 t=$2; shift 2; s=$(date +%s); ( cd $HOME/audit-r13-D11-s$t && env "$@" ) >$W/q_$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s load1=$(cut -d' ' -f1 /proc/loadavg)"; }
until grep -q ALLDONE $W/v1quick.log; do sleep 3; done
q v2hooks 6 JOBS=2 python3 $V/v2_hooks_rot.py
until grep -q ALLDONE $W/v1drive.log; do sleep 3; done
q v2policy 6 python3 $V/v2_policy.py
q v2union 7 python3 $V/v2_workflows.py union
q copydrift 7 python3 $D/s7/copy_drift.py --jobs 4
echo QUEUEDONE
