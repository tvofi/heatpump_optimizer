"""Full coordinator cycles for the D17-k1 group-B harnesses (not a harness).

The builder is tests/cycle_lane.py's `_measure`: a real
HeatPumpOptimizerCoordinator on FakeHass, fetchers no-ops, the worker pipe
`_run_in_process` replaced by an inline call, the clock frozen.
"""
import asyncio
import itertools
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
import _common  # noqa: E402,F401  (thread pin, paths)
from _common import FakeEntry, FakeHass, FakeState  # noqa: E402

from heatpump_optimizer import coordinator as cm  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

NOW = datetime(2026, 1, 15, 12, 7, tzinfo=timezone.utc)


def _inline_run(fn, a, _cancelled=None):
    return fn(*a)


cm._run_in_process = _inline_run

BASE = {"tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "two_zone_mode": "off"}


_IDS = itertools.count()


def build(cfg=None, states=None, options=None, t_out=-3.0, prices=None, hass=None, entry_id=None):
    """A coordinator over a fresh entry; each entry id is new unless given, so the
    process-wide storage stub never carries one run's records into the next."""
    hass = hass or FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState(str(t_out)))
    for k, v in (states or {}).items():
        hass.states.set(k, v if isinstance(v, FakeState) else FakeState(str(v)))
    entry = FakeEntry(data={**BASE, **(cfg or {})}, options=dict(options or {}),
                      entry_id=entry_id or f"d17b{next(_IDS)}")
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    hour = NOW.replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": (prices(h) if prices else round(0.6 + 0.5 * (h % 12) / 12, 4)),
                      "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    coord._weather_forecast = [
        {"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": t_out - 2.0,
         "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def nf():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = nf
    coord._fetch_solar_forecast = nf
    return hass, coord


def cycles(coord, n=1, now=NOW, step=timedelta(minutes=15)):
    out = []

    async def go():
        await asyncio.gather(*getattr(coord.hass, "_tasks", []))
        for i in range(n):
            dt_util.freeze(now + i * step)
            try:
                out.append(await coord._async_update_data())
            finally:
                dt_util.freeze(None)
    asyncio.run(go())
    return out
