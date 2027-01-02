"""Round 2: every store payload of the quiet arms, one line each, to compare two trees and one tree with itself."""
import re
import sys

import s8
from s2 import FAULT

OUT = open(sys.argv[1], "w")
for d in ("off", "control"):
    f = {"cfg": {**FAULT["cfg"], "pump_duty_mode": d}, "states": FAULT["states"]}
    for name, k in (("no entity", {"duty": d}), ("no entity, solves 40", {"duty": d, "solve_min": 40}), ("quiet", f),
                    ("quiet, solves 40", {**f, "solve_min": 40}),
                    ("80-200", {**f, "actions": s8.acts((80, "on"), (200, "off"))}),
                    ("80-200, solves 40", {**f, "solve_min": 40, "actions": s8.acts((80, "on"), (200, "off"))})):
        s8.SEEN.clear()
        r = s8.show(f"{d} {name}", **k)
        for s in s8.SEEN:
            print(d, name, *(re.sub(r"rv_\d+", "E", str(x)) for x in s), file=OUT)
OUT.close()
