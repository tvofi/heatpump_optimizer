import sys; sys.path.insert(0, sys.argv[1])
from rig import *
import rig
async def setup(hass, entry):
    return await ha_setup_entry(integ, hass, entry)
async def reload(hass, entry):
    await ha_unload_entry(integ, hass, entry); return await ha_setup_entry(integ, hass, entry)
async def cycle(entry): return None
_mk=make
def make(*a, **k):
    h,e=_mk(*a, **k)
    h.async_create_task=lambda coro, name=None, eager_start=True: coro.close()
    return h,e

from homeassistant.helpers.storage import _reset_store_disk
from heatpump_optimizer.topology import describe_setup as _ds
async def main():
    _reset_store_disk()
    base={"two_zone_mode":"on","lower_floor_temp_entity":"sensor.lower","mixing_valve_mode":"manual","wood_tank_top_entity":"sensor.wood_top","wood_furnace_enabled":True}
    hass, entry = make(base, states={"sensor.lower":"20.5","sensor.wood_top":"60"})
    await setup(hass, entry); await cycle(entry)
    lay = lambda: entry.runtime_data._thermal_model.params.topology_layout
    print("start layout", lay(), "two_tank", entry.runtime_data._thermal_model.params.two_tank_modelled)
    for wood in (False, True):
        cur = lay()
        try:
            r = await hass.services.async_call("heatpump_optimizer","apply_topology",{"layout":cur,"wood":wood})
        except Exception as e: r=repr(e)
        await reload(hass, entry); await cycle(entry)
        print("card toggle wood=",wood,"sent layout",cur,"->",r,"now layout",lay(),"stored",entry.options.get("topology_layout"),"two_tank",entry.runtime_data._thermal_model.params.two_tank_modelled)
    # direct: turn wood on together with two_tank
    _reset_store_disk()
    hass, entry = make({**base,"wood_furnace_enabled":False}, states={"sensor.lower":"20.5","sensor.wood_top":"60"})
    await setup(hass, entry)
    try:
        r = await hass.services.async_call("heatpump_optimizer","apply_topology",{"layout":"two_tank_4way","wood":True}); 
    except Exception as e: r=repr(e)
    print("direct two_tank+wood on, from wood off:", r)
asyncio.run(main())
