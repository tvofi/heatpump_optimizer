import sys,os,itertools,json,time; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,5,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(cal_on,label,day=15):
    now=NOW.replace(day=day); freeze(now)
    hass=new_hass({"calendar.hol":FakeState("on" if cal_on else "off",attributes={"start_time":f"2026-01-{day} 00:00:00","end_time":f"2026-01-{day+1} 00:00:00"}),"sensor.tank":FakeState("50",attributes={"unit_of_measurement":"°C"})})
    entry=new_entry(hass,data={const.CONF_DHW_TANK_VOLUME:180.0,const.CONF_DHW_TEMP_ENTITY:"sensor.tank"},entry_id=f"hw{next(ids)}")
    save(hass,entry,"away",{const.CONF_HOLIDAY_CALENDAR_ENTITY:"calendar.hol"},after_save=const.AFTER_SAVE_CLOSE)
    r=save(hass,entry,"hot_water",{const.CONF_DHW_WINDOWS:"06:00-08:00",const.CONF_HOLIDAY_DHW_WINDOWS:"10:00-12:00"},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,now)
    with mock.patch.object(cmod,"_await_optimize",_inline):
        d=asyncio.run(c._async_update_data())
    print(label, r.get("errors"), {k:v for k,v in entry.options.items() if 'window' in k}, "next_window_h",d.get("dhw_next_window_in_hours"), "windows", str(d.get("dhw_windows"))[:200])
run(False,"weekday")
run(True,"holiday")
