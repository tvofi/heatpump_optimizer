"""A pump whose online flag goes off for 20 s now and then and is back before the next read: what do the long samples still learn?

The flag's two changes are delivered to whoever listens. The pump heats on through them, so nothing about the house or the tank is different.
Two kinds of sample last longer than one cycle: the span of a heat counter (two half hours) and the stand of a hot-water tank whose
thermometer moves in whole degrees (about four hours a step at 0.24 K/h).
METRIC: samples and value of the house loss (a house with a heat counter) and of the tank's cooling rate, per spacing of the drops.
NULL CONTROL: no drops. cwd: a tree. usage: drops.py <days> [tank|house] [hours between drops, comma separated]
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shim import M  # noqa: E402

DAYS = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0
WHAT = sys.argv[2] if len(sys.argv) > 2 else "both"
KWH = {"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}


def drop(r, at):
    """Off for 20 s at ``at``; the cycle's read never sees it."""
    r.flag("offline", True, at)
    r.flag("offline", False, at + timedelta(seconds=20))


def rig(step, **cfg):
    r, kwh = M.Rig(out=-1.0, **cfg), [1000.0]
    put = r.put

    def p(t):
        tank = r.tank
        r.tank = round(tank / step) * step
        put(t)
        r.tank = tank
        r.co.hass.states.set("sensor.kwh", M.FakeState(f"{kwh[0]:.2f}", last_updated=t, unit="kWh", attributes=KWH))
        r.co.hass.states.get("select.mode").last_changed = M.START - timedelta(days=2)

    r.put = p
    return r, kwh


def run(every_h, step, tank, shift=0, **cfg):
    r, kwh = rig(step, **cfg)
    for i in range(int(DAYS * 48)):
        r.cycle()
        opened = r.t
        r.interval(r.hold())
        kwh[0] += r.heat * 0.5
        if tank and r.tank < 42.0:  # a charge the plan asked for, between two stands
            r.tank = 54.0
        if every_h and i >= shift and ((i - shift) * 0.5) % every_h in (0.0,):
            drop(r, opened + timedelta(minutes=11))
            M.dt_mod.freeze(r.t)
    L, S = r.co._learned, r.co._dhw_learner.standby
    if tank:
        return f"tank cooling samples {S.samples:3d}, rate {S.rate:.4f}"
    return f"house loss samples {L.house_heat_loss_samples:3d}, scale {L.house_heat_loss_scale:.4f}; COP samples {L.cop_samples:3d}"


asyncio.set_event_loop_policy(None)
SPACING = tuple(float(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else (0, 0.5, 1, 1.5, 2, 3, 6, 12)
if WHAT in ("house", "both"):
    for every in SPACING:
        for shift in (0, 1, 2) if every else (0,):
            print(f"heat counter, a drop every {every or '--':>4} h from half hour {shift} on: "
                  f"{run(every, 0.001, False, shift, heat_pump_heat_energy_entity='sensor.kwh')}", flush=True)
if WHAT in ("tank", "both"):
    for step in (1.0, 0.1):
        for every in SPACING:
            print(f"tank read in steps of {step:g} K, a drop every {every or '--':>4} h: {run(every, step, True)}", flush=True)
