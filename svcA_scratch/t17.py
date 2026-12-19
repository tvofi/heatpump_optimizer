import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
async def main(spec):
    _reset_store_disk()
    hass, entry = make({"dhw_tank_volume":180.0})
    await setup(hass, entry); await cycle(entry)
    r=await hass.services.async_call("heatpump_optimizer","apply_schedule",{"dhw_windows":spec})
    await reload(hass, entry); d=await cycle(entry)
    print(spec, "->", r["updated"]["e1"], "now", dt_util.now().strftime("%a %H:%M"), "next window h", d.get("dhw_next_window_in_hours"), "windows", d.get("dhw_windows"))
asyncio.run(main("weekdays 06:00-07:00, weekend 12:00-13:00"))
asyncio.run(main("weekend 06:00-07:00, weekdays 12:00-13:00"))
