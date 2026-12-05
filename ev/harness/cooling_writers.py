#!/usr/bin/env python3
"""D12-p2 cooling axis beyond supply_hold: which actuator writers act while the pump's mode reads cooling.

Metric (one line): per writer surface, writes = service calls (MQTT publishes included) to that writer's
configured entity/topic in one real HeatPumpOptimizerCoordinator._async_update_data cycle, with the
pump's mode select reading "Cool" (cooling-circuit install, no_cooling_circuit False) against "Heating".
Count key: FakeHass.services.calls production made, never the config.
supply_hold.py:3-5 states the policy: while the mode reads cooling "every other writer keeps its hands off".
A writer with writes[cool] > 0 breaks it; writes[heat] > 0 is the null control (the writer is live).
Plant: dev/audit/rounds/round11/D12/s3/surfaces.py GEN_BASE + that file's surface cells, outdoor 24 C,
indoor 24.5 C, a Tuya-style mode select. Command (repo root):
  PYTHONPATH=tests/hastub python3 <dir>/cooling_writers.py
Perturbation: the select's state "Cool" <-> "Heating" (the axis); a fix gating the writer on
pump_arbiter.cooling_mode moves writes[cool] to 0 and leaves writes[heat]."""
import asyncio, importlib.util, logging, os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path[:0] = ["tests", "custom_components"]
spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
S = importlib.util.module_from_spec(spec); sys.argv_saved = sys.argv; spec.loader.exec_module(S)
from harness import FakeState
from heatpump_optimizer import const as c
logging.disable(logging.CRITICAL)
WRITERS = {
    "space_circulation_pump": "circulation:space_pump_switch",
    "heat_curve_number_offset": "heat_curve:number_offset",
    "heat_curve_ecl110_topic": "heat_curve:ecl110_set_topic",
    "mixing_valve_smart_write": "mixing_valve:smart_write_number",
    "frequency_control": "frequency:control_evidenced",
    "space_setpoint_number": "space_setpoint:number",
    "supply_switch": "switch:switch",
}
TUYA = ["Heating", "DHW", "Heating + DHW", "Cool", "Cool + DHW"]
def run(cell, mode):
    extra_cfg, extra_states, surface, _ = S.CELLS[cell]
    cfg = {**S.GEN_BASE, **extra_cfg, c.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
           c.CONF_PUMP_DUTY_MODE: extra_cfg.get(c.CONF_PUMP_DUTY_MODE, "control")}
    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in extra_states.items()},
              "sensor.outdoor": S.T(24.0), "sensor.indoor": S.T(24.5),
              "select.hp_mode": FakeState(mode, attributes={"options": TUYA})}
    hass, coord = S.build(cfg, states, entry_id=f"cw_{cell}_{mode}")
    if cell == "frequency:control_evidenced":
        coord._freq_map.buckets = {d: [0.04, 50] for d in range(10)}
        coord._freq_last_write = None
    asyncio.run(coord._async_update_data())
    asyncio.run(coord._async_update_data())  # a second cycle: transitions a first refresh skips
    target = surface[5:] if surface.startswith("mqtt:") else surface
    n = 0
    for dom, svc, p in hass.services.calls:
        p = p or {}
        if (dom == "mqtt" and p.get("topic") == target) or p.get("entity_id") == target:
            if dom == "select":
                continue
            n += 1
    return n
tot = 0
for w, cell in WRITERS.items():
    cool, heat = run(cell, "Cool"), run(cell, "Heating")
    tot += cool > 0
    print(f"CELL {w}\twrites[cool]={cool}\twrites[heat]={heat}")
print(f"RESULT writers_acting_in_cooling={tot} count")
