"""V2 for D1-k2-15: an external-heat-reader slot 'unavailable' at a cycle, then returning.
Metric per slot: (a) production InputHealthBinarySensor.is_on and whether its problem_inputs/problems/stale_inputs
name the entity; (b) background refresh tasks the coordinator's entry creates when every listener hass recorded
for that entity fires with the returned state (real subscription path, not _on_event called by hand).
Control: CONF_SOLAR_RADIATION_ENTITY (main reader).
"""
import os, sys, asyncio
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
sys.path.insert(0,"tests")
from types import SimpleNamespace
from datetime import datetime, timezone
from harness import FakeEntry, FakeHass, FakeState, FakeCoordinator
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as C, binary_sensor
from heatpump_optimizer import coordinator as cmod
T0 = datetime(2026,12,3,4,0,tzinfo=timezone.utc)
CASES=[("solar(control)",{C.CONF_SOLAR_RADIATION_ENTITY:"sensor.x"},"300","W/m²"),
 ("room_a_surface",{C.CONF_ROOM_SOURCE_A_KIND:"stove",C.CONF_ROOM_SOURCE_A_SURFACE_ENTITY:"sensor.x"},"35","°C"),
 ("room_b_power",{C.CONF_ROOM_SOURCE_B_KIND:"electric-panel",C.CONF_ROOM_SOURCE_B_POWER_ENTITY:"sensor.x"},"0","W"),
 ("valve_outlet",{C.CONF_VALVE_OUTLET_TEMP_ENTITY:"sensor.x"},"45","°C"),
 ("wood_bottom",{C.CONF_WOOD_TANK_BOTTOM_ENTITY:"sensor.x"},"30","°C")]
def run(extra,val,unit):
    dt_util.freeze(T0); hass=FakeHass()
    hass.states.set("sensor.indoor",FakeState("21.0",last_updated=T0)); hass.states.set("sensor.outdoor",FakeState("-5.0",last_updated=T0))
    hass.states.set("sensor.x",FakeState("unavailable",last_updated=T0))
    cfg={C.CONF_INDOOR_TEMP_ENTITY:"sensor.indoor",C.CONF_OUTDOOR_TEMP_ENTITY:"sensor.outdoor",**extra}
    entry=FakeEntry(data=cfg); coord=cmod.HeatPumpOptimizerCoordinator(hass,entry)
    asyncio.run(coord._update_current_state())
    d=coord._build_data_dict()
    bs=binary_sensor.InputHealthBinarySensor(FakeCoordinator(d),entry)
    attrs=bs.extra_state_attributes
    named="sensor.x" in repr((attrs.get("problem_inputs"),attrs.get("problems"),attrs.get("stale_inputs")))
    before=len(getattr(entry,"background_tasks",[]))
    back=FakeState(val,last_updated=T0,unit=unit); hass.states.set("sensor.x",back)
    fired=0
    for ids,action in list(getattr(hass,"state_listeners",[])):
        ids=[ids] if isinstance(ids,str) else list(ids)
        if "sensor.x" in ids:
            action(SimpleNamespace(data={"entity_id":"sensor.x","old_state":None,"new_state":back})); fired+=1
    req=len(getattr(entry,"background_tasks",[]))-before
    dt_util.freeze(None)
    return bool(bs.is_on), named, fired, req
for name,extra,val,unit in CASES:
    on,named,fired,req=run(extra,val,unit)
    print(f"V2 slot={name} input_problem_on={on} entity_named={named} listeners_on_entity={fired} refresh_tasks_on_return={req}")
