#!/bin/bash
# every own harness case, 4 at a time; outputs in v2/<harness>.<case>.out
cd $HOME/audit-r13-baseline; mkdir -p $HOME/verify-D17-2/v2; export PYTHONPATH=tests/hastub
cat "$1" | xargs -P4 -L1 sh -c 'python3 $HOME/verify-D17-2/$0.py $1 $2 > $HOME/verify-D17-2/v2/$0.$1$2.out 2>&1; echo "rc=$?" >> $HOME/verify-D17-2/v2/$0.$1$2.out'
echo ALLDONE
