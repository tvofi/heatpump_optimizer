"""Shared build for the stale-and-restore reproducers. Run from a checkout root:
PYTHONPATH=tests/hastub:tests:custom_components python3 <this dir>/<script>.py [--null]"""
import asyncio, os, sys
from datetime import timedelta
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
import setup_outcomes as so  # noqa: E402
from heatpump_optimizer import const as C, off_restore, coordinator as cm, inputs  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

def base_cfg(**extra):
    """One zone, a separate hot water tank, an indoor, an outdoor and a tank thermometer, a price entity's stand-in (Tibber)."""
    return {C.CONF_TIBBER_TOKEN: "t", C.CONF_WEATHER_ENTITY: "weather.home", C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", C.CONF_DHW_TEMP_ENTITY: "sensor.dhw", **extra}

def put(hass, entity, value, attrs=None, at=None):
    """A state of ``entity`` last heard of at ``at`` (default: the frozen clock)."""
    from types import SimpleNamespace
    at = at or dt_util.now()
    hass.states.set(entity, SimpleNamespace(entity_id=entity, state=str(value), attributes=dict(attrs or {}), last_updated=at,
                                            last_reported=at, last_changed=at, context=None))
