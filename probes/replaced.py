"""A meter that reads 20 % low teaches the COP scale; the household replaces it. What does the next start plan with?

200 half hours on the D7/s2 finder's rig (shim.py), then the coordinator's own save, and a new coordinator of the same entry whose
configuration names another sensor in that slot. METRIC: the COP scale and its count after the load. NULL: no sensor replaced.
cwd: a tree. usage: replaced.py
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shim import M  # noqa: E402

KWH = {"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}
HOUSES = {
    "heat and electricity counters": {"heat_pump_heat_energy_entity": "sensor.kwh", "heat_pump_energy_entity": "sensor.el"},
    "heat power meter": {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"},
    "the pump's own COP sensor": {"heat_pump_cop_entity": "sensor.cop"},
}


def taught(cfg, low):
    r = M.Rig(out=5.0, **cfg)
    k = [1000.0, 500.0]
    put, cop = r.put, float(r.truth.compute_cop(5.0, humidity=90.0))

    def p(t):
        real = r.heat
        r.heat = real * low
        put(t)
        r.heat = real
        s = r.co.hass.states
        for e, v in (("sensor.kwh", k[0]), ("sensor.el", k[1])):
            s.set(e, M.FakeState(f"{v:.3f}", last_updated=t, unit="kWh", attributes=KWH))
        s.set("sensor.cop", M.FakeState(f"{cop * low:.3f}", last_updated=t))
        s.get("select.mode").last_changed = M.START - timedelta(days=2)

    r.put = p
    for _ in range(200):
        r.cycle()
        r.interval(r.hold())
        k[0] += r.heat * 0.5 * low
        k[1] += r.mean * 0.5
    asyncio.run(r.co._learned.async_save())
    return r.co


def reloaded(cfg):
    co = M.C.HeatPumpOptimizerCoordinator(M.FakeHass(), M.FakeEntry(data={**M.CFG, **cfg}))
    asyncio.run(co._learned.async_load())
    return f"{co._learned.cop_scale:.3f} ({co._learned.cop_samples} samples)"


for house, cfg in HOUSES.items():
    old = taught(cfg, 0.8)._learned
    print(f"{house}: learned {old.cop_scale:.3f} ({old.cop_samples}); after the restart, nothing replaced: {reloaded(cfg)}"
          + "".join(f"; {slot} replaced: {reloaded({**cfg, slot: 'sensor.new'})}" for slot in cfg), flush=True)
