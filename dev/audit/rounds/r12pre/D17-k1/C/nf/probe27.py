import sys,os,itertools,json; sys.path.insert(0,'dev/audit/rounds/r12pre/D17-k1/C')
from rig import *
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(lift,label):
    freeze(NOW)
    hass=new_hass({"climate.bed":FakeState("heat",attributes={"current_temperature":17.0,"temperature":21.0})})
    hass.states.set("sensor.indoor",FakeState("19.6"))
    entry=new_entry(hass,entry_id=f"lc{next(ids)}")
    r1=save(hass,entry,"comfort",{const.CONF_MIN_TEMP:19.5,const.CONF_COMFORT_TEMP_NIGHT:19.5,const.CONF_COMFORT_TEMP_DAY:21.0,const.CONF_TARGET_TEMP:21.0},after_save=const.AFTER_SAVE_CLOSE)
    r=save(hass,entry,"rooms",{const.CONF_ROOM_TEMPERATURE_ENTITIES:["climate.bed"],const.CONF_ROOM_LIFT_ENABLED:lift},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    for i in range(12):
        freeze(NOW+timedelta(minutes=15*i)); rr,d=solve(c)
    opt=LAST["optimizer"].config
    sch=d["schedule"]
    viol=[]
    for s in sch:
        t=datetime.fromisoformat(s["time"]); h=t.hour+t.minute/60
        lo=opt.get_temp_bounds(h,t)[0]; cf=opt.get_comfort_temp(h,t)
        if lo>cf+1e-6: viol.append((s["time"][11:16],lo,cf))
    print(label,r1.get("errors"),r.get("errors"),"lift",d["rooms"]["lift"],"opt.min",opt.min_temp,"floor>comfort steps",len(viol),viol[:3], "night room min", round(min(s["room_temp"] for s in sch if not 7<=datetime.fromisoformat(s["time"]).hour<22),2))
run(False,"off"); run(True,"on")
