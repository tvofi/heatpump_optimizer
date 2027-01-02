"""Finding 1 (b): one solve of a winter day at a running pump whose configured minimum is 2.5 kW, no power switch."""
import dataclasses, sys, copy, os
sys.path.insert(0, "dev/audit/harnesses")
import numpy as np
import r13_power_loop as h
import r13_power_loop_solve as s
LOW = float(os.environ.get("LOW", "2.5"))
old = h.solve_config
s.LEVEL_KW = LOW
for name in sys.argv[1:] or ["floor", "radiators", "buffer"]:
    over, dhw, plant, must = h.SETUPS[name]
    h.SETUPS[name] = (dict(over, heat_pump_min_power=LOW), dhw, plant, must)
    for arm in ("today", "rule", "whole"):
        whole = arm in ("whole",)
        h.solve_config = (lambda cfg, coord=None: dataclasses.replace(old(cfg, coord), clamp_planned_levels=True)) if whole else old
        r = s.solve(name, "today" if whole else arm, None)
        x = np.array(r["plan"][:96])
        part = (x > 0.01) & (x < LOW - 0.01)
        print(f"{name:10s} {arm:6s} level {r['level']}: {r['space_kwh']:.1f} kWh, runs {r['run_h']:.2f} h, steps under the minimum {int(part.sum())} of {int((x > 0.01).sum())},"
              f" a pump at its minimum there draws {float((LOW - x[part]).sum()) / 4:.1f} kWh more than booked, coldest {r['coldest_c']:.2f}  [{r['seconds']:.1f} s]", flush=True)
