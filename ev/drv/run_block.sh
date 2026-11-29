#!/bin/bash
# run the PR's new tests/entities.py block (#3885 carry 2) alone against the tree at $1
T=$1; cd $T
s=$(grep -n "^# #3885 carry 2:" tests/entities.py | cut -d: -f1)
e=$(grep -n 'R.section("The tests/features.py freeze' tests/entities.py | cut -d: -f1)
{
cat <<'PRE'
import sys, json, tempfile as _tempfile, subprocess as _subprocess
from pathlib import Path
sys.path[:0] = ["tests", "tools/ci"]
from throwaway_git import throwaway_git_init
import env_drift as _env_drift
import closure as _closure
class _R:
    fails = 0
    def check(self, name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  :: " + str(detail)[:300]))
        self.fails += (not ok)
R = _R()
PRE
sed -n "$((s)),$((e-1))p" tests/entities.py
echo 'print("BLOCK FAILS", R.fails); sys.exit(1 if R.fails else 0)'
} > /tmp/_blk_$$.py
PYTHONPATH=tests/hastub:tests python3 /tmp/_blk_$$.py 2>&1 | tail -12
rm -f /tmp/_blk_$$.py
