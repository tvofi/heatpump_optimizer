"""D1-k2 E: CONF_WEATHER_ENTITY fetch outcomes against the published staleness.

Metric: per outcome of weather.get_forecasts -- raise with no held forecast,
raise with a held forecast still covering now, empty reply, a reply whose rows
all ended, a stale-provider reply (rows covering now but first row 20 h old),
then a fresh reply -- whether coordinator._fetch_weather_forecast keeps/uses a
forecast and whether `_build_data_dict()["weather_forecast_stale_hours"]` is
None (claims fresh). `RESULT undisclosed_<outcome>` = 1 when a failed outcome
publishes stale_hours None (a stale forecast presented as fresh).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/weather_fetch_states.py
Expected at baseline: undisclosed_* = 0 for raise_no_prior, raise_held, empty,
ended; fresh_after recovers (stale_hours None, rows 48); stale_provider = 1
(reported as a lead only: no rule says a provider's past rows are stale).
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
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

T0 = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
dt_util.freeze(T0)
hass = FakeHass()
hass.states.set("sensor.indoor", FakeState("21.0", last_updated=T0))
hass.states.set("sensor.outdoor", FakeState("-2.0", last_updated=T0))
hass.states.set("weather.home", FakeState("cloudy", last_updated=T0,
                                          attributes={"temperature": -4.0, "temperature_unit": "°C"}))
MODE = {"m": "raise"}


def rows(start, n=48, temp=-6.0):
    return [{"datetime": (start + timedelta(hours=i)).isoformat(), "temperature": temp,
             "wind_speed": 3.0, "precipitation": 0.0} for i in range(n)]


async def handler(call):
    m = MODE["m"]
    now = dt_util.utcnow()
    if m == "raise":
        raise RuntimeError("provider down")
    if m == "empty":
        return {"weather.home": {"forecast": []}}
    if m == "ended":
        return {"weather.home": {"forecast": rows(now - timedelta(hours=60))}}
    if m == "stale_provider":
        return {"weather.home": {"forecast": rows(now - timedelta(hours=20))}}
    return {"weather.home": {"forecast": rows(now.replace(minute=0))}}


hass.services.async_register("weather", "get_forecasts", handler)
cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
       const.CONF_WEATHER_ENTITY: "weather.home"}
coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
c0, t0 = time.process_time(), time.thread_time()
t = T0
for name, mode, ok_first in (("raise_no_prior", "raise", False), ("fresh_first", "fresh", True),
                             ("raise_held", "raise", None), ("fresh_mid", "fresh", True),
                             ("empty", "empty", None), ("fresh_mid2", "fresh", True),
                             ("ended", "ended", None), ("fresh_mid3", "fresh", True),
                             ("stale_provider", "stale_provider", None), ("fresh_after", "fresh", True)):
    t += timedelta(minutes=30)
    dt_util.freeze(t)
    MODE["m"] = mode
    before = list(coord._weather_forecast)
    asyncio.run(coord._fetch_weather_forecast())
    stale_h = coord._build_data_dict().get("weather_forecast_stale_hours")
    kept = coord._weather_forecast == before
    failed = mode in ("raise", "empty", "ended")
    print(f"RESULT rows_{name}={len(coord._weather_forecast)} rows")
    print(f"RESULT stale_hours_{name}={stale_h} h")
    if mode != "fresh":
        print(f"RESULT kept_{name}={int(kept)}")
        print(f"RESULT undisclosed_{name}={int(stale_h is None)}")
dt_util.freeze(None)
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
