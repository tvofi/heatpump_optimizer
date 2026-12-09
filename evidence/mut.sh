#!/bin/bash
# usage: mut.sh <name> <file> <python-old> <python-new> <tests...>
cd $HOME/wt
name=$1; f=$2; old=$3; new=$4; shift 4
python3 - "$f" "$old" "$new" <<'PY' || { echo "$name: PATTERN-MISS"; exit 0; }
import sys; p,o,n=sys.argv[1:]; s=open(p).read()
assert s.count(o)==1, s.count(o); open(p,'w').write(s.replace(o,n))
PY
res=""
for t in "$@"; do PYTHONPATH=tests/hastub timeout 900 python3 tests/$t.py > /tmp/mut_${name}_${t}.log 2>&1; rc=$?; res="$res $t:rc=$rc($(grep -cE "^ *(FAIL|FAILED)" /tmp/mut_${name}_${t}.log) fail)"; done
git checkout -q -- "$f"
echo "$name:$res"
