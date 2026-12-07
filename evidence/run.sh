#!/bin/bash
# usage: run.sh NAME FILE SCRIPT  (mutation applied by apply.py)
set -u
N=$1; F=$2; S=$3; D=$HOME/mut/w2/$N.$S; rm -rf $D; mkdir -p $D
git -C $HOME/wt-head archive HEAD | tar -x -C $D
if [ "$N" != NULL ]; then python3 -I $HOME/mut/apply.py "$N" "$D/custom_components/heatpump_optimizer/$F" || { echo "$N APPLY-FAIL"; exit; }; fi
cd $D && PYTHONPATH=tests/hastub timeout 2400 python3 tests/$S.py > $HOME/mut/log2/$N.$S.log 2>&1; rc=$?
fails=$(grep -c "FAIL" $HOME/mut/log2/$N.$S.log)
echo "$N $S rc=$rc fail_lines=$fails"; grep -m3 "FAIL" $HOME/mut/log2/$N.$S.log | cut -c1-220
rm -rf $D
