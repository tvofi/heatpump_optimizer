"""Minutes a boost's output outlives its end, and what a house without a power meter books.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/design/timed-wish/end.py   (needs the finder's D17/s3/rig.py)
metric: minutes after the boost's end, stepped by one, in which the published action is still the boost; kWh booked over the three hours.
"""
import os, sys  # noqa: E401
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa: F401,F403,E402


async def one(length, phase, press=True):
    fresh(); r = Rig(drop=("heat_pump_power_entity",), price=lambda t: 1.0)
    r.vals["sensor.indoor"] = ("22.8", "°C"); r.vals["sensor.tank"] = ("55", "°C")
    await r.start(); await r.cycle(30); e0 = r.c.data["total_energy_kwh"]
    over = run = 0
    for m in range(1, 181):
        r.now += timedelta(minutes=1); r.touch()
        if press and m == phase:
            await r.call("set_boost", {"channel": "space", "duration": length}); await r.drain(); end = r.now + timedelta(minutes=length)
        for t in list(getattr(r.hass, "timers", [])):
            if getattr(t[1], "__name__", "") == "_due" and press and m >= phase and r.now >= end:
                r.hass.timers.remove(t); t[1](r.now); await r.drain()
        if m % 30 == 0:
            await r.c.async_refresh(); await r.drain()
        on = r.c.data["current_action"].get("mode") == "boost"
        run += on
        over += bool(press and m >= phase and r.now >= end and on)
    return over, run, r.c.data["total_energy_kwh"] - e0

for length, phase in ((60, 10), (120, 10), (45, 10), (45, 20)):
    o, n, k = asyncio.run(one(length, phase)); print(f"{length} min pressed {phase} min into a cycle: outlives its end by {o} min, runs {n} min, books {k:.2f} kWh, drew {n * 5 / 60:.2f}", flush=True)
print("no boost:", asyncio.run(one(60, 10, False)))
