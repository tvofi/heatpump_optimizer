import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EX={"away_presence_entity":"person.me"}
ST={"sensor.indoor":"21.0","sensor.outdoor":"-3.0","person.me":"home"}
hass, entry, coord = make(EX, ST, entry_id="p14"); sws=switches(hass, entry, coord)
def s(): d=coord.data; return (d["away_active"], d["away_source"], d["min_temperature"], sws["away"].is_on)
run(cycle(coord)); print("home", s())
async def go(h,e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(h)
run(go(hass,sws["away"],True)); print("home+switch", s())
run(go(hass,sws["away"],False)); hass.states.set("person.me", FakeState("not_home")); run(cycle(coord)); print("away person, switch off", s())
