#!/usr/bin/env python3
"""R11-D0-SOLVER-BASINS-P2 carry 4 (r11-repair-3805 item 1ecbd3b9): does the
two-descent solve ship above one of its arms alone, and on which days.

Drives the golden priced-stops two-zone DHW cell (`cycling_cost` 0.5, stop
probability 0.3 per channel, 600 s off) at a constant outdoor temperature per
day, -10 to +10 degC in 2 degC steps. Each day is solved with
``optimizer._first_solve_branches`` forced True, so ``_lowest_arm`` runs the
both arm and each arm alone; ``_lowest_arm``'s stage callable is wrapped to record
each arm's first achieved objective. One ROW line per day:

  branch   production's own ``_first_solve_branches`` reading for this cell
           (False: the cycle ships the both arm with no comparison)

  both / operand / unpriced   each arm's achieved ``objective_value``

  first    the first space multi-start's objective at its returned x (the
           stage D0-s1-01 measures), on the both arm

  shipped  min(both, operand, unpriced): what a branched cycle ships

  excess   both - min(operand, unpriced); > 1e-9 is a day where the both arm
           alone ships above an arm's plan

A day with branch False and excess > 1e-9 is the open seam the carry names.
Null control: with the stop unpriced (`cycling_cost` 0, the ``flat`` row
mode) every arm is one descent and excess reads 0.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_two_descent_arm_scan.py [scan|null]

Count key: each arm's ``objective_value`` as ``_lowest_arm`` compares it. BLAS
dependent floats: run under ``tools/audit/seat/cloud-setup.sh`` and compare
runs from one kernel class. Writes nothing.
"""
import os
import sys
from unittest import mock

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
for sub in ("tests", "custom_components", os.path.join("tests", "hastub")):
    sys.path.insert(0, os.path.join(ROOT, sub))

import golden  # noqa: E402
from profiles import solve_inputs  # noqa: E402
import heatpump_optimizer.optimizer as m  # noqa: E402

PRICED = dict(two_zone=True, opt_overrides={
    "cycling_cost": 0.5, "duty_switch_stop_probability": (0.3, 0.3),
    "duty_switch_off_seconds": (600.0, 600.0)})
UNPRICED = dict(two_zone=True, opt_overrides={"cycling_cost": 0.0})
TEMPS = tuple(range(-10, 11, 2))


def day(spec, temp_c):
    s = golden.make(dhw=True, **spec)
    o = s["optimizer"]
    outdoor = np.full_like(np.asarray(s["outdoor"], float), float(temp_c))
    branch = {}
    seen = {}
    real_branches, real_lowest = m._first_solve_branches, m._lowest_arm
    real_ms = m._multi_start_minimize

    def first_call(objective, candidates, bounds, *a, **kw):
        res = real_ms(objective, candidates, bounds, *a, **kw)
        if "first" not in branch and kw.get("args"):
            branch["first"] = float(objective(np.asarray(res.x, float), *kw["args"]))
        return res

    def forced(opt, *a):
        branch.setdefault("prod", real_branches(opt, *a))
        return True

    def lowest(opt, through, flag):
        def recorded(arm, first):
            out = through(arm, first)
            seen.setdefault(arm, float(out.objective_value))
            return out
        return real_lowest(opt, recorded, flag)

    with mock.patch.object(m, "_first_solve_branches", forced), \
            mock.patch.object(m, "_lowest_arm", lowest), \
            mock.patch.object(m, "_multi_start_minimize", first_call):
        o.optimize(inputs=solve_inputs(
            initial_state=s["state"], prices=s["prices"], outdoor_temps=outdoor,
            wind_speeds=s["wind"], precipitation=s["rain"], solar_radiation=s["solar"],
            start_time=golden.START))
    return branch.get("prod"), branch.get("first"), seen


def main(argv):
    mode = argv[0] if argv else "scan"
    if mode not in ("scan", "null"):
        print(__doc__)
        return 2
    spec = PRICED if mode == "scan" else UNPRICED
    for temp_c in TEMPS:
        prod, first, seen = day(spec, temp_c)
        arms = [seen.get(a) for a in (m._BOTH, m._OPERAND, m._UNPRICED)]
        if None in arms:
            print(f"ROW {mode} t={temp_c:+d} branch={prod} arms={sorted(seen)} (no arm comparison ran)")
            continue
        both, operand, unpriced = arms
        excess = both - min(operand, unpriced)
        print(f"ROW {mode} t={temp_c:+d} branch={prod} first={first:.4f} both={both:.4f} "
              f"operand={operand:.4f} unpriced={unpriced:.4f} shipped={min(arms):.4f} "
              f"excess={excess:+.4f}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
