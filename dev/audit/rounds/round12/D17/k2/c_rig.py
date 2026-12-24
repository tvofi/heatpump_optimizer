"""D17 k2 slice C: the shared rig for the c_* harnesses (not a harness itself).

Drives the REAL initial config flow (HeatPumpOptimizerConfigFlow) step by step,
each submit validated through the step's own data_schema with the frontend's
pre-fill of suggested values, takes the create_entry (data, options), builds a
coordinator the way tests/entities.py _honest_coordinator does
(HeatPumpOptimizerCoordinator(FakeHass(states), FakeEntry(data, options))) on
injected prices and weather, and runs one real solve in process.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import logging  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import tempfile  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
logging.disable(logging.CRITICAL)
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="d17k2c_"))

import numpy as np  # noqa: E402

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402
from heatpump_optimizer import optimizer as omod  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

NOW = datetime(2026, 1, 14, 6, 0, tzinfo=timezone.utc)  # a Wednesday
FIRST = {
    "name": "H", const.CONF_TIBBER_TOKEN: "t", const.CONF_WEATHER_ENTITY: "weather.home",
    const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p",
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
}
TEMP = {"target_temperature": 21.0, "min_temperature": 19.0, "max_temperature": 23.0,
        "comfort_temp_day": 21.0, "comfort_temp_night": 19.5, "day_start_hour": 7, "day_end_hour": 22}
QUEST = {"building_structure": "timber_slab", "building_era": "1980_2005", "building_foundation": "none",
         "heated_area_m2": 140.0, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"}
EXTRAS = {"heat_pump_cop_nominal": 3.5, "heat_pump_max_power": 5.0, "heat_pump_min_power": 1.0}
THERMAL = {"house_thermal_mass": 10.0, "house_heat_loss_coefficient": 0.15, "slab_thermal_mass": 5.0,
           "slab_heat_transfer": 0.8, "heat_pump_cop_nominal": 3.5, "heat_pump_max_power": 5.0,
           "heat_pump_min_power": 1.0, "optimization_interval": 30, "price_weight": 1.0, "comfort_weight": 5.0}
WEATHER = {"wind_sensitivity_factor": 0.03, "rain_heat_loss_multiplier": 1.15}


async def step(flow, name, answers):
    """Render the step, then submit ``answers`` through its own schema."""
    form = await getattr(flow, f"async_step_{name}")(None)
    if answers is None:
        return form
    answers = dict(answers)
    if form.get("type") == "form":
        for key in form["data_schema"].schema:
            desc = getattr(key, "description", None) or {}
            if "suggested_value" in desc and str(key) not in answers:
                answers[str(key)] = desc["suggested_value"]
        answers = form["data_schema"](answers)
    return await getattr(flow, f"async_step_{name}")(answers)


async def walk(path="describe", temp=None, quest=None, extras=None, thermal=None,
               weather=None, zones=None, seed=None, trail=None, dhw=None):
    """user screen pre-seeded, then temperature -> building menu -> path -> dhw
    -> weather_sensitivity -> setup_overview -> create_entry."""
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass()
    flow._data.update(FIRST)
    flow._data.update(seed or {})
    r = await step(flow, "temperature", {**TEMP, **(temp or {})})
    if trail is not None:
        trail.append(("temperature->", r.get("type"), r.get("step_id"), tuple(r.get("menu_options", {}))))
    if path == "describe":
        r = await step(flow, "building_describe", {**QUEST, **(quest or {})})
        r = await step(flow, "building_extras", {**EXTRAS, **(extras or {})})
    else:
        r = await step(flow, "thermal", {**THERMAL, **(thermal or {})})
        r = await step(flow, "zones", dict(zones or {}))
    if trail is not None:
        trail.append(("path->", r.get("type"), r.get("step_id")))
    r = await step(flow, "dhw", dict(dhw or {}))
    if trail is not None:
        trail.append(("dhw->", r.get("type"), r.get("step_id")))
    r = await step(flow, "weather_sensitivity", {**WEATHER, **(weather or {})})
    if trail is not None:
        trail.append(("weather->", r.get("type"), r.get("step_id")))
    r = await step(flow, "setup_overview", {})
    assert r.get("type") == "create_entry", r
    return dict(r["data"]), dict(r["options"])


def prices(kind="spiky", neg=-2.0):
    out = []
    for h in range(50):
        t = NOW + timedelta(hours=h - 2)
        if kind == "flat":
            p = 1.0
        elif kind == "saw":
            p = round(0.6 + 0.5 * (h % 12) / 12.0, 4)
        elif kind == "neg":
            p = neg if t.hour in (1, 2, 3, 4, 12, 13, 14) else 1.0
        else:  # spiky
            p = 3.0 if t.hour in (7, 8, 9, 17, 18, 19) else 0.5
        out.append({"total": p, "starts_at": t.isoformat(), "level": "NORMAL"})
    return out


def build(data, options, indoor="21.0", outdoor="-3.0", price_kind="spiky", neg=-2.0,
          wind=3.0, rain=0.0, temp=-5.0):
    dtu.freeze(NOW)
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState(indoor))
    hass.states.set("sensor.outdoor", FakeState(outdoor))
    entry = FakeEntry(data=data, options=options)
    c = HeatPumpOptimizerCoordinator(hass, entry)
    c._prices = prices(price_kind, neg)
    c._weather_forecast = [
        {"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": temp,
         "wind_speed": wind, "precipitation": rain, "humidity": 85.0}
        for h in range(48)
    ]

    async def noop(*_a, **_k):
        return None

    c._fetch_tibber_prices = noop
    c._fetch_weather_forecast = noop
    c._fetch_solar_forecast = noop
    return hass, entry, c


async def _inline(_hass, optimizer, inputs):
    return omod.optimize_in_process(optimizer, inputs)


def solve(c):
    with mock.patch.object(cmod, "_await_optimize", _inline):
        asyncio.run(c._update_current_state())
        reason = asyncio.run(c.async_run_optimization())
    res = c._optimization_result
    T = np.array(res.room_temp_trajectory)[1:]
    P = np.array(res.power_schedule)
    hrs = np.array([t.hour + t.minute / 60.0 for t in res.timestamps])
    pr = np.array(res.prices)
    return reason, res, T, P, hrs, pr


def footer(t0_proc, t0_thread):
    proc = time.process_time() - t0_proc
    thr = time.thread_time() - t0_thread
    print(f"RESULT thread_factor={proc / thr if thr > 0 else 1.0:.3f}")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        print("RESULT load1=nan")
