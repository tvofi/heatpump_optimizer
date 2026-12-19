import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def sp(d): return [r["space_power"] for r in d["space_plan"]["forecast"][:12]]
def dp(d): return [r["dhw_power"] for r in d["dhw_plan"]["forecast"][:12]]
ind=sys.argv[1] if len(sys.argv)>1 else "22.0"
hass, entry, coord = make(states={"sensor.indoor": ind, "sensor.outdoor":"3.0"})
sws = switches(hass, entry, coord)
d = run(cycle(coord)); print("base sp", sp(d)); print("base dp", dp(d)); print(d["current_action"]["power"], d["current_action"]["dhw_power"])
async def go(name, on):
    e=sws[name]
    await (e.async_turn_on() if on else e.async_turn_off())
    print(name,on,"is_on",e.is_on, e.extra_state_attributes, "pending", len(hass.pending))
    await drain(hass)
    return coord.data
for name in ["boost_space","dhw_boost","block_space","block_dhw"]:
    d=run(go(name,True)); 
    print(" after drain sp",sp(d)); print(" dp",dp(d)); print(" act",d["current_action"]["power"], d["current_action"]["dhw_power"], d["current_action"].get("mode"))
    d=run(cycle(coord)); print(" cycle sp",sp(d)," dp",dp(d), "act", coord.data["current_action"]["power"], coord.data["current_action"]["dhw_power"])
    run(go(name,False)); d=run(cycle(coord)); print(" off sp",sp(d)," dp",dp(d))
