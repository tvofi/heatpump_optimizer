"""null.py TREE ROWS STEP OUT: every STEP-th row of a D12 set planned once with the coordinator's own settings; one line per row, a digest of the plan's powers, tanks and valve targets."""
import dataclasses, hashlib, json, os, sys
from datetime import datetime
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
here = os.path.dirname(os.path.abspath(__file__)); tree, rows, step, out = sys.argv[1:]
rows = json.load(open(rows)); out = open(out, "w"); os.chdir(tree); sys.path[:0] = [here, "tests", "tests/hastub", "custom_components"]
import numpy as np
import settings
from profiles import prices, solve_inputs, weather
from heatpump_optimizer import optimizer as O, thermal_model as TM
AT = datetime(2026, 1, 15)
for r in [r for r in rows if r[0] == "install"][::int(step)]:
    w = r[2]; c = dict(w["config"])
    if hasattr(TM, "store_as_two_tanks"): c = TM.store_as_two_tanks(c)
    given, p = settings.received(c, AT); cfg = dataclasses.replace(given, horizon_hours=24, time_step_minutes=15)
    air = [np.asarray(x, float)[:96] for x in weather(w["climate"], AT)][:4]
    s = TM.ThermalState(room_temperature=21., slab_temperature=23., outdoor_temperature=float(air[0][0]), dhw_temperature=46., buffer_tank_temperature=30., upper_floor_temperature=21., lower_floor_temperature=21., dhw_hours_since_legionella=20., wood_tank_temperature=45. if p.wood_tank_configured else None)
    plan = O.HeatPumpOptimizer(TM.ThermalModel(p), cfg).optimize(inputs=solve_inputs(initial_state=s, prices=np.asarray(prices(w["price"], AT), float)[:96], outdoor_temps=air[0], wind_speeds=air[1], precipitation=air[2], solar_radiation=air[3], start_time=AT))
    h = hashlib.sha256()
    for k in ("power_schedule", "dhw_power_schedule", "buffer_temp_trajectory", "dhw_temp_trajectory", "valve_target_schedule"):
        v = getattr(plan, k, None); h.update(b"-" if v is None else np.asarray(v, float).tobytes())
    print(r[1], p.dhw_enabled, getattr(p, "one_store", False), h.hexdigest()[:16], file=out, flush=True)
