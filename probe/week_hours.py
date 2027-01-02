"""The hours Economy is on through the project's price days, new file: the defaults (75 / 40 %), the nearest return level the input allows (49 %), and one it does not (65 %)."""
import asyncio, json, os
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/economy_mode_on_price_peak.yaml"
S="sensor.heat_pump_optimizer_cost_current_electricity_price"
DAYS=json.load(open(os.environ["PROBE_TMP"]+"/week.json"))
async def go(inp,seq):
    calls=[]; box=await boot(HEAD,"econ",inp,calls,{S:("unavailable",{})}); mode="auto"; on=[]
    for i,(at,cur,rank) in enumerate(seq):
        k=len(calls); await put(box.hass,S,cur,{"day_rank":rank})
        for c in calls[k:]: mode=c[2]["mode"]
        if i>=96 and mode=="economy": on.append((i-96,rank))
    await end(box); runs=[]
    for i,_ in on:
        if runs and runs[-1][1]+1>=i and runs[-1][1]+1<=i: runs[-1][1]=i
        else: runs.append([i,i])
    clock=lambda q: f"{q//4:02d}:{q%4*15:02d}"
    return f"{len(on)/4:5.2f} h, {sum(r<0.5 for _,r in on)/4:4.2f} h of it in the cheaper half of the day: "+", ".join(clock(a)+"-"+clock(b+1) for a,b in runs)
async def main():
    print("HOME ASSISTANT",VERSION)
    for k,seq in DAYS.items():
        if not k.startswith("SEK"): continue
        for t,inp in (("75/40 default",{}),("75/49",{"day_low_share":49}),("75/65",{"day_low_share":65})): print(f"   {k[4:]:16s} {t:14s} {await go(inp,seq)}")
asyncio.run(main())
