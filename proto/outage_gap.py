"""Section D, the outage gap: a real coordinator loads a stored heartbeat (_async_load_energy_totals, so _detect_outage) at each
interval. Prints, per age of the last save, whether the two hour recovery window opens and hot water queues.
From the repository root: PYTHONPATH=tests/hastub:custom_components:tests python3 <this file>"""
import asyncio
from datetime import datetime, timedelta, timezone
import plants as P
from homeassistant.util import dt as dt_util
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
P._R9F13_NOW = NOW
AGES = {30: (25, 35, 90, 91), 60: (55, 65, 90, 91), 72: (90, 91), 90: (85, 95, 112, 113), 120: (115, 125, 150, 151)}


def read(interval, age, on=True):
    dt_util.freeze(NOW)
    c = P._r9f13_make("live", {"optimization_interval": float(interval), "outage_recovery_enabled": on})[2]

    async def stored():
        return {"last_tick": (NOW - timedelta(minutes=age)).isoformat()}
    c._energy_store.async_load = stored
    asyncio.run(c._async_load_energy_totals())
    window, queued = c._outage_recovery_until is not None, c._outage_dhw_until is not None
    assert window == queued
    return "outage" if window else "no outage"


for m, ages in AGES.items():
    print("RESULT interval", m, "|", ", ".join("%d min ago: %s" % (a, read(m, a)) for a in ages), "| null 240:", read(m, 240))
print("RESULT interval 120, recovery off |", ", ".join("%d: %s" % (a, read(120, a, False)) for a in (115, 125, 240)))
print("RESULT saved at 120, interval now 30 | 115 min ago:", read(30, 115))
