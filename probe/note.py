"""The receipt in quiet hours, in real time: quiet from an hour ago to a minute ahead."""
import asyncio, os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/notifications.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/notifications.yaml"
R={"month":"2026-12","total_sek":812.4,"saving_sek":101.2,"saving_pct":11.0,"currency":"SEK","saving_wood_cost":None,"saving_includes_wood":False,"saving_below_meter_floor":False}
async def go(title,f,ends):
    calls=[]; z=ZoneInfo("Europe/Stockholm"); now=datetime.now(z)
    inp={"notify_entity":"notify.phone","quiet_start":(now-timedelta(hours=1)).strftime("%H:%M:%S"),"quiet_end":(now+timedelta(seconds=ends)).strftime("%H:%M:%S")}
    box=await boot(f,"note",inp,calls,{"notify.phone":("unknown",{})}); h=box.hass
    st=h.states.get("automation.probe").state
    for e in ("one","two"): h.bus.async_fire("heatpump_optimizer_monthly_receipt",{**R,"entry_id":e,"month":"2026-12 "+e})
    h.bus.async_fire("heatpump_optimizer_comfort_at_risk",{"predicted_min_c":17.9,"at":now.isoformat(),"floor_c":19,"cause":None,"peak_guard_suppressing":False})
    h.bus.async_fire("heatpump_optimizer_plan_stale",{"age_minutes":91})
    await asyncio.sleep(1); early=[c[2]["title"] for c in calls]
    await asyncio.sleep(ends+2); late=[c[2]["title"]+" | "+c[2]["message"] for c in calls[len(early):]]
    print(f"   {title:9s} {st} at once: {early}\n             at quiet end: {late}", [l for l in LOG if 'rror' in l][:2]); await end(box)
async def main():
    print("HOME ASSISTANT",VERSION)
    await go("old file",BASE,12); await go("new file",HEAD,12)
asyncio.run(main())
