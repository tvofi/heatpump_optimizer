import sys; sys.path.insert(0, sys.argv[1])
from rig import *
async def main():
    hass, entry = make({"dhw_tank_volume":180.0})
    print(await setup(hass, entry))
    d = await cycle(entry)
    print(sorted(d.keys())[:200])
    print(hass.services.async_services().get("heatpump_optimizer", {}).keys())
asyncio.run(main())
