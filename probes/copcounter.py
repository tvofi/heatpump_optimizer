"""A house with a heat counter, an electricity counter and the pump's own COP sensor; that sensor reads LOW times the truth and is replaced.

The COP scale is learned on the sensor; the house loss is replayed from a slab that the draw times that COP has warmed between the counter's
steps. 240 half hours on the D7/s2 finder's rig (shim.py), the coordinator's own save, a new coordinator with another sensor in the COP slot.
METRIC: COP scale, house loss, and the electric power the model thinks holds 21 C over the power that does (1 is right). The true house is 1.
NULL CONTROLS: the same start with nothing replaced; a sensor that reads right. cwd: a tree. usage: copcounter.py
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shim import M  # noqa: E402

OUT = 0.0
KWH = {"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}
CFG = {"heat_pump_heat_energy_entity": "sensor.kwh", "heat_pump_energy_entity": "sensor.el", "heat_pump_cop_entity": "sensor.cop"}


def power(model):
    p = model.params
    ua = model.effective_heat_loss_coefficient(p.house_heat_loss_base, 0.0, 0.0)
    return (ua * (21.0 - OUT) - p.internal_gains) / float(model.compute_cop(OUT, humidity=90.0))


def told(co, truth):
    L = co._learned
    return (f"COP scale {L.cop_scale:.3f} ({L.cop_samples}), house loss {L.house_heat_loss_scale:.3f} ({L.house_heat_loss_samples}), "
            f"asked over needed {power(co._thermal_model) / power(truth):.3f}")


for low in (1.0, 1.25, 1.5, 0.8):
    k, r = [1000.0, 500.0], M.Rig(out=OUT, **CFG)
    put, cop = r.put, float(r.truth.compute_cop(OUT, humidity=90.0))

    def p(t):
        put(t)
        s = r.co.hass.states
        for e, v in (("sensor.kwh", k[0]), ("sensor.el", k[1])):
            s.set(e, M.FakeState(f"{v:.3f}", last_updated=t, unit="kWh", attributes=KWH))
        s.set("sensor.cop", M.FakeState(f"{cop * low:.3f}", last_updated=t))
        s.get("select.mode").last_changed = M.START - timedelta(days=2)

    r.put = p
    for _ in range(240):
        r.cycle()
        r.interval(r.hold())
        k[0] += r.heat * 0.5
        k[1] += r.mean * 0.5
    asyncio.run(r.co._learned.async_save())
    line = [f"the COP sensor reads {low:g} x: learned {told(r.co, r.truth)}"]
    for what, cfg in (("nothing replaced", CFG), ("it is replaced", {**CFG, "heat_pump_cop_entity": "sensor.cop2"})):
        co = M.C.HeatPumpOptimizerCoordinator(M.FakeHass(), M.FakeEntry(data={**M.CFG, **cfg}))
        asyncio.run(co._learned.async_load())
        line.append(f"{what}: {told(co, r.truth)}")
    print("; ".join(line), flush=True)
