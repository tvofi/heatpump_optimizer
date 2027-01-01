"""The saving of a house with a learned internal-gains profile: as shipped, and with the reference thermostat's demand on the hour's gains too.

usage: gains2.py <tree> [dhw]
"""
import os, sys
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[n] = "1"
tree = sys.argv[1]
for p in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, os.path.join(tree, p))
import logging
logging.disable(logging.CRITICAL)
from dataclasses import replace
from datetime import datetime, timezone
import numpy as np
from heatpump_optimizer import optimizer as om, thermal_model as tm
from profiles import prices, solve_inputs, weather

START = datetime(2026, 1, 15, tzinfo=timezone.utc)
N = 48
out, wind, rain, sun = (np.asarray(x, dtype=float)[::2][:N] for x in weather("winter_cold", START))
price = np.asarray(prices("winter_typical", START), dtype=float)[::2][:N]
base_g = float(tm.ThermalParameters().internal_gains)
shape = np.array([0.5] * 6 + [1.3] * 3 + [0.7] * 7 + [1.8] * 6 + [0.9] * 2)
shape = shape / shape.mean()
profiles_ = {"none": None, "same mean": list(base_g * shape), "mean +50%": list(1.5 * base_g * shape),
             "mean -50%": list(0.5 * base_g * shape), "flat +50%": [1.5 * base_g] * 24}
real_demand = om._thermostat_demand


def solve(two, profile, by_hour, dhw=False, gains=None):
    conf = {"two_zone_mode": "on" if two else "off", "mixing_valve_mode": "none", "dhw_enabled": dhw}
    params = replace(tm.ThermalParameters.from_config(conf), internal_gains_profile=profile)
    if gains is not None:
        params = replace(params, internal_gains=gains)
    opt = om.HeatPumpOptimizer(tm.ThermalModel(params), om.OptimizationConfig(
        horizon_hours=24, time_step_minutes=30, target_temp=21.0, min_temp=19.0, max_temp=23.0))
    kept = {}
    real = opt._compute_baseline_power
    at = [0]

    def followed(*a, **k):
        step = opt.model.simulate_step

        def counted(*b, **kw):
            at[0] += 1
            return step(*b, **kw)
        at[0] = 0
        opt.model.simulate_step = counted
        models = [tm.ThermalModel(replace(params, internal_gains=g)) for g in profile] if by_hour and profile else None
        om._thermostat_demand = (lambda model, *b: real_demand(models[int(at[0] * 0.5) % 24], *b)) if models else real_demand
        try:
            kept["power"], kept["end"] = real(*a, **k)
            return kept["power"], kept["end"]
        finally:
            om._thermostat_demand = real_demand
            del opt.model.simulate_step
    opt._compute_baseline_power = followed
    res = opt.optimize(inputs=solve_inputs(
        initial_state=tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                      outdoor_temperature=float(out[0]), dhw_temperature=50.0),
        prices=price, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun, start_time=START))
    return res, kept


for two in (False, True):
    for name, prof in profiles_.items():
        a, ka = solve(two, prof, False, len(sys.argv) > 2)
        b, kb = solve(two, prof, True, len(sys.argv) > 2)
        end = lambda k: (k["end"].upper_floor_temperature, k["end"].lower_floor_temperature) if two else (k["end"].room_temperature,)
        print(f"two={two} {name:10s} saving {a.predicted_savings:.3f} ref kWh {0.5 * ka['power'].sum():.2f} ref end {np.round(end(ka), 2)} | "
              f"demand by the hour too: saving {b.predicted_savings:.3f} ref kWh {0.5 * kb['power'].sum():.2f} ref end {np.round(end(kb), 2)}", flush=True)
    c, kc = solve(two, None, False, len(sys.argv) > 2, 1.5 * base_g)
    print(f"two={two} configured +50% saving {c.predicted_savings:.3f} ref kWh {0.5 * kc['power'].sum():.2f}", flush=True)
