import sys,os; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
def run(pres_eid, pres_state, opts, dhw=True, attrs=None):
    freeze(NOW)
    st={}
    if pres_eid: st[pres_eid]=FakeState(pres_state, attributes=attrs or {})
    hass=new_hass(st)
    entry=new_entry(hass, data={const.CONF_DHW_TANK_VOLUME:180.0} if dhw else None)
    e={const.CONF_AWAY_PRESENCE_ENTITY:pres_eid} if pres_eid else {}
    e.update(opts)
    r=save(hass,entry,"away",e,after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    reason,data=solve(c)
    sch=data["schedule"]
    m=sum(s["room_temp"] for s in sch)/len(sch)
    print(pres_eid,pres_state,opts, r.get("errors"), "away",data["away_active"],data.get("away_source"),"tgt",data["away_target_temperature"],"dhwmin",data["away_dhw_min_temperature"],data.get("dhw_min_temperature"),"room",round(m,3), "minroom", round(min(s["room_temp"] for s in sch),2))
    return hass,entry,c,data
A={const.CONF_AWAY_TEMPERATURE:12.0,const.CONF_AWAY_DHW_MIN_TEMP:15.0}
run(None,None,A)
run("person.me","home",A)
run("person.me","not_home",A)
run("person.me","not_home",{const.CONF_AWAY_TEMPERATURE:16.0,const.CONF_AWAY_DHW_MIN_TEMP:30.0})
run("device_tracker.ph","not_home",A)
run("binary_sensor.occ","off",A)
run("binary_sensor.occ","on",A)
run("calendar.away","on",A, attrs={"end_time":"2026-01-20 00:00:00","start_time":"2026-01-14 00:00:00"})
run("input_boolean.hol","on",A)
run("person.me","Work",A)
