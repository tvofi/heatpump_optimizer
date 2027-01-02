#!/usr/bin/env python3
"""The parts of the objective for the two plans of one house (houses_read.py), and for each plan's rooms beside the other's hot water.

  python3 score_parts.py BASE.json HEAD.json K       from the root of the tree that judges
"""
import dataclasses
import json
import os
import sys
from unittest import mock

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import houses_read as hr  # noqa: E402,F401  sets how the harness builds these houses
import r13_hot_water_step as hs  # noqa: E402
from heatpump_optimizer import optimizer as om  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries  # noqa: E402

np.set_printoptions(linewidth=230, precision=2, suppress=True)
old, new = (json.load(open(f))[int(sys.argv[3])] for f in sys.argv[1:3])
real, calls = om._played_plan, []
with mock.patch.object(om, "_played_plan", lambda *a, **k: calls.append(a) or real(*a, **k)):
    opt, state, price, outdoor, res, _cpu, _score = hs.solved(old["house"], old["seed"])
hs_calls = calls[-1]
print(old["house"], "seed", old["seed"])
plans = {n: (np.asarray(p["space"]), np.asarray(p["dhw"])) for n, p in (("base", old), ("head", new), ("now", dict(space=res.power_schedule, dhw=res.dhw_power_schedule)))}
for name, (space, dhw) in {**plans, "base rooms, head water": (plans["base"][0], plans["head"][1]), "head rooms, base water": (plans["head"][0], plans["base"][1])}.items():
    got = real(*hs_calls[:5], dataclasses.replace(hs_calls[5], space=space, dhw=dhw), space)
    walk = opt.model.simulate_trajectory_with_dhw(state, space, dhw, WeatherSeries(outdoor_temps=outdoor), step_hours=np.arange(hs.N) * hs.DT % 24, dt_hours=hs.DT)
    rooms = np.asarray(walk[0])[1:]
    parts = {k: round(float(v), 3) for k, v in vars(got[0]).items() if np.ndim(v) == 0 and v is not None and not isinstance(v, (str, bool))} if hasattr(got[0], "__dict__") else \
        {k: round(float(getattr(got[0], k)), 3) for k in getattr(got[0], "__slots__", getattr(got[0], "_fields", ())) if np.ndim(getattr(got[0], k)) == 0 and getattr(got[0], k) is not None}
    print(f"{name:24s} V {float(got[0].total):.3f} breach {float(got[1]):.3f} sum {float(got[0].total) + float(got[1]):.3f}; rooms {rooms.min():.2f} to {rooms.max():.2f}, over 23 C {np.maximum(rooms - 23.0, 0).sum() * hs.DT:.2f} K h; "
          f"buffer to {np.asarray(walk[1]).max():.2f}; space {space.sum() * hs.DT:.2f} kWh {np.sum(space * price) * hs.DT:.2f} SEK; water {dhw.sum() * hs.DT:.2f} kWh {np.sum(dhw * price) * hs.DT:.2f} SEK")
    print("    ", parts)
print("rooms' power, base", plans["base"][0])
print("rooms' power, head", plans["head"][0])
