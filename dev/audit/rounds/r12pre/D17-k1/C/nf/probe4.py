import sys,os; sys.path.insert(0,'dev/audit/rounds/r12pre/D17-k1/C')
from rig import *
from zoneinfo import ZoneInfo
TZ=dt_util.DEFAULT_TIME_ZONE
def run(now, cal_on, opts):
    freeze(now)
    d0=now.replace(hour=0)
    cal=FakeState("on" if cal_on else "off", attributes={"start_time":d0.strftime("%Y-%m-%d 00:00:00"),"end_time":(d0+timedelta(days=1)).strftime("%Y-%m-%d 00:00:00"),"all_day":True,"message":"Holiday"})
    hass=new_hass({"calendar.hol":cal})
    entry=new_entry(hass)
    save(hass,entry,"away",{const.CONF_HOLIDAY_CALENDAR_ENTITY:"calendar.hol"},after_save=const.AFTER_SAVE_CLOSE)
    save(hass,entry,"comfort",opts,after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,now)
    reason,data=solve(c)
    sch=data["schedule"]
    loc=lambda s: datetime.fromisoformat(s["time"]).astimezone(TZ)
    day=[s for s in sch if loc(s).date()==now.date() and 7<=loc(s).hour<22]
    m=sum(s["room_temp"] for s in day)/max(1,len(day))
    opt=LAST["optimizer"].config
    # per-slot comfort the solve used, by local hour
    ts=LAST["optimizer"]
    print(now, "cal", cal_on, reason, "n",len(day),"room",round(m,3), "hol",sorted(opt.holiday_dates))
    return m
H={const.CONF_HOLIDAY_COMFORT_DAY:17.0,const.CONF_HOLIDAY_COMFORT_NIGHT:16.0}
z=TZ
run(datetime(2026,1,15,6,0,tzinfo=z),False,H)
run(datetime(2026,1,15,6,0,tzinfo=z),True,H)
W={const.CONF_COMFORT_TEMP_DAY_WEEKEND:23.0,const.CONF_COMFORT_TEMP_NIGHT_WEEKEND:22.0}
run(datetime(2026,1,17,6,0,tzinfo=z),False,W)
run(datetime(2026,1,17,6,0,tzinfo=z),False,{})
