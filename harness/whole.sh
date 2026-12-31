#!/bin/bash
# whole.sh <checkout> <logs> <script>...: whole runs, side by side, as slicetrial.sh sets the environment
. $HOME/s.env; . $S/env.sh; cd $1; L=$2; shift 2; mkdir -p $L
export PYTHONPATH=$PWD/tests:$PWD/tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main
printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "python3 $S/d/harness/stamp.py $L/{}.txt python3 tests/{}.py"
