"""Solved again every quarter from 14:00 to 20:00, the tank moved by each plan's own first step: what the tap holds at 19:00.

Arms: nothing else heating; another source reported as heating (the tank itself gets nothing from it); the peak guard on. With and without the wish.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import rev as V
from dataclasses import replace
from datetime import timedelta
from profiles import DT, solve_inputs
from heatpump_optimizer import dhw_schedule
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalModel


def roll(name, tap, flags, due=5.0, n=24, tank=None):
    params, conf, st, s, start, extra = V.build(name)
    spec = V.HOUSES[name]
    V.HOUSES["_long"] = {**spec, "hours": 30}
    params, conf, st, s, start, extra = V.build("_long")
    conf = replace(conf, horizon_hours=24)
    if tank is not None:
        st = replace(st, dhw_temperature=tank)
    store = params.dhw_store
    at = start + timedelta(hours=due)
    paid, trace, asked = 0.0, [], tap is not None
    for q in range(n):
        now = start + timedelta(hours=q * DT)
        late = now >= at
        if asked and late and (now >= at + timedelta(hours=1) or store.tap_temp_for_store(st.dhw_temperature) >= tap - 0.5):
            asked = False
        wish = dhw_schedule.HotWaterBy(at, at + timedelta(hours=1.0 if late else 0.25), tap) if asked else None
        cut = {k: v[q:q + 96] for k, v in s.items()}
        o = HeatPumpOptimizer(ThermalModel(replace(params, dhw_wish=wish)), conf)
        r = o.optimize(inputs=solve_inputs(initial_state=replace(st, outdoor_temperature=float(cut["outdoor"][0]), external_heat_active="external_heat_active" in flags, peak_guard_active="peak_guard_active" in flags), prices=cut["prices"], outdoor_temps=cut["outdoor"],
                                           wind_speeds=cut["wind"], precipitation=cut["rain"], solar_radiation=cut["solar"], start_time=now))
        t = store.tap_temp_for_store(st.dhw_temperature)
        k = int(round((due - q * DT) / DT))
        trace.append((now.strftime("%H:%M"), round(float(t), 1), round(float(r.dhw_power_schedule[0]), 2), round(float(store.tap_temp_for_store(r.dhw_temp_trajectory[k])), 1) if k >= 0 else None))
        paid += float(cut["prices"][0]) * float(r.dhw_power_schedule[0]) * DT
        st = replace(st, dhw_temperature=float(r.dhw_temp_trajectory[1]), dhw_hours_since_legionella=st.dhw_hours_since_legionella + DT)
    return trace, paid


for name in (sys.argv[1].split(",") if len(sys.argv) > 1 else ("own200", "layered")):
    for flags in ((), ("external_heat_active",), ("peak_guard_active",)):
        for tap in (None, 45.0):
            tr, paid = roll(name, tap, flags)
            due = next(x for x in tr if x[0] in ("19:00",))
            peak = max(x[1] for x in tr if x[0] >= "19:00")
            print(f"{name:10s} {'+'.join(flags) or 'nothing else':22s} wish={tap} tap at 19:00={due[1]} warmest 19-20={peak} promised at 14:00={tr[0][3]} hot-water SEK 14-20={paid:.2f} charged at {[x[0] for x in tr if x[2] > 0]}", flush=True)
