"""Three zone groups, one winter day: today's plan against the prototype's at each money scale. Run from a patched tree."""
import sys, logging
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
logging.disable(logging.CRITICAL)
from dataclasses import replace
from datetime import datetime
import numpy as np
from profiles import house, prices, weather, solve_inputs
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.zone_groups import ZoneGroupSpec
S = datetime(2026, 1, 15)
gs = tuple(ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=2.0) for i in range(3))
p = replace(ThermalParameters.from_config(house(two_zone=False, dhw=False)), zone_groups=gs)
out, wind, rain, sun = weather("winter_cold", S)
for name, k, lv in [("base", 1, 1), ("today", .0881, 1), ("design", .0881, .0881), ("design", .0625, .0625), ("today", 15.33, 1), ("design", 15.33, 15.33), ("design", 16., 16.)]:
    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(target_temp=21., min_temp=19., max_temp=23., money_level=lv))
    st = ThermalState(room_temperature=21., slab_temperature=22., outdoor_temperature=float(out[0]), upper_floor_temperature=21., lower_floor_temperature=21., dhw_temperature=50., buffer_tank_temperature=40.)
    r = o.optimize(inputs=solve_inputs(initial_state=st, prices=np.asarray(prices("winter_typical", S)) * k, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun, start_time=S))
    air = np.array(list(r.zone_temps.values())) if r.zone_temps else np.array([r.room_temp_trajectory])
    print(f"{name:7s} k={k:<7g} level={lv:<7g} groups={len(r.zone_temps or ())} cost/k={r.predicted_cost / k:.3f} mean={air.mean():.3f} lowest={air.min():.3f}", flush=True)
