"""A wood tank probe assigned, the furnace question never answered, one OTHER quick-setup answer changed: does the furnace stay? Real options flow. wf.py from a tree root."""
import sys,asyncio
sys.path[:0]=["tests/hastub","custom_components","tests"]
from homeassistant.helpers import storage
from harness import FakeEntry,FakeHass
from heatpump_optimizer import config_flow as CF, const as K, quick_setup as Q, wood_fuel as W
on=W.wood_furnace_on
async def go(stored,change):
    h=FakeHass(); e=FakeEntry(data={K.CONF_WEATHER_ENTITY:"weather.home"},options=dict(stored),entry_id="qs"); h.config_entries.entries.append(e)
    f=CF.HeatPumpOptimizerConfigFlow.async_get_options_flow(e); f.hass=h
    try: f.config_entry=e
    except Exception: pass
    s=await f.async_step_quick_setup(None); shown={}
    for m in s["data_schema"].schema:
        sv=(m.description or {}).get("suggested_value") if getattr(m,"description",None) else None
        d=m.default() if callable(getattr(m,"default",None)) else None
        v=sv if sv is not None else d
        if v is not None and str(m.schema)!=K.CONF_AFTER_SAVE: shown[str(m.schema)]=v
    r=await f.async_step_quick_setup({**shown,**change,K.CONF_AFTER_SAVE:K.AFTER_SAVE_CLOSE})
    now={**e.data,**(r.get("data") or e.options)}
    print(stored,"change",change,"| page showed furnace",shown.get(Q.FIELD_WOOD_FURNACE),"| furnace runs before",on({**e.data,**stored}),"after",on(now),"stored:",now.get(K.CONF_WOOD_FURNACE_ENABLED))
for st in ({K.CONF_WOOD_TANK_TOP_ENTITY:"sensor.t"},{K.CONF_WOOD_TANK_TOP_ENTITY:"sensor.t",K.CONF_WOOD_FURNACE_ENABLED:True},{K.CONF_WOOD_TANK_VOLUME:800.},{}):
    asyncio.run(go(st,{K.CONF_HEATED_AREA:200.}))
