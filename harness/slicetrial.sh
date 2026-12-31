#!/bin/bash
# slicetrial.sh <script> <lanes> <at once>: every lane, then the comparison with the whole run's log
H=$(cd "$(dirname "$0")" && pwd); s=$1; n=$2; j=$3; cd ${CHECKOUT:?a checkout}; export PYTHONPATH=$PWD/tests:$PWD/tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main
M=${LOGS:?folder with the whole run as <script>.txt}
seq $n | xargs -P $j -I{} sh -c "python3 $H/stamp.py $M/sl-$s-{}.txt python3 $H/slicerun.py tests/$s.py {} $n $M/$s.txt $4"
for k in $(seq $n); do head -1 $M/sl-$s-$k.txt; tail -1 $M/sl-$s-$k.txt; done
python3 $H/slicerun.py --compare $M/$s.txt $(for k in $(seq $n); do echo $M/sl-$s-$k.txt; done)
