#!/usr/bin/env python3
"""D6-s3 part 2: does a due 60 C cycle on a combi store fail in hard cold and complete when milder?

Metric: grid cells where the planned hot-water layer stays under 59.5 C over two cold days and reaches it over two mild ones.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/combi_grid.py
Expected (exact): see combi_grid.log. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, cloud box B3, 4 cores, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v, "1")
import importlib, itertools, sys
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [".", "custom_components", "tests"]
import harness, golden, numpy as np  # noqa: E401,F401
M = lambda n: importlib.import_module("custom_components.heatpump_optimizer." + n)
T, O = M("thermal_model"), M("optimizer")
BASE = dict(dhw_enabled=True, dhw_min_temp=45.0, dhw_setpoint=50.0, dhw_windows=[(6.0, 9.0), (17.0, 22.0)], dhw_daily_consumption=150.0, dhw_legionella_enabled=True,
            dhw_legionella_temp=60.0, mixing_valve_mode="smart_write", cop_flow_carnot=True, one_store=True, combi_potable_volume_l=40.0, buffer_tank_volume=270.0, dhw_tank_volume=270.0)
GRID = list(itertools.product((3.0, 4.5, 6.0), (0.2, 0.3), (0.0, 0.6), (0.6, 0.85), (-22.0, 5.0)))


def run(c):
    kw, loss, below, eps, air = c
    p = T.ThermalParameters(**BASE, max_electrical_power=kw, heat_loss_coefficient=loss, dhw_charge_below=below, dhw_effectiveness=eps)
    s = T.ThermalState(room_temperature=20.5, slab_temperature=24.0, dhw_temperature=42.0, buffer_tank_temperature=38.0, outdoor_temperature=air, dhw_hours_since_legionella=190.0)
    r = O.HeatPumpOptimizer(T.ThermalModel(p), O.OptimizationConfig(horizon_hours=24.0)).optimize(inputs=golden.solve_inputs(initial_state=s, prices=np.full(96, 1.0), outdoor_temps=np.full(96, air),
        wind_speeds=np.zeros(96), precipitation=np.zeros(96), solar_radiation=np.zeros(96), start_time=golden.START))
    return round(float(np.max(r.dhw_temp_trajectory)), 1), round(float(np.min(r.room_temp_trajectory)), 1)


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: res = dict(zip(GRID, ex.map(run, GRID)))
    n = 0
    for c in GRID[::2]:
        cold, mild = res[c], res[c[:4] + (5.0,)]; n += cold[0] < 59.5 <= mild[0]
        print(f"pump {c[0]} kW, loss {c[1]}, charge_below {c[2]}, effectiveness {c[3]}: hottest water, coolest room cold {cold} mild {mild}")
    print(f"RESULT cold_fails_mild_completes={n} of {len(GRID) // 2} cells\nRESULT load1={os.getloadavg()[0]:.2f} load")
