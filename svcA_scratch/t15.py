import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
async def main():
    _reset_store_disk()
    hass, entry = make({"dhw_tank_volume":180.0,"dhw_temp_entity":"sensor.dhw"}, states={"sensor.dhw":"44"})
    await setup(hass, entry); d=await cycle(entry)
    print({k:(v if not isinstance(v,list) else (len(v), v[:3])) for k,v in d["dhw_plan"].items()})
asyncio.run(main())
