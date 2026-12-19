import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EX={"heat_pump_switch_entity":"switch.hp"}
ST={"sensor.indoor":"21.0","sensor.outdoor":"3.0","switch.hp":"on"}
hass, entry, coord = make(EX, ST, entry_id="p4")
sws = switches(hass, entry, coord)
d = run(cycle(coord)); print("mode",coord.mode, "calls", hass.services.calls)
hass.services.calls.clear()
async def go(e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(hass)
run(go(sws["optimizer_active"],False)); print("after off mode",coord.mode,"is_on",sws["optimizer_active"].is_on,"calls",hass.services.calls, coord.data["current_action"].get("mode"))
d=run(cycle(coord)); print("cycle", coord.data["mode"], hass.services.calls[-3:])
# restart
hass2, entry2, coord2 = make(EX, ST, entry_id="p4")
sws2=switches(hass2, entry2, coord2)
run(drain(hass2)); print("restart before cycle mode", coord2.mode)
d=run(cycle(coord2)); print("restart after cycle mode", coord2.mode, sws2["optimizer_active"].is_on)
# set comfort then turn on
run(coord2.async_set_mode("comfort", refresh=False)); run(go(sws2["optimizer_active"],True)); print("comfort+on ->", coord2.mode)
run(go(sws2["optimizer_active"],False)); run(go(sws2["optimizer_active"],True)); print("off+on ->", coord2.mode)
