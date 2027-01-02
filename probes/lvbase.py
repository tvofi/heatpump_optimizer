"""Shared set-up of the probes: a registry that behaves as Home Assistant's, real tasks, whole cycles."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import logging
import sys
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import reg

REG = reg.install()
if "-v" not in sys.argv:
    logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import const as c, coordinator as cm, issues  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

DOMAIN = "heatpump_optimizer"
T0 = datetime(2026, 1, 15, 12, 7, tzinfo=timezone.utc)
HEAD = hasattr(issues, "clear_unraised")


class LiveHass(FakeHass):
    """Spawned work runs, eagerly, as Home Assistant starts it."""

    def __init__(self):
        super().__init__()
        self.issues = []
        self.live = []

    def async_create_task(self, coro, name=None, eager_start=True):
        loop = asyncio.get_running_loop()
        task = asyncio.Task(coro, loop=loop, eager_start=True) if eager_start else loop.create_task(coro)
        self.live.append(task)
        return task

    async def settle(self):
        for _ in range(50):
            pending = [t for t in self.live if not t.done()]
            if not pending:
                return
            await asyncio.wait(pending, timeout=0.02)


def inline(fn, a, _cancelled=None):
    return fn(*a)


cm._run_in_process = inline


def feed(coord):
    """Prices and weather, and no network."""
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    coord._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def nf(*a, **k):
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nf


async def setup(hass, entry):
    async def no_feed(self):
        return {}
    with mock.patch.object(cm.HeatPumpOptimizerCoordinator, "_async_update_data", no_feed):
        assert await ha_setup_entry(integration, hass, entry)
    await hass.settle()
    coord = entry.runtime_data
    coord._skip_solve_once = False
    feed(coord)
    return coord


async def reload(hass, entry):
    assert await ha_unload_entry(integration, hass, entry)
    await hass.settle()
    return await setup(hass, entry)


async def whole_cycle(coord):
    """One whole production cycle and its listeners (the notifier among them)."""
    feed(coord)
    data = await coord._async_update_data()
    coord.data = data
    held = getattr(coord, "_listeners", None) or []
    for listener in list(held.values() if isinstance(held, dict) else held):
        fn = listener[0] if isinstance(listener, tuple) else listener
        fn()
    return data


def house(**more):
    return {"tibber_token": "x", "weather_entity": "weather.home", "target_temperature": 21.0,
            "min_temperature": 19.0, "max_temperature": 23.0, "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "two_zone_mode": "off", "dhw_tank_volume": 0.0, **more}


def new_hass():
    hass = LiveHass()
    for eid, v in (("sensor.indoor", "21.0"), ("sensor.outdoor", "-3.0")):
        hass.states.set(eid, FakeState(v))
    return hass
