"""M46: comfort/boost rows and pump_arbiter writes, with apply_fixed_pin and with it taken out. Run from the m17 tree root."""
import sys, asyncio
from dataclasses import replace
from datetime import timedelta
sys.path[:0] = ["tests", "tests/hastub", "custom_components", "."]
from harness import FakeState
import manual_plan as T
from heatpump_optimizer import pump_arbiter as PA, coordinator as C, manual_plan as MP
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.const import MODE_COMFORT, MODE_BOOST
from homeassistant.util import dt as dt_util
now = dt_util.now()
expires = now + timedelta(hours=20)
on_now = [{"start": now.isoformat(), "end": (now + timedelta(hours=1)).isoformat()}]
CASES = [("no pin (null)", None), ("space pin on", dict(space_slots=on_now)), ("space pin off, tank warm", dict(space_slots=[])),
         ("space+dhw off, tank warm", dict(space_slots=[], dhw_slots=[])), ("dhw pin off", dict(dhw_slots=[])),
         ("space+dhw off, tank 38<42", dict(space_slots=[], dhw_slots=[], _dhw=38.0)), ("space off, room 18<19", dict(space_slots=[], _room=18.0))]
IDS = __import__("itertools").count()
real = C.apply_fixed_pin
def run(mode, pin, item):
    C.apply_fixed_pin = real if item else (lambda row, *a: row)
    pin = dict(pin or {}); dhw = pin.pop("_dhw", 50.0); room = pin.pop("_room", 21.0)
    T._reset_store_disk(); c = T._mk_coordinator(); c.entry.entry_id = f"m46_{next(IDS)}"; c._mode = mode
    c._opt_config.min_temp = 19.0
    c._thermal_params = replace(c._thermal_params, dhw_enabled=True, dhw_min_temp=42.0)
    c._current_state = replace(c._current_state, room_temperature=room, dhw_temperature=dhw, outdoor_temperature=0.0)
    c._manual_override = MP.build_override(space_slots=pin.get("space_slots"), dhw_slots=pin.get("dhw_slots"), expires_at=expires, now=now) if pin else None
    c._config = EntryConfig.from_mapping({"pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
        "dhw_setpoint_entity": "number.dhw_set", "space_setpoint_entity": "number.water_set", "space_setpoint_unit": "flow",
        "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0})
    s = c.hass.states._states
    s["select.pump_mode"] = FakeState("Heating + DHW", attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]})
    s["number.dhw_set"] = FakeState("53", attributes={"min": 40, "max": 63})
    s["number.water_set"] = FakeState("45", attributes={"min": 25, "max": 63})
    a = c._current_action = c._fixed_mode_action()
    duty = PA._planned_duty(c, c.arbiter_inputs(), now)
    asyncio.run(PA.apply(c, now))
    w = {d["entity_id"].split(".")[1]: d.get("option", d.get("value")) for _d, _s, d in c.hass.services.calls}
    return (f"on={a['heat_pump_on']!s:5} mode={a['mode']:9} kW={a['power']:.2f} disp={a['displace_value']:.1f} dhw_kW={a.get('dhw_power',0):.1f} "
            f"duty={duty!s:5} writes={w}")
for mode in (MODE_COMFORT, MODE_BOOST):
    for name, pin in CASES:
        w, wo = run(mode, pin, True), run(mode, pin, False)
        print(f"{mode} | {name} | {'SAME' if w == wo else 'DIFF'}\n  with    {w}\n  without {wo}")
