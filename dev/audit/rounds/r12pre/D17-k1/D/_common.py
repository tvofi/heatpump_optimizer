"""Shared rig for the D17-k1 group-D harnesses (imported, never run alone).

Thread pin first; then the tree's stub and package on the path, relative to
the repository root the harness is run from.
"""
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
sys.path[:0] = ["tests", "custom_components"]

import asyncio  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.data_entry_flow import AbortFlow  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
_T0 = (time.process_time(), time.thread_time())


def base_data():
    return {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_DHW_TANK_VOLUME: 180.0}


def options_flow(opts=None, states=None, entry_id="d17d"):
    """An options flow over an entry, as the integration's options dialog builds it."""
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-2.0"))
    for k, v in (states or {}).items():
        hass.states.set(k, v)
    entry = FakeEntry(data=base_data(), options=dict(opts or {}), entry_id=entry_id)
    hass.config_entries.entries.append(entry)
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    return flow, entry, hass


def submit(flow, step, answers):
    async def go():
        try:
            return await getattr(flow, f"async_step_{step}")(dict(answers) if answers is not None else None)
        except AbortFlow as err:
            return {"type": "abort", "reason": err.reason}
    return asyncio.run(go())


def form_defaults(result):
    out = {}
    for key in result["data_schema"].schema:
        d = getattr(key, "default", None)
        out[str(key)] = d() if callable(d) else None
    return out


def coordinator(opts, *, now=NOW, tout=-2.0, states=None, entry_id="d17dc"):
    """A coordinator on injected 50 h of prices and flat weather, fetches no-ops (tests/plants.py `_r9f13_make`)."""
    dtu.freeze(now)
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState(str(tout)))
    for k, v in (states or {}).items():
        hass.states.set(k, v)
    entry = FakeEntry(data=base_data(), options=dict(opts or {}), entry_id=entry_id)
    hass.config_entries.entries.append(entry)
    coord = cmod.HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
                      "starts_at": (now + timedelta(hours=h - 2)).isoformat(), "level": "NORMAL"}
                     for h in range(50)]
    coord._weather_forecast = [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": tout,
                                "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def noop(*_a, **_k):
        return None
    coord._fetch_tibber_prices = noop
    coord._fetch_weather_forecast = noop
    coord._fetch_solar_forecast = noop
    return hass, entry, coord


async def _inline(hass, optimizer, inputs):
    return optimize_in_process(optimizer, inputs)


def solve(coord):
    """One real optimization cycle, the in-process fallback forced (tests/plants.py `_r9f13_inline`)."""
    with mock.patch.object(cmod, "_await_optimize", _inline):
        reason = asyncio.run(coord.async_run_optimization())
    return reason, coord._optimization_result


def footer():
    p, t = time.process_time() - _T0[0], time.thread_time() - _T0[1]
    print(f"RESULT thread_factor={p / t if t > 0 else 1.0:.3f}")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        print("RESULT load1=nan")
    swap = "nan"
    try:
        with open("/proc/vmstat") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    swap = line.split()[1]
    except OSError:
        pass
    print(f"RESULT swapins={swap}")
