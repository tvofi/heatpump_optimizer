#!/bin/bash
# G4_4 -- is dependabot_merge.py's CLI refusal of an empty changed-path list pinned by its --self-test?
# Run from the tree root:  bash <path>/G4_4.sh
# Count key: exit status of `python3 -I tools/pr/dependabot_merge.py --self-test` with main()'s
# `if not paths:` turned into `if False:`; plus the mutant's `owned` exit status on an empty list
# (the workflow reads an empty stdout as "nothing code-owned" -> approve=true).
# RESULT empty_list_mutant_killed=<1|0>. Mutated in place, restored by an EXIT trap.
set -u
f=tools/pr/dependabot_merge.py
bak=$(mktemp); cp -p "$f" "$bak"; e=$(mktemp)
trap 'cp -p "$bak" "$f"; rm -f "$bak" "$e"' EXIT
python3 -I "$f" owned --codeowners .github/CODEOWNERS --paths "$e" >/dev/null 2>&1; echo "baseline owned(empty) rc=$?"
grep -q '^        if not paths:$' "$f" || { echo "anchor not found"; exit 2; }
sed -i 's/^        if not paths:$/        if False:  # MUTANT/' "$f"
python3 -I "$f" owned --codeowners .github/CODEOWNERS --paths "$e" >/dev/null 2>&1; echo "mutant owned(empty) rc=$?"
python3 -I "$f" --self-test >/dev/null 2>&1; mut=$?
echo "mutant self-test rc=$mut"
echo "RESULT empty_list_mutant_killed=$([ "$mut" -ne 0 ] && echo 1 || echo 0)"
