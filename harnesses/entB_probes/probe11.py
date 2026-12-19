import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
det = sys.argv[1]=="1"
EX={"external_heat_detection_enabled":det,"external_heat_entity":"binary_sensor.stove"}
ST={"sensor.indoor":"21.0","sensor.outdoor":"-3.0","binary_sensor.stove":"on","sensor.tank":FakeState(os.environ.get("TANK","40"),attributes={"unit_of_measurement":"°C"})}
eid="p11"+sys.argv[1]
def summ(c):
    d=c.data; sp=d["space_plan"]["forecast"]; dp=d["dhw_plan"]["forecast"]
    eh=d.get("external_heat") or {}
    return dict(active=d.get("external_heat_active"), supp=d.get("external_heat_suppressing"), bi=eh.get("block_ignored"), ehkeys=sorted(eh)[:12], e_space=round(sum(r["space_power"] for r in sp),1), e_dhw=round(sum(r["dhw_power"] for r in dp),1), frozen=d.get("learners_frozen"), why=d.get("learner_freeze_reason"))
hass, entry, coord = make(EX, ST, entry_id=eid); sws=switches(hass, entry, coord)
run(cycle(coord)); print("fire", summ(coord))
async def go(h,e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(h)
run(go(hass,sws["external_heat_ignore_block"],True)); run(cycle(coord)); print("fire+ignore", summ(coord), sws["external_heat_ignore_block"].extra_state_attributes)
hass2, entry2, coord2 = make(EX, ST, entry_id=eid); sws2=switches(hass2, entry2, coord2); run(cycle(coord2)); print("restart", sws2["external_heat_ignore_block"].is_on, summ(coord2))
hass2.states.set("binary_sensor.stove", FakeState("off")); run(cycle(coord2)); print("nofire+ignore", summ(coord2))
run(go(hass2,sws2["external_heat_ignore_block"],False)); run(cycle(coord2)); print("nofire", summ(coord2))
