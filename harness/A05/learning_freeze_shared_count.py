#!/usr/bin/env python3
"""A05 D5 harness: learning_freeze._shared's docstring says "The nine reasons every kind but the
delivered ratio answers"; drive _shared and count the reasons it returns.

Run from the tree root: PYTHONPATH=tests/hastub python3 <this> --root .
Key: values learning_freeze._shared RETURNS (ROOM_AIR sample, key "room") over one Facts per
producer the coordinator feeds it: external heat; each PumpSignals.freeze_reason (pump_signals
FREEZE_OFFLINE/FAULT/COOLING); defrosting; an unusable keyed reading; ventilation; the boost freeze
(boost.FREEZE_REASON); each _tail_freeze producer (early_cutoff.FREEZE_CUT, supply_hold.FREEZE_HELD,
frost_hold.FREEZE_FROST, thermal_model.UNMETERED_POWER_FREEZE). Counted two ways: distinct reason
codes (a keyed reading counted once) and distinct branches of _shared (one per Facts field).
mismatch = 1 when the stated number equals neither count.
Null control: reason(...) for Sample.DELIVERED_RATIO with defrosting set returns None -- the
docstring's "the delivered ratio answers its own reason alone ... exempts defrosting".
"""
import argparse, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root); sys.path.insert(0, os.path.join(root, "tests/hastub")); sys.path.insert(0, root)
from custom_components.heatpump_optimizer import (boost, early_cutoff, frost_hold, learning_freeze as lf,
                                                  pump_signals as ps, supply_hold, thermal_model)
F = lf.Facts
cases = {"external_heat": [F(external_heat=True)],
         "signals": [F(signals=s) for s in (ps.FREEZE_OFFLINE, ps.FREEZE_FAULT, ps.FREEZE_COOLING)],
         "defrosting": [F(defrosting=True)], "unusable": [F(unusable={"room": "stale"})],
         "ventilation": [F(ventilation=True)], "boost": [F(boost=boost.FREEZE_REASON)],
         "tail": [F(tail=t) for t in (early_cutoff.FREEZE_CUT, supply_hold.FREEZE_HELD, frost_hold.FREEZE_FROST,
                                      thermal_model.UNMETERED_POWER_FREEZE)]}
codes = set(); branches = 0
for field, facts in cases.items():
    got = {lf._shared(f, ("room",), lf.Sample.ROOM_AIR) for f in facts} - {None}
    branches += bool(got); codes |= got
src = open(os.path.join(root, "custom_components/heatpump_optimizer/learning_freeze.py"), encoding="utf-8").read()
words = {"five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}
m = re.search(r'"""The (\w+) reasons every kind but the delivered ratio answers', src)
stated = words.get(m.group(1), -1) if m else -1
null = lf.reason(F(defrosting=True), (), lf.Sample.DELIVERED_RATIO)
print(f"RESULT distinct_codes={len(codes)}")
print(f"RESULT branches={branches}")
print(f"RESULT stated={stated}")
print(f"RESULT mismatch={int(stated not in (len(codes), branches))}")
print(f"RESULT null_delivered_ratio_exempt={int(null is None)}")
print("codes:", sorted(codes))
