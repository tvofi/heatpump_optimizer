#!/bin/bash
# Reviewer's hand-mutant driver for PR #4359 at 87b5ab3778df64dedc774634aa974986a3cbfd1a.
# Each mutant: a git archive copy, one python string replacement (refuses if not applied exactly once),
# then the delta's two judging checks. Usage: mut.sh <name> <file> <old> <new>
set -u
cd /home/user/heatpump_optimizer
eval "$(bash .claude/hooks/session-start.sh --env-lines)" >/dev/null 2>&1
H=87b5ab3778df64dedc774634aa974986a3cbfd1a
NAME=$1; F=$2; OLD=$3; NEW=$4
D=$(mktemp -d); git archive $H | tar -x -C $D
if [ "$F" != "-" ]; then
python3 - "$D/$F" "$OLD" "$NEW" <<'EOF' || { echo "MUTANT $NAME NOT-APPLIED"; exit 9; }
import sys
p,o,n=sys.argv[1:]
s=open(p).read()
c=s.count(o)
if c!=1: print("count",c); sys.exit(1)
open(p,"w").write(s.replace(o,n))
EOF
fi
cd $D
S=$(PYTHONPATH=tests/hastub timeout 600 python3 tests/features_surface.py 2>&1); rs=$?
PYTHONPATH=tests/hastub timeout 600 python3 tests/plan_view.py >/dev/null 2>&1; C=$(timeout 600 node tests/card.mjs 2>&1); rc=$?
echo "MUTANT $NAME surface rc=$rs: $(echo "$S" | grep -E 'FAILED|PASSED' | tail -1)"
echo "$S" | grep -E '^\s*(FAIL|not ok|✗)' | head -4
echo "MUTANT $NAME card rc=$rc: $(echo "$C" | grep -E 'FAIL|PASSED' | tail -1)"
echo "$C" | grep -E 'FAIL' | head -4
rm -rf $D
