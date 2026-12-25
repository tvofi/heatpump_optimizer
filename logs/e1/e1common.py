"""Shared probe setup: builders from tests/, production functions from the tree in cwd."""
import asyncio, logging, sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
sys.path.insert(0, "tests")
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
import plants
from plants import _PaCoord, _PA_TUYA, _PA_T0, _pa_run, _pa_settled, _pa_result
from heatpump_optimizer import pump_arbiter as pa, off_restore, boost, entry_tasks, frost_hold
from heatpump_optimizer.entry_config import EntryConfig
T0 = _PA_T0
def at(s): return T0 + timedelta(seconds=s)
def cfg(c, **kw): c._config = EntryConfig.from_mapping({**c._config, **kw})
def take(c):
    """apply the recorded calls to the fake entities and return them as (entity, value)"""
    out = []
    for _d, _s, data in c.hass.services.calls:
        v = data.get("option", data.get("value"))
        e = data["entity_id"]
        if v is not None:
            c.device(e, str(v)); out.append((e.split(".")[1], v))
        else:
            out.append((e.split(".")[1], _s))
    c.hass.services.calls.clear()
    return out
def run(c, seconds):
    asyncio.run(pa.apply(c, at(seconds)))
    return take(c)
def armed(c, key=None):
    r = asyncio.run(off_restore.async_armed_entry(c.hass, c.entry, key or pa.CONSUMER))
    return r and r["value"]
def state(c, e): return c.hass.states.get(e).state
def off(c):
    """the optimizer set Off: the production restore, then what the entities read"""
    c._mode = "off"
    asyncio.run(off_restore.async_restore(c.hass, c.entry, c._config, "mode_off"))
    return take(c)
__all__ = [n for n in list(globals()) if not n.startswith("__")]
