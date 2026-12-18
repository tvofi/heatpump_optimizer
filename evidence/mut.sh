#!/bin/bash
# usage: mut.sh <name> <file> <python-replace-old> <python-replace-new>
H=78097f66e18e0a0c71ef2883bfc0b4599c601559; name=$1; f=$2
D=$(mktemp -d); git -C $HOME/wt-4335 archive $H | tar -x -C $D
export GIT_DIR=/home/user/heatpump_optimizer/.git
python3 - "$D/$f" "$3" "$4" <<'PY'
import sys;p,o,n=sys.argv[1:];s=open(p).read();assert s.count(o)==1,(o,s.count(o));open(p,'w').write(s.replace(o,n))
PY
cd $D; out=$(PYTHONPATH=tests/hastub timeout 200 python3 dev/audit/harnesses/codescan_1217_regex.py 2>&1); rc=$?
echo "MUTANT $name harness rc=$rc $(echo "$out" | grep RESULT) $(echo "$out"|grep -E '^(REAL|CORPUS|NESTED)' | grep -vE 'mismatches=0 |nested=0|unclassified=0$' | tr '\n' ';')"
if [[ $f == tools/audit/seat/seat_gen.py ]]; then st=$(timeout 200 python3 tools/audit/seat/seat_gen.py --self-test 2>&1 | tail -2 | tr '\n' ' '); echo "MUTANT $name selftest: $st"; fi
rm -rf $D
