import sys,os,itertools,json; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(pres, dmin, label, tank="35"):
    freeze(NOW)
    hass=new_hass({"person.me":FakeState(pres),"sensor.tank":FakeState(tank,attributes={"unit_of_measurement":"°C"})})
    entry=new_entry(hass,data={const.CONF_DHW_TANK_VOLUME:180.0,const.CONF_DHW_TEMP_ENTITY:"sensor.tank"},entry_id=f"dh{next(ids)}")
    r=save(hass,entry,"away",{const.CONF_AWAY_PRESENCE_ENTITY:"person.me",const.CONF_AWAY_DHW_MIN_TEMP:dmin},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    with mock.patch.object(cmod,"_await_optimize",_inline):
        d=asyncio.run(c._async_update_data())
    dp=d.get("dhw_plan")
    print(label, r.get("errors"), "away",d["away_active"],"dhw_energy",d.get("dhw_energy_kwh"),"dhw_min",d.get("dhw_min_temperature"),d.get("away_dhw_min_temperature"),"setpoint",d.get("dhw_setpoint"), "heat_now", d.get("dhw_heating_active"), (str(dp)[:300] if dp else None))
run("home",20.0,"home")
run("not_home",20.0,"away min20")
run("not_home",40.0,"away min40")
run("not_home",10.0,"away min10")
