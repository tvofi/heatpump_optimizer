import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EX={"heat_pump_switch_entity":"switch.hp"}
ST={"sensor.indoor":sys.argv[1],"sensor.outdoor":sys.argv[2],"switch.hp":"on"}
hass, entry, coord = make(EX, ST, entry_id="p13"); sws=switches(hass, entry, coord)
run(cycle(coord)); a=coord.data["current_action"]; print("base", a["power"])
print("pre-press attr", sws["block_space"].extra_state_attributes)
async def go(h,e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(h)
run(go(hass,sws["block_space"],True)); run(cycle(coord)); a=coord.data["current_action"]; print("blocked at floor", sws["block_space"].is_on, sws["block_space"].extra_state_attributes, a["power"])
hass.states.set("sensor.indoor", FakeState("21.5")); run(cycle(coord)); run(cycle(coord)); a=coord.data["current_action"]; print("warm", sws["block_space"].is_on, sws["block_space"].extra_state_attributes, a["power"])
