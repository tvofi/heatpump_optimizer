"""D17 k2 slice A: user_sensors.solar_forecast_source / solar_location -- "Open-Meteo fetches a
free forecast for the location below"; location "Only used when the source is Open-Meteo"
(strings.json config.step.user_sensors.data_description).

Metric: the coordinate HeatPumpOptimizerCoordinator._fetch_solar_forecast asks Open-Meteo for
  (OpenMeteoSolar.async_refresh recorded, no network), per arm; keyed on the refresh call.
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_solar_source.py
Expected: open_meteo arm refreshes once at (61.5, 17.25); weather arm 0 refreshes; open_meteo
  without location refreshes at hass.config home; RESULT mismatches=0
Perturb: --perturb makes _solar_location ignore the stored location -> mismatches=1.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox. Counts only.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time, tempfile, itertools
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp()
from harness import FakeHass, FakeEntry  # noqa
from heatpump_optimizer import const as c, open_meteo, coordinator as cm  # noqa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa
_IDS = itertools.count()
CALLS = []


async def _refresh(self, now, force=False):
    CALLS.append((round(self.latitude, 4), round(self.longitude, 4)))
    return True
open_meteo.OpenMeteoSolar.async_refresh = _refresh


def run(cfg):
    CALLS.clear()
    hass = FakeHass()
    hass.config.latitude, hass.config.longitude = 59.0, 18.0
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"a_so_{next(_IDS)}"))
    asyncio.run(co._fetch_solar_forecast())
    return list(CALLS)


def main():
    loc = {c.CONF_SOLAR_LOCATION: {"latitude": 61.5, "longitude": 17.25}}
    arms = {
        "open_meteo": run({c.CONF_SOLAR_FORECAST_SOURCE: c.SOLAR_SOURCE_OPEN_METEO, **loc}),
        "weather": run({c.CONF_SOLAR_FORECAST_SOURCE: c.SOLAR_SOURCE_WEATHER, **loc}),
        "open_meteo_noloc": run({c.CONF_SOLAR_FORECAST_SOURCE: c.SOLAR_SOURCE_OPEN_METEO}),
    }
    exp = {"open_meteo": [(61.5, 17.25)], "weather": [], "open_meteo_noloc": [(59.0, 18.0)]}
    for k, v in arms.items():
        print(f"RESULT refresh_{k}={v}")
    print("RESULT mismatches=%d count" % sum(arms[k] != exp[k] for k in exp))


if "--perturb" in sys.argv:
    HeatPumpOptimizerCoordinator._solar_location = lambda self: (59.0, 18.0)
t0p, t0t = time.process_time(), time.thread_time()
main()
print("RESULT thread_factor=%.3f" % ((time.process_time() - t0p) / max(1e-9, time.thread_time() - t0t)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
