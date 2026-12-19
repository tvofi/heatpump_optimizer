import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
async def main(data, call):
    _reset_store_disk()
    hass, entry = make(data)
    await setup(hass, entry); d0=await cycle(entry)
    lay = entry.runtime_data._thermal_model.params.topology_layout
    r = await hass.services.async_call("heatpump_optimizer","apply_topology",{"layout":lay, **call})
    await reload(hass, entry); d=await cycle(entry); p=entry.runtime_data._thermal_model.params
    dp=d.get("dhw_plan")
    print(data, call, "dhw_enabled", d0.get("dhw_enabled"),"->",d.get("dhw_enabled"), p.dhw_enabled, "vol", p.dhw_tank_volume, "dhw_plan", type(dp).__name__, (len(dp) if hasattr(dp,'__len__') else dp))
asyncio.run(main({"dhw_tank_volume":180.0},{"dhw":False}))
asyncio.run(main({},{"dhw":True}))
