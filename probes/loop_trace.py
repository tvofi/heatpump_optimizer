#!/usr/bin/env python3
"""One house of house_loop.py plan by plan: from the states one tree's day runs through, what each tree plans, and how the head scores both.

  python3 loop_trace.py walk KIND K PATH.pkl         in the tree whose day is followed: its states and its plans
  python3 loop_trace.py plan PATH.pkl PLANS.json     in the other tree: its plans from the same states
  python3 loop_trace.py judge PATH.pkl PLANS.json    in the head: both plans of every state on the head's own walk and objective
"""
import json
import os
import pickle
import sys
from dataclasses import replace
from unittest import mock

for _n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_n, "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [".", "tests", "custom_components", "tests/hastub", "dev/audit/harnesses", HERE]
import numpy as np  # noqa: E402

import house_loop as hl  # noqa: E402
import profiles  # noqa: E402
import r13_hot_water_step as hs  # noqa: E402

REAL_INPUTS = profiles.solve_inputs


def series(res):
    dhw = np.asarray(res.dhw_power_schedule, dtype=float)
    return np.asarray(res.power_schedule, dtype=float).tolist(), (dhw if dhw.size else np.zeros(hs.N)).tolist()


def walk(kind, k, path):
    h, seed = hl.drawn(kind, int(k))
    asked, plans, real = [], [], hs.built

    def built(*a):
        opt, *rest = real(*a)
        inner = opt.optimize

        def optimize(inputs):
            res = inner(inputs=inputs)
            plans.append(series(res))
            return res
        opt.optimize = optimize
        return (opt, *rest)
    with mock.patch.object(hs, "built", built), mock.patch.object(profiles, "solve_inputs", lambda **kw: asked.append(kw) or REAL_INPUTS(**kw)):
        row = hl.loop(h, seed)
    with open(path, "wb") as out:
        pickle.dump((h, seed, asked, plans), out)
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items() if k != "house"})


def plan(path, out):  # the pickle is this script's own, written by `walk` a moment before: never read one from elsewhere
    h, seed, asked, _ = pickle.load(open(path, "rb"))
    opt = hs.built(h, seed)[0]
    json.dump([series(opt.optimize(inputs=REAL_INPUTS(**kw))) for kw in asked], open(out, "w"))


def judge(path, other):
    from heatpump_optimizer import optimizer as om
    from heatpump_optimizer.thermal_model import WeatherSeries
    h, seed, asked, own = pickle.load(open(path, "rb"))
    theirs, opt = json.load(open(other)), hs.built(h, seed)[0]
    two, real, rows = opt.model.params.two_zone_enabled, om._played_plan, []
    print(h, seed, "\nat   | score: base's plan, head's less base's | first 3 h: SEK, K h under 20.5 | 24 h: SEK, K h under 20.5, rooms' end, buffer's end, hot-water kWh | same hot water")
    for i, (kw, mine, old) in enumerate(zip(asked, own, theirs)):
        calls = []
        with mock.patch.object(om, "_played_plan", lambda *a, **k: calls.append(a) or real(*a, **k)):
            opt.optimize(inputs=REAL_INPUTS(**kw))

        def read(space, dhw):
            space, dhw = np.asarray(space), np.asarray(dhw)
            args, held = calls[-1][:5], calls[-1][5]
            got = real(*args, replace(held, space=space, dhw=dhw), space)
            clock = (i * hl.EVERY + np.arange(hs.N)) * hs.DT % 24
            path_ = opt.model.simulate_trajectory_with_dhw(
                kw["initial_state"], space, dhw, WeatherSeries(outdoor_temps=kw["outdoor_temps"]), step_hours=clock, dt_hours=hs.DT)
            rooms = np.minimum(path_[2], path_[3])[1:] if two else np.asarray(path_[0])[1:]
            sek, cold = np.asarray(kw["prices"]) * (space + dhw) * hs.DT, np.maximum(20.5 - rooms, 0.0) * hs.DT
            n = hl.EVERY
            return np.array([float(got[0].total) + float(got[1]), sek[:n].sum(), cold[:n].sum(), sek.sum(), cold.sum(), rooms[-1], np.asarray(path_[1])[-1], dhw.sum() * hs.DT])
        a, b = read(*old), read(*mine)
        d = b - a
        rows.append(d)
        print(f"{i * hl.EVERY * hs.DT:4.1f} h | {a[0]:9.2f} {d[0]:+8.3f} | {a[1]:6.2f} {d[1]:+6.2f}  {a[2]:6.2f} {d[2]:+6.2f} | {a[3]:6.2f} {d[3]:+6.2f}  {a[4]:6.2f} {d[4]:+6.2f}  "
              f"{a[5]:5.2f} {d[5]:+5.2f}  {a[6]:5.2f} {d[6]:+5.2f}  {a[7]:5.2f} {d[7]:+5.2f} | {old[1] == mine[1]}", flush=True)
    rows = np.array(rows)
    print(f"RESULT plans={len(rows)} scored_worse={int(np.sum(rows[:, 0] > 0.02))} scored_better={int(np.sum(rows[:, 0] < -0.02))} "
          f"mean: score {rows[:, 0].mean():+.3f}, first 3 h {rows[:, 1].mean():+.3f} SEK {rows[:, 2].mean():+.3f} K h, 24 h {rows[:, 3].mean():+.3f} SEK {rows[:, 4].mean():+.3f} K h")


if __name__ == "__main__":
    dict(walk=walk, plan=plan, judge=judge)[sys.argv[1]](*sys.argv[2:])
