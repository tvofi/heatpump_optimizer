#!/bin/bash
# drive.sh: every (tree, mode, shard), four at a time, one BLAS thread each
cd "$HOME/job"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1
{ for m in houses sweep jitter; do for s in 0 1 2 3 4 5 6 7; do echo head $m $s 8 soft,none,tiny,wide; done; done
  for t in main prev wip orig; do for s in 0 1 2 3; do echo $t jitter $s 4 soft,none,tiny; done; done; } |
xargs -P4 -L1 bash -c 'cd $HOME/wt/$0 && python3 $HOME/job/harness/worker.py $1 $2 $3 $4 > $HOME/job/out/$0-$1-$2.jsonl 2> $HOME/job/out/$0-$1-$2.err; echo "$0 $1 $2 rc=$? $(date +%T)" >> $HOME/job/drive.log'
touch $HOME/done-drive
