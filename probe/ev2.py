"""More houses for the EV blueprint: the charger's own draw in the loop, old inputs on small fuses, and the switch's own state."""
import asyncio, os
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/charge_ev_from_grid_headroom.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/charge_ev_from_grid_headroom.yaml"
S="sensor.heat_pump_optimizer_cost_power_headroom"; W="switch.charger"
M={"baseline_source":"house meter"}
OLD={"charger_switch":W}
# a winter evening and night, kW of everything but the charger, one value an hour from 17:00
HOUSE=[4.5,5.0,4.0,3.5,3.0,2.5,1.5,1.0,0.9,0.8,0.8,0.9,1.2,2.5,4.0,3.0]
async def night(f,inp,fuse,draw):
    calls=[]; box=await boot(f,"ev",inp,calls,{S:(str(round(max(0,fuse-HOUSE[0]),2)),M),W:("off",{})})
    kwh=0.0; marks=[]
    for i,h in enumerate(HOUSE):
        for q in range(12):  # a reading every five minutes, a few watts apart
            on=box.hass.states.get(W).state=="on"
            n=len(calls); await put(box.hass,S,round(max(0.0,fuse-h-(draw if on else 0))+0.01*(q%3),2),M)
            marks+=[f"{(17+i)%24:02d}:{q*5:02d} {c[1][5:]}" for c in calls[n:]]
            kwh+=draw/12 if box.hass.states.get(W).state=="on" else 0
    await end(box); return marks,round(kwh,1)
async def states(f,inp,first,switch,seq,switch_later=None):
    calls=[]; box=await boot(f,"ev",inp,calls,{S:first,W:(switch,{})})
    for i,(v,a) in enumerate(seq):
        if switch_later and i==switch_later[0]: await put(box.hass,W,switch_later[1])
        if v is None: box.hass.states.async_remove(S); await box.hass.async_block_till_done()
        else: await put(box.hass,S,v,a)
    out=[c[1][5:] for c in calls]; log=[l[:200] for l in LOG if "probe" in l or "emplate" in l]; await end(box); return out or "no call",log
async def main():
    print("HOME ASSISTANT",VERSION)
    print("N  a night of 16 h, an automation that has the old inputs only (start above 5, stop below 2)")
    for amps,fuse in ((16,11.0),(20,13.8),(25,17.3)):
        for draw in (3.7,7.4,11.0):
            r=[await night(f,OLD,fuse,draw) for f in (BASE,HEAD)]
            r.append(await night(HEAD,{**OLD,"charger_power_kw":draw},fuse,draw))
            print(f"   {amps} A, {draw:4.1f} kW charger: old file {r[0][1]:5.1f} kWh in {len(r[0][0]):2d} switchings | new file, power not set {r[1][1]:5.1f} kWh, {len(r[1][0]):2d} | power set {r[2][1]:5.1f} kWh, {len(r[2][0]):2d}  {r[2][0][:4]}")
    for t,first,sw,seq,later in (
        ("S1 switch 'unknown', headroom 1.0",("6.0",M),"unknown",[("1.0",M),("0.5",M)],None),
        ("S2 room already open (15) when automations start, switch off",("15.0",M),"off",[("14.9",M),("15.1",M),("14.8",M)],None),
        ("S3 room opens while the switch is unavailable, switch back off after",("unavailable",{}),"unavailable",[("15.0",M),("14.9",M),("15.1",M)],(1,"off")),
        ("S4 the sensor is removed",("6.0",M),"on",[(None,None)],None),
        ("S5 the sensor has no baseline_source (older integration), 15 then 1",("4.0",{}),"off",[("15.0",{}),("1.0",{})],None)):
        for n,f,i in (("old file",BASE,OLD),("new file",HEAD,{**OLD,"charger_power_kw":7.4})):
            o,l=await states(f,i,first,sw,seq,later); print(f"{t:72s} {n}: {o}", ("LOG "+" | ".join(l[:2])) if l else "")
asyncio.run(main())
