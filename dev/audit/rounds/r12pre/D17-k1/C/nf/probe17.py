import sys,os,itertools,json,time; sys.path.insert(0,'dev/audit/rounds/r12pre/D17-k1/C')
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
RET_H=float(sys.argv[1]) if len(sys.argv)>1 else 16
def loop(eid_on=True):
    freeze(NOW)
    ret=NOW+timedelta(hours=RET_H)
    hass=new_hass({"calendar.away":FakeState("on",attributes={"start_time":"2026-01-10 00:00:00","end_time":ret.strftime("%Y-%m-%d %H:%M:%S")})})
    hass.states.set("sensor.indoor",FakeState("16.0"))
    entry=new_entry(hass,entry_id=f"cl{int(time.time()*1000)%100000}")
    save(hass,entry,"away",{const.CONF_AWAY_PRESENCE_ENTITY:"calendar.away",const.CONF_AWAY_TEMPERATURE:16.0},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    c._prices=[{"total":round(0.6+0.5*(h%12)/12.0,4),"starts_at":(NOW+timedelta(hours=h-2)).isoformat(),"level":"NORMAL"} for h in range(80)]
    c._weather_forecast=[{"datetime":(NOW+timedelta(hours=h)).isoformat(),"temperature":-5.0,"wind_speed":3.0,"precipitation":0.0,"humidity":85.0} for h in range(80)]
    temp=16.0; log=[]
    n=int(RET_H*4)+1
    for i in range(n):
        t=NOW+timedelta(minutes=15*i); freeze(t)
        hass.states.set("sensor.indoor",FakeState(f"{temp:.3f}",last_updated=t) if 'last_updated' in FakeState.__init__.__code__.co_varnames else FakeState(f"{temp:.3f}"))
        r,d=solve(c)
        sch=d["schedule"]
        nxt=[s for s in sch if datetime.fromisoformat(s["time"])>=t+timedelta(minutes=15)]
        temp=nxt[0]["room_temp"] if nxt else temp
        if i%4==0: log.append((t.strftime("%H:%M"),round(temp,2),d["away_recovery_active"],round(d.get("away_recovery_hours") or 0,1)))
    print("RET_H",RET_H,"room_at_return",round(temp,2),"comfort",d.get("comfort_temp_day"), log)
loop()
