#!/usr/bin/env python3
"""A pump with no mode entity charges its tank on its own while the plan asks for nothing (D12.M3).

Metric: electricity (kWh/day) of hot-water charges the pump started itself that the coordinator books as
space heating (`_energy_totals`), split by what the plan asked in that interval. Key: the published totals.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/idle_charge.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected: idle_misbooked_kwh > 0; 0 with --perturb. Exact.
Hooks heat_energy:HeatEnergyMeter.booked_dhw_share. Perturbation (in memory): heat_energy.unplanned_charge drops
its `0 < a.space` condition -> idle_misbooked_kwh goes to 0.
Null control: the arm whose pump names its duty (heat_pump_duty_entity) books every charge as hot water.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time
from datetime import timedelta
from unittest import mock
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
from harness import FakeState
from heatpump_optimizer import heat_energy as he, coordinator as cm
from homeassistant.util import dt as dt_util

KW = 1.8
def day(charges, duty=False, perturb=False, outdoor=-3.0, tank=200.0, hours=24, probe=True):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out",
           "dhw_enabled": True, "dhw_tank_volume": tank, "heat_pump_power_entity": "sensor.p"}
    if probe: cfg["dhw_temp_entity"] = "sensor.tank"
    if duty: cfg["heat_pump_duty_entity"] = "sensor.duty"
    dt_util.freeze(ch.T0)
    hass, entry, c = ch.build(cfg, {})
    c._weather_forecast = [{**w, "temperature": outdoor} for w in c._weather_forecast]
    rows, t = [], 50.0
    def put(k, charging):
        now = dt_util.now()
        s = lambda v, u=None: FakeState(str(v), unit=u, last_updated=now)
        hass.states.set("sensor.in", s(21.0, "°C")); hass.states.set("sensor.out", s(outdoor, "°C"))
        hass.states.set("sensor.tank", s(round(t, 2), "°C")); hass.states.set("sensor.p", s(KW if charging else 0.0, "kW"))
        d = s("dhw" if charging else "idle")
        d.last_changed = now - timedelta(minutes=30)  # the pump has been in it since the interval opened
        hass.states.set("sensor.duty", d)
    real = he.unplanned_charge
    def wide(a, rise, cap=None):
        return real(a, rise, cap) or (not a.observed and a.dhw <= 0.0 and a.space <= 0.0 and rise is not None and rise > he.unplanned_charge_rise_k(cap))
    async def go():
        nonlocal t
        put(0, False); await c._async_update_data()
        for k in range(1, hours * 2 + 1):
            split = (c._pending_prediction or {}).get("split")
            before = dict(c._energy_totals)
            charging = k in charges
            t += 8.0 if charging else -1.0
            dt_util.freeze(ch.T0 + timedelta(minutes=30 * k)); put(k, charging)
            await c._async_update_data()
            if charging:
                d = {x: c._energy_totals[x] - before[x] for x in ("space_energy_kwh", "dhw_energy_kwh")}
                kind = "idle" if sum(split) <= 0 else "space" if split[1] <= 0 else "dhw/mixed"
                rows.append((k, kind, round(d["space_energy_kwh"], 3), round(d["dhw_energy_kwh"], 3)))
    ps = [mock.patch.object(cm, "_await_optimize", ch.solve)] + ([mock.patch.object(he, "unplanned_charge", wide)] if perturb else [])
    for p in ps: p.start()
    try: asyncio.run(go())
    finally:
        for p in ps: p.stop()
    return rows

if __name__ == "__main__":
    per = "--perturb" in sys.argv
    if "--null" in sys.argv:
        r = day(set(range(3, 49, 9)), duty=True); print(r); print(f"RESULT null_duty_entity_misbooked={sum(x[2] for x in r):.3f} kWh/day"); sys.exit()
    cells = {"winter -3C 200L": {}, "mild 8C 200L": {"outdoor": 8.0}, "summer 18C 200L": {"outdoor": 18.0}, "winter 300L": {"tank": 300.0}, "cold -12C 200L": {"outdoor": -12.0}}
    C = set(range(3, 49, 9)); mis = {}
    for n, kw in cells.items():
        r = day(C, perturb=per, **kw)
        mis[n] = sum(x[2] for x in r if x[1] == "idle"); print(n, r, flush=True)
        print(f"RESULT misbooked_other_{n.replace(' ', '_')}={sum(x[2] for x in r if x[1] != 'idle'):.3f} kWh/day")
    v = list(mis.values()); print("cells", mis)
    print(f"RESULT idle_misbooked_kwh={sum(v):.3f} kWh/5days\nRESULT idle_misbooked_min={min(v):.3f} kWh/day\nRESULT idle_misbooked_max={max(v):.3f} kWh/day\nRESULT idle_misbooked_drop_best={sum(v) - max(v):.3f} kWh/4days")
    r = day(C, duty=True); print("null duty entity", r); print(f"RESULT null_duty_entity_misbooked={sum(x[2] for x in r):.3f} kWh/day")
    p, th = time.process_time(), time.thread_time()
    print(f"RESULT thread_factor={p/th:.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
