"""A pump meter that repeats its value and then falls silent (no 'unavailable'): what the interval books that finds it stale. Args: the tree.

The meter says 3.0 kW every minute until minute ``last`` and nothing after it; its age limit is 30 minutes. Cycles as the setting asks (30 minutes by
default). For each interval: what the closing read says, the cycle's mean, the energy booked and the plan's own ask.
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
from rig import *  # noqa: E402,F403
import asyncio  # noqa: E402
from datetime import timedelta  # noqa: E402
from heatpump_optimizer import cycle_draw as CD  # noqa: E402

CFG = {C.CONF_POWER_ENTITY: "sensor.kw"}  # noqa: F405


def mk(now, last):
    """The meter at ``now``: one value since long ago, reported each minute until ``last``."""
    return FakeState("3.0", last_updated=START - timedelta(hours=2), last_reported=min(now, last), unit="kW")  # noqa: F405


async def arm(minutes, silent_from, n):
    storage._reset_store_disk()  # noqa: F405
    last = START + timedelta(minutes=silent_from)  # noqa: F405
    cfg = {**CFG, "optimization_interval": minutes}
    hass, entry, coord = await build(START, cfg, {"sensor.kw": mk(START, last)})  # noqa: F405
    await cycle(hass, coord, START, {"sensor.kw": mk(START, last)})  # noqa: F405
    for i in range(1, n + 1):
        at = START + timedelta(minutes=minutes * i)  # noqa: F405
        before = coord._energy_totals["total_energy_kwh"]
        ask = sum((coord._pending_prediction or {}).get("split") or (0, 0)) * minutes / 60
        dt_util.freeze(at)  # noqa: F405
        await cycle(hass, coord, at, {"sensor.kw": mk(at, last)})  # noqa: F405
        booked = coord._energy_totals["total_energy_kwh"] - before
        lo, hi = minutes * (i - 1), minutes * i
        read = max(0.0, min(hi, silent_from) - lo)
        print(f"  cycles of {minutes} min, silent after minute {silent_from}; {lo}-{hi}: reported for {read:g} of {minutes} min, closing read "
              f"{coord._measured_power}, the cycle's mean {CD.draw_of(coord).closed}, booked {booked:.3f} kWh, the plan asked {ask:.3f}", flush=True)
    await close(hass, coord)  # noqa: F405


async def main():
    await arm(30, 31, 4)
    await arm(60, 1, 2)
    await arm(60, 61, 3)
    await arm(15, 16, 5)


asyncio.run(main())
