#!/bin/bash
# re-run every finder harness of the unit, 3 at a time; run from the finder's worktree
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1
O=$HOME/verify-D16-1/finder_runs; S=dev/audit/rounds/round13/D16
printf '%s\n' "s1/idle_tank.py" "s1/single_duty.py" "s1/boost_top.py" "s1/ledger_ceiling.py" "s1/recorder_order.py" "s1/lost_write.py" "s1/lost_write.py --fix" "s1/supply_gone.py" "s1/supply_gone.py --skip" "s1-twin/d16_s1_twin_findings.py" "s1-twin/d16_s1_twin_enum.py" "s1-twin/d16_s1_twin_full.py" |
xargs -P 3 -I{} bash -c 'n=$(echo "{}"|tr "/ " "__"); s=$(date +%s); python3 '$S'/{} > '$O'/$n.out 2>&1; echo "{} exit=$? $(( $(date +%s)-s ))s load1=$(cut -d" " -f1 /proc/loadavg)"'
