"""Probe: dhw_planner.py:696 CMP_BOUND (DhwPlanner._dhw_legionella_ceilings, 'c_dhw > 0.0' -> '>= 0.0').

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/dhw_planner_696_CMP_BOUND_cdhw.py
Instrumented: DhwPlanner._dhw_legionella_ceilings called directly (tests/guard_pins.py _sve_ceil shape,
  cycle on step 40 of 96 x 15 min) with a store whose capacity_kwh_per_c is 0.0 (the only value
  where the arms differ; a ThermalParameters subclass overrides dhw_store, as guard_pins' lossless
  planner does). Metric: max of the returned max_temp, or the exception raised.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys, types
from dataclasses import replace
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, dhw_store_of  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

F = "custom_components/heatpump_optimizer/dhw_planner.py"
L = 696
OLD = "        if c_dhw > 0.0 and legionella_step is not None and n_steps > 0 and ("
ARMS = {"orig": None, "mutant": OLD.replace("c_dhw > 0.0", "c_dhw >= 0.0"), "null": OLD + "  # probe-null"}
N = 96


class P0(ThermalParameters):
    dhw_store = property(lambda self: replace(dhw_store_of(self), capacity_kwh_per_c=0.0))


for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    p = P0(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3)
    pl = mod.DhwPlanner(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15), None, None)
    h = types.SimpleNamespace(initial_state=ThermalState(dhw_temperature=48.0, dhw_hours_since_legionella=20.0),
                              n_steps=N, dt=0.25, outdoor_temps=np.zeros(N), humidity=None)
    try:
        r = pl._dhw_legionella_ceilings(h, params=p, draw_rates=np.zeros(N), floor_temps=np.full(N, 20.0),
                                        p_dhw_run=4.0, legionella_due=True, legionella_hour=10.0, legionella_step=40)
        print(f"RESULT {arm}.max_temp_max={float(r.max_temp.max())!r}")
    except Exception as err:  # noqa: BLE001
        print(f"RESULT {arm}.raised {type(err).__name__}: {err}")
