"""Shared builders for the D17-k1 group E harnesses (not a harness itself)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, asyncio, resource, time
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
import voluptuous as vol  # noqa: E402

BASE = {
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    const.CONF_DHW_TANK_VOLUME: 180.0,
    const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
    const.CONF_PRICE_ENTITY: "sensor.price",
}


def hass_with_states(extra=None):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set("sensor.price", FakeState("1.0"))
    for k, v in (extra or {}).items():
        hass.states.set(k, v)
    return hass


def options_flow(data=None, options=None, hass=None):
    hass = hass or hass_with_states()
    entry = FakeEntry(data=dict(data if data is not None else BASE), options=dict(options or {}), entry_id="e17")
    hass.config_entries.entries.append(entry)
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    return flow, entry, hass


def _nested(value):
    s = getattr(value, "schema", None)
    return s if isinstance(s, vol.Schema) else None


def untouched_post(schema):
    out = {}
    for marker, value in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = _nested(value)
        if inner is not None:
            out[key] = untouched_post(inner)
            continue
        default = getattr(marker, "default", vol.UNDEFINED)
        if default is not vol.UNDEFINED:
            out[key] = default() if callable(default) else default
            continue
        sug = (getattr(marker, "description", None) or {}).get("suggested_value")
        if sug is not None:
            out[key] = sug
    return out


def tail():
    ru = resource.getrusage(resource.RUSAGE_SELF)
    pc = time.process_time()
    tc = time.thread_time() or pc
    print(f"RESULT thread_factor={pc / tc:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={ru.ru_nswap}")
