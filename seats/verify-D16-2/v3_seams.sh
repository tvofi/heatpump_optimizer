#!/bin/bash
# V3: run each finding's seam_rule and D16-s2-02's displace arms, four at a time. Run: bash v3_seams.sh; logs in $HOME/work/v3/
export PATH=$HOME/venv-ci/bin:$PATH PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
cd $HOME/audit-r13-D16-s2; O=$HOME/work/v3; mkdir -p $O; export O
run(){ n=$1; shift; s=$(date +%s); eval "$*" >$O/$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s"; }; export -f run
S=dev/audit/rounds/round13/D16/s2; export S; P=custom_components/heatpump_optimizer
grep -nE '_commanded_split\(|signals\.mode\.(space_heat|dhw)\b' $P/*.py > $O/seam01.log
grep -nE '_pump_signals\.(makes_no_dhw|mode\b)' $P/*.py > $O/seam04.log
printf '%s\n' \
 "seam02 python3 -I tools/audit/enumerate.py d16-writes" \
 "seam71 python3 tools/audit/classes/n_step_grid.py --no-card" \
 "seam72 python3 tools/audit/classes/p2_fact_twice.py" \
 "seam7375 python3 tools/audit/classes/n_record_before_send.py" \
 "seam74 python3 tools/audit/classes/n_stale_step_actuation.py" \
 "seam76 python3 tools/audit/classes/p11_write_record.py" \
 "disp python3 $S/cells.py --fault mqtt_raises" \
 "disp_owe python3 $S/cells.py --fault mqtt_raises --owe-displace" \
 "seam03 python3 -I tools/audit/product_reads.py operation --ledger $S/operation.tsv --repo . --jobs 2" \
 | xargs -P4 -I{} bash -c 'run {}'
