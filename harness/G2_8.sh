#!/bin/bash
# Run from tree root. Does anything refuse GROWTH of the known-bad ledger
# (dev/governance/config/policy_known_bad.json: "The list may only shrink")?
# Arm A: a new dead citation in CLAUDE.md, ledger untouched -> policy_lint rc.
# Arm B: same citation, plus one new ledger entry suppressing it -> policy_lint rc.
# RESULT policy_lint_rc_<arm>=<rc>; RESULT ledger_entries_<arm>=<n>
L=dev/governance/config/policy_known_bad.json
n() { python3 -c "import json;print(len(json.load(open('$L'))['entries']))"; }
sed -i 's#`tests/closures.json`#`tests/closurez.json`#' CLAUDE.md   # same length: no budgets movement
node tools/policy/policy_lint.mjs > /tmp/claude-0/-home-user-heatpump-optimizer/9fd4bb38-7eb9-504e-a7eb-8762cd838be9/scratchpad/tmp-G2/g2_8a.txt 2>&1; echo "RESULT policy_lint_rc_new_defect=$?"; echo "RESULT ledger_entries_new_defect=$(n)"
grep -m2 "closurez" /tmp/claude-0/-home-user-heatpump-optimizer/9fd4bb38-7eb9-504e-a7eb-8762cd838be9/scratchpad/tmp-G2/g2_8a.txt | cut -c1-200
#key=$(grep -m1 "closurez" /tmp/claude-0/-home-user-heatpump-optimizer/9fd4bb38-7eb9-504e-a7eb-8762cd838be9/scratchpad/tmp-G2/g2_8a.txt | sed -E 's/^ *ERROR +\[([a-z-]+)\] ([^:]+):[0-9]*:? ?(.*)$/\1|\2|\3/' | cut -c1-$((0)) )
python3 - "$L" <<'P'
import json,sys,re
p=sys.argv[1]; d=json.load(open(p))
line=[l for l in open('/tmp/claude-0/-home-user-heatpump-optimizer/9fd4bb38-7eb9-504e-a7eb-8762cd838be9/scratchpad/tmp-G2/g2_8a.txt') if 'closurez' in l][0]
m=re.match(r'\s*ERROR\s+\[([\w-]+)\]\s+([^:]+):(?:\d+:)?\s*(.*)',line)
msg=m.group(3).strip()
d['entries'].append({"key": f"{m.group(1)}|{m.group(2)}|{msg[:60]}", "count": 1})
json.dump(d,open(p,'w'),indent=2)
P
node tools/policy/policy_lint.mjs > /tmp/claude-0/-home-user-heatpump-optimizer/9fd4bb38-7eb9-504e-a7eb-8762cd838be9/scratchpad/tmp-G2/g2_8b.txt 2>&1; echo "RESULT policy_lint_rc_defect_plus_ledger_entry=$?"; echo "RESULT ledger_entries_defect_plus_ledger_entry=$(n)"
grep -E "TOTAL|KNOWN-BAD|known-bad|no_such_probe" /tmp/claude-0/-home-user-heatpump-optimizer/9fd4bb38-7eb9-504e-a7eb-8762cd838be9/scratchpad/tmp-G2/g2_8b.txt | head -5 | cut -c1-220
git checkout -q -- CLAUDE.md $L
