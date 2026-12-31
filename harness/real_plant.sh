#!/bin/bash
# real_plant.sh REPO WORK: tests/features_plan.py with two lines added to its first block (a repository constant changed, never put back).
# REPO is a detached checkout of its own; WORK holds fp.json, the recording of the unedited script. Whole run, lanes and join side by side.
cd "$1"; W=$2; export PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH="$1/tests:$1/tests/hastub"
git checkout -q -- tests/features_plan.py
python3 - <<'P'
p = "tests/features_plan.py"; t = open(p).read()
at = 'R.section("Batch C: what the coordinator does with one interval, a rule at a time")\n'
assert t.count(at) == 1
open(p, "w").write(t.replace(at, at + "from heatpump_optimizer import freq_control as _plant_mod\n_plant_mod.FREQ_WATCHDOG_TICKS = 4\n"))
P
( python3 tests/features_plan.py > $W/pl-whole.log 2>&1; echo "whole rc $?" ) &
for k in 1 2 3; do ( python3 tools/ci/blocks.py lane tests/features_plan.py --rec $W/fp.json --lane $k/4 --receipt $W/pl-$k.json > $W/pl-l$k.log 2>&1; echo "lane $k rc $?" ) & done; wait
python3 tools/ci/blocks.py lane tests/features_plan.py --rec $W/fp.json --lane 4/4 --receipt $W/pl-4.json > $W/pl-l4.log 2>&1; echo "lane 4 rc $?"
python3 tools/ci/blocks.py join tests/features_plan.py --rec $W/fp.json --receipts $W/pl-[1-4].json; echo "join rc $?"
echo "failing checks, whole:"; grep -h "^  FAIL" $W/pl-whole.log | cut -c1-140; echo "failing checks, lanes:"; grep -h "^  FAIL" $W/pl-l[1-4].log | cut -c1-140
python3 - $W <<'P'
# the join on receipts emptied of every check line, for the edited text and (control) the recorded one
import json, sys, subprocess, pathlib
sys.path.insert(0, "tools/ci"); import blocks
W = sys.argv[1]; rec = json.load(open(W + "/fp.json")); s = blocks.Script("tests/features_plan.py")
def emptied(tag):
    q = [json.load(open(f"{W}/{tag}-{k}.json")) for k in (1, 2, 3, 4)]; n = sum(len(b["lines"]) for x in q for b in x["blocks"])
    for x in q:
        x["inputs"] = []
        for b in x["blocks"]: b["lines"] = []
    return q, n
q, n = emptied("pl"); print(f"edited text, all {n} check lines taken from the receipts: join finds {len(blocks.join_faults(s, rec, q))} faults")
subprocess.run(["git", "checkout", "-q", "--", "tests/features_plan.py"], check=True)
q, n = emptied("fp"); print(f"CONTROL recorded text, all {n} taken: join finds {len(blocks.join_faults(blocks.Script('tests/features_plan.py'), rec, q))} faults")
P
touch $HOME/done-plant
