#!/bin/bash
n=$1; l=$2; old=$3; new=$4
d=/root/muts/$n; rm -rf $d; mkdir -p $d
(cd /root/wt && tar --exclude=.git -cf - .) | tar -x -C $d
f=$d/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
python3 - "$f" "$l" "$old" "$new" <<'PY'
import sys
p,l,o,n=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
L=open(p).read().split("\n")
assert o in L[l-1], (L[l-1],o)
L[l-1]=L[l-1].replace(o,n,1)
open(p,"w").write("\n".join(L))
PY
[ $? -ne 0 ] && { echo "$n NOT-APPLIED" > /root/muts/$n.res; exit 1; }
cd $d && PYTHONPATH=tests/hastub timeout 300 python3 tests/plan_view.py >/dev/null 2>&1; timeout 900 node tests/card.mjs > out.txt 2>&1; rc=$?
echo "$n rc=$rc $(grep -m1 'FAIL' out.txt | cut -c1-220) | $(tail -1 out.txt)" > /root/muts/$n.res
