#!/usr/bin/env python3
"""Two small proofs. (1) The lazy least-run stage ships the same bits for fewer tank steps (#5437).
(2) How many planned hot-water steps cannot show a rise in their own step, by the plan's own walk.
Command: PYTHONPATH=tests/hastub python3 spike/checks.py"""
import os, sys
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import bench2 as B, arms2
from heatpump_optimizer import dhw_planner as dp, duty_ledger
from heatpump_optimizer.thermal_model import WeatherSeries
from profiles import solve_inputs
RISE = duty_ledger.TANK_RISE_C


def run(job):
    house, arm = job
    opt, st, price, outdoor = B.build(house, 1)
    steps, inside = [0], [False]
    extend, stage = dp.DhwPlanner._dhw_extend_temps, arms2._lazy_min_run if arm == "lazy" else dp.DhwPlanner._apply_dhw_min_run
    def count(self, temps, at, plan, *a, **k):
        steps[0] += (len(plan) - at) if inside[0] else 0
        return extend(self, temps, at, plan, *a, **k)
    def staged(self, **k):
        inside[0] = True
        try: return stage(self, **k)
        finally: inside[0] = False
    dp.DhwPlanner._dhw_extend_temps, dp.DhwPlanner._apply_dhw_min_run = count, staged
    try:
        r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor, start_time=B.START))
    finally:
        dp.DhwPlanner._dhw_extend_temps = extend
    dhw, sp = np.array(r.dhw_power_schedule, float), np.array(r.power_schedule, float)
    hrs = (B.START.hour + B.START.minute / 60 + np.arange(96) / 4) % 24
    t = np.asarray(opt.model.simulate_trajectory_with_dhw(st, sp, dhw, WeatherSeries(outdoor_temps=outdoor), step_hours=hrs, dt_hours=.25).dhw)
    on = dhw > 1e-6
    return steps[0], dhw.tobytes() + sp.tobytes(), int(on.sum()), int((np.diff(t)[on] < RISE).sum())


if __name__ == "__main__":
    hs = [(s, two, 250.0, 0.15, 3.0, None, o) for s in B.STORES for two in (False, True) for o in (-12.0, 4.0)]
    with ProcessPoolExecutor(4) as ex:
        a, b = (list(ex.map(run, [(h, arm) for h in hs])) for arm in ("base", "lazy"))
    print(f"RESULT houses={len(hs)} same_bits={sum(x[1] == y[1] for x, y in zip(a, b))} stage_steps base={sum(x[0] for x in a)} lazy={sum(x[0] for x in b)}")
    print(f"RESULT planned hot-water steps={sum(x[2] for x in a)} of them with a planned rise under {RISE} K={sum(x[3] for x in a)}")
