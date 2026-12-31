"""Reviewer's own: one forecast row that is not a mapping. usage: row.py <tree>
A: the real coordinator method with a planted service reply. B: the same rows given by a real HA weather entity."""
import sys, os, asyncio, types, tempfile, logging
from datetime import timedelta
sys.dont_write_bytecode = True
sys.path.append(os.environ["HX"]); sys.path.insert(0, sys.argv[1])
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from homeassistant.const import __version__
import custom_components.heatpump_optimizer.coordinator as c
logging.disable(logging.CRITICAL)
C = c.HeatPumpOptimizerCoordinator
now = dt_util.utcnow().replace(minute=0, second=0, microsecond=0)
def good(i, t): return {"datetime": (now + timedelta(hours=i)).isoformat(), "temperature": t, "wind_speed": 3.0, "precipitation": 0.0}
class Fake:
    _weather_fetch_failed = C._weather_fetch_failed; _weather_fetch_recovered = C._weather_fetch_recovered; weather_stale_hours = C.weather_stale_hours
    def __init__(s, reply, unit, held):
        s._config = types.SimpleNamespace(weather_entity="weather.w"); s._weather_forecast = held; s._weather_outage_cycles = 0; s._weather_stale_since = None; s._solar_radiation_forecast = []
        st = types.SimpleNamespace(state="sunny", attributes={"temperature_unit": unit, "temperature": 41.0 if unit == "°F" else 5.0, "wind_speed_unit": "m/s", "precipitation_unit": "mm"})
        async def call(*a, **k): return {"weather.w": {"forecast": reply}}
        s.hass = types.SimpleNamespace(services=types.SimpleNamespace(async_call=call), states=types.SimpleNamespace(get=lambda e: st))
        s.reason = None
print("ha", __version__)
for unit, t in (("°C", 5.0), ("°F", 41.0)):
    for name, bad in (("null: all good", None), ("'x'", ["x"]), ("None", [None])):
        for held in ([], [{"held": 1}]):
            f = Fake([good(0, t)] + (bad or []) + [good(i, t) for i in range(1, 24)], unit, list(held))
            orig = f._weather_fetch_failed
            def rec(r, f=f, orig=orig): f.reason = r; orig(r)
            f._weather_fetch_failed = rec
            asyncio.run(C._fetch_weather_forecast(f))
            n = f._weather_forecast
            kind = "held kept" if n and n[0] == {"held": 1} else "made from present weather" if len(n) == 48 else "fetched"
            print(f"A {unit} bad row {name:15} held={bool(held)!s:5} -> {kind}, {len(n)} rows, stale={f._weather_stale_since is not None}, {f.reason}")
async def real():
    from homeassistant.components import weather as w
    from homeassistant.helpers.entity_component import EntityComponent
    from homeassistant.util.unit_system import US_CUSTOMARY_SYSTEM, METRIC_SYSTEM
    from homeassistant.setup import async_setup_component
    for name, bad in (("null: all good", []), ("'x'", ["x"]), ("None", [None])):
        for us, uname in ((METRIC_SYSTEM, "metric"), (US_CUSTOMARY_SYSTEM, "US")):
            with tempfile.TemporaryDirectory() as d:
                hass = HomeAssistant(d)
                try:
                    hass.config.units = us
                    from homeassistant.config_entries import ConfigEntries
                    hass.config_entries = ConfigEntries(hass, {}); hass.config_entries.async_wait_initialized = (lambda: asyncio.sleep(0))
                    from homeassistant.helpers import frame, entity_registry as er, device_registry as dr, issue_registry as ir, translation
                    try: frame.async_setup(hass)
                    except Exception: pass
                    for m in (dr, er, ir):
                        if hasattr(m, 'async_setup') and m is not ir: m.async_setup(hass)
                        try: r = m.async_load(hass, load_empty=True)
                        except TypeError: r = m.async_load(hass)
                        if asyncio.iscoroutine(r): await r
                    await w.async_setup(hass, {}) 
                    class W(w.WeatherEntity):
                        _attr_name = "w"; _attr_condition = "sunny"; _attr_native_temperature = 5.0; _attr_native_temperature_unit = "°C"; _attr_native_wind_speed_unit = "m/s"
                        _attr_supported_features = w.WeatherEntityFeature.FORECAST_HOURLY; _attr_should_poll = False
                        async def async_forecast_hourly(self): return [{"datetime": now.isoformat(), "native_temperature": 5.0, "condition": "sunny"}] + bad
                    e = W(); e.entity_id = "weather.w"
                    comp = hass.data[w.DATA_COMPONENT] if hasattr(w, "DATA_COMPONENT") else hass.data["weather"]
                    await comp.async_add_entities([e])
                    try:
                        r = await hass.services.async_call("weather", "get_forecasts", {"entity_id": "weather.w", "type": "hourly"}, blocking=True, return_response=True)
                        print(f"B {uname} native row {name:15} -> reply {len(r['weather.w']['forecast'])} rows, {[type(x).__name__ for x in r['weather.w']['forecast']]}")
                    except Exception as x: print(f"B {uname} native row {name:15} -> the service itself raises {type(x).__name__}: {x}")
                finally: await hass.async_stop(force=True)
try: asyncio.run(real())
except Exception:
    import traceback; traceback.print_exc()
