#!/bin/bash
# lanes.sh <checkout> <whole logs> <out> <n> <flags> <script>...: all lanes of all scripts, four at once
. $HOME/s.env; . $S/env.sh; cd $1; W=$2; O=$3; N=$4; F=$5; shift 5; mkdir -p $O
export PYTHONPATH=$PWD/tests:$PWD/tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main
H=$S/d/harness
for s in "$@"; do for k in $(seq $N); do echo $s $k; done; done | xargs -P 4 -L1 sh -c "python3 $H/stamp.py $O/\$0-\$1.txt python3 $H/slicerun.py tests/\$0.py \$1 $N $W/\$0.txt $F"
