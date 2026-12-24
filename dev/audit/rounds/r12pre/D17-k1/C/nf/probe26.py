import sys,os,itertools,json,time; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
ids=itertools.count()
def run(now,pres,label):
    freeze(now)
    hass=new_hass({"person.me":FakeState(pres)}); hass.states.set("sensor.indoor",FakeState("15.0"))
    entry=new_entry(hass,entry_id=f"wk{next(ids)}")
    save(hass,entry,"away",{const.CONF_AWAY_PRESENCE_ENTITY:"person.me",const.CONF_AWAY_TEMPERATURE:14.0},after_save=const.AFTER_SAVE_CLOSE)
    save(hass,entry,"comfort",{const.CONF_COMFORT_TEMP_DAY_WEEKEND:23.0,const.CONF_COMFORT_TEMP_NIGHT_WEEKEND:22.0},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,now); r,d=solve(c)
    sch=d["schedule"]
    print(label,"away",d["away_active"],"mean room",round(sum(s["room_temp"] for s in sch)/len(sch),2),"max",round(max(s["room_temp"] for s in sch),2))
run(datetime(2026,1,17,6,0,tzinfo=timezone.utc),"not_home","sat away")
run(datetime(2026,1,15,6,0,tzinfo=timezone.utc),"not_home","thu away")
run(datetime(2026,1,17,6,0,tzinfo=timezone.utc),"home","sat home")
