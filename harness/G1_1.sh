#!/bin/bash
# G1_1: is an edit to a budget GRADER (not the budget file) owner-gated, as a budget raise is?
# Run from the tree root.  Key: for each *_budgets.json read by a tests/ script that tests/run.sh runs
# (the `tests / fast` job runs the PR's copy), does (a) a CODEOWNERS owner pattern match the grader,
# or (b) budget_raise_gate.py see the loosening?  Drives tools/policy/budget_raise_gate.py on two
# throwaway commits: a cap raise in the budget file (control arm) and an equal loosening in the grader.
# Prints RESULT lines.  Writes only under $TMPDIR.
set -u
ROOT=$(pwd); T=$(mktemp -d)
git clone -q --no-hardlinks "$ROOT" "$T/r" 2>/dev/null || cp -r "$ROOT" "$T/r"
cd "$T/r"; git checkout -q -- . 2>/dev/null; cp "$ROOT/.github/CODEOWNERS" .github/CODEOWNERS
git -c user.email=a@b -c user.name=h commit -qam base --allow-empty; BASE=$(git rev-parse HEAD)
# grader arm: structure.py under-reports one metric by 50; budget file untouched
python3 - <<'PY'
p='tests/structure.py'; s=open(p).read()
# GROW stands in for production growth of 5 seam cuts; CLAMP is the grader loosening that hides it
s=s.replace('    print_report(result)\n','    result["metrics"]["seam_cut_total"] += 5  # GROW\n    result["metrics"]["seam_cut_total"] = min(result["metrics"]["seam_cut_total"], 416)  # CLAMP\n    print_report(result)\n',1)
open(p,'w').write(s)
PY
git -c user.email=a@b -c user.name=h commit -qam grader; G=$(git rev-parse HEAD)
git checkout -q "$BASE"
python3 - <<'PY'
import json;p='tests/structure_budgets.json';d=json.load(open(p));d['seam_cut_total']+=50;open(p,'w').write(json.dumps(d,indent=1)+"\n")
PY
git -c user.email=a@b -c user.name=h commit -qam budget; B=$(git rev-parse HEAD)
brg(){ GH_TOKEN= GITHUB_TOKEN= timeout 60 python3 -I tools/policy/budget_raise_gate.py --base "$BASE" --head "$1" --pr 1 --repo x/y >/dev/null 2>&1; echo $?; }
git checkout -q "$BASE"
rb=$(brg "$B"); rg=$(brg "$G")
echo "RESULT budget_file_raise_refused_by_brg=$([ "$rb" != 0 ] && echo 1 || echo 0)"
echo "RESULT grader_loosening_refused_by_brg=$([ "$rg" != 0 ] && echo 1 || echo 0)"
own=$(python3 - <<'PY'
import sys; sys.path.insert(0,'dev/audit/rounds/round6/D11/fix')
import codeowners_gap as c
r=c.patterns()
for g in ["tests/structure.py","tests/cycle_lane.py","tests/entities.py"]:
    print(g, 1 if c.covered([g],r) else 0)
PY
)
echo "$own" | sed 's/^/# owner /'
echo "RESULT grader_edit_owner_gated=$(echo "$own" | awk '$1=="tests/structure.py"{print $2}')"
git checkout -q "$G"; python3 tests/structure.py >/dev/null 2>&1; echo "RESULT structure_py_green_grow_plus_clamp=$([ $? = 0 ] && echo 1 || echo 0)"
sed -i '/# CLAMP$/d' tests/structure.py; python3 tests/structure.py >/dev/null 2>&1; echo "RESULT structure_py_green_grow_only=$([ $? = 0 ] && echo 1 || echo 0)"; git checkout -q -- .
rm -rf "$T"
