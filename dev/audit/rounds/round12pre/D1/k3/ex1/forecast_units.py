"""D1 round12pre k3 ex1 -- one non-dict forecast row fails the whole fetch on any
weather entity whose units need converting (degF/mph/in, or degC with km/h wind --
the common metric default), where an all-model-unit entity (degC, m/s, mm) drops
just the row.

Metric: feed_rows_adopted = rows of coordinator._weather_forecast after one real
  HeatPumpOptimizerCoordinator._fetch_weather_forecast whose temperature is the
  fed 4.0 degC (39.2 degF) -- i.e. rows taken from the provider's reply, not the
  fabricated constant trajectory (30 attr -> other value). Keyed on the stored
  rows the production seam delivers, not on any input attribute.
Instrumented symbols: coordinator:HeatPumpOptimizerCoordinator._fetch_weather_forecast,
  coordinator:_forecast_in_model_units, coordinator:_plausible_forecast_rows.
Command:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex1/forecast_units.py [--perturb]
Expected:  baseline  imperial_/kmh_bad_row_adopted=0 (each of 3 hostile rows), *_bad_row_failed_fetches=3;
           metric_bad_row_adopted=48 and every *_clean_adopted=48 (null controls)
           --perturb imperial_/kmh_bad_row_adopted=48 (x3), *_bad_row_failed_fetches=0
Tolerance: exact (counts).
Perturbation (--perturb, applied to a temp copy of the package, tree untouched):
  coordinator.py _forecast_in_model_units:
    "    for entry in forecast:\n        row = dict(entry)"  ->  skip non-dict entries
  (one line: `for entry in (e for e in forecast if isinstance(e, dict)):`).
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit box (counts are contention-immune).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # thread pin first, before numpy

PERTURB = "--perturb" in sys.argv
EDITS = [("coordinator.py",
          "    for entry in forecast:\n        row = dict(entry)",
          "    for entry in (e for e in forecast if isinstance(e, dict)):\n        row = dict(entry)")] if PERTURB else []
_common.setup_paths(EDITS)

import asyncio, logging
from datetime import timedelta
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer import const
from heatpump_optimizer import coordinator as cmod
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.util import dt as dt_util

assert cmod.__file__.startswith(_common.PKG) != PERTURB, cmod.__file__

class Count(logging.Handler):
    def __init__(self): super().__init__(); self.n = 0
    def emit(self, record):
        if record.levelno >= logging.WARNING: self.n += 1
counter = Count(); logging.getLogger("heatpump_optimizer").addHandler(counter)
logging.getLogger("heatpump_optimizer").setLevel(logging.DEBUG)
logging.getLogger("heatpump_optimizer").propagate = False

NOW = dt_util.now()

UNITS = {
    "imperial": {"temperature": 30.0, "temperature_unit": "°F", "wind_speed_unit": "mph", "precipitation_unit": "in"},
    "kmh": {"temperature": 30.0, "temperature_unit": "°C", "wind_speed_unit": "km/h", "precipitation_unit": "mm"},
    "metric": {"temperature": 30.0, "temperature_unit": "°C", "wind_speed_unit": "m/s", "precipitation_unit": "mm"},
}

def coordinator(label, rows):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set("weather.home", FakeState("cloudy", attributes=dict(UNITS[label])))
    async def handler(call):
        return {"weather.home": {"forecast": rows}}
    hass.services.async_register("weather", "get_forecasts", handler)
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_WEATHER_ENTITY: "weather.home"}
    return HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))

def feed(label, bad):
    temp = 39.2 if label == "imperial" else 4.0
    rows = [{"datetime": (NOW + timedelta(hours=i)).isoformat(), "temperature": temp,
             "wind_speed": 3.0, "precipitation": 0.0} for i in range(-1, 47)]
    if bad is not _CLEAN:
        rows.insert(5, bad)
    return rows

_CLEAN = object()
HOSTILE = ["garbage", 5, None]

def run(label, bad):
    c = coordinator(label, feed(label, bad))
    asyncio.run(c._fetch_weather_forecast())
    adopted = sum(1 for r in c._weather_forecast
                  if isinstance(r.get("temperature"), (int, float)) and abs(float(r["temperature"]) - 4.0) < 0.01)
    return adopted, c._weather_outage_cycles, len(c._weather_forecast)

for label in ("imperial", "kmh", "metric"):
    failed = 0
    for bad in HOSTILE:
        adopted, outage, n = run(label, bad)
        failed += outage
        print(f"RESULT {label}_bad_row_adopted[{bad!r}]={adopted} rows (stored {n})")
    print(f"RESULT {label}_bad_row_failed_fetches={failed} fetches")
    adopted, outage, n = run(label, _CLEAN)
    print(f"RESULT {label}_clean_adopted={adopted} rows (null control, failed={outage})")
print(f"RESULT warnings_logged={counter.n} records")
print(f"RESULT perturbed={int(PERTURB)}")
_common.trailer()
