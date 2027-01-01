"""A space-only house with a learned internal-gains profile: what the settlement and the saving read at each end.

usage: gains_end.py <tree>
Prints, per house and profile: the plan's cost, the deferred energy cost, the saving, and the saving where the reference
thermostat is walked with the same hours of day as the plan (the like-for-like figure).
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
profiles_ = {"none": None, "same mean": list(base_g * shape), "mean +50%": list(1.5 * base_g * shape), "mean -50%": list(0.5 * base_g * shape)}


def solve(two, profile, hours_in_reference, dhw=False):
    conf = {"two_zone_mode": "on" if two else "off", "mixing_valve_mode": "none", "dhw_enabled": dhw}
    params = replace(tm.ThermalParameters.from_config(conf), internal_gains_profile=profile)
    opt = om.HeatPumpOptimizer(tm.ThermalModel(params), om.OptimizationConfig(
        horizon_hours=24, time_step_minutes=30, target_temp=21.0, min_temp=19.0, max_temp=23.0))
    if hours_in_reference:
        real = opt._compute_baseline_power

        def with_hours(*a, **k):
            step, count = opt.model.simulate_step, [0]

            def hourly(*b, **kw):
                kw.setdefault("hour_of_day", (START.hour + count[0] * 0.5) % 24)
                count[0] += 1
                return step(*b, **kw)
            opt.model.simulate_step = hourly
            try:
                return real(*a, **k)
            finally:
                del opt.model.simulate_step
        opt._compute_baseline_power = with_hours
    res = opt.optimize(inputs=solve_inputs(
        initial_state=tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                                      outdoor_temperature=float(out[0]), dhw_temperature=50.0),
        prices=price, outdoor_temps=out, wind_speeds=wind, precipitation=rain, solar_radiation=sun, start_time=START))
    return res


print("configured gains", base_g)
for dhw in ((False, True) if len(sys.argv) > 2 else (False,)):
    for two in (False, True):
        for name, prof in profiles_.items():
            a, b = solve(two, prof, False, dhw), solve(two, prof, True, dhw)
            print(f"dhw={dhw} two={two} {name:10s} cost {a.predicted_cost:.3f} base {a.baseline_cost:.3f} deferred {a.deferred_energy_cost:.3f} "
                  f"saving {a.predicted_savings:.3f} | reference by the hour: deferred {b.deferred_energy_cost:.3f} saving {b.predicted_savings:.3f}", flush=True)
