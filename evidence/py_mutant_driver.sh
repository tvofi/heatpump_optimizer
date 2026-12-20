#!/bin/bash
# usage: run.sh name file lineno 'old' 'new'
n=$1; f=$2; l=$3; old=$4; new=$5
d=/root/muts/$n; rm -rf $d; mkdir -p $d
git -C /root/wt archive HEAD | tar -x -C $d
python3 - "$d/$f" "$l" "$old" "$new" <<'PY'
import sys
p,l,o,n=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
L=open(p).read().split("\n")
assert o in L[l-1], (L[l-1],o)
L[l-1]=L[l-1].replace(o,n,1)
open(p,"w").write("\n".join(L))
PY
cd $d && PYTHONPATH=tests/hastub timeout 600 python3 tests/features_surface.py > out.txt 2>&1; rc=$?
echo "$n rc=$rc $(grep -m1 -E '^ *FAIL|FAIL' out.txt | cut -c1-200) | $(tail -1 out.txt)" > /root/muts/$n.res
