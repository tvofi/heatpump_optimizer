#!/bin/bash
# Run from tree root: the mutation lane's verdict after deleting one class's
# REQUIRED_ROT pin. RESULT lane_rc_<class>_pin_removed=<rc> (0 = lane green).
f=tools/policy/policy_lint.mjs
for arm in "no-gh|  'no-gh': { count: 1 }," "duplicates|  duplicates: { count: 1 },"; do
  cls=${arm%%|*}; pin=${arm#*|}
  python3 - "$f" "$pin" <<'P'
import sys; p,a=sys.argv[1:]; s=open(p).read(); assert s.count(a+"\n")==1; open(p,'w').write(s.replace(a+"\n",""))
P
  out=$(timeout 900 node tools/policy/policy_lint_mutants.mjs 2>&1); rc=$?
  echo "RESULT lane_rc_${cls}_pin_removed=$rc"; printf '%s\n' "$out" | grep -E "ACCEPTED|DELETABLE|MUTANTS ok" | cut -c1-160 | sed 's/^/  /'
  git checkout -q -- $f
done
