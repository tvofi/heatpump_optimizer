#!/usr/bin/env python3
"""A13 harness: replan.py's module docstring vs the scheduler it documents.

Run from the repo root:  PYTHONPATH=tests/hastub python3 <this> --root .
Imports tools/plan/replan.py from --root (offline) and executes three docstring sentences:
 A "List scheduling ... with six pull-request slots": the slots a replan given no caps draws at
   (cli_caps(parse_args([]))["slots"]).
 B "up to six [in-progress groups] start at the replan instant ... and the rest wait for a slot":
   build_plan on 7 in-progress groups at slots=6 (the docstring's six); count those whose start
   is the replan instant. The docstring predicts 6.
 C "`--measure-ci` is the one network path": parse_args accepts --measure-sizes, whose branch
   imports size_durations (fetch() runs `gh api graphql`); count network-path flags != 1.
Key: the values cli_caps, build_plan and parse_args return.
RESULT contradicted = number of arms the executed code contradicts (0 = docstring true).
"""
import argparse, datetime as dt, os, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
sys.path.insert(0, os.path.join(root, "tools/plan"))
os.chdir(root)
import replan as R
bad = 0
slots = R.cli_caps(R.parse_args([]))["slots"]
print(f"A default slots {slots}; docstring says six")
bad += int(slots != 6)
durations = {"sizes_hours": {"S": 2.0, "M": 4.0, "L": 6.0, "XL": 8.0}, "live_remaining_fraction": 0.7,
             "batch_window_minutes": 20, "stamp_lead_minutes": 60, "closure_lead_minutes": 120,
             "ci": {"fast (3.14)": {"median_minutes": 50.0}, "closures": {"median_minutes": 22.0},
                    "Analyze (python)": {"median_minutes": 27.0, "cancelled_rate": 0.04}},
             "provenance": {}, "first_round_hours": {"S": 2.0, "M": 4.0, "L": 6.0, "XL": 8.0},
             "review_rounds": {"S": 1.0, "M": 1.0, "L": 1.0, "XL": 1.0}, "round_hours": 0.0,
             "carry_part_hours": 1.0, "carries_per_part": 1.0}
roster = {"groups": [{"group": f"L{i}", "size": "S", "lane": "Core model", "kind": "defect",
                      "after": [], "resume": {"stage": "in-progress"}} for i in range(7)]}
start = dt.datetime(2026, 1, 5, 0, 0)
p = R.build_plan(roster, durations, dict(R.DEFAULT_CAPS, slots=6, seats=8), start, "v1.0.0", round_n=2)
t0 = start.strftime("%Y-%m-%dT%H:%M:%SZ")
at0 = sum(1 for g in p["groups"].values() if g["start"] == t0)
print(f"B in-progress groups starting at the replan instant with slots=6: {at0} of 7; docstring says up to 6")
bad += int(at0 > 6)
import argparse as _ap
seen = []
orig = _ap.ArgumentParser.parse_args
def grab(self, *aa, **kw):
    seen.extend(s for act in self._actions for s in act.option_strings)
    return orig(self, *aa, **kw)
_ap.ArgumentParser.parse_args = grab
R.parse_args([])
_ap.ArgumentParser.parse_args = orig
netflags = [f for f in ("--measure-ci", "--measure-sizes") if f in seen]
print(f"C network-path flags accepted: {netflags}; docstring says --measure-ci is the one")
bad += int(len(netflags) != 1)
print(f"RESULT contradicted={bad}")
