"""A house whose pump names its duty (the duty slot: heating / idle / defrost), and a compressor that rests or defrosts between two reads.

cwd: a tree. Over the group's own rig (fixer_harness.py beside this file): N half hours; the sensor leaves "heating" for the last OFF of
every ON + OFF minutes. The draw and the heat of the rig stay its own means, so the house's true scale is 1 and every interval is space
heat alone. Null control: the same sensor that never changes.
usage: duty_sensor.py [N]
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
METER = {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}
HOUSES = {"one zone": {}, "heat meter": METER, "two zones": fh.FLOORS, "no tank": fh.NO_TANK}
CASES = {"never changes (control)": None, "rests 10 of 50 min": ("idle", 40, 10), "rests 15 of 35 min": ("idle", 20, 15),
         "rests 20 of 60 min, mild": ("idle", 40, 20), "defrosts 6 of 90 min": ("defrost", 84, 6), "defrosts 6 of 50 min": ("defrost", 44, 6)}


def one(house, case):
    pat = CASES[case]
    fh.SIGNALS.clear()
    fh.SIGNALS.update(BASE)
    fh.SIGNALS["rest"] = ("sensor.duty", pat[0] if pat else "idle", "heating")
    rig, by, off = fh.Rig(**{**HOUSES[house], "heat_pump_duty_entity": "sensor.duty"}), Counter(), False
    for _ in range(N):
        rig.cycle()
        a = he.meter_of(rig.co).attribution(rig.co._commanded_split())
        by[getattr(a, "by", "seen" if a.observed else "plan")] += 1
        first = int((rig.t - fh.START).total_seconds() // 60) + 7  # off the read's own minute
        for m in range(30 if pat else 0):
            rests = (first + m) % (pat[1] + pat[2]) >= pat[1]
            if rests is not off:
                off = rests
                rig.flag("rest", rests, rig.t + timedelta(minutes=m))
        rig.interval(None)
    rig.cycle()
    return f"{house:10} {case:25}: {fh.shown(rig.co._learned)}; intervals {dict(sorted(by.items()))}"


if __name__ == "__main__":
    for h in HOUSES:
        for c in CASES:
            if h in ("one zone",) or c in ("never changes (control)", "rests 15 of 35 min", "defrosts 6 of 90 min"):
                print(one(h, c), flush=True)
