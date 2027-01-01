"""Shared rig (not a harness itself): the real coordinator on a real asyncio loop.

Spawned loads and saves really run; stores live in the stub's JSON `_DISK`, so a
second Rig over the same disk is a restart. HPO_TREE selects another tree.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys, asyncio, json, logging, time
from datetime import datetime, timedelta, timezone
ROOT = os.environ.get("HPO_TREE", os.getcwd())
os.chdir(ROOT)
sys.path[:0] = [ROOT + "/tests", ROOT + "/tests/hastub", ROOT + "/custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage
from heatpump_optimizer import coordinator as C
START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)

class LoopHass(FakeHass):
    def __init__(self, states=None):
        super().__init__(states); self.live = set(); self.fired = []
        self.bus.async_fire = lambda name, data=None, **k: self.fired.append((name, data))
        self.bus.async_listen_once = getattr(self.bus, "async_listen_once", lambda *a, **k: (lambda: None))
    def async_create_task(self, coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); self.live.add(t)
        t.add_done_callback(self.live.discard); return t

class Logs(logging.Handler):
    def __init__(self): super().__init__(logging.WARNING); self.rows = []
    def emit(self, r):
        self.rows.append((r.levelname, r.name.split(".")[-1], r.getMessage()[:240], bool(r.exc_info)))

BASE = {"tibber_token": "x", "weather_entity": "weather.home", "dhw_tank_volume": 200.0,
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0}

def states(now, extra=None):
    out = {"sensor.indoor": FakeState("21.0", last_updated=now, unit="°C"),
           "sensor.outdoor": FakeState("-3.0", last_updated=now, unit="°C")}
    for k, v in (extra or {}).items(): out[k] = FakeState(v, last_updated=now) if isinstance(v, str) else v
    return out

def feed(coord, now, hours=36):
    base = now.replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": 0.4 + 0.3 * ((h % 24) in (7, 8, 17, 18, 19)), "level": "NORMAL",
                      "starts_at": (base + timedelta(hours=h)).isoformat()} for h in range(hours)]
    coord._weather_forecast = [{"datetime": (base + timedelta(hours=h)).isoformat(), "temperature": -5.0,
        "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(hours)]
    async def nf(): return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nf

async def settle(hass):
    for _ in range(200):
        if not hass.live: return
        await asyncio.wait(list(hass.live), timeout=0.05)

async def build(now, cfg=None, extra=None, hours=36):
    dt_util.freeze(now)
    hass = LoopHass(states(now, extra))
    entry = FakeEntry(data={**BASE, **(cfg or {})})
    coord = C.HeatPumpOptimizerCoordinator(hass, entry)
    await settle(hass)
    feed(coord, now, hours)
    return hass, entry, coord

async def cycle(hass, coord, now, extra=None, hours=36):
    dt_util.freeze(now)
    for k, v in states(now, extra).items(): hass.states.set(k, v)
    feed(coord, now, hours)
    data = await coord._async_update_data()
    coord.data = data
    await settle(hass)
    return data

async def close(hass, coord):
    try: await coord.async_shutdown()
    finally:
        await settle(hass)
