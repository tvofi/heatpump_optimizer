"""A restart or an outage across the price's fall, through the economy blueprint and the documented example."""
import asyncio, json, os
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/economy_mode_on_price_peak.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/economy_mode_on_price_peak.yaml"
S="sensor.heat_pump_optimizer_cost_current_electricity_price"
SEQ=json.load(open(os.environ["PROBE_TMP"]+"/ranks.json"))["4h at 2.0 (17-21), 20h at 1.0"]
async def go(f,inp,seq,first):
    calls=[]; box=await boot(f,"econ",inp,calls,{S:first}); marks=[f"at the start {c[2]['mode']}" for c in calls]
    for at,cur,rank in seq:
        n=len(calls)
        if cur is None: await put(box.hass,S,"unavailable",{})
        else: await put(box.hass,S,cur,{"day_rank":rank})
        marks+=[f"{at[8:10]}/{at[11:16]} {c[2]['mode']}" for c in calls[n:]]
    await end(box); return marks or "never switches"
async def main():
    print("HOME ASSISTANT",VERSION)
    i=next(k for k,x in enumerate(SEQ) if x[0][11:16]=="21:00")
    after=SEQ[i:];
    out=[(x[0],None,None) if x[0][8:16] in ("11T20:45","11T21:00") else x for x in SEQ[i-20:]]
    for t,f,inp in (("old file, 1.5/1.2",BASE,{"price_high":1.5,"price_back_down":1.2}),("new file, 1.5/1.2",HEAD,{"price_high":1.5,"price_back_down":1.2}),("new file, defaults",HEAD,{})):
        print(f"   {t:20s} R1 restart, the price fell at 21:00 while it was down, Economy on:", await go(f,inp,after,(str(after[0][1]),{"day_rank":after[0][2]})))
        print(f"   {t:20s} R1b the same, the sensor gets its first value only after the start:       ", await go(f,inp,after,("unavailable",{})))
        print(f"   {t:20s} R2 the sensor unavailable over the fall (20:45-21:15):          ", await go(f,inp,out,(str(out[0][1]),{"day_rank":out[0][2]})))
asyncio.run(main())
