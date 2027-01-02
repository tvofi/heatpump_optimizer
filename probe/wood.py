"""The wood notification through a day, a follow-up, an outage and a restart; and the documented examples 3 and 4."""
import asyncio, os, re, yaml, json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from hx import *
import hx
from homeassistant.helpers import device_registry as dr
from homeassistant.config_entries import ConfigEntry
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/notify_wood_cheaper_window.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/notify_wood_cheaper_window.yaml"
S="binary_sensor.heat_pump_optimizer_wood_cheaper"; Z=ZoneInfo("Europe/Stockholm")
def at(h,m=0): return datetime.now(Z).replace(hour=h,minute=m,second=0,microsecond=0).isoformat()
def attrs(*w): return {"cheaper_windows":[{"start":at(*a),"end":at(*b)} for a,b in w],"lighting_start":at(14),"lighting_end":at(15)}
A=attrs(((16,),(18,))); B=attrs(((16,),(18,)),((20,),(22,))); N={"cheaper_windows":[],"lighting_start":None,"lighting_end":None}
async def go(f,title,first,seq,daily=True):
    calls=[]; send=(datetime.now(Z)+timedelta(seconds=6)).strftime("%H:%M:%S") if daily else "00:00:01"
    import types
    class E: pass
    box=await boot(f,"wood",{"notify_device":"PHONE","send_time":send},calls,{S:first} if first else {},before=None)
    return box,calls
async def main():
    print("HOME ASSISTANT",VERSION)
    for t,f in (("old file",BASE),("new file",HEAD)):
        calls=[]
        src=open(f).read().replace("notify.mobile_app_{{ device_attr(notify_device, 'name') | slugify }}","notify.send_message")
        p=os.environ["PROBE_TMP"]+"/wood_probe.yaml"; open(p,"w").write(src)
        send=(datetime.now(Z)+timedelta(seconds=8)).strftime("%H:%M:%S")
        box=await boot(p,"wood",{"notify_device":"PHONE","send_time":send,"followup_until":"23:59:00"},calls,{S:("on",A)}); marks=[]
        for lab,act in (("daily",None),("replan with 20-22",("on",B)),("the same again",("on",B)),("unavailable",("unavailable",{})),("back with 20-22",("on",B)),("windows gone",("off",N)),("back",("on",A))):
            n=len(calls)
            if act is None: await asyncio.sleep(10); await box.hass.async_block_till_done()
            else: await put(box.hass,S,*act)
            marks.append(f"{lab}:{len(calls)-n}")
        print(f"   {t}: {box.hass.states.get('automation.probe').state} {' | '.join(marks)}  first text: {calls[0][2].get('message') if calls else None!r}", [l[:160] for l in hx.LOG if "probe" in l][:2]); await end(box)
        calls=[]; box=await boot(p,"wood",{"notify_device":"PHONE","send_time":"00:00:01","followup_until":"23:59:00"},calls,{}); await put(box.hass,S,"unavailable",{}); await put(box.hass,S,"on",A); print(f"   {t}: restart after the send time, first value with a window: {len(calls)}"); await end(box)
asyncio.run(main())
