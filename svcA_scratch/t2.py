import sys; sys.path.insert(0, sys.argv[1])
from rig import *
async def main():
    hass, entry = make({"dhw_tank_volume":180.0})
    await setup(hass, entry)
    d = await cycle(entry)
    s=d["schedule"]; print(type(s), len(s)); print(s[0] if isinstance(s,list) else list(s)[:5])
    print({k:(type(v).__name__) for k,v in d["space_plan"].items()} if isinstance(d["space_plan"],dict) else d["space_plan"])
    print(d["dhw_plan"].keys() if isinstance(d["dhw_plan"],dict) else d["dhw_plan"])
asyncio.run(main())
