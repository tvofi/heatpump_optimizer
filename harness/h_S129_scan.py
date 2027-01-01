"""Verifier: the budgets work.budget really gives this house: half its own last full solve, the least, the first and the powers of two; several days."""
import os, sys, hashlib, numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
from datetime import datetime, timedelta
import profiles
from profiles import solve_inputs
from heatpump_optimizer import work
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
START = datetime(2026, 1, 15)
for scen in ("winter_mild", "winter"):
  for room in (20.0, 21.0):
    for kw in (4.0, 6.0):
        p = ThermalParameters.from_config(profiles.house(heat_pump_max_power=kw)); p.dhw_enabled = True
        o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, min_temp=19.0, max_temp=23.0)); n = o.config.n_steps
        try: t, w, r, s = profiles.weather(scen, START)
        except Exception as e: print(scen, "no such day", e); break
        inp = solve_inputs(initial_state=ThermalState(room_temperature=room, outdoor_temperature=float(t[0]), dhw_temperature=45.0),
            prices=np.asarray(profiles.prices("winter_typical", START))[:n], outdoor_temps=t[:n], wind_speeds=w[:n], precipitation=r[:n], solar_radiation=s[:n], start_time=START, dhw_blocked=True)
        why = work.refusal(p, o.config, inp, 15.0); full = o.optimize(inputs=inp)
        line = [f"{scen} room {room} {kw} kW refusal {why!r} full spent {full.work_spent} dhw kWh {sum(full.dhw_power_schedule)/4}"]
        if not why:
            need = float(os.environ.get("NEED", 0)) or full.work_spent
            for u in (18750.0, max(18750.0, need / 2), 32768.0):
                res = o.optimize(inputs=work.shortened(p, inp, u, 15.0)); ps = np.asarray(res.power_schedule)
                line.append(f"  budget {u}: cost {res.predicted_cost:.4f} kWh {ps.sum()/4:.3f} {hashlib.md5(ps.round(3).tobytes()).hexdigest()[:8]} {res.work_dropped}")
        print("\n".join(line))
