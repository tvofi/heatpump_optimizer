"""D1-k2 E: an unavailable weather entity at the first fetch plans 48 h at an invented 5.0 C.

Home Assistant refuses a response-returning entity service whose only target is
unavailable ("Service call requested response data but did not match any
entities", a HomeAssistantError), which is how weather.get_forecasts answers while
the weather integration is still loading at boot, or offline. With no forecast held
yet, coordinator._fetch_weather_forecast then builds `_fabricated_forecast(state)`
from the unavailable state, which carries no `temperature` attribute, so every row
takes the 5.0 C fallback -- replacing the no-forecast path of `_weather_series`,
which plans on the measured outdoor temperature.
Metric: over the solve horizon `_weather_series(n_steps, midnight, offset)[0]`,
the count of steps whose outdoor temperature is the invented 5.0 C while the outdoor
thermometer reads -15.0 C, and the horizon mean. Key: the series the production
seam hands the solve.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/weather_fabricated_default.py [--fix]
Expected at baseline: n_steps=96, invented_steps=92, horizon_mean_c=4.17 (exact counts;
steps 0-3, the first hour, carry the thermometer reading).
Null control: the weather entity available with temperature -14.0 and the same
raise (the documented stale-from-birth fabrication): invented_steps_null=0.
Perturbation (`--fix`, in memory; production one-liner: `_fabricated_forecast`
returns [] when `temperature_c(attrs.get("temperature"), None)` is None):
invented_steps -> 0, horizon_mean_c -> -15.0.
Baseline sha 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared sandbox, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import resource
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.exceptions import HomeAssistantError  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402

T0 = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)

if "--fix" in sys.argv:
    _orig = cmod._fabricated_forecast

    def _fixed(state):
        attrs = getattr(state, "attributes", None) or {}
        if cmod.temperature_c(attrs.get("temperature"), None) is None:
            return []
        return _orig(state)
    cmod._fabricated_forecast = _fixed


def run(weather_state):
    dt_util.freeze(T0)
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=T0))
    hass.states.set("sensor.outdoor", FakeState("-15.0", last_updated=T0, unit="°C"))
    hass.states.set("weather.home", weather_state)

    async def refuse(call):
        raise HomeAssistantError(
            "Service call requested response data but did not match any entities")
    hass.services.async_register("weather", "get_forecasts", refuse)
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_WEATHER_ENTITY: "weather.home"}
    coord = cmod.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(coord._update_current_state())
    asyncio.run(coord._fetch_weather_forecast())
    n = coord._ctx._opt_config.n_steps
    now = dt_util.now()
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    offset = int((now - midnight).total_seconds() / 60 / cmod.PLAN_STEP_MINUTES)
    outdoor = coord._weather_series(n, midnight, offset)[0]
    stale = coord._build_data_dict().get("weather_forecast_stale_hours")
    dt_util.freeze(None)
    return n, outdoor, stale


c0, t0 = time.process_time(), time.thread_time()
n, out, stale = run(FakeState("unavailable", last_updated=T0))
print(f"RESULT n_steps={n} steps")
print(f"RESULT invented_steps={sum(1 for v in out if v == 5.0)} steps")
print(f"RESULT horizon_mean_c={sum(out) / len(out):.2f} C")
print(f"RESULT stale_hours={stale} h")
n, out, _ = run(FakeState("cloudy", last_updated=T0, attributes={"temperature": -14.0, "temperature_unit": "°C"}))
print(f"RESULT invented_steps_null={sum(1 for v in out if v == 5.0)} steps")
print(f"RESULT horizon_mean_c_null={sum(out) / len(out):.2f} C")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
