"""Shared rig: the real coordinator of either tree, on a real loop, with the
weather answered by a service stub. HPO_TREE selects the tree."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys, asyncio, logging
from datetime import datetime, timedelta, timezone
ROOT = os.environ["HPO_TREE"]
os.chdir(ROOT)
sys.path[:0] = [ROOT + "/tests", ROOT + "/tests/hastub", ROOT + "/custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as C
HEAD = os.path.exists(ROOT + "/custom_components/heatpump_optimizer/weather_feed.py")
NOW = datetime(2027, 1, 15, 6, 0, tzinfo=timezone.utc)

class LoopHass(FakeHass):
    def __init__(self, states=None):
        super().__init__(states); self.live = set(); self.fired = []
        self.bus.async_fire = lambda name, data=None, **k: self.fired.append((name, data))
        self.bus.async_listen_once = getattr(self.bus, "async_listen_once", lambda *a, **k: (lambda: None))
    def async_create_task(self, coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); self.live.add(t)
        t.add_done_callback(self.live.discard); return t

class Logs(logging.Handler):
    def __init__(self, level=logging.WARNING): super().__init__(level); self.rows = []
    def emit(self, r): self.rows.append((r.levelname, r.name.split(".")[-1], r.getMessage()[:300], bool(r.exc_info)))

def rows_of(now, temp, hours=48, start=-1, step=1):
    base = now.replace(minute=0, second=0, microsecond=0)
    t = temp if callable(temp) else (lambda h: temp)
    return [{"datetime": (base + timedelta(hours=h)).isoformat(), "temperature": t(h),
             "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(start, hours, step)]

def prices(now, hours=36):
    base = now.replace(minute=0, second=0, microsecond=0)
    return [{"total": 0.4 + 0.3 * ((h % 24) in (7, 8, 17, 18, 19)), "level": "NORMAL",
             "starts_at": (base + timedelta(hours=h)).isoformat()} for h in range(-1, hours)]

def set_prices(co, rows):
    if HEAD: co._price_feed.rows = rows
    else: co._prices = rows

def weather(hass, now, temp, answer, available=True):
    """The entity's state and what get_forecasts answers."""
    if available:
        hass.states.set("weather.home", FakeState("cloudy", attributes={"temperature": temp, "temperature_unit": "°C",
            "wind_speed_unit": "m/s", "wind_speed": 3.0, "humidity": 85.0}, last_updated=now))
    else:
        hass.states.set("weather.home", FakeState("unavailable", attributes={}, last_updated=now))
    async def call(domain, service, data=None, blocking=False, return_response=False, **k):
        if (domain, service) in (("weather", "get_forecasts"),):
            if isinstance(answer, Exception): raise answer
            return answer
        hass.calls_made = getattr(hass, "calls_made", []); hass.calls_made.append((domain, service, dict(data or {})))
        return None
    hass.services.async_call = call

BASE = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
        "target_temperature": 21.0, "min_temperature": 19.0, "max_temperature": 23.0}

def sensors(hass, now, thermometer=None, indoor=21.0):
    hass.states.set("sensor.indoor", FakeState(str(indoor), last_updated=now, unit="°C"))
    if thermometer is not None:
        hass.states.set("sensor.outdoor", FakeState(str(thermometer), last_updated=now, unit="°C"))

async def settle(hass):
    for _ in range(400):
        if not hass.live: return
        await asyncio.wait(list(hass.live), timeout=0.05)

def make(hass, entry, now, **kw):
    dt_util.freeze(now)
    co = C.HeatPumpOptimizerCoordinator(hass, entry, **kw)
    async def nf(): return None
    co._fetch_tibber_prices = nf
    co._fetch_solar_forecast = nf
    set_prices(co, prices(now))
    return co

def kwh12(co):
    r = co._optimization_result
    return None if r is None else round(float(sum(r.power_schedule[:48])) * 0.25, 2)

def report(co, tag):
    st = co._ctx._current_state if hasattr(co, "_ctx") else co._current_state
    pend = co._pending_prediction or {}
    print(f"{tag:58s} state.outdoor={st.outdoor_temperature!s:6} kWh12={kwh12(co)} next interval's outdoor sample={pend.get('outdoor')}", flush=True)
