import sys,os,itertools; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(lift, hol=False, away=False, rooms=("climate.bed",)):
    freeze(NOW)
    st={"climate.bed":FakeState("heat",attributes={"current_temperature":18.0,"temperature":21.0,"hvac_action":"heating"}),
        "sensor.kitchen":FakeState("20.0",attributes={"unit_of_measurement":"°C","device_class":"temperature"}),
        "calendar.hol":FakeState("on" if hol else "off",attributes={"start_time":"2026-01-15 00:00:00","end_time":"2026-01-18 00:00:00"}),
        "person.me":FakeState("not_home" if away else "home")}
    hass=new_hass(st)
    entry=new_entry(hass, entry_id=f"rl{next(ids)}")
    save(hass,entry,"away",{const.CONF_HOLIDAY_CALENDAR_ENTITY:"calendar.hol",const.CONF_AWAY_PRESENCE_ENTITY:"person.me"},after_save=const.AFTER_SAVE_CLOSE)
    r=save(hass,entry,"rooms",{const.CONF_ROOM_TEMPERATURE_ENTITIES:list(rooms),const.CONF_ROOM_LIFT_ENABLED:lift},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW); reason,data=solve(c)
    reason,data=solve(c)
    sch=data["schedule"]
    opt=LAST["optimizer"].config
    print("lift",lift,"hol",hol,"away",away,r.get("type"),r.get("errors"),"room",round(sum(s["room_temp"] for s in sch)/len(sch),3),"min",round(min(s["room_temp"] for s in sch[:40]),2), "opt.min",opt.min_temp, {k:data.get(k) for k in data if 'room' in k.lower()})
    return c,data
run(False); run(True); run(True,hol=True); run(True,away=True)
