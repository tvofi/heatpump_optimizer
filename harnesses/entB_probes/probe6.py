import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
EX=eval(sys.argv[1]) if len(sys.argv)>1 else {}
ST={"sensor.indoor":"21.0","sensor.outdoor":"-3.0"}
hass, entry, coord = make(EX, ST, entry_id="p6"+str(len(EX)))
sws = switches(hass, entry, coord)
def summ(d):
    sp=d["space_plan"]["forecast"]; dp=d["dhw_plan"]["forecast"]
    return dict(away=d["away_active"], ovr=d["away_override_active"], tgt=d["away_target_temperature"], src=d["away_source"], dhwmin=d.get("away_dhw_min_temperature"), min_t=d["min_temperature"], e_space=round(sum(r["space_power"] for r in sp),1), e_dhw=round(sum(r["dhw_power"] for r in dp),1), room_min=min(r["room"] for r in sp), dhw_min=min(r["dhw_temp"] for r in dp))
d = run(cycle(coord)); print("base", summ(d))
async def go(e,on):
    await (e.async_turn_on() if on else e.async_turn_off()); await drain(hass)
run(go(sws["away"],True)); print("on is_on",sws["away"].is_on); d=coord.data; print("after on(drained refresh?)", summ(d))
d=run(cycle(coord)); print("cycle", summ(d))
hass2, entry2, coord2 = make(EX, ST, entry_id="p6"+str(len(EX)))
sws2=switches(hass2, entry2, coord2); d=run(cycle(coord2)); print("restart is_on", sws2["away"].is_on, summ(d))
run(go(sws2["away"],False)); d=run(cycle(coord2)); print("off", sws2["away"].is_on, summ(d))
