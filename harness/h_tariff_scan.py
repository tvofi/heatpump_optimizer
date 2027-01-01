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
from custom_components.heatpump_optimizer import tariff as T
cnt={}; orig=O.peak_cost_batch
def spy(m,b,bill,h=None):
    cnt[h]=cnt.get(h,0)+1
    try: return orig(m,b,bill,h)
    except Exception as e: cnt[type(e).__name__]=cnt.get(type(e).__name__,0)+1; raise
O.peak_cost_batch=spy
for hh in (2,12,18):
  for th in (2.0,3.0,4.0):
    for k in (1,3):
        cnt.clear(); run(f"start {hh}:00 thr {th} k {k}", datetime(2026,1,15,hh,0), peak_threshold_kw=th, peak_count=k); print("   ",cnt)
