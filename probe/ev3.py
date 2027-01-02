"""One evening and night after the re-import, the charger's own draw in the loop: old file, new file with the old inputs, new file with the power set."""
import asyncio, os
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/charge_ev_from_grid_headroom.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/charge_ev_from_grid_headroom.yaml"
S="sensor.heat_pump_optimizer_cost_power_headroom"; W="switch.charger"; M={"baseline_source":"house meter"}
REST=[4.0,3.5,3.0,2.5,1.5,1.0,0.9,0.8,0.8,0.9,1.2,2.5]
async def night(f,inp,fuse,draw,busy):
    house=[fuse-4.0 if busy else 4.5]+REST  # the first hour: cooking, 4 kW left (or a quiet house)
    calls=[]; box=await boot(f,"ev",inp,calls,{S:(str(round(fuse-house[0],2)),M),W:("off",{})}); kwh=0.0; marks=[]; low=99
    for i,h in enumerate(house):
        for q in range(12):
            on=box.hass.states.get(W).state=="on"; room=fuse-h-(draw if on else 0); low=min(low,room)
            n=len(calls); await put(box.hass,S,round(max(0.0,room)+0.01*(q%3),2),M)
            marks+=[f"{(18+i)%24:02d}:{q*5:02d} {c[1][5:]}" for c in calls[n:]]
            kwh+=draw/12 if box.hass.states.get(W).state=="on" else 0
    await end(box); return marks,kwh,low
async def main():
    print("HOME ASSISTANT",VERSION)
    for busy in (True,False):
        print("first hour busy, 4 kW left" if busy else "a quiet evening, the room open from the start")
        for amps,fuse in ((16,11.0),(20,13.8),(25,17.3)):
            for draw in (3.7,7.4,11.0):
                line=f"   {amps} A, {draw:4.1f} kW:"
                for t,f,inp in (("old file",BASE,{}),("new, power not set",HEAD,{}),("new, power set",HEAD,{"charger_power_kw":draw})):
                    m,k,low=await night(f,{"charger_switch":W,**inp},fuse,draw,busy); line+=f" | {t} {k:5.1f} kWh, {len(m):2d} switchings, lowest room {low:4.1f}"
                print(line)
asyncio.run(main())
