import sys,os; sys.path.insert(0,'dev/audit/rounds/r12pre/D17-k1/C')
from rig import *
def run(now, cal_on, opts, label):
    freeze(now)
    d0=now.replace(hour=0)
    cal=FakeState("on" if cal_on else "off", attributes={"start_time":d0.strftime("%Y-%m-%d 00:00:00"),"end_time":(d0+timedelta(days=3)).strftime("%Y-%m-%d 00:00:00")})
    hass=new_hass({"calendar.hol":cal})
    entry=new_entry(hass)
    save(hass,entry,"away",{const.CONF_HOLIDAY_CALENDAR_ENTITY:"calendar.hol"},after_save=const.AFTER_SAVE_CLOSE)
    r=save(hass,entry,"comfort",opts,after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,now); reason,data=solve(c)
    sch=data["schedule"]; today=[s for s in sch if datetime.fromisoformat(s["time"]).date()==now.date()]
    opt=LAST["optimizer"].config
    ts=[datetime.fromisoformat(s["time"]) for s in today]
    comf=[opt.get_comfort_temp(t.hour+t.minute/60,t) for t in ts]
    lo=[opt.get_temp_bounds(t.hour+t.minute/60,t)[0] for t in ts]
    print(label, r.get("errors"), {k:v for k,v in entry.options.items() if 'comfort' in k}, "room",round(sum(s["room_temp"] for s in today)/len(today),3),"comf",round(sum(comf)/len(comf),2),"lo",round(sum(lo)/len(lo),2),"min/max",opt.min_temp,opt.max_temp)
X={const.CONF_HOLIDAY_COMFORT_DAY:23.0,const.CONF_HOLIDAY_COMFORT_NIGHT:22.0}
W={const.CONF_COMFORT_TEMP_DAY_WEEKEND:23.0,const.CONF_COMFORT_TEMP_NIGHT_WEEKEND:22.0}
run(datetime(2026,1,17,6,0,tzinfo=timezone.utc),True,X,"sat holiday 23/22")
run(datetime(2026,1,17,6,0,tzinfo=timezone.utc),False,W,"sat weekend 23/22")
run(datetime(2026,1,15,6,0,tzinfo=timezone.utc),True,X,"thu holiday 23/22")
run(datetime(2026,1,15,6,0,tzinfo=timezone.utc),False,X,"thu nohol")
