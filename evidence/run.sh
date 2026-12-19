#!/bin/bash
# usage: run.sh name file python-replace-old python-replace-new
cd ~/wm
f=custom_components/heatpump_optimizer/$2
cp $f /tmp/mut_bak
python3 - "$f" "$3" "$4" <<'PY'
import sys
p,o,n=sys.argv[1:4]
s=open(p).read()
assert s.count(o)==1, (o, s.count(o))
open(p,'w').write(s.replace(o,n))
PY
export PYTHONPATH=tests/hastub:custom_components
r1=$(python3 dev/audit/harnesses/r11_pickers_p3_slots.py 2>&1 | grep RESULT | tail -1)
r2=$(python3 dev/audit/harnesses/r11_pickers_p3_slots.py --null-base ~/wb 2>&1 | grep RESULT| tail -1)
cp /tmp/mut_bak $f
echo "MUTANT $1 :: $r1 :: $r2"
