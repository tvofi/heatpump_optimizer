"""plan.py TREE HOUSE DAY PRICE LEVEL HOUR: one plan from a stated state; its powers per quarter, its starts, and its own cost figures."""
import dataclasses, json, os, sys
from datetime import datetime, timedelta
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); tree, house, day, shape, level, hour = sys.argv[1:7]; level, hour = float(level), int(hour)
os.chdir(tree); sys.path[:0] = [HERE, "tests", "tests/hastub", "custom_components"]
import numpy as np, settings, shapes
from houses import DAYS, HOUSES, PRICES
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
C = HOUSES[house][0]; T0 = datetime(2026, 1, 15); mean, swing = DAYS[day]; h = np.arange(96) / 4
roll = lambda x: np.roll(x, -4 * hour); px = roll(np.asarray(shapes.prices(PRICES[shape], T0), float)[:96]); out = roll(mean - swing * np.cos((h - 3.) / 24 * 2 * np.pi)); z = np.zeros(96)
given, p = settings.received(C, T0); cfg = dataclasses.replace(given, horizon_hours=24, time_step_minutes=15)
for kv in os.environ.get("CFG", "").split(): k, v = kv.split("="); cfg = dataclasses.replace(cfg, **{k: float(v)})
s = TM.ThermalState(room_temperature=21., slab_temperature=25., outdoor_temperature=float(out[0]), dhw_temperature=level, buffer_tank_temperature=level, upper_floor_temperature=21., lower_floor_temperature=21., dhw_hours_since_legionella=20.)
r = O.HeatPumpOptimizer(TM.ThermalModel(p), cfg).optimize(inputs=solve_inputs(initial_state=s, prices=px, outdoor_temps=out, wind_speeds=z, precipitation=z, solar_radiation=z, start_time=T0 + timedelta(hours=hour)))
sp = np.asarray(r.power_schedule, float); hw = np.asarray(r.dhw_power_schedule, float) if len(r.dhw_power_schedule or ()) else z; a = sp + hw; on = a > .05
print(os.path.basename(tree), house, day, shape, "level", level, "hour", hour, "| starts", int(on[0]) + int((on[1:] & ~on[:-1]).sum()), "kWh space %.2f hot %.2f" % (sp.sum() / 4, hw.sum() / 4), "bill %.2f" % float(a @ px / 4),
      "predicted", r.predicted_cost, "cycling", {f.name: getattr(cfg, f.name) for f in dataclasses.fields(cfg) if "cycl" in f.name or "start_price" in f.name}, "store %.1f..%.1f" % (min(r.buffer_temp_trajectory), max(r.buffer_temp_trajectory)))
print("  space", " ".join("%.1f" % v if v else "-" for v in sp)); print("  hot  ", " ".join("%.1f" % v if v else "-" for v in hw))
