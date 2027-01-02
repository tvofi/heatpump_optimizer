#!/usr/bin/env python3
"""The houses in which `hold_to_the_hour` leaves charges the pump will not start, stage by stage.

  PYTHONPATH=tests:tests/hastub python3 hold_case.py [steps]      from the root of a tree that holds the group's harness

Each line: what the stage was given and what it gave; `lost` charges the pump does not start, `planned` K steps missed in the plan, `missed` as the
pump runs it (the charges it does not start taken out), `deep` the deepest of those misses, K. With `steps`, the steps around the change.
"""
import os
import sys
from dataclasses import replace
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import stages  # noqa: E402
from heatpump_optimizer import dhw_charges as dc  # noqa: E402

CASES = [
    ({"store": "uniform", "two": True, "litres": 250.0, "loss": 0.15, "pump": 2.5, "outlet": None, "out_c": 4.0, "since_h": 24.0, "limited": False}, 54, 7.0, False, 38.0, 3.0),
    ({"store": "layered", "two": False, "litres": 120.0, "loss": 0.15, "pump": 3.0, "outlet": None, "out_c": 12.0, "since_h": 200.0, "limited": False}, 23, 2.0, True, 42.0, 1.0),
]


def main():
    steps = "steps" in sys.argv[1:]
    for job in CASES:
        h, seed, hyst, running, tank, cost = job
        print(f"{h} seed {seed} hysteresis {hyst} tank {tank} charge running {running} start cost {cost}")
        kept = {}

        def spy(plan, walk, need, ceiling, lowest, least, may_charge, clamp, highest, forced_off=None, _real=stages.REAL["hold_to_the_hour"]):
            out = _real(plan, walk, need, ceiling, lowest, least, may_charge, clamp, highest, forced_off)
            kept.update(before=np.array(plan), after=np.array(out), walk=walk, need=np.array(need), ceiling=np.array(ceiling), least=least)
            return out

        real = dict(stages.REAL)
        stages.REAL["hold_to_the_hour"] = spy
        try:
            rows = stages.one(*job)
            ctx = [r for r in stages.LOG if r[0] == "ctx"][-1]
        finally:
            stages.REAL.update(real)
        for name, before, after in rows:
            print("  ", name, {k: (round(before[k], 2), round(after[k], 2)) if not isinstance(before[k], bool) else (before[k], after[k]) for k in before})
        if steps and kept:
            b, a, walk = kept["before"], kept["after"], kept["walk"]
            tb, ta = walk(b), walk(a)
            below = ctx[4]
            moved = np.flatnonzero(b != a)
            print(f"   least level {kept['least']:.2f} kW; steps changed {moved.tolist()}")
            for i in range(max(0, int(moved[0]) - 2), min(b.size, int(moved[-1]) + 34)) if moved.size else ():
                print(f"    step {i:2d} plan {b[i]:.2f} -> {a[i]:.2f} kW, opens at {tb[i]:.2f} -> {ta[i]:.2f}; starts under {np.broadcast_to(below, b.shape)[i]:.2f}, need at its end {kept['need'][i]:.2f}, ceiling {kept['ceiling'][i]:.2f}")


if __name__ == "__main__":
    main()
