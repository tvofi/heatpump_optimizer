import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EX={"holiday_calendar_entity":"calendar.hol","holiday_comfort_temp_day":23.0,"holiday_comfort_temp_night":23.0, "away_temperature":15.0}
ST={"sensor.indoor":"21.0","sensor.outdoor":"5.0","calendar.hol":"on"}
hass, entry, coord = make(EX, ST, entry_id="p7")
sws = switches(hass, entry, coord)
def summ(d):
    sp=d["space_plan"]["forecast"]
    return dict(away=d["away_active"], tgt=d["away_target_temperature"], min_t=d["min_temperature"], max_t=d["max_temperature"], cd=d["comfort_temp_day"], cn=d["comfort_temp_night"], e_space=round(sum(r["space_power"] for r in sp),1), room_min=min(r["room"] for r in sp), room_max=max(r["room"] for r in sp))
d = run(cycle(coord)); print("hol base", summ(d))
async def go(e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(hass)
run(go(sws["away"],True)); d=run(cycle(coord)); print("hol+away", summ(d))
hass.states.set("calendar.hol", FakeState("off")); d=run(cycle(coord)); print("nohol+away", summ(d))
run(go(sws["away"],False)); d=run(cycle(coord)); print("nohol", summ(d))
