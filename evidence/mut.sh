#!/bin/bash
# usage: mut.sh <label> <file> <python-literal-old> <python-literal-new> <cmd...>
label=$1 f=$2 old=$3 new=$4; shift 4
python3 - "$f" "$old" "$new" <<'PY' || { echo "$label: APPLY-FAILED"; exit; }
import sys; f,o,n=sys.argv[1:]; s=open(f).read(); assert s.count(o)==1,(s.count(o)); open(f,"w").write(s.replace(o,n))
PY
out=$(PYTHONPATH=tests/hastub timeout 220 "$@" 2>&1 | tail -3 | tr '\n' ' ')
git checkout -q -- "$f"
echo "$label: $out"
