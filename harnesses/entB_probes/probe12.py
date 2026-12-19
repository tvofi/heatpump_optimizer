import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EX={"hybrid_source_enabled":True,"mixing_valve_mode":"manual","buffer_tank_volume":750.0,"hybrid_source_cost":float(os.environ.get("COST","0.1"))}
ST={"sensor.indoor":"21.0","sensor.outdoor":"-3.0"}
eid="p12"
def summ(c):
    d=c.data; sp=d["space_plan"]["forecast"]; dp=d["dhw_plan"]["forecast"]
    hs=d.get("hybrid_source") or {}
    return dict(hs={k:hs.get(k) for k in ("status","enabled","manual","freeze_reason","space_learning_frozen","refusal")}, e_space=round(sum(r["space_power"] for r in sp),1), e_dhw=round(sum(r["dhw_power"] for r in dp),1), frozen=d.get("learners_frozen"), why=d.get("learner_freeze_reason"), hsrc=[r.get("heat_source") for r in sp[:3]])
hass, entry, coord = make(EX, ST, entry_id=eid); sws=switches(hass, entry, coord)
print(sorted(sws)); run(cycle(coord)); print("base", sws["hybrid_source"].is_on, sws["hybrid_manual"].is_on, summ(coord))
async def go(h,e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(h)
run(go(hass,sws["hybrid_source"],False)); run(cycle(coord)); print("src off", summ(coord))
run(go(hass,sws["hybrid_source"],True)); run(go(hass,sws["hybrid_manual"],True)); run(cycle(coord)); print("manual on", summ(coord))
hass2, entry2, coord2 = make(EX, ST, entry_id=eid); sws2=switches(hass2, entry2, coord2); run(cycle(coord2)); print("restart", sws2["hybrid_source"].is_on, sws2["hybrid_manual"].is_on, summ(coord2))
run(go(hass2,sws2["hybrid_source"],False)); 
hass3, entry3, coord3 = make(EX, ST, entry_id=eid); sws3=switches(hass3, entry3, coord3); run(cycle(coord3)); print("restart2", sws3["hybrid_source"].is_on, sws3["hybrid_manual"].is_on, summ(coord3))
print(sorted((coord3.data.get("hybrid_source") or {}).keys()))
