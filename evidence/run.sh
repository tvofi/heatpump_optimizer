#!/bin/bash
# usage: run.sh <name> <file> <python-replace-old> <python-replace-new>
set -u
name=$1; f=$2; old=$3; new=$4
d=$HOME/mut/$name; rm -rf $d; mkdir -p $d
git -C $HOME/wt archive d60e7c0b3b4717f50776f13d70d3ff2f9fdb5080 | tar -x -C $d
python3 - "$d/$f" "$old" "$new" <<'PY'
import sys
p,o,n=sys.argv[1:]
s=open(p).read()
c=s.count(o)
assert c==1, f"count {c}"
open(p,'w').write(s.replace(o,n))
PY
[ $? -ne 0 ] && { echo "$name APPLY-FAILED" > $HOME/mut/$name.res; exit; }
cd $d && env PYTHONPATH=tests/hastub timeout 600 python3 tests/features_plan.py > $HOME/mut/$name.log 2>&1
rc=$?
fails=$(grep -c "^  FAIL\|^  fail\|FAILED" $HOME/mut/$name.log)
echo "$name rc=$rc $(grep -E 'FAIL' $HOME/mut/$name.log | head -3 | cut -c1-200 | tr '\n' '|')" > $HOME/mut/$name.res
rm -rf $d
