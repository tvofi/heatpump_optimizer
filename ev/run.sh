#!/bin/bash
n=$1; M=$HOME/mut; cd $M/wt_$n
for t in tests/features_surface.py tests/manual_plan.py tests/features.py; do
  b=$(basename $t .py)
  PYTHONPATH=tests/hastub timeout 5400 python3 $t > $M/${n}_$b.txt 2>&1; echo "$t rc=$?" >> $M/${n}.rc
done
echo done >> $M/${n}.rc
