import sys,os; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
freeze(NOW)
cal=FakeState("on", attributes={"start_time":"2026-01-15 00:00:00","end_time":"2026-01-16 00:00:00"})
for pres in ("home","not_home"):
    hass=new_hass({"calendar.hol":cal,"person.me":FakeState(pres)})
    entry=new_entry(hass)
    save(hass,entry,"away",{const.CONF_HOLIDAY_CALENDAR_ENTITY:"calendar.hol",const.CONF_AWAY_PRESENCE_ENTITY:"person.me",const.CONF_AWAY_TEMPERATURE:12.0},after_save=const.AFTER_SAVE_CLOSE)
    save(hass,entry,"comfort",{const.CONF_HOLIDAY_COMFORT_DAY:23.0,const.CONF_HOLIDAY_COMFORT_NIGHT:22.0},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW); reason,data=solve(c)
    sch=data["schedule"]; today=[s for s in sch if s["time"].startswith("2026-01-15")]
    print(pres,"away",data["away_active"],"room_today",round(sum(s["room_temp"] for s in today)/len(today),3))
    # restart: a fresh coordinator over the same entry and hass
    c2=coordinator(hass,entry,NOW); reason,data2=solve(c2)
    sch=data2["schedule"]; today=[s for s in sch if s["time"].startswith("2026-01-15")]
    print(" restart away",data2["away_active"],"room_today",round(sum(s["room_temp"] for s in today)/len(today),3))
