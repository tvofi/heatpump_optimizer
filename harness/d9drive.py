"""Shared driver for round-12 D9 slice-2 harnesses (retained bytes, payload bytes).

Not a harness itself. Builds a real HeatPumpOptimizerCoordinator on FakeHass,
replaces the three fetchers with refreshers that publish a 48 h window of
prices/forecast relative to the (frozen, advancing) clock, and runs the worker
call `coordinator:_run_in_process` inline so cycles stay in one process.
Each cycle advances the frozen clock by STEP minutes (default 10, the shortest
interval the options flow accepts), and nudges the indoor/outdoor sensors.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import copy  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

_argv = sys.argv
sys.argv = [_argv[0]]
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="d9k2-"))
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

sys.argv = _argv

START = datetime(2026, 1, 15, 0, 7, tzinfo=timezone.utc)
BASE = {"tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0}
CONFIGS = {
    "minimal": dict(BASE),
    "dhw": {**BASE, "dhw_tank_volume": 200.0, "dhw_setpoint": 55.0,
            "dhw_min_temperature": 45.0, "dhw_windows": "06:00-08:30, 17:00-22:00"},
    "two_zone_dhw": {**BASE, "dhw_tank_volume": 200.0, "upper_floor_thermal_mass": 3.0,
                     "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08,
                     "lower_floor_heat_loss": 0.07},
    "all_features": {**BASE, "dhw_tank_volume": 200.0, "peak_tariff_enabled": True,
                     "peak_tariff_price_per_kw": 45.0, "pv_enabled": True, "pv_peak_kw": 8.0,
                     "pv_export_price": 0.3, "away_enabled": True,
                     "external_heat_detection_enabled": True, "comfort_learning_enabled": True,
                     "system_identification_enabled": True, "compressor_cycling_cost": 0.5},
}


class Drive:
    """One coordinator advanced cycle by cycle on a frozen, stepping clock."""

    def __init__(self, config_name="all_features", step_min=10, replay_after=None, extra=None):
        self.step = timedelta(minutes=step_min)
        self.now = START
        self.replay_after = replay_after  # replay recorded solves after this many cycles
        self.recorded = {}
        self.calls = {}
        self.cycle = 0
        cfg = dict(CONFIGS[config_name], **(extra or {}))
        dt_util.freeze(self.now)
        self.hass = FakeHass()
        self.hass.states.set("sensor.indoor", FakeState("21.0"))
        self.hass.states.set("sensor.outdoor", FakeState("-3.0"))
        self.entry = FakeEntry(data=cfg)
        self.coord = cm.HeatPumpOptimizerCoordinator(self.hass, self.entry)
        self._refresh()
        coord = self.coord

        async def fetch_prices(*a, **k):
            self._refresh_prices()

        async def fetch_weather(*a, **k):
            self._refresh_weather()

        async def fetch_solar(*a, **k):
            return None
        coord._fetch_tibber_prices = fetch_prices
        coord._fetch_weather_forecast = fetch_weather
        coord._fetch_solar_forecast = fetch_solar
        self._orig_run = cm._run_in_process
        cm._run_in_process = self._inline

    def _inline(self, fn, a, _cancelled=None):
        key = getattr(fn, "__qualname__", repr(fn))
        self.calls[key] = self.calls.get(key, 0) + 1
        rec = self.recorded.get(key)
        if self.replay_after is not None and self.cycle > self.replay_after and rec:
            return copy.deepcopy(rec[self.cycle % len(rec)])
        r = fn(*a)
        if self.replay_after is not None and self.cycle <= self.replay_after:
            self.recorded.setdefault(key, []).append(copy.deepcopy(r))
        return r

    def _refresh_prices(self):
        hour = self.now.replace(minute=0, second=0, microsecond=0)
        if os.environ.get("D9_PRICE_RES") == "15":  # quarter-hour prices, 50 h
            self.coord._prices = [
                {"total": round(0.6 + 0.5 * ((hour.hour + q // 4) % 12) / 12 + 0.01 * (q % 4), 4),
                 "level": "NORMAL",
                 "starts_at": (hour + timedelta(minutes=15 * q - 120)).isoformat()} for q in range(200)]
            return
        self.coord._prices = [
            {"total": round(0.6 + 0.5 * ((hour.hour + h) % 12) / 12, 4), "level": "NORMAL",
             "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]

    def _refresh_weather(self):
        hour = self.now.replace(minute=0, second=0, microsecond=0)
        self.coord._weather_forecast = [
            {"datetime": (hour + timedelta(hours=h)).isoformat(),
             "temperature": -5.0 + 3.0 * ((hour.hour + h) % 24) / 24.0,
             "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
        self.coord._solar_radiation_forecast = [
            max(0.0, 200.0 * (1 - abs(12 - ((hour.hour + h) % 24)) / 12.0)) for h in range(48)]

    def _refresh(self):
        self._refresh_prices()
        self._refresh_weather()

    def _sensors(self):
        k = self.cycle
        self.hass.states.set("sensor.indoor", FakeState(f"{21.0 + 0.3 * math.sin(k / 9):.2f}"))
        self.hass.states.set("sensor.outdoor", FakeState(f"{-3.0 + 2.0 * math.sin(k / 72):.2f}"))

    async def start(self):
        await asyncio.gather(*getattr(self.hass, "_tasks", []))

    async def step_once(self):
        """Advance the clock one interval and run one real coordinator cycle."""
        self.cycle += 1
        self.now = self.now + self.step
        dt_util.freeze(self.now)
        self._sensors()
        d = await self.coord._async_update_data()
        self.coord.data = d
        return d

    def close(self):
        cm._run_in_process = self._orig_run
        dt_util.freeze(None)


def footer():
    import resource
    import time
    pc, tc = time.process_time(), time.thread_time()
    print(f"RESULT thread_factor={pc / tc if tc else 0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = sum(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin"))
    except OSError:
        sw = -1
    print(f"RESULT swapins={sw}")
    print(f"RESULT ru_maxrss_kb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}")
