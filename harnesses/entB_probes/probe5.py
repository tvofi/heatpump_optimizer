import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EX={"heat_curve_displace_entity":"number.offset","heat_curve_target_kind":"offset"}
ST={"sensor.indoor":"21.0","sensor.outdoor":"3.0","number.offset":FakeState("0",attributes={"min":-10,"max":10,"step":0.5})}
hass, entry, coord = make(EX, ST, entry_id="p5")
sws = switches(hass, entry, coord)
d = run(cycle(coord)); print("calls", hass.services.calls)
hass.states.set("number.offset", FakeState("2.5",attributes={"min":-10,"max":10,"step":0.5}))
hass.services.calls.clear()
async def go(e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(hass)
run(go(sws["optimizer_active"],False)); print("after off calls",hass.services.calls)
run(cycle(coord)); print("after cycle calls",hass.services.calls)
