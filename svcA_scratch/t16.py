import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from datetime import datetime
from homeassistant.helpers.storage import _reset_store_disk
async def main(slots, away):
    _reset_store_disk()
    hass, entry = make({"dhw_tank_volume":180.0,"dhw_temp_entity":"sensor.dhw"}, states={"sensor.dhw":"50"})
    await setup(hass, entry); await cycle(entry)
    if away: await hass.services.async_call("heatpump_optimizer","set_away",{"active":True})
    now=dt_util.now()
    sl = lambda a,b: {"start":(now+timedelta(hours=a)).isoformat(),"end":(now+timedelta(hours=b)).isoformat()}
    s = [sl(*x) for x in slots]
    await hass.services.async_call("heatpump_optimizer","apply_manual_plan",{"dhw_slots":s})
    d=await cycle(entry)
    ins=outs=n_in=0
    for row in d["dhw_plan"]["forecast"]:
        h=(datetime.fromisoformat(row["t"])-now).total_seconds()/3600
        if h>=19.75: continue
        inside=any(a<=h<b for a,b in slots)
        if inside: n_in+=1; ins+=row["dhw_power"]>0.01
        else: outs+=row["dhw_power"]>0.01
    mp=d.get("manual_plan") or {}
    print("slots",slots,"away",away,"dhw on inside",ins,"/",n_in,"outside",outs,"released_dhw",len(mp.get("released_dhw",[])))
for sl,aw in [([(10,11)],False),([],False),([(10,11)],True)]:
    asyncio.run(main(sl,aw))
