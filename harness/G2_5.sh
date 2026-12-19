#!/bin/bash
# Run from tree root: budget_raise_gate.py --self-test under two hand mutations.
# RESULT selftest_rc_<arm>=<rc>  (0 = self-test green)
f=tools/policy/budget_raise_gate.py
arm() { local n="$1" a="$2" b="$3"; if [ -n "$a" ]; then python3 - "$f" "$a" "$b" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1, a; open(p,'w').write(s.replace(a,b))
P
fi; python3 -I $f --self-test > /dev/null 2>&1; echo "RESULT selftest_rc_$n=$?"; git checkout -q -- $f; }
arm baseline "" ""
arm no_head_check '    if last.get("commit_id") != head:' '    if False:'
arm no_justify '            if not ok:
                return False, f"a mandated approval is on this head' '            if False:
                return False, f"a mandated approval is on this head'
arm no_state_check '    if last.get("state") != "APPROVED":' '    if False:'
