#!/bin/bash
# arm.sh <tree> <case>...: the cases on one more tree
t=$1; shift
for c in "$@"; do echo "$t $c"; done | xargs -P 2 -L1 bash -c 'cd $HOME/$0 && PYTHONPATH=tests/hastub:custom_components:tests timeout 900 python3 $HOME/rig/house.py $1 > $HOME/out/$(basename $0)-$1.txt 2>&1 || echo "FAILED $0 $1"'
for c in "$@"; do sed -n "s|^RESULT|$t|p" $HOME/out/$(basename $t)-$c.txt; done
