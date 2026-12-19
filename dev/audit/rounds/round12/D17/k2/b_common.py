# D17 round 12 k2 (sub-seat B) shared driver -- not a harness on its own.
# Drives the real initial ConfigFlow as a user does (untouched submits post
# exactly what the form presents: its default or suggested value), seeds a
# heat-pump device from tests/fixtures/tuya_heat_pump_000004k4z6.json, and
# builds a coordinator from the created entry the way tests/entities.py
# _honest_coordinator does. Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import pathlib  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tools/devices"))
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="d17b_"))

import voluptuous as vol  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.data_entry_flow import AbortFlow  # noqa: E402

from heatpump_optimizer import config_flow, const  # noqa: E402

import gen_device_fixtures as _gen  # noqa: E402

FIXTURE = _gen.load("tuya_heat_pump_000004k4z6.json")
DEVICE_ID = "dev_pump"
SLUG = FIXTURE["device_name"].lower().replace(" ", "_")
FIRST = {
    "name": "Heat Pump Optimizer",
    const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
    const.CONF_PRICE_ENTITY: "sensor.price",
    const.CONF_WEATHER_ENTITY: "weather.home",
}


def seed_device(hass, dhwset="52"):
    """The Tuya fixture's entities on one device, plus states to read."""
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er

    dr.async_get(hass).add(DEVICE_ID, name=FIXTURE["device_name"])
    reg = er.async_get(hass)
    for row in FIXTURE["records"]:
        reg.add(row["entity_id"], unique_id=row["unique_id"], device_id=DEVICE_ID,
                platform="tuya_heat_pump", original_name=row["original_name"],
                original_device_class=row["device_class"],
                unit_of_measurement=row["unit"])
    states = {
        "outdoor_ambient_temperature_t4": ("sensor", "-3.5"),
        "dhw_tank_temperature": ("sensor", "48.0"),
        "outlet_water_temperature_t1": ("sensor", "35.2"),
        "heat_exchanger_inlet_water_temperature_tin": ("sensor", "30.1"),
        "night_mode_silent": ("switch", "off"),
        "dhw_setpoint": ("number", dhwset),
        "fault_alarm": ("binary_sensor", "off"),
        "fault_description": ("sensor", "OK"),
    }
    for name, (domain, value) in states.items():
        hass.states.set(f"{domain}.{SLUG}_{name}", FakeState(value))
    for row in FIXTURE["records"]:
        if hass.states.get(row["entity_id"]) is None:
            hass.states.set(row["entity_id"], FakeState("0"))


def presented(result):
    """What an untouched submit of this form posts: default or suggestion."""
    out = {}
    schema = result.get("data_schema") or vol.Schema({})
    for marker in schema.schema:
        key = str(getattr(marker, "schema", marker))
        default = getattr(marker, "default", vol.UNDEFINED)
        if default is not vol.UNDEFINED:
            out[key] = default() if callable(default) else default
            continue
        desc = getattr(marker, "description", None) or {}
        if "suggested_value" in desc:
            out[key] = desc["suggested_value"]
    return out


async def step(flow, name, answers=None):
    try:
        return await getattr(flow, f"async_step_{name}")(answers)
    except AbortFlow as err:
        return {"type": "abort", "reason": err.reason}


async def untouched(flow, name):
    form = await step(flow, name, None)
    assert form.get("type") == "form", (name, form)
    return await step(flow, name, presented(form))


def new_flow(hass):
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    return flow


async def first_two(flow):
    r = await step(flow, "user", dict(FIRST))
    assert r.get("step_id") == "user_sensors", r
    return await step(flow, "user_sensors", {})


async def keep_prefill(flow, device=DEVICE_ID):
    """Pick the device, then submit the preview untouched (keep everything)."""
    shown = await step(flow, "device_prefill", None)
    preview = await step(flow, "device_prefill", {"prefill_device": device})
    kept = presented(preview) if preview.get("type") == "form" else {}
    if preview.get("errors"):
        return preview, {}
    after = await step(flow, "device_prefill", dict(kept))
    return after, kept


async def finish(flow):
    r = await step(flow, "setup_overview", None)
    assert r.get("step_id") == "setup_overview", r
    return await step(flow, "setup_overview", {})


def coordinator(created, hass=None):
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    hass = hass or FakeHass()
    hass.states.set("sensor.price", FakeState("1.0"))
    coord = HeatPumpOptimizerCoordinator(
        hass, FakeEntry(data=created["data"], options=created.get("options") or {}))
    return coord


def env_results():
    t0p, t0t = time.process_time(), time.thread_time()
    x = 0
    for i in range(200000):
        x += i * i
    dp, dt = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT thread_factor={dp / dt if dt else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    swap = 0
    try:
        for line in open("/proc/vmstat"):
            if line.startswith("pswpin "):
                swap = int(line.split()[1])
    except OSError:
        pass
    print(f"RESULT swapins={swap}")


def run(coro):
    return asyncio.run(coro)
