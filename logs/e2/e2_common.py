"""Shared set-up for the E2 probes: run from a tree root with PYTHONPATH=tests/hastub."""
import asyncio, json, logging, math, sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage
import heatpump_optimizer.coordinator as co

T0 = datetime(2026, 3, 10, 12, 0, tzinfo=timezone.utc)
dt_util.freeze(T0)
logging.disable(logging.CRITICAL)
DATA = {"tibber_token": "x", "weather_entity": "weather.home", "dhw_tank_volume": 200.0}

def coordinator(extra=None, states=None, hass=None):
    hass = hass or FakeHass(states)
    return co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={**DATA, **(extra or {})}))

def put(store, doc):
    storage._DISK[store._store_key] = json.dumps(doc); storage._VERSIONS.pop(store._store_key, None)

def disk(store):
    return json.loads(storage._DISK[store._store_key]) if store._store_key in storage._DISK else None

def run(c):
    return asyncio.run(c)

def show(label, value):
    print(f"{label}: {value}")

def tried(f):
    try:
        return f()
    except Exception as err:
        return f"raised {type(err).__name__}: {err}"
