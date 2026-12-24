"""Untouched and edited saves of the Hot water options page, through the real step.  Run from a tree root."""
import sys, os, asyncio, logging
sys.path[:0] = [os.getcwd()+"/tests/hastub", os.getcwd()+"/tests", os.getcwd()+"/custom_components"]
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass
from plants import _LC_DATA
from heatpump_optimizer import config_flow as cf

def shown(schema):
    out = {}
    for m, v in schema.schema.items():
        inner = getattr(v, "schema", None); d = getattr(m, "default", None)
        if isinstance(getattr(inner, "schema", None), dict): out.update(shown(inner))
        elif callable(d): out[str(m)] = d()
        elif (s := (getattr(m, "description", None) or {}).get("suggested_value")) is not None: out[str(m)] = s
    return out

async def page(stored, **typed):
    e = FakeEntry(data=dict(_LC_DATA), options=dict(stored), entry_id="p"); h = FakeHass({}); h.config_entries.entries.append(e)
    f = cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(e); f.hass = h
    p = shown((await f.async_step_hot_water(None))["data_schema"])
    r = await f.async_step_hot_water({**p, **typed})
    after = {**e.data, **e.options}
    return r["errors"] if r.get("errors") else ("saved", cf.dhw_enabled_from_config(after), after.get("dhw_windows"))

HIT, NIGHT = {"quiet_off_windows": "06:00-07:00"}, {"quiet_off_windows": "02:00-03:00"}
OFF, ON = {"dhw_enabled": False}, {"dhw_enabled": True}
rows = [("never, off hit, untouched", HIT, {}), ("switched off, untouched", {**OFF, **HIT}, {}),
 ("switched off, minimum 31", {**OFF, **HIT}, {"dhw_min_temperature": 31}),
 ("never, minimum 31", HIT, {"dhw_min_temperature": 31}),
 ("null night", NIGHT, {}), ("null no off window", {}, {}),
 ("off, types 06:30-08:00", {**OFF, **HIT}, {"dhw_windows": "06:30-08:00"}),
 ("off, types 09:00-10:00", {**OFF, **HIT}, {"dhw_windows": "09:00-10:00"}),
 ("off, clears", {**OFF, **HIT}, {"dhw_windows": ""}), ("never, clears", HIT, {"dhw_windows": ""}),
 ("on own 09-10, untouched", {**ON, **HIT, "dhw_windows": "09:00-10:00"}, {}),
 ("on own 09-10, types hit", {**ON, **HIT, "dhw_windows": "09:00-10:00"}, {"dhw_windows": "06:30-08:00"}),
 ("on, contradiction stored, minimum 31", {**ON, **HIT, "dhw_windows": "06:30-08:00"}, {"dhw_min_temperature": 31}),
 ("volume only, untouched", {"dhw_tank_volume": 150.0, **HIT}, {}),
 ("off, stale hit, untouched", {**OFF, **HIT, "dhw_windows": "06:30-08:00"}, {}),
 ("off, stale hit, types default", {**OFF, **HIT, "dhw_windows": "06:30-08:00"}, {"dhw_windows": cf.DEFAULT_DHW_WINDOWS}),
 ("off, stale hit, types clear", {**OFF, **HIT, "dhw_windows": "06:30-08:00"}, {"dhw_windows": "09:00-10:00"})]
for n, s, t in rows: print(f"{n:40}", asyncio.run(page(s, **t)))
