"""Shortened solve (work.budget after a worker killed at its deadline) in a heating-only pump mode (dhw_blocked)."""
import os, sys, hashlib, numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
from datetime import datetime
import profiles
from profiles import solve_inputs
from heatpump_optimizer import work
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
START = datetime(2026, 1, 15, 0, 0)
SPENT = os.environ.get("SHOW_SPENT")
for scen in ("winter_mild",):
    p = ThermalParameters.from_config(profiles.house()); p.dhw_enabled = True
    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, min_temp=19.0, max_temp=23.0))
    n = o.config.n_steps
    t, w, r, s = profiles.weather(scen, START)
    inp = solve_inputs(initial_state=ThermalState(room_temperature=21.0, outdoor_temperature=float(t[0]), dhw_temperature=45.0),
        prices=np.asarray(profiles.prices("winter_typical", START))[:n], outdoor_temps=t[:n], wind_speeds=w[:n],
        precipitation=r[:n], solar_radiation=s[:n], start_time=START, dhw_blocked=True)
    assert work.refusal(p, o.config, inp, 15.0) == ""   # the gate lets a shortened plan into this house
    full = o.optimize(inputs=inp)
    if SPENT: print("full spent", full.work_spent)
    units = [float(u) for u in range(23600, 25800, 200)]  # work.budget gives need / 2 after one kill, any value
    for u in units:
        res = o.optimize(inputs=work.shortened(p, inp, u, 15.0))
        ps = np.asarray(res.power_schedule)
        print(scen, u, "cost %.4f" % res.predicted_cost, "plan kWh %.4f" % (ps.sum() * 0.25), hashlib.md5(ps.round(3).tobytes()).hexdigest()[:8], res.work_dropped, res.work_spent if SPENT else "")
