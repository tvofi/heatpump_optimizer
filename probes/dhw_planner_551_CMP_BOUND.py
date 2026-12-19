"""Probe: dhw_planner.py:551 CMP_BOUND (DhwPlanner._dhw_legionella_due, 'n_steps > 0' -> '>= 0').

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/dhw_planner_551_CMP_BOUND.py
Instrumented: DhwPlanner._dhw_legionella_due with an EMPTY horizon (n_steps = 0, the only value
  where the arms differ), legionella enabled, 7-day interval, and the cycle overdue (200 h since the
  last one) or not (20 h). Metric: the returned (due, hour, step) or the exception raised.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402

F = "custom_components/heatpump_optimizer/dhw_planner.py"
L = 551
OLD = "            and n_steps > 0"
ARMS = {"orig": None, "mutant": "            and n_steps >= 0", "null": OLD + "  # probe-null"}
E = np.zeros(0)


def due(mod, since):
    p = ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3, dhw_legionella_enabled=True)
    pl = mod.DhwPlanner(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15), None, None)
    h = types.SimpleNamespace(initial_state=ThermalState(dhw_temperature=50.0, dhw_hours_since_legionella=since),
                              n_steps=0, dt=0.25, outdoor_temps=E, humidity=None)
    try:
        return repr(pl._dhw_legionella_due(h, params=p, hours_mod=E, draw_rates=E, ready_temps=np.zeros(0),
                                           p_dhw_run=4.0, dhw_prices=E))
    except Exception as err:  # noqa: BLE001
        return f"raised {type(err).__name__}: {err}"


for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    print(f"RESULT {arm}.overdue={due(mod, 200.0)}")
    print(f"RESULT {arm}.not_overdue={due(mod, 20.0)}")
