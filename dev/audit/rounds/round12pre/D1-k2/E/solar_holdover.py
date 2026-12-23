"""D1-k2 E: a lost pyranometer's last value is held and published as the measured irradiance.

Metric: after the CONF_SOLAR_RADIATION_ENTITY sensor stops (state `unavailable`, or
silent past its 90 min age limit), over 25 half-hourly cycles 18:00..06:00 UTC
(all dark), count the cycles where the value the coordinator publishes
(`data["solar_radiation"]`, the Solar Irradiance sensor's payload path) and stores
on `_current_state.solar_radiation` (the learners' `is_sunlit_interval` input)
still equals the pre-loss reading 650 W/m2. Key: the value the production seam
delivers (coordinator._update_current_state -> _build_data_dict), not an input attribute.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/solar_holdover.py
Expected at baseline: held_published_unavailable=25, held_published_stale=25,
sunlit_dark_unavailable=25, sunlit_dark_stale=25 (exact, counts). Null control: the
sensor reporting 0 W/m2 at night: held_published_null=0.
Perturbation: reset the reading before the sensor read in
coordinator.py:_update_current_state (insert `self._solar_radiation = state.solar_radiation = 0.0`
above `solar = reader.read(CONF_SOLAR_RADIATION_ENTITY)`): every count -> 0.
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
from heatpump_optimizer.thermal_model import is_sunlit_interval  # noqa: E402

T0 = datetime(2026, 3, 10, 12, 0, tzinfo=timezone.utc)
LOST = T0 + timedelta(hours=6)
CYCLES = 25


def run(mode: str) -> tuple[int, int]:
    dt_util.freeze(T0)
    hass = FakeHass()

    def fresh(t, sun):
        hass.states.set("sensor.indoor", FakeState("21.4", last_updated=t))
        hass.states.set("sensor.outdoor", FakeState("-3.0", last_updated=t))
        if sun is not None:
            hass.states.set("sensor.sun", FakeState(sun, last_updated=t, unit="W/m²"))

    fresh(T0, "650")
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
           const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_SOLAR_RADIATION_ENTITY: "sensor.sun"}
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    assert coord._open_meteo is None
    asyncio.run(coord._update_current_state())
    assert coord._build_data_dict()["solar_radiation"] == 650.0
    held = sunlit = 0
    for i in range(CYCLES):
        t = LOST + timedelta(minutes=30 * i)
        dt_util.freeze(t)
        if mode == "unavailable":
            fresh(t, "unavailable")
        elif mode == "stale":
            fresh(t, None)  # the sensor stops writing; its stamp stays at T0
        else:  # null control: the sensor reports the dark
            fresh(t, "0")
        asyncio.run(coord._update_current_state())
        pub = coord._build_data_dict()["solar_radiation"]
        held += int(pub == 650.0)
        sunlit += int(is_sunlit_interval(coord._ctx._current_state.solar_radiation))
    dt_util.freeze(None)
    return held, sunlit


c0, t0 = time.process_time(), time.thread_time()
for mode in ("unavailable", "stale"):
    h, s = run(mode)
    print(f"RESULT held_published_{mode}={h} cycles")
    print(f"RESULT sunlit_dark_{mode}={s} cycles")
h, s = run("null")
print(f"RESULT held_published_null={h} cycles")
print(f"RESULT sunlit_dark_null={s} cycles")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
