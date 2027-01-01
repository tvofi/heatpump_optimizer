#!/usr/bin/env python3
"""What the plan owes hour by hour against what its tank gives: schedule on, schedule off.

Command: PYTHONPATH=tests/hastub python3 spike/owed.py
"""
import os, sys
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import bench2 as B
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
from profiles import solve_inputs


def run(job):
    on, store, two = job
    opt, st, price, outdoor = B.build((store, two, 250.0, 0.25, 4.0, None, -12.0), 0)
    p = replace(opt.model.params, dhw_schedule_enabled=on)
    opt = HeatPumpOptimizer(ThermalModel(p), opt.config)
    r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor, start_time=B.START))
    hrs = (B.START.hour + B.START.minute / 60 + np.arange(96) / 4) % 24
    w = opt.model.simulate_trajectory_with_dhw(st, np.array(r.power_schedule), np.array(r.dhw_power_schedule), WeatherSeries(outdoor_temps=outdoor), step_hours=hrs, dt_hours=0.25)
    need, tank = np.asarray(opt._dhw_requirement, float), np.asarray(w.dhw)[1:]
    want = p.dhw_store.store_temp_for_tap(42.0)
    return job, want, hrs[::4], need[::4], tank[::4], np.array(r.dhw_power_schedule)[::4], p.dhw_windows, np.maximum(need - tank - .05, 0).sum() / 4, np.maximum(want - tank, 0).sum() / 4


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        for job, want, h, need, tank, kw, win, miss, und in ex.map(run, [(True, "layered", True), (False, "layered", True), (True, "separate", True), (False, "separate", True)]):
            print(job, f"store temperature a 42 C tap needs={want:.1f} windows={win} owed_miss={miss:.2f} store_under={und:.2f}")
            for n, v in (("hour", h), ("owed", need), ("tank", tank), ("kw", kw)):
                print("  ", n, " ".join(f"{x:5.1f}" for x in v))
