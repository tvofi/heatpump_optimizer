"""Reviewer's own D12 probe for PR 4281 (reviewer-built, not the finder's): rows the body does not test."""
import sys
from datetime import timedelta
from types import SimpleNamespace
from harness import FakeHass, FakeState, FakeEntry
from homeassistant.util import dt as dtu
from heatpump_optimizer import pump_arbiter as pa

def row(duty_state, dhw_enabled, *, mode_entity=True, sel_state="Heating + DHW", options=("Heating", "DHW", "Heating + DHW"),
        flow_unit=False, served="space", disinfecting=False):
    now = dtu.utcnow()
    params = SimpleNamespace(dhw_setpoint=48.0, dhw_max_temp=60.0, dhw_cycle_temp=None, min_electrical_power=1.0,
                             max_electrical_power=5.0, dhw_enabled=dhw_enabled)
    states = {"number.dhw": FakeState("50", attributes={"min": 20, "max": 60, "step": 1}),
              "sensor.op": FakeState(duty_state, last_updated=now - timedelta(minutes=2), last_reported=now)}
    config = {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.dhw", "heat_pump_duty_entity": "sensor.op"}
    if mode_entity:
        states["select.pump_mode"] = FakeState(sel_state, attributes={"options": list(options)})
        config["heat_pump_mode_entity"] = "select.pump_mode"
    if flow_unit:
        states["number.flow"] = FakeState("35", attributes={"min": 20, "max": 55, "step": 1})
        config.update(space_setpoint_entity="number.flow", space_setpoint_unit="flow")
    hass = FakeHass(states)
    class C: pass
    c = C(); c.hass = hass; c.entry = FakeEntry(entry_id=f"p{id(c)}")
    inp = pa.ArbiterInputs(hass=hass, config=config, mode="auto", plan=None, plan_stale=False, entry_released=False,
        state=SimpleNamespace(outdoor_temperature=2.0, room_temperature=20.0, dhw_temperature=45.0),
        thermal=SimpleNamespace(params=params), params=params, action={"heat_pump_on": True},
        measured_power_kw=None, disinfecting=disinfecting, defrosting=None)
    cmd = pa.desired(c, inp, served, now)
    return (cmd.mode, cmd.dhw_setpoint, cmd.space_setpoint)

cases = {
  "no mode entity: own charge": row("hot_water", False, mode_entity=False),
  "no mode entity: disinfection": row("heating", False, mode_entity=False, disinfecting=True),
  "no mode entity: base (role heating)": row("heating", False, mode_entity=False),
  "flow unit: own charge": row("hot_water", False, flow_unit=True),
  "flow unit: disinfection": row("heating", False, flow_unit=True, disinfecting=True),
  "flow unit: base": row("heating", False, flow_unit=True),
  "cooling select: own charge": row("hot_water", False, sel_state="Cooling", options=("Heating", "Cooling", "DHW", "Heating + DHW")),
  "cooling select: base": row("heating", False, sel_state="Cooling", options=("Heating", "Cooling", "DHW", "Heating + DHW")),
}
for k, v in cases.items():
    print(f"{k}: {v}")
ok = (cases["no mode entity: own charge"] == cases["no mode entity: disinfection"] != cases["no mode entity: base (role heating)"]
      and cases["flow unit: own charge"][:2] == cases["flow unit: disinfection"][:2]
      and cases["cooling select: own charge"] == cases["cooling select: base"] == (None, None, None))
print("D12-PROBE", "PASS" if ok else "FAIL")
