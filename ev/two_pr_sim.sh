# Reviewer-built. usage: two_pr_sim.sh <disposable shared clone at the head under review>
# PR 1 changes only recorded_at (back to the parent of module_excess_loc's landing) and lands.
# PR 2 adds 260 lines to optimizer.py and changes no number. Control: PR 2 without PR 1.
cd "$1" || exit 2
H=53fb9802fced404dbf612545f7614d020213d5b3
OLD=$(git rev-parse '59b17e97ae^1')
judge() { python3 tests/structure.py > o.txt 2>&1; echo "RESULT $1: structure.py rc=$?"; grep -E 'module_excess_loc|BREACHED|IMPROVED|RATCHET PASSED' o.txt; rm -f o.txt; }
gate() { printf '## Raise justification\n\nnone\n' > b.md; python3 -I tools/policy/budget_raise_gate.py --check-body b.md --base "$(git rev-parse origin/main)" --head "$(git rev-parse HEAD)" 2>&1 | tail -1; echo "budget_raise_gate rc=${PIPESTATUS[0]}"; rm -f b.md; }
grow() { python3 -c "
p='custom_components/heatpump_optimizer/optimizer.py'; t=open(p).read(); open(p,'w').write('#pad\n'*260+t)"; git commit -qam "PR 2: own growth"; }
git checkout -q --detach $H; git update-ref refs/remotes/origin/main $H
python3 -c "
import re; p='tests/structure_budgets.json'; t=open(p).read()
open(p,'w').write(re.sub('\"recorded_at\": \"[0-9a-f]*\"', '\"recorded_at\": \"$OLD\"', t))"
git commit -qam "PR 1: recorded_at only"; git diff --stat HEAD^ HEAD | tail -1
judge "PR 1, recorded_at only"; gate
git update-ref refs/remotes/origin/main HEAD
grow; judge "PR 2 on that main, +260 lines"; gate
git checkout -q --detach $H; git update-ref refs/remotes/origin/main $H
grow; judge "control: PR 2 without PR 1"
