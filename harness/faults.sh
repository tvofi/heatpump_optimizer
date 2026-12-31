#!/bin/bash
# whole runs of ten faults, then the lanes of every fault
. $HOME/s.env; . $S/env.sh; while [ ! -e $HOME/done-wide ]; do sleep 2; done
python3 $S/mut.py $S/w 20261231 10 > $S/mut.txt 2>&1
export PYTHONPATH= OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 GOLDEN_MODE=drift GOLDEN_REF=origin/main
one(){ i=$1 s=$2 k=$3; cd $S/r$i; export PYTHONPATH=$PWD/tests:$PWD/tests/hastub; mkdir -p $S/f$i
 if [ $k = w ]; then python3 $S/d/harness/stamp.py $S/f$i/$s.txt python3 tests/$s.py; else python3 $S/d/harness/stamp.py $S/f$i/$s-$k.txt python3 $S/d/harness/slicerun.py tests/$s.py $k 4 $S/m/$s.txt; fi; }
export -f one; export S
for i in 0 1 2 3 4 5 6 7 8 9; do for s in features_surface features_inputs; do for k in w 1 2 3 4; do echo $i $s $k; done; done; done | xargs -P 4 -L1 bash -c 'one $0 $1 $2'
touch $HOME/done-faults
