"""Real HeatPumpOptimizer.optimize solves with a capacity tariff; prints plan, cost, peak."""
import hashlib
from datetime import datetime
import numpy as np
from custom_components.heatpump_optimizer import optimizer as O
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
import sys
for _k in [k for k in sys.modules if k.startswith("custom_components.")]:
    sys.modules[_k[len("custom_components."):]] = sys.modules[_k]
from profiles import house, prices, weather, solve_inputs
assert "<baseline tree>/custom" not in O.__file__
def run(tag, start, horizon=24, **cfg):
    p = ThermalParameters.from_config(house(two_zone=False)); p.dhw_enabled = True
    opt = O.HeatPumpOptimizer(ThermalModel(p), O.OptimizationConfig(horizon_hours=horizon, time_step_minutes=15, peak_price_per_kw=20.0, **cfg))
    n = horizon*4
    pr = prices("winter_typical", start)[:n]
    ot, wi, ra, so = (np.asarray(a, dtype=float)[:n] for a in weather("winter_cold", start))
    try:
        r = opt.optimize(inputs=solve_inputs(initial_state=ThermalState(room_temperature=21.0, slab_temperature=22.0,
            outdoor_temperature=float(ot[0]), upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
            dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0), prices=pr, outdoor_temps=ot, wind_speeds=wi,
            precipitation=ra, solar_radiation=so, start_time=start))
    except Exception as e:
        print(tag, "RAISED", type(e).__name__, e); return
    tot = np.asarray(r.power_schedule, dtype=float)
    print(tag, "kWh", round(float(tot.sum()*.25), 3), "max kW", round(float(tot.max()), 3), "peak_cost", r.peak_cost, "power_schedule+dhw",
          "plan", np.round(tot[:96:8], 3).tolist(), hashlib.md5(np.round(tot, 4).tobytes()).hexdigest()[:8])
run("default k3 distinct 00:45", datetime(2026,1,15,0,45), peak_threshold_kw=1.0)
run("k1 distinct 02:00", datetime(2026,1,15,2,0), peak_threshold_kw=1.0, peak_count=1)
run("k3 windows", datetime(2026,1,15,0,45), peak_threshold_kw=1.0, peak_distinct_days=False)
run("default k3 midnight start", datetime(2026,1,15,0,0), peak_threshold_kw=1.0)
