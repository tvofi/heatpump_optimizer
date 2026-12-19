#!/usr/bin/env python3
"""A13 harness: group_costs.py's docstring says "A draw is accepted only when it is at least
what the group has already fired plus its stage's minimum. The remaining seats are then the
draw minus what has already fired." Does `simulate` do that?

Run from the repo root:  PYTHONPATH=tests/hastub python3 <this> --root .
Calls tools/plan/group_costs.simulate on a size-M pool of two draws, LOW {fixer 1, reviewer 1}
and HIGH {fixer 3, reviewer 3}, for a group that has fired {fixer 1, reviewer 1} at a stage whose
minimum is {fixer 1, reviewer 1}. Under the docstring only HIGH (>= fired + minimum = 2) is
accepted and the remaining fixer seats are 3 - 1 = 2 on every draw. Key: the mean remaining
fixer seats simulate returns.
RESULT below_minimum_accepted_pct = share of draws whose accepted draw was below fired+minimum,
read off the mean remaining fixer seats (2.0 -> 0 %, 1.0 -> 100 %); 0 = docstring true.
"""
import argparse, collections, os, random, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
sys.path.insert(0, os.path.join(root, "tools/plan"))
import group_costs as gc
low = {"fixer": 1, "reviewer": 1, "designer": 0, "design-reviewer": 0}
high = {"fixer": 3, "reviewer": 3, "designer": 0, "design-reviewer": 0}
classes = {"fixer/opus/M": {"obs": [2.0], "blended_hours": 2.0},
           "reviewer/opus/-": {"obs": [1.0], "blended_hours": 1.0}}
fired = collections.Counter({"fixer": 1, "reviewer": 1})
p50, p90, seats, used = gc.simulate({"size": "M"}, "not-started", fired, {"M": [low, high]}, 1.0,
                                    classes, 1.0, random.Random(7), 4000)
fx = seats.get("fixer", 0.0)
pct = round((2.0 - fx) / (2.0 - 1.0) * 100)
print(f"mean remaining fixer seats {fx} (docstring rule: 2.0), reviewer {seats.get('reviewer')}")
print(f"RESULT below_minimum_accepted_pct={pct}")
