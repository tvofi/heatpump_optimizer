#!/bin/bash
# reviewer's targeted mutants: file|line|python-regex-from|to
cd $HOME/wtm
export PYTHONPATH=tests/hastub
CC=custom_components/heatpump_optimizer
while IFS='|' read -r name f ln from to; do
  [ -z "$name" ] && continue
  cp $CC/$f /tmp/mut_bak
  python3 - "$CC/$f" "$ln" "$from" "$to" <<'PY'
import sys,re
p,ln,a,b=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
T=open(p).read(); assert T.count(a)==1,(a,T.count(a))
open(p,'w').write(T.replace(a,b,1))
PY
  [ $? -ne 0 ] && { echo "$name APPLY-FAIL"; cp /tmp/mut_bak $CC/$f; continue; }
  res=""
  for t in ${TESTS:-features_model}; do
    out=$(timeout 900 python3 tests/$t.py 2>&1); rc=$?
    if [ $rc -ne 0 ]; then res="KILLED by $t rc=$rc :: $(echo "$out" | grep -m2 -E 'FAIL|Error' | tr '\n' ' ' | cut -c1-300)"; break; fi
  done
  [ -z "$res" ] && res="SURVIVED (${TESTS:-features_model})"
  echo "$name $f:$ln $res"
  cp /tmp/mut_bak $CC/$f
done
git -C $HOME/wtm status --short | head
echo MUTDONE
