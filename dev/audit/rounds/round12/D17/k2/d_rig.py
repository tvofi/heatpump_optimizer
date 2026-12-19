"""Shared rig for the d_ harnesses (D17 round 12, slice 2, zones + dhw config steps).

Not a harness by itself: imported by d_zones.py and d_dhw.py.

* ``walk(zones, dhw)`` drives the REAL initial config flow from the thermal page
  through zones -> dhw -> weather_sensitivity -> setup_overview -> create_entry,
  every answer passed through the step's own voluptuous schema first (what Home
  Assistant's flow manager does, so vol.Optional defaults are filled as a user
  who leaves a field untouched would post them).
* ``solve(cfg)`` builds ``HeatPumpOptimizerCoordinator(FakeHass, FakeEntry)`` on
  the created entry's data/options and runs one real ``async_run_optimization``
  with the solve forced in-process, on deterministic prices/weather/solar.

Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

_TMP = tempfile.mkdtemp(prefix="d17k2d_")
os.environ.setdefault("HPO_PLANDATA", _TMP)

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402

NOW = datetime(2026, 1, 15, 4, 0, tzinfo=timezone.utc)  # a Thursday


class _Resp:
    status = 200

    async def json(self):
        return {"data": {"viewer": {"name": "Home"}}}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class _Session:
    def post(self, *a, **k):
        return _Resp()


config_flow.async_get_clientsession = lambda hass, verify_ssl=True: _Session()

SEED = {
    "name": "Heat Pump Optimizer",
    const.CONF_TIBBER_TOKEN: "tok",
    const.CONF_WEATHER_ENTITY: "weather.home",
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    const.CONF_TARGET_TEMP: 21.0,
    const.CONF_MIN_TEMP: 19.0,
    const.CONF_MAX_TEMP: 23.0,
}
THERMAL = {
    const.CONF_HOUSE_THERMAL_MASS: 10.0,
    const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.15,
    const.CONF_SLAB_THERMAL_MASS: 5.0,
    const.CONF_SLAB_HEAT_TRANSFER: 0.8,
    const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5,
    const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
    const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
    const.CONF_OPTIMIZATION_INTERVAL: 30,
    const.CONF_PRICE_WEIGHT: 1.0,
    const.CONF_COMFORT_WEIGHT: 5.0,
}


def _through_schema(result, answers):
    """Validate answers by the form's own schema, as the HA flow manager does."""
    schema = result.get("data_schema")
    return dict(schema(dict(answers))) if schema is not None else dict(answers)


async def _walk(zones: dict, dhw: dict, extra_seed: dict | None = None):
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass()
    flow._data.update({**SEED, **(extra_seed or {})})
    shown = await flow.async_step_thermal(None)
    shown = await flow.async_step_thermal(_through_schema(shown, THERMAL))
    assert shown.get("step_id") == "zones", shown
    shown = await flow.async_step_zones(_through_schema(shown, zones))
    assert shown.get("step_id") == "dhw", shown
    shown = await flow.async_step_dhw(_through_schema(shown, dhw))
    assert shown.get("step_id") == "weather_sensitivity", shown
    shown = await flow.async_step_weather_sensitivity(_through_schema(shown, {}))
    assert shown.get("step_id") == "setup_overview", shown
    made = await flow.async_step_setup_overview({})
    assert made.get("type") == "create_entry", made
    return made["data"], made["options"]


def walk(zones: dict, dhw: dict, extra_seed: dict | None = None):
    """(data, options) of the entry the real flow creates."""
    return asyncio.run(_walk(zones, dhw, extra_seed))


_N = 0


async def _inline(hass, optimizer, inputs):
    return optimize_in_process(optimizer, inputs)


def make_coord(data: dict, options: dict, now: datetime = NOW, *, solar_peak: float = 400.0,
               outdoor: float = -3.0, entry_id: str | None = None):
    global _N
    _N += 1
    entry_id = entry_id or f"d17k2_{_N}"  # a fresh store per arm: no state leaks between arms
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState(str(outdoor)))
    entry = FakeEntry(data=data, options=options, entry_id=entry_id)
    coord = cmod.HeatPumpOptimizerCoordinator(hass, entry)
    start = now.replace(minute=0, second=0, microsecond=0)
    coord._prices = [
        {"total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
         "starts_at": (start + timedelta(hours=h - 2)).isoformat(), "level": "NORMAL"}
        for h in range(50)
    ]
    coord._weather_forecast = [
        {"datetime": (start + timedelta(hours=h)).isoformat(), "temperature": outdoor,
         "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
        for h in range(48)
    ]
    # Local solar noon ~ 12 UTC: a sunny day.
    coord._solar_radiation_forecast = [
        max(0.0, solar_peak * (1 - abs(12 - ((start.hour + h) % 24)) / 6.0)) for h in range(48)
    ]

    async def _noop(*_a, **_k):
        return None

    coord._fetch_tibber_prices = _noop
    coord._fetch_weather_forecast = _noop
    coord._fetch_solar_forecast = _noop
    return coord


async def _cycle(coord):
    # The production update: input read (tank, legionella age, rooms), then the solve.
    await coord._async_update_data()
    return getattr(coord, "_last_solve_reason", None)


def run_cycle(coord, now: datetime = NOW):
    dt_util.freeze(now)
    try:
        with mock.patch.object(cmod, "_await_optimize", _inline):
            reason = asyncio.run(_cycle(coord))
    finally:
        dt_util.freeze(None)
    return reason, coord._optimization_result


def solve(data: dict, options: dict, now: datetime = NOW, **kw):
    coord = make_coord(data, options, now, **kw)
    reason, res = run_cycle(coord, now)
    return coord, reason, res


def tail_lines():
    t_cpu = time.thread_time() or 1e-9
    p_cpu = time.process_time()
    print(f"RESULT thread_factor={p_cpu / t_cpu:.3f}")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        print("RESULT load1=nan")
    try:
        with open("/proc/vmstat") as fh:
            sw = next((ln.split()[1] for ln in fh if ln.startswith("pswpin ")), "0")
    except OSError:
        sw = "nan"
    print(f"RESULT swapins={sw}")
