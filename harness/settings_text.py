import sys,os,asyncio,logging,json
root=sys.argv[1]; sys.path[:0]=[root+"/tests/hastub",root+"/tests",root+"/custom_components"]; os.chdir(root); logging.disable(50)
from harness import FakeEntry,FakeHass
from heatpump_optimizer import config_flow as cf
from heatpump_optimizer.const import *
from heatpump_optimizer.thermal_model import ThermalParameters
async def go(d):
    h=FakeHass(); e=FakeEntry(data=d,options={},entry_id="o",unique_id="u"); h.config_entries.entries.append(e)
    f=cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(e); f.hass=h
    r=await f.async_step_all_settings(None); t=json.dumps(r.get("description_placeholders"),ensure_ascii=False)
    p=ThermalParameters.from_config(d)
    print([l for l in t.split("\\n") if "[dhw_windows]" in l], "| runtime windows:", [getattr(p,a) for a in vars(p) if "window" in a.lower()][:2])
B={"name":"H","price_source":"entity",CONF_PRICE_ENTITY:"sensor.p"}
for d in ({**B,CONF_DHW_TANK_VOLUME:200},{**B,CONF_DHW_ENABLED:True},{**B,CONF_DHW_TANK_VOLUME:200,CONF_DHW_WINDOWS:"05:00-07:00"},{**B,CONF_DHW_TANK_VOLUME:200,CONF_DHW_WINDOWS:""}): asyncio.run(go(d))
