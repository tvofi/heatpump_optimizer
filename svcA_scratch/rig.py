import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v,"1")
import sys, asyncio, tempfile
sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integ
from homeassistant.util import dt as dt_util
from datetime import timedelta

def seed_prices(hass, hours=48, base=0.5):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState(str(base), attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(base + 0.1*(h%4)+ (0.8 if 16<= (now+timedelta(hours=h)).hour <=19 else 0),3)} for h in range(hours)]}))

def make(data=None, states=None, entry_id="e1"):
    hass = FakeHass()
    hass.fired=[]
    hass._real_tasks=[]
    def _ct(coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); hass._real_tasks.append(t); return t
    hass.async_create_task = _ct
    hass.bus.async_fire = lambda ev, data=None, **k: hass.fired.append((ev, data))
    seed_prices(hass)
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    for k,v in (states or {}).items(): hass.states.set(k, FakeState(v) if isinstance(v,str) else v)
    cfg = {"price_source":"entity","price_entity":"sensor.prices","weather_entity":"weather.home",
           "indoor_temp_entity":"sensor.indoor","outdoor_temp_entity":"sensor.outdoor"}
    cfg.update(data or {})
    entry = FakeEntry(data=cfg, entry_id=entry_id)
    return hass, entry

async def drain(hass):
    for _ in range(5):
        pend=[t for t in hass._real_tasks if not t.done()]
        if not pend: break
        await asyncio.wait(pend, timeout=30)

async def setup(hass, entry):
    ok = await ha_setup_entry(integ, hass, entry)
    await drain(hass)
    return ok

async def reload(hass, entry):
    await ha_unload_entry(integ, hass, entry)
    await drain(hass)
    return await setup(hass, entry)

async def cycle(entry):
    c = entry.runtime_data
    await c.async_refresh()
    return c.data
