#!/usr/bin/env python3
"""A05 D5 harness: payload.LearnerProgress.waiting_for's comment lists its values as
"colder" | "darker" | "sunnier" | "boost"; drive learner_progress.learner_progress and compare.

Run from the tree root: PYTHONPATH=tests/hastub python3 <this> --root .
Key: the ``waiting_for`` field of the dict learner_progress.learner_progress RETURNS, for
(a) each weather wait the coordinator passes as ``blocked_by`` (colder, darker, sunnier: the
literals coordinator.py returns) with no rate, and (b) a freeze for every reason
learner_progress.pauses shows (boost.FREEZE_REASON, learning_freeze.REASON_VENTILATION, and an
unusable reading "stale:room_temperature_entity"). undocumented = produced values absent from the
comment's quoted list; never_produced = listed values no input produced.
Null control: the "phase" comment on the line above ("off" | "waiting" | "counting" | "settling" |
"frozen") -- every phase produced is listed.
"""
import argparse, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root); sys.path.insert(0, os.path.join(root, "tests/hastub")); sys.path.insert(0, root)
from custom_components.heatpump_optimizer import boost, learning_freeze, learner_progress as lp
src = open(os.path.join(root, "custom_components/heatpump_optimizer/payload.py"), encoding="utf-8").read()
cls = src.split("class LearnerProgress(TypedDict):")[1].split("\nclass ")[0]
listed = set(re.findall(r'"([^"]+)"', re.search(r"waiting_for: str \| None\s*#(.*)", cls).group(1)))
phases_listed = set(re.findall(r'"([^"]+)"', re.search(r"phase: str\s*#(.*)", cls).group(1)))
def inputs(blocked=None, enabled=True):
    return lp.LearnerInputs(enabled=enabled, samples=5, gate=lambda n: n >= 10, walked=None,
                            blocked_by=blocked, rate_per_day=None)
outs = [lp.learner_progress(inputs(b)) for b in ("colder", "darker", "sunnier")]
outs += [lp.learner_progress(inputs(), (r, None)) for r in
         (boost.FREEZE_REASON, learning_freeze.REASON_VENTILATION, "stale:room_temperature_entity")]
outs += [lp.learner_progress(inputs(enabled=False)), lp.learner_progress(inputs())]
produced = {o["waiting_for"] for o in outs if o["waiting_for"] is not None}
phases = {o["phase"] for o in outs}
print(f"RESULT undocumented={len(produced - listed)}")
print(f"RESULT never_produced={len(listed - produced)}")
print(f"RESULT null_phases_unlisted={len(phases - phases_listed)}")
print("produced:", sorted(produced), "listed:", sorted(listed))
