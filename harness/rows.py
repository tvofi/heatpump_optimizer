"""Reviewer's own rows: kinds of house the designer's 50 and the fixer's 33 leave out, krona, euro and yen.

Per row: cost over k, objective over k, K h under the floor (worst zone), lowest air, mean air, starts, digest.
Run from a tree root: python3 rows.py <label>"""
import hashlib
import logging
import os
import sys

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
logging.disable(50)
from dataclasses import fields, replace
from datetime import datetime

import numpy as np
from profiles import house, prices, solve_inputs, weather
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, _step_clock
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
from heatpump_optimizer.zone_groups import ZoneGroupSpec as Z, serialize_zone_groups

T0 = datetime(2026, 1, 15)
HAS = any(f.name == "money_level" for f in fields(OptimizationConfig))


def G(*g):
    return {"zone_groups": serialize_zone_groups(g)}


cold = Z("cold", "cold", thermal_mass_kwh_per_k=1.5, ua_share=0.5, emitter_share=0.0, adjacency=(("a", 0.1),))
a = Z("a", "a", thermal_mass_kwh_per_k=3.0, emitter_kind="slab", slab_mass_kwh_per_k=4.0, slab_transfer_kw_per_k=0.5, adjacency=(("cold", 0.1),))
b = Z("b", "b", thermal_mass_kwh_per_k=2.0, comfort_day_c=22.0, comfort_night_c=20.0, comfort_min_c=19.0)
MIX = {"lower_floor_emitter": "floor", "upper_floor_emitter": "radiators", "two_zone_mode": "on"}
CL = {"clamp_planned_levels": True, "cycling_cost": 0.0}
ROWS = {
    "groups, one unheated": (dict(dhw=False, dhw_enabled=False, **G(a, b, cold)), {}),
    "groups, slab and direct, hot water": (dict(dhw_enabled=True, **G(replace(a, adjacency=()), b)), {}),
    "groups behind a valve, 500 l": (dict(dhw=False, dhw_enabled=False, buffer_tank_volume=500.0, mixing_valve_mode="smart_write", **G(b, Z("c", "c"))), {}),
    "two floors, floor and radiators": (dict(two_zone=True, dhw_enabled=False, **MIX), {}),
    "both kinds, valve 500 l, hot water": (dict(two_zone=True, dhw_enabled=True, buffer_tank_volume=500.0, mixing_valve_mode="smart_read", **MIX), {}),
    "one zone, clamped": (dict(dhw_enabled=False, heat_pump_min_power=2.0), CL),
    "two floors, clamped, hot water": (dict(two_zone=True, dhw_enabled=True, heat_pump_min_power=2.0, two_zone_mode="on"), CL),
    "leaky small pump, floor 20": (dict(dhw_enabled=False, heat_pump_max_power=3.0), {"min_temp": 20.0}),
    "weight 20": (dict(dhw_enabled=False), {"comfort_weight": 20.0}),
    "weight 2.3": (dict(dhw_enabled=False), {"comfort_weight": 2.3}),
    "summer": (dict(dhw_enabled=True), {"_w": "summer_cool", "_p": "summer_negative"}),
    "capacity charge 45": (dict(two_zone=True, dhw_enabled=True, two_zone_mode="on"), {"peak_price_per_kw": 45.0}),
    "flat price": (dict(dhw_enabled=False), {"_p": "flat"}),
    "dear prices": (dict(dhw_enabled=False), {"_p": "winter_extreme"}),
}


def run(opts, cfg, k):
    cfg = dict(cfg)
    w, pr = cfg.pop("_w", "winter_cold"), cfg.pop("_p", "winter_typical")
    m = {n: cfg.pop(n, d) * k for n, d in (("cycling_cost", 0.5), ("peak_price_per_kw", 2.0), ("pv_export_price", 0.3))}
    p = ThermalParameters.from_config(house(**opts))
    c = {**dict(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0), **cfg, **m}
    if HAS:
        c["money_level"] = k
    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(**c))
    out, wind, rain, sun = weather(w, T0)
    st = ThermalState(room_temperature=20.5, slab_temperature=23.0, outdoor_temperature=float(out[0]), upper_floor_temperature=20.5,
                      lower_floor_temperature=20.5, dhw_temperature=50.0, buffer_tank_temperature=38.0)
    r = o.optimize(inputs=solve_inputs(initial_state=st, prices=np.asarray(prices(pr, T0)) * k, outdoor_temps=out, wind_speeds=wind,
                                       precipitation=rain, solar_radiation=sun, start_time=T0))
    n = len(r.power_schedule)
    tm, hr = _step_clock(T0, n, .25)[:2]
    lo = np.asarray(o._build_comfort_bounds(hr, n, None, None, tm)[1], float).reshape(-1, n)
    airs = list(r.zone_temps.values()) if r.zone_temps else (
        [r.upper_temp_trajectory, r.lower_temp_trajectory] if p.several_zones else [r.room_temp_trajectory])
    airs = [np.asarray(x, float)[1:n + 1] for x in airs]
    und = [float(np.maximum(0, lo[min(i, len(lo) - 1)] - x).sum() * .25) for i, x in enumerate(airs)]
    d = hashlib.sha256(np.asarray(r.power_schedule, float).tobytes() + np.asarray(r.dhw_power_schedule, float).tobytes()
                       + np.float64(r.objective_value).tobytes()).hexdigest()[:10]
    return (f"{r.predicted_cost / k:9.3f} {r.objective_value / k:9.3f} under {max(und):.3f} low {min(x.min() for x in airs):.2f} "
            f"mean {np.mean(airs):.2f} starts {r.compressor_starts} {d}")


for name, (o_, c_) in ROWS.items():
    for lab, k_ in (("SEK", 1.0), ("EUR", 0.0881), ("JPY", 15.33)):
        try:
            got = run(o_, c_, k_)
        except Exception as e:  # noqa: BLE001
            got = "ERR " + repr(e)[:160]
        print(f"{sys.argv[1]:5s} {name:36s} {lab} {got}", flush=True)
print("END")
