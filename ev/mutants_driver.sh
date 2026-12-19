#!/bin/bash
# usage: mutants_driver.sh <worktree>; applies each mutant to tests/closure.py, runs selftest, restores
cd "$1"
run() { name=$1; old=$2; new=$3
  python3 - "$old" "$new" <<'PY'
import sys,pathlib
p=pathlib.Path("tests/closure.py"); t=p.read_text(); o,n=sys.argv[1],sys.argv[2]
assert t.count(o)==1,(o,t.count(o)); p.write_text(t.replace(o,n))
PY
  out=$(PYTHONPATH=tests/hastub timeout 900 python3 tests/closure.py selftest 2>&1); rc=$?
  git checkout -q tests/closure.py
  echo "== $name rc=$rc"; echo "$out" | grep -E 'FAIL|ALL [0-9]+' | head -8
}
out=$(PYTHONPATH=tests/hastub timeout 900 python3 tests/closure.py selftest 2>&1); echo "== unmutated rc=$?"; echo "$out" | grep -E 'FAIL|ALL [0-9]+|recordings beside|re-timing that changes|identical one|empty table plans' | head
run I 'if new == prev and recorded_table(CLOSURES) == prev_recorded:' 'if new == prev:'
run J '    recorded = recorded_table()
    try:
        lanes_out = lane_plan(' '    recorded = {}
    try:
        lanes_out = lane_plan('
