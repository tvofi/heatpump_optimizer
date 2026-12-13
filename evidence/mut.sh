#!/bin/bash
# reviewer's targeted mutants: name|line|python-regex-from|to ; run section harness; restore.
cd $HOME/wt; F=custom_components/heatpump_optimizer/optimizer.py
run() { env PYTHONPATH=tests/hastub:tests:custom_components timeout 220 python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section > $HOME/probe/out.txt 2>&1; echo $?; }
while IFS='|' read -r name line from to; do
  [ -z "$name" ] && continue
  python3 - "$F" "$line" "$from" "$to" <<'PY'
import sys; f,l,a,b=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
L=open(f).read().split('\n'); assert a in L[l-1], (a, L[l-1]); L[l-1]=L[l-1].replace(a,b,1); open(f,'w').write('\n'.join(L))
PY
  rc=$(run); fails=$(grep -E "FAIL|Error|CHECKS" $HOME/probe/out.txt | head -4 | tr '\n' ' ')
  if [ "$rc" = 0 ]; then echo "SURVIVED $name :$line"; else echo "KILLED $name :$line rc=$rc :: $fails"; fi
  git checkout -q -- $F
done
