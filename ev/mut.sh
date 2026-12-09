#!/bin/bash
# usage: mut.sh <worktree> <evfile>
cd "$1"; EV="$2"; : > "$EV"
S=custom_components/heatpump_optimizer/store.py; A=custom_components/heatpump_optimizer/arbiter_record.py
run() { # name file line sed-expr
  git checkout -q -- custom_components
  sed -i "$3s/$4" "$2" || echo SED-FAILED >> "$EV"
  echo "=== $1 ($2:$3) diff:" >> "$EV"; git diff -U0 -- custom_components | grep '^[-+][^-+]' >> "$EV"
  out=$(env PYTHONPATH=tests/hastub timeout 900 python3 tests/finite_boundary.py 2>&1); rc=$?
  echo "rc=$rc" >> "$EV"
  echo "$out" | grep -E "FAIL|a bad silent value|FINITE BOUNDARY CHECKS" | head -8 >> "$EV"
}
run L589_revert $S 589 '_FLAG._replace(whole=_WRITTEN),/_FLAG,/'
run L592_revert $S 592 ', whole=_WRITTEN)/)/'
run L593_revert $S 593 ', whole=_WRITTEN)/)/'
run L592_hi24 $S 592 '0, 23,/0, 24,/'
run L593_hi60 $S 593 '0, 59,/0, 60,/'
run writable_revert $A 231 ' and 0 <= value <= top//'
run writable_top24 $A 230 'top = 23/top = 24/'
run writable_top60 $A 230 'else 59/else 60/'
git checkout -q -- custom_components
