#!/bin/bash
# drive3.sh: the third set, after drive2.sh
until [ -e $HOME/done-drive2 ]; do sleep 3; done
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1
for t in head wrote; do for s in 0 1 2 3; do echo $t scale $s 4 soft,none,tiny; done; done |
xargs -P4 -L1 bash -c 'cd $HOME/wt/$0 && python3 $HOME/job/harness/worker.py $1 $2 $3 $4 > $HOME/job/out/$0-$1-$2.jsonl 2> $HOME/job/out/$0-$1-$2.err; echo "$0 $1 $2 rc=$? $(date +%T)" >> $HOME/job/drive.log'
touch $HOME/done-drive3
