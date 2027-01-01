"""A running experiment, and a pump whose connection drops for 20 s between two reads: does the experiment go on?

cwd: a tree. The coordinator's own cycle, then its _run_system_identification, over a real SystemIdentification in its step phase.
Cases: nothing; the online flag alone drops; the whole connection drops, so the mode select is unavailable with it and comes back
in the same mode (its last_changed moves); only the select drops (no online flag set up); the pump's duty sensor says idle for five
minutes, as a compressor that stops and starts again does; the pump is offline at the read.
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import fixer_harness as fh  # noqa: E402
from homeassistant.util import dt as dt_mod  # noqa: E402

from heatpump_optimizer import coordinator as cm, sysid  # noqa: E402


async def no_step(*_a, **_k):
    return None


cm._sysid_step_off_loop = no_step
CFG = sysid.SysIdConfig()
SETUP = {"select alone": {"heat_pump_online_entity": None}, "duty sensor, no rest": {"heat_pump_duty_entity": "sensor.duty"},
         "duty sensor rests 5 min": {"heat_pump_duty_entity": "sensor.duty"}}
CASES = ("nothing", "online flag alone", "whole connection", "select alone", "duty sensor, no rest", "duty sensor rests 5 min",
         "offline at the read")


def sample(when):
    fields = {f: 0.0 for f in sysid.SysIdSample.__dataclass_fields__}
    return sysid.SysIdSample(**{**fields, "when": when})


def run(case):
    fh.SIGNALS.pop("rest", None)
    if case.startswith("duty sensor"):
        fh.SIGNALS["rest"] = ("sensor.duty", "idle", "heating")
    rig = fh.Rig(**SETUP.get(case, {}))
    for _ in range(6):  # three quiet hours: the mode select sees every interval
        rig.cycle()
        rig.interval(None)
    rig.cycle()
    x = rig.co._sysid = sysid.SystemIdentification(CFG)
    x.phase, x.phase_started, x.samples = sysid.PHASE_STEP, rig.t, [sample(rig.t)]
    start = rig.t
    down, up = start + timedelta(minutes=10), start + timedelta(minutes=10, seconds=20)
    if case in ("online flag alone", "whole connection"):
        rig.flag("offline", True, down)
        rig.flag("offline", False, up)
    if case in ("whole connection", "select alone"):
        rig.changed["cooling"] = up  # unavailable at minute 10, the same mode again 20 s later
    if case in ("duty sensor rests 5 min",):
        rig.flag("rest", True, down)
        rig.flag("rest", False, start + timedelta(minutes=15))
    if case in ("offline at the read",):
        rig.flag("offline", True, down)
    rig.interval(None)
    rig.cycle()
    dt_mod.freeze(rig.t)
    asyncio.run(rig.co._run_system_identification(None))
    L = rig.co._learned
    return f"{case:24} phase {x.phase:9} reason {x.result.reason or '-':16} house folds {L.house_heat_loss_samples}"


if __name__ == "__main__":
    hours = {k: getattr(CFG, k) for k in ("settle_hours", "step_hours", "relax_hours") if hasattr(CFG, k)}
    print(f"experiment lasts {hours}")
    for c in CASES:
        print(run(c))
