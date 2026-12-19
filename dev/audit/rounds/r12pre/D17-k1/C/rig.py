"""Shared rig for the D17-k1 group C harnesses (not a harness itself).

An entry set through the real options flow (``HeatPumpOptimizerOptionsFlow``),
then a real ``HeatPumpOptimizerCoordinator`` over that entry on injected
prices and weather (the ``tests/plants.py:_r9f13_make`` rig), solving in
process. Writes nothing to disk.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path[:0] = ["tests", "custom_components"]

import voluptuous as vol  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.data_entry_flow import AbortFlow  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import config_flow, const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402

BASE_DATA = {
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
}


def new_hass(states=None):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    for eid, st in (states or {}).items():
        hass.states.set(eid, st)
    return hass


def new_entry(hass, data=None, options=None, entry_id="d17c"):
    entry = FakeEntry(data={**BASE_DATA, **(data or {})}, options=dict(options or {}), entry_id=entry_id)
    hass.config_entries.entries.append(entry)
    return entry


def _nested(value):
    inner = getattr(value, "schema", None)
    return inner if isinstance(inner, vol.Schema) else None


def untouched(schema):
    out = {}
    for marker, value in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = _nested(value)
        if inner is not None:
            out[key] = untouched(inner)
            continue
        default = getattr(marker, "default", vol.UNDEFINED)
        if default is not vol.UNDEFINED:
            out[key] = default() if callable(default) else default
            continue
        sug = (getattr(marker, "description", None) or {}).get("suggested_value")
        if sug is not None:
            out[key] = sug
    return out


def _merge(post, edits):
    """Place each flat edit where the form carries it (top level or a section)."""
    for k, v in edits.items():
        placed = False
        for sk, sv in post.items():
            if isinstance(sv, dict) and k in sv:
                sv[k] = v
                placed = True
        if not placed:
            post[k] = v
    return post


def options_flow(hass, entry):
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    return flow


async def save_page(hass, entry, step, edits, after_save=None, flow=None):
    """Open ``step`` as a user does, change ``edits``, submit; the result."""
    flow = flow or options_flow(hass, entry)
    shown = await getattr(flow, f"async_step_{step}")(None)
    post = _merge(untouched(shown["data_schema"]), dict(edits))
    if after_save is not None:
        post[const.CONF_AFTER_SAVE] = after_save
    try:
        result = await getattr(flow, f"async_step_{step}")(post)
    except AbortFlow as err:
        return {"type": "abort", "reason": err.reason}
    if result.get("type") == "create_entry":
        # What Home Assistant's options-flow manager does with a finished flow.
        hass.config_entries.async_update_entry(entry, options=dict(result.get("data") or {}))
    return result


def save(hass, entry, step, edits, after_save=None):
    return asyncio.run(save_page(hass, entry, step, edits, after_save))


def coordinator(hass, entry, now):
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [
        {"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
         "starts_at": (now + timedelta(hours=h - 2)).isoformat(), "level": "NORMAL"}
        for h in range(50)
    ]
    coord._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -5.0,
         "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
        for h in range(48)
    ]

    async def _noop(*_a, **_k):
        return None

    coord._fetch_tibber_prices = _noop
    coord._fetch_weather_forecast = _noop
    coord._fetch_solar_forecast = _noop
    return coord


LAST = {}


async def _inline(hass, optimizer, inputs):
    LAST["optimizer"], LAST["inputs"] = optimizer, inputs
    return optimize_in_process(optimizer, inputs)


def solve(coord):
    """One real cycle's state read plus solve; the published data dict."""
    with mock.patch.object(cmod, "_await_optimize", _inline):
        asyncio.run(coord._update_current_state())
        reason = asyncio.run(coord.async_run_optimization())
    data = coord._build_data_dict()
    return reason, data


def freeze(when):
    dt_util.freeze(when)


def tail():
    t0p, t0t = time.process_time(), time.thread_time()
    load1 = os.getloadavg()[0]
    tf = (t0p / t0t) if t0t else 1.0
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={load1:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            swp = next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0")
    except OSError:
        swp = "0"
    print(f"RESULT swapins={swp}")
