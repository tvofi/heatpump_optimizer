"""Houses with 2, 3 and 4 zone groups, the kind the stress sweep has no row for. From a tree's root: python3 groups.py k dhw(0/1) price weather"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
from dataclasses import replace
from datetime import datetime
import numpy as np
from profiles import house, prices, solve_inputs, weather
from heatpump_optimizer import optimizer as o
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.zone_groups import ZoneGroupSpec, serialize_zone_groups
k, dhw, price, wea = int(sys.argv[1]), sys.argv[2] == "1", sys.argv[3], sys.argv[4]
n0 = [0]; real = o._scoped_minimize
def scoped(*a, **kw):
    r = real(*a, **kw); n0[0] += int(getattr(r, "nfev", 0) or 0) + int(getattr(r, "njev", 0) or 0); return r
o._scoped_minimize = scoped
w = np.arange(1, k + 1) / (k * (k + 1) / 2)
groups = tuple(ZoneGroupSpec(f"g{i}", f"g{i}", thermal_mass_kwh_per_k=12.0 * w[i], area_share=w[i], ua_share=w[i], emitter_share=w[i],
    adjacency=tuple((f"g{j}", 0.1) for j in range(k) if j != i)) for i in range(k))
stored = {**house(), "zone_groups": serialize_zone_groups(groups)}
p = ThermalParameters.from_config(stored); p.dhw_enabled = dhw
c = replace(OptimizationConfig.from_mapping(stored), horizon_hours=24, time_step_minutes=15); start = datetime(2026, 1, 15)
pr = np.asarray(prices(price, start), float)[:96] * (1 + float(os.environ.get("NUDGE") or 0)); ot, wi, ra, so = weather(wea, start)
st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]), upper_floor_temperature=21.0, lower_floor_temperature=21.0,
    buffer_tank_temperature=40.0, dhw_temperature=48.0, zone_temperatures=(21.0,) * k, zone_slab_temperatures=(22.0,) * k)
r = HeatPumpOptimizer(ThermalModel(p), c).optimize(inputs=solve_inputs(initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start))
print(f"k={k} dhw={int(dhw)} {price}/{wea} obj {r.objective_value:.4f} breach {r.dhw_breach_cost:.4f} evals {n0[0]}")
