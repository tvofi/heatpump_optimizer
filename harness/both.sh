#!/bin/bash
# both.sh <workers> <case>...: each case on base and head
w=$1; shift; mkdir -p $HOME/out
for c in "$@"; do echo "base $c"; echo "head $c"; done | xargs -P $w -L1 bash -c 'cd $HOME/$0 && PYTHONPATH=tests/hastub:custom_components:tests timeout 900 python3 $HOME/rig/house.py $1 > $HOME/out/$0-$1.txt 2>&1 || echo "FAILED $0 $1: $(tail -1 $HOME/out/$0-$1.txt)"'
for c in "$@"; do for t in base head; do sed -n "s/^RESULT/$t/p" $HOME/out/$t-$c.txt; done; done
