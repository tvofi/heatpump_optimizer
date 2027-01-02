"""The savings row's own sum, step by step and without a solve: which part of a house's own warming or cooling it books.

Run from the repository's root: PYTHONPATH=tests/hastub python3 identity.py
One house, the integration's own model. Each quarter a new plan is settled as the cycle settles it (the thermostat's held
start, the change predicted from the measured state); the "plan" is a plain thermostat's own power in the real house, so the
true saving is 0 by construction. The real house loses more, or less, than the model says, or opens its windows at 24.5 degrees.
"""
import os, sys
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from dataclasses import replace
from datetime import datetime
import numpy as np
from profiles import house, weather
from heatpump_optimizer import thermal_model as T
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig

DT = 0.25
FLOORS = ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")


def one(climate, start, loss, cap, two=False, days=12, lead=9):
    p = T.ThermalParameters.from_config(house(two_zone=two, dhw=False))
    opt = HeatPumpOptimizer(T.ThermalModel(p), OptimizationConfig())
    q = replace(p, heat_loss_coefficient=p.heat_loss_coefficient * loss, upper_floor_heat_loss=p.upper_floor_heat_loss * loss,
                lower_floor_heat_loss=p.lower_floor_heat_loss * loss)
    real = HeatPumpOptimizer(T.ThermalModel(q), OptimizationConfig())
    out, _w, _r, sun = (np.asarray(x, float)[:96] for x in weather(climate, start))

    def wx(k):
        return T.WeatherSeries(outdoor_temps=out[k:k + 1], wind_speeds=np.full(1, 2.0), precipitation=np.zeros(1), solar_radiation=sun[k:k + 1])

    s = real._compute_baseline_power(wx(0), T.ThermalState(), DT)[1]
    store = opt._stored_thermal_energy
    got = dict.fromkeys(("booked", "bought", "planned", "measured", "idle", "carried", "carried booked"), 0.0)
    ref = s
    for k in range(days * 96):
        w = wx(k % 96)
        power, end = real._compute_baseline_power(w, s, DT, start=s)
        if cap is not None:
            end = replace(end, **{f: min(getattr(end, f), cap) for f in FLOORS})
        thermostat, _ = opt._compute_baseline_power(w, s, DT)
        own, after = opt._compute_baseline_power(w, s, DT, start=ref)
        want = opt.model.simulate_step(s, float(power[0]), float(w.outdoor_temps[0]), 2.0, 0.0, float(w.solar_radiation[0]), DT)
        after = replace(after, **{f: getattr(after, f) + getattr(end, f) - getattr(want, f) for f in (*FLOORS, "slab_temperature")})
        if k >= lead * 96:
            got["carried booked"] += own[0] * DT * opt.model.compute_cop(float(w.outdoor_temps[0]))
            got["carried"] += store(end) - store(s) - (store(after) - store(ref))
            weather0 = (float(w.outdoor_temps[0]), 2.0, 0.0, float(w.solar_radiation[0]), DT)
            cop = opt.model.compute_cop(weather0[0])
            pred = store(opt.model.simulate_step(s, float(power[0]), *weather0)) - store(s)
            drift = store(opt.model.simulate_step(s, 0.0, *weather0)) - store(s)
            got["booked"] += thermostat[0] * DT * cop
            got["bought"] += power[0] * DT * cop
            got["planned"] += pred
            got["measured"] += store(end) - store(s)
            held = O._thermostat_held_state(opt.model, s, w, opt.target, DT)
            got["idle"] += pred - drift if O.thermostat_demand_kw(opt.model, held, opt.target, weather0[:4], DT) <= 1e-9 else pred
        s, ref = end, after
    n = days - lead
    row = {k: (got["booked"] - got["bought"] + got[k]) / n for k in ("planned", "measured", "idle")}
    row["carried"] = (got["carried booked"] - got["bought"] + got["carried"]) / n
    print(f"{climate:12s} {'two floors' if two else 'one zone':10s} loss x{loss:.2f} {'windows' if cap else '':8s} thermostat booked {got['booked'] / n:6.1f}, really bought {got['bought'] / n:6.1f} kWh heat a day |"
          f" heat called saved a day (truth 0): planned {row['planned']:+6.1f}  measured {row['measured']:+6.1f}  idle {row['idle']:+6.1f}  carried {row['carried']:+6.1f}", flush=True)


ONLY = sys.argv[1:]
for climate, start in (("winter_cold", datetime(2026, 1, 12)), ("winter_mild", datetime(2026, 1, 12)), ("shoulder", datetime(2026, 4, 13)),
                       ("summer_cool", datetime(2026, 7, 6)), ("summer_warm", datetime(2026, 7, 6))):
    if ONLY and climate not in ONLY:
        continue
    for two in (False, True):
        for loss, cap in ((1.0, None), (1.15, None), (1 / 1.15, None), (1.0, 24.5)):
            try:
                one(climate, start, loss, cap, two)
            except Exception as e:
                print(climate, two, loss, cap, "FAILED", repr(e)[:150], flush=True)
