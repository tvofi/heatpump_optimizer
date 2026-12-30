#!/bin/bash
# drive2.sh: the second set, after drive.sh
until [ -e $HOME/done-drive ]; do sleep 3; done
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1
{ for s in 0 1 2 3 4 5 6 7 8 9 10 11; do echo head more $s 12 soft,none,tiny,wide; done
  for s in 0 1 2 3; do echo head bindjit $s 4 soft,none,tiny,wide; done
  for t in wrote main; do for s in 0 1 2 3; do echo $t houses $s 4 soft,none,tiny; done; done
  for t in wrote pretopk topk; do for s in 0 1 2 3; do echo $t jitter $s 4 soft,none,tiny; done; done; } |
xargs -P4 -L1 bash -c 'cd $HOME/wt/$0 && python3 $HOME/job/harness/worker.py $1 $2 $3 $4 > $HOME/job/out/$0-$1-$2.jsonl 2> $HOME/job/out/$0-$1-$2.err; echo "$0 $1 $2 rc=$? $(date +%T)" >> $HOME/job/drive.log'
touch $HOME/done-drive2
