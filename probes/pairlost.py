"""A heat meter that reads 20 % low teaches two values that cancel: the COP scale and the house loss. The household replaces the meter.

What does the next start plan with? N half hours on the D7/s2 finder's rig (shim.py), the coordinator's own save, then a new coordinator of
the same entry whose configuration names another sensor in the heat meter's slot; and the same again with nothing replaced (null control).
After the replacement the new, right meter teaches on for four days: the same figure every 12 h.
METRIC: the COP scale, the house-loss scale, and the electric power the model thinks holds 21 C over the power that does (1 is right).
The last house has no heat meter: its heat is the power meter's reading at the modelled COP, and the power meter is what is replaced.
cwd: a tree. usage: pairlost.py [N] [factor the old meter reads at: 0.8] [words of the house]
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shim import M  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 600
LOW = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8
OUT = 0.0
ONLY = sys.argv[3] if len(sys.argv) > 3 else ""
KWH = {"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}
HOUSES = {
    "heat power meter": ({"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}, "heat_pump_thermal_power_entity"),
    "heat and electricity counters": ({"heat_pump_heat_energy_entity": "sensor.kwh", "heat_pump_energy_entity": "sensor.el"}, "heat_pump_heat_energy_entity"),
    "power meter alone": ({}, "heat_pump_power_entity"),
}


def power(model, out):
    """The electric power that holds 21 C by ``model``: what a plan would ask for."""
    p = model.params
    ua = model.effective_heat_loss_coefficient(p.house_heat_loss_base, 0.0, 0.0)
    return (ua * (21.0 - out) - p.internal_gains) / float(model.compute_cop(out, humidity=90.0))


def heat_meter(cfg):
    return any("thermal" in key or "heat_energy" in key for key in cfg)


def rig(cfg, low, k):
    r = M.Rig(out=OUT, **cfg)
    put = r.put

    def p(t):
        real, drew = r.heat, r.mean
        r.heat, r.mean = real * low, drew * (low if cfg.get("heat_pump_power_entity", "sensor.hp_power") in ("sensor.hp_power",) and not heat_meter(cfg) else 1.0)
        put(t)
        r.heat, r.mean = real, drew
        s = r.co.hass.states
        for e, v in (("sensor.kwh", k[0]), ("sensor.el", k[1]), ("sensor.new_kwh", k[0])):
            s.set(e, M.FakeState(f"{v:.3f}", last_updated=t, unit="kWh", attributes=KWH))
        s.set("sensor.new_power", M.FakeState(f"{drew:.3f}", last_updated=t, unit="kW"))
        s.set("sensor.new_heat", M.FakeState(f"{real * low:.3f}", last_updated=t, unit="kW"))
        s.get("select.mode").last_changed = M.START - timedelta(days=2)

    r.put = p
    return r


def run(r, n, low, k):
    for _ in range(n):
        r.cycle()
        r.interval(r.hold())
        k[0] += r.heat * 0.5 * low
        k[1] += r.mean * 0.5
    return r


def told(co, truth):
    L = co._learned
    return (f"COP scale {L.cop_scale:.3f} ({L.cop_samples:3d}), house loss {L.house_heat_loss_scale:.3f} ({L.house_heat_loss_samples:3d}), "
            f"power asked over power needed {power(co._thermal_model, OUT) / power(truth, OUT):.3f}")


def reloaded(cfg):
    co = M.C.HeatPumpOptimizerCoordinator(M.FakeHass(), M.FakeEntry(data={**M.CFG, **cfg}))
    asyncio.run(co._learned.async_load())
    return co


for house, (cfg, slot) in HOUSES.items():
    if ONLY not in house:
        continue
    k = [1000.0, 500.0]
    r = run(rig(cfg, LOW, k), N, LOW, k)
    asyncio.run(r.co._learned.async_save())
    print(f"{house}, reads {LOW:g} of the heat: learned           {told(r.co, r.truth)}")
    print(f"{house}, next start, nothing replaced (null): {told(reloaded(cfg), r.truth)}")
    print(f"{house}, next start, that meter replaced    : {told(reloaded({**cfg, slot: 'sensor.new'}), r.truth)}", flush=True)
    new = rig({**cfg, slot: {"sensor.heat": "sensor.new_heat", "sensor.kwh": "sensor.new_kwh", None: "sensor.new_power"}[cfg.get(slot)]}, 1.0, k)
    asyncio.run(new.co._learned.async_load())
    new.state, new.t = r.state, r.t
    course = [power(new.co._thermal_model, OUT) / power(new.truth, OUT)]
    for _ in range(8):
        run(new, 24, 1.0, k)
        course.append(power(new.co._thermal_model, OUT) / power(new.truth, OUT))
    print(f"{house}, the right meter teaches on, asked over needed every 12 h: " + " ".join(f"{c:.3f}" for c in course), flush=True)
