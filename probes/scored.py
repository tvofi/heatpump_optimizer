#!/usr/bin/env python3
"""Two plans of one house of houses_read.py (one from each tree) under this tree's own objective: what each part says, step by step.

  python3 scored.py BASE.json HEAD.json K      K = the place in the set; from the root of the tree that judges
  python3 scored.py BASE.json HEAD.json worst  the house the tree scores furthest up
"""
import json
import os
import sys

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import houses_read as hr  # noqa: E402,F401  sets how the harness builds these houses
import r13_hot_water_step as hs  # noqa: E402
from heatpump_optimizer import dhw_charges as dc  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries  # noqa: E402

np.set_printoptions(linewidth=230, precision=2, suppress=True)
pairs = list(zip(*(json.load(open(f)) for f in sys.argv[1:3]), strict=True))
if sys.argv[3] == "worst":
    k = max(range(len(pairs)), key=lambda i: hs.judged(pairs[i])["score"])
else:
    k = int(sys.argv[3])
old, new = pairs[k]
h = old["house"]
print(k, h, "seed", old["seed"])
opt, state, price, outdoor, res, _cpu, _score = hs.solved(h, old["seed"])
need = res._dhw_requirement
print("judged", {n: v for n, v in hs.judged((old, new)).items() if n not in ("house",)})
print("need, every second step", np.asarray(need, dtype=float)[::2])
owed = getattr(need, "owed", None)
if owed is not None:
    print("owed, every second step", np.asarray(owed, dtype=float)[::2])
for name, plan in (("base", old), ("head", new)):
    space, dhw = np.asarray(plan["space"]), np.asarray(plan["dhw"])
    walk = np.asarray(opt.model.simulate_trajectory_with_dhw(state, space, dhw, WeatherSeries(outdoor_temps=outdoor), step_hours=np.arange(hs.N) * hs.DT % 24, dt_hours=hs.DT)[4])
    on = np.flatnonzero(dhw > 0)
    runs = np.split(on, np.flatnonzero(np.diff(on) > 1) + 1) if on.size else []
    gaps, still = np.maximum(dc.hot_water_gaps(need, walk), 0.0), np.maximum(dc.owed_gaps(need, walk), 0.0)
    print(f"{name}: charges", " | ".join(f"{r[0]}-{r[-1]}:" + ",".join(f"{dhw[i]:.2f}" for i in r) for r in runs))
    print(f"  tank every second step {walk[1::2]}")
    print(f"  under the need {gaps.sum():.3f} K steps, still owed {still.sum():.3f} K steps, hottest {walk.max():.2f}, water {np.sum(dhw * price) * hs.DT:.3f} SEK, {np.sum(dhw) * hs.DT:.2f} kWh")
    print(f"  owed at {[(int(i), round(float(still[i]), 2)) for i in np.flatnonzero(still > 0.01)][:40]}")
