"""The thermostat's bill as the month's row books it, beside the bill of the same thermostat left running in the same house.

Run from the repository's root: PYTHONPATH=tests/hastub python3 setback.py
booked   every half hour a new plan, its thermostat started as if it had always held the target now in force, its first half hour booked
running  one thermostat in the integration's own house, carried on from step to step
Same model, same weather, same targets, no solve. flat = 21 degrees day and night (the null control), setback = the defaults, 19.5 degrees from 22 to 07.
"""
import os, sys
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from datetime import datetime
import numpy as np
from profiles import house, prices, weather
from heatpump_optimizer import thermal_model as T
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig

DT, HOURS = 0.25, np.arange(96) / 4.0
SETBACK = np.where((HOURS >= 22) | (HOURS < 7), 19.5, 21.0)  # the defaults of the setup
for climate, price, start in (("winter_mild", "winter_typical", datetime(2026, 1, 12)), ("winter_cold", "winter_typical", datetime(2026, 1, 12)), ("shoulder", "shoulder", datetime(2026, 4, 13))):
    out, _w, _r, sun = (np.asarray(x, float)[:96] for x in weather(climate, start))
    px = np.asarray(prices(price, start), float)[:96]
    for two in (False, True):
        p = T.ThermalParameters.from_config(house(two_zone=two, dhw=False))
        opt = HeatPumpOptimizer(T.ThermalModel(p), OptimizationConfig())
        for name, targets in (("flat", np.full(96, 21.0)), ("setback", SETBACK)):
            wx = lambda k, n: T.WeatherSeries(outdoor_temps=np.roll(out, -k)[:n], wind_speeds=np.full(n, 2.0), precipitation=np.zeros(n), solar_radiation=np.roll(sun, -k)[:n])
            state, booked, running = T.ThermalState(), np.zeros(96), np.zeros(96)
            for day in range(5):
                for k in range(0, 96, 2):
                    now = np.roll(targets, -k)[:2]
                    power, state = opt._compute_baseline_power(wx(k, 2), state, DT, now, start=state)
                    if day in (4,):
                        running[k:k + 2] = power
                        booked[k:k + 2] = opt._compute_baseline_power(wx(k, 2), state, DT, now)[0]
            b, r = booked * DT, running * DT
            line = lambda x: " ".join(f"{x[i:i + 12].sum():4.1f}" for i in range(0, 96, 12))
            print(f"{climate:11s} {'two floors' if two else 'one zone':10s} {name:7s} booked {b.sum():5.1f} kWh, {(b * px).sum():6.2f} a day; running {r.sum():5.1f} kWh, {(r * px).sum():6.2f}; booked less running {(b * px).sum() - (r * px).sum():+6.2f} a day"
                  f" | kWh per 3 h booked {line(b)} | running {line(r)}", flush=True)
