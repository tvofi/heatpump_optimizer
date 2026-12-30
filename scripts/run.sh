#!/bin/bash
# one job: run.sh <kind> <kernel>
kind=$1; K=$2; B=$HOME/m1
export OPENBLAS_CORETYPE=$K OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 DRIFT_NO_CACHE=1
start=$(date +%s)
case $kind in
  drift) cd $B/head && PYTHONPATH=$B/head/tests/hastub python3 tests/env_drift.py --all 5f85c2f1743fcf3e5db7ce83e10010721040c5d1 > $B/logs/drift-$K.log 2>&1 ;;
  main|head|head2) root=$B/${kind%2}; cd $root && PYTHONPATH=$root/tests/hastub python3 $root/tests/env_drift.py --capture $root $B_TMP/$K-$kind.json --all > $B/logs/cap-$K-$kind.log 2>&1 ;;
  main2) root=$B/main; cd $root && PYTHONPATH=$root/tests/hastub python3 $root/tests/env_drift.py --capture $root $B_TMP/$K-$kind.json --all > $B/logs/cap-$K-$kind.log 2>&1 ;;
esac
rc=$?
echo "job=$kind kernel=$K rc=$rc seconds=$(( $(date +%s)-start ))" >> $B/logs/rc.txt
