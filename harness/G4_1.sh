#!/bin/bash
# G4_1 -- is stamp.py rule 4's CALL SITE (main()) pinned by any live control?
# Run from the tree root:  bash <path>/G4_1.sh
# Count key: the exit status of `python3 -I tools/release/stamp.py --self-test`
# with main()'s `if why:` before `raise Refuse(4, why)` turned into `if why and False:`.
# RESULT callsite_mutant_killed=1 when the self-test goes red (the control fires), 0 when it stays green.
# The file is mutated in place and restored by an EXIT trap (byte-identical, checked).
set -u
f=tools/release/stamp.py
bak=$(mktemp); cp -p "$f" "$bak"; sum=$(sha256sum < "$f")
trap 'cp -p "$bak" "$f"; rm -f "$bak"; [ "$(sha256sum < "$f")" = "$sum" ] || echo "RESTORE FAILED" >&2' EXIT
export PYTHONPATH=tests/hastub
python3 -I "$f" --self-test >/dev/null 2>&1; base=$?
python3 - "$f" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read()
a='    why = rule4_problem(window, body, last_tag or "the first commit", nxt)\n    if why:\n'
assert s.count(a)==1, "anchor"
open(p,'w').write(s.replace(a, a.replace('if why:', 'if why and False:  # MUTANT')))
PY
python3 -I "$f" --self-test >/dev/null 2>&1; mut=$?
echo "baseline_selftest_rc=$base mutant_selftest_rc=$mut"
echo "RESULT callsite_mutant_killed=$([ "$mut" -ne 0 ] && echo 1 || echo 0)"
