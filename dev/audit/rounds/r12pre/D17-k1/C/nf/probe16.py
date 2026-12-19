import sys,os,itertools,json; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
TZ=dt_util.DEFAULT_TIME_ZONE
ids=itertools.count()
def run(ret_h, label, eid="calendar.away", via="attr", indoor="16.0"):
    freeze(NOW)
    ret=(NOW+timedelta(hours=ret_h)).astimezone(TZ)
    attrs={"start_time":(NOW-timedelta(days=2)).astimezone(TZ).strftime("%Y-%m-%d %H:%M:%S"),"end_time":ret.strftime("%Y-%m-%d %H:%M:%S")} if via=="attr" else {}
    hass=new_hass({eid:FakeState("on" if eid.startswith("calendar") else "not_home",attributes=attrs)})
    hass.states.set("sensor.indoor",FakeState(indoor))
    entry=new_entry(hass,entry_id=f"rt{next(ids)}")
    save(hass,entry,"away",{const.CONF_AWAY_PRESENCE_ENTITY:eid,const.CONF_AWAY_TEMPERATURE:14.0},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    if via=="override": asyncio.run(c.async_set_away(None, return_time=(NOW+timedelta(hours=ret_h)).isoformat(), refresh=False))
    c._update_current_state
    r,d=solve(c)
    sch=d["schedule"]
    at=[s for s in sch if datetime.fromisoformat(s["time"])>=NOW+timedelta(hours=ret_h)][:1]
    print(label, "sched_h", len(sch)/4, [round(s["room_temp"],1) for s in sch][::8], "away",d["away_active"],"ret",d.get("away_return_time"),"rec",d.get("away_recovery_active"),d.get("away_recovery_hours"),"room@ret", at[0]["room_temp"] if at else None, "min", round(min(s["room_temp"] for s in sch),2), "comfort", d.get("comfort_temp_day"))
for h in (4,8,12,20): run(h,f"cal end +{h}h")
run(20,"indoor 21 +20h",indoor="21.0")
