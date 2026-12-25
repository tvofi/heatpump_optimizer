#!/bin/bash
# e2_probe.sh <id> [patch tree]: untouched twice, patched once
S=TMP; i=$1; t=${2:-$1}
go() { (cd $S/trees/$1 && PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 timeout 600 python3 A4/exp/e2/probe_$i.py 2>&1); }
O=A4/exp/e2
go base > $O/$i.probe.null1; go base > $O/$i.probe.null2; go $t > $O/$t.probe.patched
cmp -s $O/$i.probe.null1 $O/$i.probe.null2 && echo "null stable" || echo "NULL MOVED"
echo "--- null"; cat $O/$i.probe.null1; echo "--- diff patched"; diff $O/$i.probe.null1 $O/$t.probe.patched
