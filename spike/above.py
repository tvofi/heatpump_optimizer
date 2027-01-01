#!/usr/bin/env python3
"""A need above the pump's outlet limit: what the plan misses against the least any plan can miss.
The least: the tank walked with the pump's full power on hot water in every step (rooms ignored).
Command: PYTHONPATH=tests/hastub python3 spike/above.py"""
import os, sys
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np
import bench2 as B, arms2
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
from profiles import solve_inputs


def run(job):
    store, two, outlet, low, arm = job
    opt, st, price, outdoor = B.build((store, two, 250.0, 0.15, 3.0, outlet, -5.0), 0)
    opt = HeatPumpOptimizer(ThermalModel(replace(opt.model.params, dhw_min_temp=low)), opt.config)
    st = replace(st, dhw_temperature=min(50.0, outlet))
    p = opt.model.params
    hrs = (B.START.hour + B.START.minute / 60 + np.arange(96) / 4) % 24
    arms2._SOLVE["now"] = (st.dhw_temperature, hrs, 0.25)
    with arms2.ARMS[arm]():
        r = opt.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor, start_time=B.START))
    need, w = np.asarray(opt._dhw_requirement, float), WeatherSeries(outdoor_temps=outdoor)
    tank = lambda sp, dw: np.asarray(opt.model.simulate_trajectory_with_dhw(st, sp, dw, w, step_hours=hrs, dt_hours=.25).dhw)[1:]
    miss = lambda t: float(np.maximum(need - t - .05, 0).sum() / 4)
    sp, dw = np.array(r.power_schedule, float), np.array(r.dhw_power_schedule, float)
    return miss(tank(sp, dw)), miss(tank(0 * sp, np.full(96, p.max_electrical_power))), float(need.max()), float(dw.sum() / 4), float((price * (sp + dw)).sum() / 4)


if __name__ == "__main__":
    cases = [(s, two, o, low) for s in ("separate", "layered", "uniform") for two in (False,) for o, low in ((45.0, 42.0), (47.0, 42.0), (50.0, 45.0))]
    got = {}
    with ProcessPoolExecutor(4) as ex:
        js = [(*c, a) for c in cases for a in ("base", "within", "settle")]
        got = dict(zip(js, ex.map(run, js)))
    for c in cases:
        b, n, z = (got[(*c, x)] for x in ("base", "within", "settle"))
        print(f"{c[0]:9s} {'two' if c[1] else 'one'} outlet={c[2]} tap_min={c[3]} need_max={b[2]:.1f} miss base={b[0]:.2f} within={n[0]:.2f} settle={z[0]:.2f} least={b[1]:.2f} dhw_kwh {b[3]:.1f} {n[3]:.1f} {z[3]:.1f} sek {b[4]:.2f} {n[4]:.2f} {z[4]:.2f}")
