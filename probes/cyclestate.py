"""A state of the plant that is real, short enough to miss every read, and comes again and again: is it taken for a flapping signal?

A stove whose thermostat runs it MIN minutes every EVERY hours (3 kW into the room), or a pump whose fault stops it as long, always between
two reads; each change is delivered to whoever listens, and a state keeps the instant it began, as Home Assistant's last_changed does.
METRIC: samples and value of the house loss after DAYS days (the true house is 1). NULL CONTROLS: the same house without the state; and the
state once in EVERY = 4 h, which no rule on flapping reaches.
ARM words: a fault that stands the same minutes under two codes, the second for its last 20 s.
cwd: a tree. usage: cyclestate.py <days> <stove|fault|words> [minutes:hours, comma separated]
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shim import M  # noqa: E402

DAYS, WHAT = float(sys.argv[1]), sys.argv[2]
ARMS = [tuple(float(x) for x in a.split(":")) for a in (sys.argv[3] if len(sys.argv) > 3 else "0:0,20:4,20:2,20:1,10:1,5:1").split(",")]
NAME = "external_heat" if WHAT == "stove" else "fault"


def kept(states):
    """Home Assistant's own rule: a state written again with the same value keeps its last_changed."""
    raw = states.set

    def put(entity, state):
        old = states.get(entity)
        if old is not None and old.state == state.state:
            state.last_changed = old.last_changed
        raw(entity, state)

    states.set = put


def run(minutes, every, **cfg):
    r = M.Rig(out=-1.0, **cfg)
    kept(r.co.hass.states)
    for i in range(int(DAYS * 48)):
        r.cycle()
        on = bool(every) and (i * 0.5) % every == 0.0 and i > 0
        if on and WHAT == "words":
            t = r.t
            M.SIGNALS["fault"] = ("sensor.fault", "12", "0")
            r.flag("fault", True, t + timedelta(minutes=4))
            M.SIGNALS["fault"] = ("sensor.fault", "7", "0")
            r.flag("fault", True, t + timedelta(minutes=4 + minutes, seconds=-20))
            r.flag("fault", False, t + timedelta(minutes=4 + minutes))
            M.dt_mod.freeze(t)
            r.interval(r.hold(), heat=lambda _: 1.0 - minutes / 30.0)
        else:
            r.interval(r.hold(), ((NAME, 4, 4 + int(minutes)),) if on else ())
    L = r.co._learned
    return f"house loss samples {L.house_heat_loss_samples:3d}, scale {L.house_heat_loss_scale:.4f}"


asyncio.set_event_loop_policy(None)
EXTRA = {"heat_pump_fault_entity": "sensor.fault"} if WHAT == "words" else {}
for minutes, every in ARMS:
    print(f"{WHAT}, {minutes:g} minutes every {every:g} h: {run(minutes, every, **EXTRA)}", flush=True)
