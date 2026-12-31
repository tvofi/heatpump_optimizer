"""D17 k2 slice A: user_sensors.solar_radiation_entity -- strings.json
config.step.user_sensors.data_description.solar_radiation_entity: "It tells the optimizer how much
solar heat the house is getting right now ... Expected sun later in the day comes from the Solar
irradiance source, not from this sensor."

Metric: night_steps_with_sensor_sun = count of the plan horizon's 15-min steps whose local hour is
  in [22, 05) and whose irradiance in HeatPumpOptimizerCoordinator._forecast_arrays(now)
  .solar_radiation equals the sensor's current reading (> 0). Keyed on the irradiance series
  the solver is handed. Also printed: the series max over night steps.
State driven: the weather entity's get_forecasts returns no forecast at start-up (entity not yet
  ready), so _weather_forecast stays empty; the solar sensor reads 600 W/m2 at 12:00 local.
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_solar_sensor_horizon.py
Expected (baseline): night_steps_with_sensor_sun > 0 in the no_forecast arm (measured 28),
  0 in the null-control arm (forecast present) and 0 with the sensor unset.
Perturb: --perturb replaces the sensor-reading fill with zeros in _weather_series's no-forecast
  branch (coordinator attribute swap of _solar_radiation to 0.0 before _forecast_arrays) ->
  night_steps_with_sensor_sun=0.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox. Counts only, load-immune.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, tempfile, itertools
from datetime import timedelta
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp()
from harness import FakeHass, FakeEntry, FakeState  # noqa
from homeassistant.util import dt as dt_util  # noqa
from heatpump_optimizer import const as c  # noqa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa
_IDS = itertools.count()
PERTURB = "--perturb" in sys.argv


def arm(sensor, forecast):
    hass = FakeHass()
    now = dt_util.now().replace(hour=12, minute=0, second=0, microsecond=0)
    hass.states.set("sensor.in", FakeState("21.0"))
    hass.states.set("sensor.rad", FakeState("600.0"))
    hass.states.set("weather.home", FakeState("sunny", attributes={"temperature": 3.0}))
    async def acall(domain, service, data=None, **k):
        if not forecast:
            return {}
        rows = [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": 3.0,
                 "solar_irradiance": 400.0 if 8 <= (12 + h) % 24 < 16 else 0.0} for h in range(-1, 48)]
        return {"weather.home": {"forecast": rows}}
    hass.services.async_call = acall
    cfg = {c.CONF_INDOOR_TEMP_ENTITY: "sensor.in", c.CONF_WEATHER_ENTITY: "weather.home"}
    if sensor:
        cfg[c.CONF_SOLAR_RADIATION_ENTITY] = "sensor.rad"
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"a_ssh_{next(_IDS)}"))
    asyncio.run(co._update_current_state())
    asyncio.run(co._fetch_weather_forecast())
    # 48 h of prices, as tests/golden.py:_capture_coordinator injects them (the horizon needs a price).
    co._prices = [{"total": 1.0, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(-12, 48)]
    if PERTURB:
        co._solar_radiation = 0.0
    fa = co._forecast_arrays(now)
    n = len(fa.solar_radiation)
    if "--debug" in sys.argv:
        print(n, list(fa.solar_radiation)[:200:8])
    night = [float(fa.solar_radiation[i]) for i in range(n)
             if not (5 <= (now + timedelta(minutes=15 * i)).hour < 22)]
    hits = sum(1 for v in night if v == 600.0)
    return hits, (max(night) if night else None), len(night), bool(co._weather_forecast)


def main():
    for name, s, f in (("no_forecast", True, False), ("null_forecast_present", True, True), ("sensor_unset", False, False)):
        hits, mx, nn, has_fc = arm(s, f)
        print(f"RESULT {name}_night_steps_with_sensor_sun={hits} steps  # of {nn} night steps, night max={mx} W/m2, forecast_held={has_fc}")


t0p, t0t = time.process_time(), time.thread_time()
main()
print("RESULT thread_factor=%.3f" % ((time.process_time() - t0p) / max(1e-9, time.thread_time() - t0t)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
