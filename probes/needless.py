"""An electricity counter, or the pump's own COP sensor, is added or replaced in a house whose heat loss was not learned on it.

The true house loses 0.7 of what the configuration says; N half hours on the D7/s2 finder's rig (shim.py), the coordinator's own save, a new
coordinator of the same entry with the other sensor, and then the same house for ten days more.
METRIC 1: what the learners hold after the same N half hours when that sensor reads 1, 0.5 and 2 times the truth (the same digits: nothing was
learned on it). METRIC 2: the house loss and its count after the next start. METRIC 3: the electric power the model thinks holds 21 C over the
power that does, every 24 h of the new start (1 is right). NULL: nothing added or replaced.
cwd: a tree. usage: needless.py [N]
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shim import M  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 480
ONLY = sys.argv[2] if len(sys.argv) > 2 else ""
OUT, LOSS = 0.0, 0.7
KWH = {"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}
EL, COP = "heat_pump_energy_entity", "heat_pump_cop_entity"
METER = {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}
COUNTERS = {"heat_pump_heat_energy_entity": "sensor.kwh", EL: "sensor.el"}
#: house: (its sensors before, the slot that changes, what it holds after)
HOUSES = {
    "power meter; an electricity counter is added": ({}, EL, "sensor.el"),
    "power meter and electricity counter; the counter is replaced": ({EL: "sensor.el"}, EL, "sensor.el2"),
    "heat and electricity counters; the electricity counter is replaced": (COUNTERS, EL, "sensor.el2"),
    "heat power meter; the pump's COP sensor is added": (METER, COP, "sensor.cop"),
    "both counters and COP sensor; the COP sensor is replaced": ({**COUNTERS, COP: "sensor.cop"}, COP, "sensor.cop2"),
    "heat power meter and COP sensor; the COP sensor is replaced": ({**METER, COP: "sensor.cop"}, COP, "sensor.cop2"),
}


def power(model):
    p = model.params
    ua = model.effective_heat_loss_coefficient(p.house_heat_loss_base, 0.0, 0.0)
    return (ua * (21.0 - OUT) - p.internal_gains) / float(model.compute_cop(OUT, humidity=90.0))


def rig(cfg, off, k):
    r = M.Rig(out=OUT, **cfg)
    r.truth.params.house_heat_loss_scale = LOSS
    put, cop = r.put, float(r.truth.compute_cop(OUT, humidity=90.0))

    def p(t):
        put(t)
        s = r.co.hass.states
        for e, v in (("sensor.kwh", k[0]), ("sensor.el", k[1] * off), ("sensor.el2", 70.0 + k[1] * off)):
            s.set(e, M.FakeState(f"{v:.3f}", last_updated=t, unit="kWh", attributes=KWH))
        for e in ("sensor.cop", "sensor.cop2"):
            s.set(e, M.FakeState(f"{cop * off:.3f}", last_updated=t))
        s.get("select.mode").last_changed = M.START - timedelta(days=2)

    r.put = p
    return r


def run(r, n, k):
    for _ in range(n):
        r.cycle()
        r.interval(r.hold())
        k[0] += r.heat * 0.5
        k[1] += r.mean * 0.5
    return r


for house, (before, slot, after) in HOUSES.items():
    if ONLY not in house:
        continue
    if slot in before:
        for off in (1.0, 0.5, 2.0):
            k = [1000.0, 500.0]
            L = run(rig(before, off, k), N, k).co._learned
            print(f"{house}: that sensor reads {off:g} x the truth: house loss {L.house_heat_loss_scale!r} ({L.house_heat_loss_samples}), COP {L.cop_scale:.3f} ({L.cop_samples})", flush=True)
    k = [1000.0, 500.0]
    r = run(rig(before, 1.0, k), N, k)
    asyncio.run(r.co._learned.async_save())
    L = r.co._learned
    for what, cfg in (("nothing changed (null)", before), ("changed", {**before, slot: after})):
        kk = list(k)
        new = rig(cfg, 1.0, kk)
        new.co = M.C.HeatPumpOptimizerCoordinator(M.FakeHass(), M.FakeEntry(data={**M.CFG, **cfg}))
        new.co._snapshots_loaded = True
        new.co._weather_forecast = r.co._weather_forecast
        asyncio.run(new.co._learned.async_load())
        G = new.co._learned
        first = f"house loss {G.house_heat_loss_scale:.3f} ({G.house_heat_loss_samples}), COP {G.cop_scale:.3f} ({G.cop_samples})"
        new.state, new.t = r.state, r.t
        course = [power(new.co._thermal_model) / power(new.truth)]
        for _ in range(10):
            run(new, 48, kk)
            course.append(power(new.co._thermal_model) / power(new.truth))
        print(f"{house}: learned house loss {L.house_heat_loss_scale:.3f} ({L.house_heat_loss_samples}); next start, {what}: {first}; asked over needed each day "
              + " ".join(f"{c:.2f}" for c in course), flush=True)
