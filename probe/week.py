"""Hours in Economy on the second of two equal days, old and new file, both with no price set: what a home with the defaults notices after the import."""
import asyncio, json, os
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/economy_mode_on_price_peak.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/economy_mode_on_price_peak.yaml"
S="sensor.heat_pump_optimizer_cost_current_electricity_price"
DAYS=json.load(open(os.environ["PROBE_TMP"]+"/week.json"))
async def go(f,inp,seq):
    calls=[]; box=await boot(f,"econ",inp,calls,{S:("unavailable",{})}); mode="auto"; n=0
    for i,(at,cur,rank) in enumerate(seq):
        k=len(calls); await put(box.hass,S,cur,{"day_rank":rank})
        for c in calls[k:]: mode=c[2]["mode"]
        if i>=96 and mode=="economy": n+=1
    await end(box); return n/4,mode
async def main():
    print("HOME ASSISTANT",VERSION,"| hours in Economy on the second day (the mode it ends in)")
    for cur in ("SEK","EUR"):
        tot=[0,0]
        for k,seq in DAYS.items():
            if not k.startswith(cur): continue
            a,b=await go(BASE,{},seq),await go(HEAD,{},seq); tot[0]+=a[0]; tot[1]+=b[0]
            p=[x[1] for x in seq[96:]]; print(f"   {k:22s} {min(p):6.3f}..{max(p):6.3f}  old {a[0]:5.2f} ({a[1]})  new {b[0]:5.2f} ({b[1]})")
        print(f"   {cur} together: old {tot[0]:.2f} h, new {tot[1]:.2f} h in 7 days")
asyncio.run(main())
