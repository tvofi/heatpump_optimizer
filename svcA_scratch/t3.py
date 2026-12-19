import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from datetime import datetime
from heatpump_optimizer import sensor as S
async def main(mode, away):
    hass, entry = make({"dhw_tank_volume":180.0}, states={"sensor.dhw":"50"})
    await setup(hass, entry)
    c = entry.runtime_data
    await cycle(entry)
    if away: await hass.services.async_call("heatpump_optimizer","set_away",{"active":True})
    if mode!="auto": await hass.services.async_call("heatpump_optimizer","set_mode",{"mode":mode})
    now = dt_util.now()
    sl = lambda a,b: {"start":(now+timedelta(hours=a)).isoformat(),"end":(now+timedelta(hours=b)).isoformat()}
    r = await hass.services.async_call("heatpump_optimizer","apply_manual_plan",{"space_slots":[sl(4,6)],"dhw_slots":[]})
    d = await cycle(entry)
    sch = d["schedule"]
    exp = datetime.fromisoformat(d["manual_plan"]["expires_at"]) if d.get("manual_plan") else None
    out_on=0; in_on=0; tot_in=0
    for row in sch:
        t = datetime.fromisoformat(row["time"])
        if exp and t>=exp: continue
        h=(t-now).total_seconds()/3600
        inside = 4<=h<6
        if inside: tot_in+=1; in_on += row["power"]>0.01
        else: out_on += row["power"]>0.01
    dp = d.get("dhw_plan") or {}
    print(mode, away, "space_on_outside_slots", out_on, "space_on_inside", in_on, "/", tot_in, "manual_plan", bool(d.get("manual_plan")), "released", d.get("manual_plan",{}).get("released_space") if d.get("manual_plan") else None, "mode", d["mode"])
    # restart
    await reload(hass, entry); d2 = await cycle(entry)
    print("  after reload manual_plan present", bool(d2.get("manual_plan")))
    await hass.services.async_call("heatpump_optimizer","clear_manual_plan",{})
    d3 = entry.runtime_data.data
    print("  after clear (no extra cycle) manual_plan", d3.get("manual_plan"))
for mode in ["auto","economy","comfort","boost","off"]:
    asyncio.run(main(mode, False))
asyncio.run(main("auto", True))
