#!/bin/bash
# Re-run M6/M7 (the first driver split their '||' on IFS='|') and M10's control.
W=/tmp/tmp.DJVa5YgWzq; cd $W/wt2; git checkout -q -- .
log=$W/ev/mutants2.txt; : > $log
for m in M6 M7; do
  M=$m python3 - <<'P'
import os
p='tools/policy/policy_lint.mjs'; s=open(p).read()
old={'M6':"(byCommit.get(head) ?? []).includes(e.check) || ",
     'M7':" || !isAncestor(e.fixed_by, head)) continue"}[os.environ['M']]
new={'M6':"", 'M7':") continue"}[os.environ['M']]
c=s.count(old); assert c==1,(old,c); open(p,'w').write(s.replace(old,new))
print('applied', os.environ['M'])
P
  echo "=== $m (diff below)" >> $log; git diff -U0 | grep '^[-+] ' >> $log
  node tools/policy/policy_lint.mjs > $W/ev/$m.out 2>&1; echo "rc=$?" >> $log
  grep -iE "inherited|FIXTURE ok|SyntaxError" $W/ev/$m.out | head -8 >> $log
  git checkout -q -- .
done
echo DONE >> $log
