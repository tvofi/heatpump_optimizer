#!/bin/bash
# V1 for the twin seat's harnesses, in a copy of the tree without the macOS ._* sidecars that make them crash.
# Run: bash run_twin.sh  (copy at $HOME/work/clean)
cd $HOME/work/clean || exit 2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
O=$HOME/verify-D7-3/v1; B=dev/audit/rounds/round13/D7/s3-twin
for h in m5_added_modules m6_dead_code m8_duplicated_shapes m9_special_cases; do
 ( for s in base perturb list; do a=; [ $s != base ] && a=--$s; python3 $B/$h.py $a > $O/$h.$s.log 2>&1; echo "EXIT=$? LOAD=$(cut -d' ' -f1 /proc/loadavg)" >> $O/$h.$s.log; done ) &
done; wait
