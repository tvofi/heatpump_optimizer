#!/usr/bin/env python3
"""D12-p2 cooling axis: the space circulation pump is switched off while the heat pump cools.

Metric (one line): off_writes = homeassistant.turn_off calls on the configured space circulation pump
that one real coordinator input cycle + HeatPumpOptimizerCoordinator._async_drive_pumps makes, per arm.
Count key: the service calls production sends (FakeHass.services.calls), never the config.
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_drive_pumps ->
pump_schedule:space_pump_should_run -> circulation:command.
Arms (summer: outdoor 24 C, indoor 24.5 C, no plan heat):
  cool          mode select reads "Cooling", cooling circuit (no_cooling_circuit False, the default) -> the defect
  heat          mode select reads "Heating" (null control: trimming an idle heating loop in summer is the feature)
  cool_nocirc   mode "Cooling" on an install declared no_cooling_circuit (supply_hold returns it to heating)
Perturbation: mode "Cooling" -> "Heating" must not change the count if cooling were honoured; a fix that
reads the pump mode moves `cool` to 0 and leaves `heat` at 1.
Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/cooling_space_pump.py"""
import asyncio, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
import harness  # noqa
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const as C
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

def arm(mode_state, no_circ):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("24.5", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("24.0", unit="°C"))
    hass.states.set("switch.space_pump", FakeState("on"))
    hass.states.set("select.hp_mode", FakeState(mode_state, attributes={"options": ["Heating", "Cooling", "Hot water", "Off"]}))
    cfg = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           C.CONF_SPACE_PUMP_ENTITY: "switch.space_pump", C.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
           C.CONF_NO_COOLING_CIRCUIT: no_circ}
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    from types import SimpleNamespace
    from homeassistant.util import dt as dt_util
    from datetime import timedelta
    now = dt_util.now()
    # an idle plan: 8 steps of zero space and DHW power starting at this step (the summer plan)
    coord._optimization_result = SimpleNamespace(
        power_schedule=[0.0] * 8, dhw_power_schedule=[0.0] * 8,
        timestamps=[now + timedelta(minutes=15 * i) for i in range(8)])
    coord._plan_is_stale = lambda *a, **k: False  # a fresh plan; staleness is not the axis
    async def run():
        await coord._update_current_state()
        await coord._async_drive_pumps()
    asyncio.run(run())
    offs = [c for c in hass.services.calls if c[1] == "turn_off" and (c[2] or {}).get("entity_id") == "switch.space_pump"]
    return len(offs)

res = {"cool": arm("Cooling", False), "heat": arm("Heating", False), "cool_nocirc": arm("Cooling", True)}
for k, v in res.items():
    print(f"RESULT off_writes[{k}]={v} count")
