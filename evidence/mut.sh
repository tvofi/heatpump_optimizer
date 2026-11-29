#!/bin/bash
# usage: mut.sh name file python-replace-old python-replace-new
cd $HOME/wt; name=$1; f=$2
python3 - "$f" "$3" "$4" <<'PY'
import sys
f,o,n=sys.argv[1:]
s=open(f).read(); assert s.count(o)==1,(o,s.count(o)); open(f,'w').write(s.replace(o,n))
PY
PYTHONPATH=tests/hastub timeout 230 python3 tests/config_flow_steps.py > /tmp/m_$name.txt 2>&1; rc=$?
git checkout -q -- "$f"
echo "MUTANT $name rc=$rc $(tail -1 /tmp/m_$name.txt)"; grep '^ *FAIL' /tmp/m_$name.txt | head -4
