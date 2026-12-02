#!/bin/bash
# usage: mut.sh W
W=$1; cd $W/wt2; export PYTHONPATH=tests/hastub
log=$W/ev/mutants.txt; : > $log
run() { echo "=== $1" >> $log; }
# M1 brief_lint drift branch disabled
python3 - <<'P'
p='tools/policy/brief_lint.mjs'; s=open(p).read()
old="else if (errs.every((x) => x.kind === 'path:line')) {"
assert s.count(old)==1; open(p,'w').write(s.replace(old,"else if (false) {"))
P
run "M1 brief_lint drift branch -> else if (false)"; node tools/policy/brief_lint.mjs 2>&1 | grep -E "VACUOUS|LEGACY" >> $log; echo "rc=${PIPESTATUS[0]}" >> $log; git checkout -q -- .
# M2 legacy delist reverted: carry-1644 back on list (should the head refuse? null side)
# M3 ci_predict main_line_tip returns tip
python3 - <<'P'
p='tools/pr/ci_predict.py'; s=open(p).read()
old='    return (git(root, "merge-base", tip, "refs/remotes/origin/main") or "").strip() or tip'
assert s.count(old)==1; open(p,'w').write(s.replace(old,'    return tip'))
P
run "M3 main_line_tip -> return tip"; python3 tools/pr/ci_predict.py --self-test 2>&1 | grep -E "FAIL|failed" >> $log; echo "rc=${PIPESTATUS[0]}" >> $log; git checkout -q -- .
# M4 ci_tree_run call reverted to tip
python3 - <<'P'
p='tools/pr/ci_predict.py'; s=open(p).read()
old='main_line_tip(root, tip))  # mut:stackbase'
assert s.count(old)==1; open(p,'w').write(s.replace(old,'tip)  # mut:stackbase'))
P
run "M4 ci_tree_run update-ref back to tip"; python3 tools/pr/ci_predict.py --self-test 2>&1 | grep -E "FAIL|failed" >> $log; echo "rc=${PIPESTATUS[0]}" >> $log; git checkout -q -- .
# M5..M8 inheritedReds clauses
for pair in \
 "M5 every-commit clause -> true|on.every((sha) => !isAncestor(e.fixed_by, sha))|true" \
 "M6 head-red clause dropped|(byCommit.get(head) ?? []).includes(e.check) || |" \
 "M7 head-carries-fix clause dropped| || !isAncestor(e.fixed_by, head)|" \
 "M8 on.length guard dropped|if (on.length && on.every|if (on.every" \
 "M9 cmdPrBody filter dropped|      redAll = redAll.filter((name) => !inherited.has(name))\n|" \
 "M10 readInheritedReds sha regex dropped|/^[0-9a-f]{40}\$/.test(e?.fixed_by ?? '') && |" \
 "M11 readInheritedReds catch returns sample|    return []\n  }\n}\n\nfunction inheritedRedLine|    return [{check:'x',fixed_by:'f'.repeat(40),rca:'r'}]\n  }\n}\n\nfunction inheritedRedLine" ; do
  IFS='|' read -r name old new <<< "$pair"
  OLD="$old" NEW="$new" python3 - <<'P'
import os; p='tools/policy/policy_lint.mjs'; s=open(p).read()
o=os.environ['OLD'].replace('\\n','\n'); n=os.environ['NEW'].replace('\\n','\n')
c=s.count(o); assert c==1,(o,c); open(p,'w').write(s.replace(o,n))
P
  run "$name"; node tools/policy/policy_lint.mjs 2>&1 | grep -iE "inherited|FIXTURE ok|VACUOUS: inh" | head -8 >> $log; echo "rc=${PIPESTATUS[0]}" >> $log; git checkout -q -- .
done
echo DONE >> $log
