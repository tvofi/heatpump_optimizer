#!/bin/bash
# V1: re-run every finder harness, base and perturbed, four at a time, pinned to one BLAS thread.
# Run: bash v1_rerun.sh  (from the seat worktree); logs in $HOME/work/v1/
export PATH=$HOME/venv-ci/bin:$PATH PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd $HOME/audit-r13-D16-s2; O=$HOME/work/v1; mkdir -p $O; export O
run(){ n=$1; shift; s=$(date +%s); "$@" >$O/$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s"; }; export -f run
S=dev/audit/rounds/round13/D16/s2; T=dev/audit/rounds/round13/D16/s2-twin
cat <<L | xargs -P4 -I{} bash -c 'run {}'
freq python3 $S/freq_split.py
freq_fix python3 $S/freq_split.py --fix
lost python3 $S/lost_write.py
lost_fix python3 $S/lost_write.py --fix
late python3 $S/late_disinfection.py
late_fix python3 $S/late_disinfection.py --fix
f1 python3 $T/h_f1_feedback_step.py
f2 python3 $T/h_f2_dhw_supply_mismatch.py
f3 python3 $T/h_f3_supply_half_no_retry.py
f4 python3 $T/h_f4_stale_action_race.py
f5 python3 $T/h_f5_feedback_unavail_drift.py
f6 python3 $T/h_f6_unavail_writes.py
reader python3 $S/reader.py
reader_fix python3 $S/reader.py --fix
L
