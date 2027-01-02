"""One plan of the hot water alone, tank 50 C: today's parameters and the held tank's, with a disinfection cycle due and not due.

Command (root of a tree with prototype.patch): PYTHONPATH=tests:tests/hastub python3 spike/due.py
Metrics: planned hot-water kWh, the cycle's step, the highest planned tank temperature, predicted and comparison cost of the same solve.
Null control: not due and held: 0 kWh, no cycle step.
"""
import os, sys
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
from dataclasses import fields, replace
from datetime import timedelta
import numpy as np
from handback import START, house, series
from profiles import solve_inputs
from heatpump_optimizer import hybrid_source as hs
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel


def main():
    for windows in (True, False):
        p, cfg, st = house(windows, 2.0)
        legio = {f.name: getattr(p, f.name) for f in fields(p) if "legionella" in f.name}
        if windows:
            print("parameters", legio)
        price, outdoor = series(0, 2.0, 96)
        pins = np.full(96, np.nan)
        pins[20:24] = 1.0
        for held in (False, True):
            q = replace(p, **hs.HELD_TANK) if held else p
            r = HeatPumpOptimizer(ThermalModel(q), cfg).optimize(inputs=solve_inputs(
                initial_state=replace(st, dhw_temperature=50.0, dhw_hours_since_legionella=24.0), prices=price, outdoor_temps=outdoor,
                start_time=START + timedelta(0), space_blocked=True, dhw_pins=pins))
            dw = np.asarray(r.dhw_power_schedule, dtype=float)
            print(f"windows={windows} hour 5 to 6 pinned on by hand held={held!s:5} kWh={dw.sum() * 0.25:5.2f} steps={np.nonzero(dw > 0)[0].tolist()[:12]}")
        for since in (24.0, 2000.0):
            for held in (False, True):
                q = replace(p, **hs.HELD_TANK) if held else p
                r = HeatPumpOptimizer(ThermalModel(q), cfg).optimize(inputs=solve_inputs(
                    initial_state=replace(st, dhw_temperature=50.0, dhw_hours_since_legionella=since), prices=price, outdoor_temps=outdoor,
                    start_time=START + timedelta(0), space_blocked=True))
                dw = np.asarray(r.dhw_power_schedule, dtype=float)
                tank = np.asarray(r.dhw_temp_trajectory, dtype=float)
                info = {k: getattr(r, k) for k in vars(r) if "legionella" in k}
                print(f"windows={windows} hours since a cycle={since:6.0f} held={held!s:5} kWh={dw.sum() * 0.25:5.2f} steps={np.nonzero(dw > 0)[0].tolist()[:12]} "
                      f"tank max={np.nanmax(tank):5.1f} end={tank[-1]:5.1f} predicted={r.predicted_cost:6.2f} comparison={r.baseline_cost:6.2f} {info}")


if __name__ == "__main__":
    main()
