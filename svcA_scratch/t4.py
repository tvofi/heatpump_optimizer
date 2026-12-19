import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from datetime import datetime
from homeassistant.helpers.storage import _reset_store_disk
def count(d, now, a, b):
    out_on=in_on=0
    for row in d["schedule"]:
        h=(datetime.fromisoformat(row["time"])-now).total_seconds()/3600
        if h>=20: continue
        if a<=h<b: in_on += row["power"]>0.01
        else: out_on += row["power"]>0.01
    return out_on, in_on
async def main():
    _reset_store_disk()
    hass, entry = make({"dhw_tank_volume":180.0})
    await setup(hass, entry); d0=await cycle(entry)
    now = dt_util.now()
    sl = lambda a,b: {"start":(now+timedelta(hours=a)).isoformat(),"end":(now+timedelta(hours=b)).isoformat()}
    print("auto before", count(d0, now, 4, 6), "dhw steps", sum(r>0.01 for r in (d0["dhw_plan"].get("power") or [])) if isinstance(d0.get("dhw_plan"),dict) else d0.get("dhw_plan") and type(d0["dhw_plan"]))
    await hass.services.async_call("heatpump_optimizer","apply_manual_plan",{"space_slots":[sl(4,6)]})
    d1 = entry.runtime_data.data
    print("after apply (no explicit cycle)", count(d1, now,4,6), bool(d1.get("manual_plan")))
    await hass.services.async_call("heatpump_optimizer","clear_manual_plan",{})
    d2 = entry.runtime_data.data
    print("after clear", count(d2, now,4,6), bool(d2.get("manual_plan")))
    from homeassistant.helpers import update_coordinator as U
    await asyncio.sleep(getattr(U,"REQUEST_REFRESH_DEFAULT_COOLDOWN",10)+1.5); await drain(hass)
    d2b=entry.runtime_data.data; print("after cooldown", count(d2b, now,4,6), bool(d2b.get("manual_plan")))
    await reload(hass, entry); d3=await cycle(entry)
    print("after reload", d3.get("manual_plan"), entry.runtime_data._manual_override)
asyncio.run(main())
