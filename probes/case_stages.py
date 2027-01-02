#!/usr/bin/env python3
"""One solve of a traced day (loop_trace.py walk), stage by stage: what each stage of the hot-water plan hands on, and what its tank misses.

  python3 case_stages.py PATH.pkl INDEX [LABEL]      in each tree, from its root
"""
import os
import pickle
import sys
from unittest import mock

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import r13_hot_water_step as hs  # noqa: E402
from profiles import solve_inputs  # noqa: E402
from heatpump_optimizer import dhw_charges as dc, dhw_planner as dp, dhw_start as ds  # noqa: E402

np.set_printoptions(linewidth=220, precision=2, suppress=True)
h, seed, asked, own = pickle.load(open(sys.argv[1], "rb"))  # this probe's own file, never one from elsewhere
kw = asked[int(sys.argv[2])]
opt = hs.built(h, seed)[0]
builds = []
real = {n: getattr(dc, n) for n in ("commit_charges", "hold_to_the_hour", "place_startable") if hasattr(dc, n)}
if hasattr(dc, "settle"):
    real["settle"] = dc.settle


def brief(plan):
    on = np.flatnonzero(np.asarray(plan) > 0)
    runs, out = np.split(on, np.flatnonzero(np.diff(on) > 1) + 1) if on.size else [], []
    for r in runs:
        out.append(f"{r[0]}-{r[-1]}:" + ",".join(f"{plan[i]:.2f}" for i in r))
    return " | ".join(out)


def ship(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running=True):
    def missed(p):
        temps = planner._ctx_temps(store[0], *store[1:], np.asarray(p, dtype=float))
        need = np.minimum(np.asarray(limits[0], dtype=float), np.asarray(limits[1], dtype=float))
        gaps = np.maximum(need - temps[1:], 0.0)
        gaps[gaps <= 0.05] = 0.0
        idle = (np.asarray(p) > 0) & ~ds.startable_steps(np.asarray(p, dtype=float), temps, start_below, charge_running)
        return f"misses {gaps.sum():8.3f} K steps at {np.flatnonzero(gaps).tolist()[:14]} deepest {gaps.max():.2f}; idle steps {np.flatnonzero(idle).tolist()[:12]}; kWh {np.sum(p) * 0.25:.2f}; SEK {np.sum(store[0].prices * p) * 0.25:.3f}"
    rows = [("as built", np.array(plan, dtype=float))]
    wrapped = {}
    for name, fn in real.items():
        def spy(*a, _fn=fn, _name=name, **k):
            got = _fn(*a, **k)
            if isinstance(got, np.ndarray) and got.shape == np.shape(plan):
                rows.append((_name, np.array(got)))
            return got
        wrapped[name] = spy
    with mock.patch.multiple(dc, **wrapped):
        out = SHIP(planner, plan, store, limits, forced_off, start_below, space_demand, charge_running)
    rows.append(("shipped", np.array(out)))
    builds.append(([(n, missed(p), brief(p)) for n, p in rows], np.array(out), np.asarray(limits[0], dtype=float), None if start_below is None else np.asarray(start_below, dtype=float)))
    return out


SHIP = dp.ship_charges
with mock.patch.object(dp, "ship_charges", ship):
    res = opt.optimize(inputs=solve_inputs(**kw))
dhw = np.asarray(res.dhw_power_schedule, dtype=float)
state = kw["initial_state"]
print(f"== {sys.argv[3] if len(sys.argv) > 3 else ''} tank {state.dhw_temperature:.2f}, under way {state.dhw_charge_under_way}, hysteresis {state.dhw_start_hysteresis_k}, builds {len(builds)}")
shown = None
for i, (rows, out, need, below) in enumerate(builds):
    mark = "PUBLISHED" if np.allclose(out, dhw, atol=1e-6) else ""
    if not mark and i not in (0, len(builds) - 1):
        continue
    if shown is not None and np.allclose(shown, out, atol=1e-9):
        continue
    shown = out
    print(f"-- build {i} {mark}")
    for name, text, plan in rows:
        print(f"   {name:17s} {text}\n       {plan}")
need, below = builds[-1][2:]
print("need  ", need[::4])
print("start ", None if below is None else below[::4])
req = np.asarray(res._dhw_requirement, dtype=float)
tank = np.asarray(res.dhw_temp_trajectory, dtype=float)
gaps = np.maximum(req - tank[1:], 0.0)
gaps[gaps <= 0.05] = 0
print("published: misses", round(float(gaps.sum()), 3), "K steps at", np.flatnonzero(gaps).tolist()[:20], "| tank", tank[::4])
print("  ", brief(dhw))
