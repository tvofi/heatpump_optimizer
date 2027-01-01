"""A compressor that cycles: the pump's duty sensor says heating, idle, heating within a half hour. What do the learners fold?

cwd: a tree. Over the group's own rig (fixer_harness.py beside this file): N half hours, the sensor in the duty slot (heating / idle) or a
status sensor in the mode slot (Heat / Off), the compressor on for ON minutes and off for OFF. The power meter is the rig's mean of the
half hour, the house's true scale is 1. Null control: the same sensor that never changes.
usage: cyc.py [N]
"""
import os
import sys
from collections import Counter
from datetime import timedelta

sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import fixer_harness as fh  # noqa: E402

from heatpump_optimizer import heat_energy as he  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
BASE = dict(fh.SIGNALS)
SLOTS = {"duty slot": ({"heat_pump_duty_entity": "sensor.duty"}, ("sensor.duty", "idle", "heating")),
         "mode slot": ({"heat_pump_mode_entity": "sensor.duty"}, ("sensor.duty", "Off", "Heat"))}
PATTERNS = {"never off (control)": None, "on 90 off 30": (90, 30), "on 45 off 15": (45, 15), "on 40 off 10": (40, 10), "on 20 off 15": (20, 15)}


def one(slot, name):
    (cfg, sig), pat = SLOTS[slot], PATTERNS[name]
    fh.SIGNALS.clear()
    fh.SIGNALS.update({k: v for k, v in BASE.items() if k != "cooling" or slot != "mode slot"})
    fh.SIGNALS["cycle"] = sig
    rig, by, off = fh.Rig(**cfg), Counter(), False
    for _ in range(N):
        rig.cycle()
        a = he.meter_of(rig.co).attribution(rig.co._commanded_split())
        by[getattr(a, "by", "seen" if a.observed else "plan")] += 1
        first = int((rig.t - fh.START).total_seconds() // 60)
        for m in range(30 if pat else 0):
            idle = (first + m) % sum(pat) >= pat[0]
            if idle is not off:
                off = idle
                rig.flag("cycle", idle, rig.t + timedelta(minutes=m))
        rig.interval(None)
    rig.cycle()
    return f"{slot}, {name:20}: {fh.shown(rig.co._learned)}; intervals {dict(sorted(by.items()))}"


if __name__ == "__main__":
    for s in SLOTS:
        for p in PATTERNS:
            print(one(s, p), flush=True)
