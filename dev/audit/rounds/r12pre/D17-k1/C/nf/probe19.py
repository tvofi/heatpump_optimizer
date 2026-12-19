import sys,os,itertools,json,time; sys.path.insert(0,"dev/audit/rounds/r12pre/D17-k1/C")
from rig import *
from harness import minutes_ago
NOW=datetime(2026,1,15,6,0,tzinfo=timezone.utc)
ids=itertools.count()
def run(states, rooms, label):
    freeze(NOW)
    hass=new_hass(states)
    entry=new_entry(hass,entry_id=f"ro{next(ids)}")
    r=save(hass,entry,"rooms",{const.CONF_ROOM_TEMPERATURE_ENTITIES:rooms},after_save=const.AFTER_SAVE_CLOSE)
    c=coordinator(hass,entry,NOW); asyncio.run(c._update_current_state()); d=c._build_data_dict()
    ro=d.get("rooms") or {}
    print(label, r.get("type"), r.get("errors"), {k:ro.get(k) for k in ("configured_count","valid_count","average","spread","dropped")})
S=lambda v,**a: FakeState(v,attributes={"unit_of_measurement":"°C","device_class":"temperature",**a})
run({"sensor.a":S("20.0"),"sensor.b":S("22.0")},["sensor.a","sensor.b"],"two sensors")
run({"sensor.a":S("20.0"),"sensor.b":FakeState("unavailable")},["sensor.a","sensor.b"],"unavailable")
run({"sensor.a":S("20.0"),"sensor.b":S("85.0")},["sensor.a","sensor.b"],"out of range")
run({"sensor.a":S("20.0"),"sensor.b":FakeState("22.0",attributes={"unit_of_measurement":"°C"},last_updated=NOW-timedelta(hours=30)) },["sensor.a","sensor.b"],"stale 30h")
run({"sensor.a":S("20.0"),"sensor.f":FakeState("71.6",attributes={"unit_of_measurement":"°F","device_class":"temperature"})},["sensor.a","sensor.f"],"fahrenheit")
run({"climate.a":FakeState("heat",attributes={"current_temperature":19.0,"temperature":21}),"climate.b":FakeState("off",attributes={"current_temperature":23.0})},["climate.a","climate.b"],"climates")
many={f"sensor.r{i}":S(str(18+i%5)) for i in range(33)}
run(many,list(many),"33 rooms")
