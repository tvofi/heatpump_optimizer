import asyncio, sys, os
from hx import *
HEAD=os.environ["HEAD_TREE"]+"/blueprints/automation/charge_ev_from_grid_headroom.yaml"
BASE=os.environ["BASE_TREE"]+"/blueprints/automation/charge_ev_from_grid_headroom.yaml"
S="sensor.heat_pump_optimizer_cost_power_headroom"
M={"baseline_source":"house meter"}; H={"baseline_source":"heat pump"}
OLD={"charger_switch":"switch.charger"}
NEW={"charger_switch":"switch.charger","charger_power_kw":7.4}
def show(calls): return [c[1] for c in calls] or "no call"
async def run(title, f, inp, start_state, seq, started_first=False):
    calls=[]
    box=await boot(f,"ev",inp,calls,{S:start_state,"switch.charger":("on",{})} if start_state else {"switch.charger":("on",{})})
    st=[s for s in box.hass.states.async_all("automation")]
    a=[(s.entity_id,s.state) for s in st]
    mark=len(calls)
    for v,attrs in seq: await put(box.hass,S,v,attrs)
    err=[l for l in LOG if "lueprint" in l or "nput" in l]
    print(f"  {title:58s} automation={a} calls={show(calls)}", ("LOG: "+err[0][:230]) if err else "")
    from homeassistant.helpers import issue_registry as ir
    iss=[(k[1],i.translation_key,i.translation_placeholders) for k,i in ir.async_get(box.hass).issues.items()]
    if iss: print("      repair:",iss)
    await end(box)
async def main():
    print("HOME ASSISTANT",VERSION)
    print("E0 an automation made from the old version, charger on, headroom 6 -> 1.0 kW")
    for n,f,i in (("old file, old inputs",BASE,OLD),("new file, old inputs",HEAD,OLD),("new file, power set",HEAD,NEW)):
        await run(n,f,i,("6.0",M),[("1.0",M)])
    print("E1 restart, sensor unavailable when automations start, charger on, then 1.0, 0.5, 0.0, 1.5 kW on the house meter")
    for n,f,i in (("old file",BASE,OLD),("new file",HEAD,NEW)):
        await run(n,f,i,("unavailable",{}),[("1.0",M),("0.5",M),("0.0",M),("1.5",M)])
    print("E1b as E1, the optimizer up first on the heat pump only (8.0), the house meter a minute later (1.0)")
    for n,f,i in (("old file",BASE,OLD),("new file",HEAD,NEW)):
        await run(n,f,i,("8.0",H),[("1.0",M),("0.5",M),("0.0",M)])
    print("E1c sensor already 1.0 on the meter when automations start")
    for n,f,i in (("old file",BASE,OLD),("new file",HEAD,NEW)):
        await run(n,f,i,("1.0",M),[("0.5",M),("0.0",M)])
    print("E2 no house meter at all, charger on, values 8.0, 1.0, 0.0")
    for n,f,i in (("old file",BASE,OLD),("new file",HEAD,NEW)):
        await run(n,f,i,("8.0",H),[("8.1",H),("1.0",H),("0.0",H)])
    print("E3 meter there, charging (4.0), integration reloaded, back at 4.0")
    for n,f,i in (("old file",BASE,OLD),("new file",HEAD,NEW)):
        await run(n,f,i,("4.0",M),[("unavailable",{}),("4.0",M)])
    print("E3b as E3 but back at 1.0 (below the stop limit)")
    for n,f,i in (("old file",BASE,OLD),("new file",HEAD,NEW)):
        await run(n,f,i,("4.0",M),[("unavailable",{}),("1.0",M)])
    print("E4 the sensor entity does not exist at all when automations start, then 1.0 on the meter")
    for n,f,i in (("old file",BASE,OLD),("new file",HEAD,NEW)):
        await run(n,f,i,None,[("1.0",M)])
asyncio.run(main())
