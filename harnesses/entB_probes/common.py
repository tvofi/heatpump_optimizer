import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio
sys.path.insert(0, os.path.join(os.getcwd(), "tests")); sys.path.insert(0, os.path.join(os.getcwd(), "tests", "hastub")); sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
from datetime import timedelta
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dt_util
import heatpump_optimizer.coordinator as cm
from heatpump_optimizer import switch as sw, const

class QueueHass(FakeHass):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.pending = []
    def async_create_task(self, coro, name=None, eager_start=True):
        self.pending.append(coro)
        return None

async def drain(hass, run_refresh=True):
    n = 0
    while hass.pending:
        c = hass.pending.pop(0)
        await c
        n += 1
    return n

def make(extra=None, states=None, entry_id="entb1", price=None):
    hass = QueueHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set("sensor.tank", FakeState("45.0", attributes={"unit_of_measurement": "°C", "device_class":"temperature"}))
    for k, v in (states or {}).items():
        hass.states.set(k, v if isinstance(v, FakeState) else FakeState(v))
    _orig = hass.services.async_call
    async def _reflect(domain, service, data=None, *a, **k):
        r = await _orig(domain, service, data, *a, **k)
        eid = (data or {}).get("entity_id")
        if isinstance(eid, str):
            old = hass.states.get(eid)
            attrs = dict(getattr(old, "attributes", {}) or {})
            if service == "select_option": hass.states.set(eid, FakeState(data["option"], attributes=attrs))
            elif service in ("turn_on", "turn_off") and domain in ("switch", "input_boolean"): hass.states.set(eid, FakeState(service[5:], attributes=attrs))
            elif service == "set_value": hass.states.set(eid, FakeState(str(data["value"]), attributes=attrs))
        return r
    hass.services.async_call = _reflect
    cfg = {"tibber_token": "x", "weather_entity": "weather.home",
           "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.tank"}
    cfg.update(extra or {})
    cfg = {k: v for k, v in cfg.items() if v is not None}
    entry = FakeEntry(data=cfg)
    entry.entry_id = entry_id
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": (price(h) if price else round(0.6 + 0.5 * (h % 12) / 12, 4)), "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    coord._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -5.0,
         "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    async def nf(*a, **k): return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nf
    return hass, entry, coord

def switches(hass, entry, coord):
    added = []
    def add(ents):
        for e in ents: e.hass = hass
        added.extend(ents)
    entry.runtime_data = coord
    asyncio.run(sw.async_setup_entry(hass, entry, add))
    return {e._attr_translation_key: e for e in added}

def run(coro): return asyncio.run(coro)

async def cycle(coord):
    await drain(coord.hass)
    d = await coord._async_update_data()
    await drain(coord.hass)
    coord.data = d
    return d
