import sys,os,itertools,json,time; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from rig import _inline
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(pres,label,due=True):
    freeze(NOW)
    hass=new_hass({"person.me":FakeState(pres),"sensor.tank":FakeState("40",attributes={"unit_of_measurement":"°C"})})
    entry=new_entry(hass,data={const.CONF_DHW_TANK_VOLUME:180.0,const.CONF_DHW_TEMP_ENTITY:"sensor.tank"},entry_id=f"lg{next(ids)}")
    save(hass,entry,"away",{const.CONF_AWAY_PRESENCE_ENTITY:"person.me",const.CONF_AWAY_DHW_MIN_TEMP:20.0},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    c._legionella.last_cycle=NOW-timedelta(days=7 if due else 2,hours=1)
    with mock.patch.object(cmod,"_await_optimize",_inline):
        d=asyncio.run(c._async_update_data())
    fc=(d.get("dhw_plan") or {}).get("forecast") or []
    print(label,"away",d["away_active"],"leg_enabled",d.get("dhw_legionella_enabled"),"due_in",d.get("dhw_legionella_due_in_hours"),"active",d.get("dhw_legionella_cycle_active"),"max planned dhw temp",max((f.get("dhw_temp") or 0) for f in fc) if fc else None, "kWh", round(sum((f.get("dhw_power") or 0) for f in fc)*0.25,2))
run("home","home due"); run("not_home","away due"); run("not_home","away notdue",due=False)
def detail(pres,due,tank="40"):
    freeze(NOW)
    hass=new_hass({"person.me":FakeState(pres),"sensor.tank":FakeState(tank,attributes={"unit_of_measurement":"°C"})})
    entry=new_entry(hass,data={const.CONF_DHW_TANK_VOLUME:180.0,const.CONF_DHW_TEMP_ENTITY:"sensor.tank"},entry_id=f"lg{next(ids)}")
    save(hass,entry,"away",{const.CONF_AWAY_PRESENCE_ENTITY:"person.me",const.CONF_AWAY_DHW_MIN_TEMP:20.0},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW)
    c._legionella.last_cycle=NOW-timedelta(days=7 if due else 2,hours=1)
    with mock.patch.object(cmod,"_await_optimize",_inline):
        d=asyncio.run(c._async_update_data())
    fc=(d.get("dhw_plan") or {}).get("forecast") or []
    print(pres, "tank",tank, [(f["t"][11:16],f["dhw_power"],round(f["dhw_temp"],1),f["reason"]) for f in fc if f.get("dhw_power")][:12], "n",len(fc))
detail("not_home",False); detail("not_home",False,tank="25"); detail("home",False)
