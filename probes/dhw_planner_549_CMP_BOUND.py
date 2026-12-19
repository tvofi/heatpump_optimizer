"""Probe: dhw_planner.py:549 CMP_BOUND (DhwPlanner._dhw_legionella_due, 'interval_hours > 0' -> '>= 0').

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/dhw_planner_549_CMP_BOUND.py
Instrumented: DhwPlanner._dhw_legionella_due on the tests/guard_pins.py _sve_due shape (200 L tank,
  96 x 15 min horizon, one cheap step at 40), with dhw_legionella_interval_days = 0 (the only value
  where the arms differ), legionella enabled, tank 50 C, 20 h since the last cycle.
Metric keys: due/hour/step = the (due, hour, step) tuple the stage returns (it sets the step's
  ready temperature to the disinfection temperature and drives the boost).
Arms: orig, mutant, null (comment-only edit); a control row at interval 7 days for each arm.
"""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

F = "custom_components/heatpump_optimizer/dhw_planner.py"
L = 549
OLD = "            and interval_hours > 0"
ARMS = {"orig": None, "mutant": "            and interval_hours >= 0", "null": OLD + "  # probe-null"}
N, DT = 96, 0.25


def due(mod, days):
    p = ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3,
                          dhw_legionella_enabled=True, dhw_legionella_interval_days=days)
    pl = mod.DhwPlanner(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15), None, None)
    h = types.SimpleNamespace(initial_state=ThermalState(dhw_temperature=50.0, dhw_hours_since_legionella=20.0),
                              n_steps=N, dt=DT, outdoor_temps=np.zeros(N), humidity=None)
    prices = np.where(np.arange(N) == 40, 0.1, 2.0)
    ready = np.zeros(N)
    out = pl._dhw_legionella_due(h, params=p, hours_mod=np.arange(N) * DT % 24.0, draw_rates=np.zeros(N),
                                 ready_temps=ready, p_dhw_run=4.0, dhw_prices=prices)
    return out, float(ready.max())


for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    (d, hr, st), rmax = due(mod, 0.0)
    print(f"RESULT {arm}.interval0 due={d} hour={hr} step={st} max_ready_temp={rmax}")
    (d, hr, st), rmax = due(mod, 7.0)
    print(f"RESULT {arm}.interval7 due={d} hour={hr} step={st}")
