"""Two days of a price sensor through the economy blueprint, one value a quarter-hour."""
import asyncio, json, os
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/economy_mode_on_price_peak.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/economy_mode_on_price_peak.yaml"
S="sensor.heat_pump_optimizer_cost_current_electricity_price"
DAYS=json.load(open(os.environ["PROBE_TMP"]+"/ranks.json"))
async def day(f,inp,seq,first=("unavailable",{})):
    calls=[]; box=await boot(f,"econ",inp,calls,{S:first}); st=box.hass.states.get("automation.probe").state
    marks=[]
    for at,cur,rank in seq:
        n=len(calls); await put(box.hass,S,cur,{"day_rank":rank})
        marks+= [f"{at[8:10]}/{at[11:16]} {c[2]['mode']}" for c in calls[n:]]
    await end(box); return st,marks
async def main():
    print("HOME ASSISTANT",VERSION)
    for name,seq in DAYS.items():
        print(name)
        for t,f,i in (("old file, defaults",BASE,{}),("new file, defaults",HEAD,{}),("old file, 1.5/1.2 set",BASE,{"price_high":1.5,"price_back_down":1.2}),("new file, 1.5/1.2 set",HEAD,{"price_high":1.5,"price_back_down":1.2}),("new file, only 1.5 set",HEAD,{"price_high":1.5})):
            st,m=await day(f,i,seq); print(f"   {t:24s} {st:4s} {m or 'never switches'}")
asyncio.run(main())
