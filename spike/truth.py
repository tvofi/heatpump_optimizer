#!/usr/bin/env python3
"""Uniform stores: the plan made on the static charge (base) and on the walked one, both scored by the solve's own objective on the walked charge.
Command: PYTHONPATH=tests/hastub python3 spike/truth.py"""
import os, sys
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
from concurrent.futures import ProcessPoolExecutor
from unittest import mock
import numpy as np
import bench2 as B, arms2
from heatpump_optimizer import optimizer as O
from profiles import solve_inputs


def run(job):
    house, seed = job
    plans, real = {}, O._played_plan
    for arm in ("base", "walk"):
        opt, st, price, outdoor = B.build(house, seed)
        arms2._SOLVE["now"] = (st.dhw_temperature, (B.START.hour + B.START.minute / 60 + np.arange(96) * .25) % 24, .25)
        calls = []
        def spy(*a, **k):
            calls.append(a); return real(*a, **k)
        with arms2.ARMS[arm](), mock.patch.object(O, "_played_plan", spy):
            r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor, start_time=B.START))
            plans[arm] = np.array(r.power_schedule, float), np.array(r.dhw_power_schedule, float)
            if arm == "base":
                own = [real(*calls[-1][:5], *plans["base"], plans["base"][0]).objective_value]
            else:  # the last solve's objective, on the walked charge
                out = [(lambda q: q.objective_value + q.dhw_breach_cost)(real(*calls[-1][:5], s, d, s)) for s, d in (plans["base"], plans["walk"])]
    return house, seed, own[0], out


if __name__ == "__main__":
    js = [(h, s) for h in B.houses("stores") if h[0] == "uniform" and h[6] == -12.0 for s in range(3)]
    with ProcessPoolExecutor(4) as ex:
        got = list(ex.map(run, js))
    for h, s, own, (b, w) in got:
        print(h[1:2] + h[5:], s, f"static plan {b:.2f} walked plan {w:.2f} gain {b - w:+.2f} (the static plan's own belief, rooms only {own:.2f})")
    print("RESULT houses", len(got), "walked plan scores worse in", sum(w > b + 0.01 for *_, (b, w) in got), "better in", sum(w < b - 0.01 for *_, (b, w) in got))
