#!/usr/bin/env python3
"""The no-rise verdict against a pump that obeys, and one whose charge never reaches the tank.
Each planned hot-water step is run on the plan's own tank minute by minute; its heat reaches the sensor DELAY minutes late.
now: flat over the step. planned: flat, and the plan's walk rises 0.5 K in the step. wait: as planned, and flat still one step later.
Command: PYTHONPATH=tests/hastub python3 spike/verdict.py"""
import os, sys
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import bench2 as B
from heatpump_optimizer import thermal_model as T
from heatpump_optimizer.duty_ledger import TANK_RISE_C as RISE
from profiles import solve_inputs


def run(house):
    opt, st, price, outdoor = B.build(house, 1)
    r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor, start_time=B.START))
    p, m, dhw = opt.model.params, opt.model, np.array(r.dhw_power_schedule, float)
    store, hrs = p.dhw_store, (B.START.hour + B.START.minute / 60 + np.arange(96) / 4) % 24
    draws = [m.dhw_draw_rate(float(h)) for h in hrs]
    plan = np.asarray(m.simulate_dhw_only(st.dhw_temperature, dhw, outdoor, np.array(draws)))
    on, out = dhw > 1e-6, []
    for delay, works in ((0, 1), (5, 1), (10, 1), (0, 0), (10, 0)):
        t, pipe, seen = st.dhw_temperature, [0.0] * delay, [st.dhw_temperature]
        for k in range(96 * 15):
            i = k // 15
            pipe.append(works * T.dhw_charge_kw(m, t, dhw[i], float(outdoor[i])) if on[i] else 0.0)
            t = T.store_step(store, t, T.outlet_bounded_kw(p, store, pipe.pop(0), t, 1 / 60), draws[i], store.ambient_c, 1 / 60)[0]
            seen.append(t)
        seen = np.array(seen)
        opened, closed = seen[np.arange(96) * 15], seen[np.arange(1, 97) * 15]
        later = np.array([seen[i * 15: min((i + 2) * 15, 1440) + 1].max() for i in range(96)])
        flat, due = closed - opened < RISE, np.diff(plan) >= RISE
        starts = np.flatnonzero(on & ~np.r_[False, on[:-1]]); ends = [next((j for j in range(s, 96) if not on[j]), 96) for s in starts]
        hit = lambda v: sum(bool(v[a:b].any()) for a, b in zip(starts, ends))
        rules = (on & flat, on & flat & due, on & due & (later - opened < RISE))
        out.append([int(on.sum()), len(starts)] + [x for v in rules for x in (int(v.sum()), hit(v))])
    return out


if __name__ == "__main__":
    hs = [(s, two, 250.0, 0.15, 3.0, None, o) for s in B.STORES for two in (False, True) for o in (-12.0, 4.0)]
    with ProcessPoolExecutor(2) as ex:
        tot = np.sum(list(ex.map(run, hs)), axis=0)
    for (d, w), v in zip(((0, 1), (5, 1), (10, 1), (0, 0), (10, 0)), tot):
        print(f"RESULT delay={d:2d} min pump={'heats' if w else 'no heat'} steps={v[0]} charges={v[1]} no-rise steps/charges now={v[2]}/{v[3]} planned={v[4]}/{v[5]} wait={v[6]}/{v[7]}")
