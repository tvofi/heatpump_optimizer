"""Verifier-own builder (independent of the finder's rig.py). Run from WT with PYTHONPATH=tests/hastub."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys
from datetime import datetime, timedelta, timezone
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState  # noqa
from homeassistant.util import dt as dt_util  # noqa
from heatpump_optimizer import const  # noqa
from heatpump_optimizer import coordinator as cmod  # noqa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa
from heatpump_optimizer.optimizer import optimize_in_process  # noqa

CAP = {}

def build(now, states, data=None, options=None, price=lambda h: 1.0, outdoor=0.0, eid="own"):
    dt_util.freeze(now)
    hass = FakeHass()
    for k, v in states.items():
        hass.states.set(k, FakeState(v))
    d = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    d.update(data or {})
    entry = FakeEntry(data=d, options=dict(options or {}), entry_id=eid)
    hass.config_entries.entries.append(entry)
    c = HeatPumpOptimizerCoordinator(hass, entry)
    c._prices = [{"total": price(h), "starts_at": (now + timedelta(hours=h - 1)).isoformat(), "level": "NORMAL"} for h in range(49)]
    c._weather_forecast = [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": outdoor,
                            "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0} for h in range(48)]
    async def _n(*a, **k):
        return None
    c._fetch_tibber_prices = c._fetch_weather_forecast = c._fetch_solar_forecast = _n
    return hass, entry, c

async def _inl(hass, opt, inputs):
    CAP["opt"], CAP["inputs"] = opt, inputs
    return optimize_in_process(opt, inputs)

def cycle(c):
    with mock.patch.object(cmod, "_await_optimize", _inl):
        asyncio.run(c._update_current_state())
        asyncio.run(c.async_run_optimization())
    return c._build_data_dict()
