#!/bin/bash
# V1: re-run finder harnesses. usage: v1_runs.sh <lane a|b|c>  (from the D14-s2 worktree; output to $HOME/work/v1_<name>.txt)
cd $HOME/audit-r13-D14-s2 || exit 2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
D=dev/audit/rounds/round13/D14
r(){ n=$1; shift; s=$(date +%s); l=$(cut -d' ' -f1 /proc/loadavg); "$@" > $HOME/work/v1_$n.txt 2>&1; echo "$n rc=$? load1=$l secs=$(( $(date +%s)-s ))"; }
T=$D/s2-twin; S=$D/s2
case $1 in
a) for m in "" --null --perturb; do r 71$m python3 $T/registry_leak_solve_gate.py $m; r 72$m python3 $T/order_coupling_co_optimize.py $m; done
   r 73 python3 $T/livehead_cancel_snapshot.py; r 73--null-head python3 $T/livehead_cancel_snapshot.py --null-head; r 73--perturb python3 $T/livehead_cancel_snapshot.py --perturb
   r 73self python3 dev/audit/harnesses/livehead_cancels.py --self-test
   r 74 python3 $T/ledger_ratchet_drift.py; r 74--perturb python3 $T/ledger_ratchet_drift.py --perturb
   for m in "" --null --perturb; do r 75$m python3 $D/s2-twin-more/p2_stale_plants.py $m; done
   r 75control python3 tools/audit/classes/p2_fact_twice.py --control ;;
b) r 01 python3 $S/ratchet_slack.py ;;
c) r 02 python3 $S/livehead_pause_blind.py; r 04 python3 $S/ledger_commands.py; r 05 python3 $S/p6_unread_modules.py; r 03 python3 $S/step_grid_card_gap.py ;;
esac
