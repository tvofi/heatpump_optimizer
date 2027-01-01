"""D17-s1 e_writes: options whose documented effect is a write: what is written, option on and off.

METRIC: per arm, the service calls to the option's entity over 6 half-hour cycles (an idle, a running and a
hot-water step), listed as service:value.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/e_writes.py
NULL CONTROL: the same house with the option at its other value. PERTURBATION: --blind drops the option: writes fall to 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio
from datetime import timedelta
from concurrent.futures import ProcessPoolExecutor
from ctx import CTX

def arm(name, step, field, value, cn, opts2=None, st2=None, cycles=6, extra=None, now=rig.NOW, prep=None, blind=False):
    c = CTX[cn]; opts = {**c.get("options", {}), **(opts2 or {})}; st = {**c.get("states", {}), **(st2 or {})}
    try:
        rig.FLOW_STATES = st
        res, e = asyncio.run(rig.save_option(step, field, value, rig.BASE_DATA, opts, extra=extra))
        if res.get("errors"): return name, "REFUSED", repr(res["errors"]), []
        if "--blind" in sys.argv: e.options = {k: v for k, v in e.options.items() if k != field}
        from homeassistant.helpers import storage; storage._reset_store_disk()
        h, co = rig.build_coord(e, st, now=now); log = []
        if prep: __import__("d_oracle").PREP[prep](co)
        for i in range(cycles):
            t = now + timedelta(minutes=30 * i); rig.dt_util.freeze(t)
            for k, v in {**rig.BASE_STATES, **st}.items():
                if k.split(".")[0] == "sensor": h.states.set(k, rig.as_state(k, v, t))
            n = len(h.services.calls); d = rig.run_cycles(co, 1)
            for x in h.services.calls[n:]:
                log.append((i, x)); 
                try:
                    dom, svc, data = x[0], x[1], x[2]
                    eid = data.get("entity_id"); eid = eid[0] if isinstance(eid, list) else eid
                    if svc in ("turn_on", "turn_off"): h.states.set(eid, rig.as_state(eid, svc[5:], t))
                    elif svc == "set_value": h.states.set(eid, rig.as_state(eid, data["value"], t))
                    elif svc == "select_option": h.states.set(eid, rig.as_state(eid, data["option"], t))
                except Exception: pass
        short = [f"{i}:{x[2].get('entity_id') or x[2].get('topic')}={x[1]}:{x[2].get('value', x[2].get('option', x[2].get('payload', x[2].get('temperature', ''))))}" for i, x in log]
        return name, len(log), "", short
    except Exception as x:
        import traceback
        return name, "RAISED", f"{type(x).__name__}: {x}"[:200] + traceback.format_exc()[-300:], []

DS = {"options": {}}
A = [
    ("duty_control", "entities_pump", "pump_duty_mode", "control", "duty"),
    ("duty_observe", "entities_pump", "pump_duty_mode", "observe", "duty"),
    ("duty_off", "entities_pump", "pump_duty_mode", "off", "duty"),
    ("unit_return", "entities", "space_setpoint_unit", "return", "duty"),
    ("flow_heat_40", "entities", "flow_heat_c", 40, "duty", {"space_setpoint_power_feedback": False}),
    ("flow_heat_55", "entities", "flow_heat_c", 55, "duty", {"space_setpoint_power_feedback": False}),
    ("lift_1", "entities", "flow_min_lift_k", 1, "duty", {"space_setpoint_power_feedback": False}),
    ("high_limit_36", "entities", "space_setpoint_high_limit_c", 36, "duty"),
    ("no_feedback", "entities", "space_setpoint_power_feedback", False, "duty"),
    ("frost_on", "entities", "frost_hold", True, "meter", {"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": "on"}, 12),
    ("frost_off", "entities", "frost_hold", False, "meter", {"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": "on"}, 12),
    ("frost_below_-10", "entities", "frost_hold_below_c", -10, "meter", {"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": "on"}, 12),
    ("nocool_on", "entities_pump", "no_cooling_circuit", True, "meter", {"heat_pump_mode_entity": "select.mode"}, {"select.mode": "Cooling"}),
    ("nocool_off", "entities_pump", "no_cooling_circuit", False, "meter", {"heat_pump_mode_entity": "select.mode"}, {"select.mode": "Cooling"}),
    ("faulthold_on", "entities_pump", "fault_hold", True, "duty", {"heat_pump_fault_entity": "binary_sensor.f"}, {"binary_sensor.f": "on"}),
    ("faulthold_off", "entities_pump", "fault_hold", False, "duty", {"heat_pump_fault_entity": "binary_sensor.f"}, {"binary_sensor.f": "on"}),
    ("curve_entity", "heat_curve", "heat_curve_displace_entity", "number.curve", "curve"),
    ("curve_band_1", "heat_curve", "heat_curve_offset_band_k", 1, "curve"),
    ("curve_pers", "heat_curve", "heat_curve_persistent_writes_per_day", 6, "curve_p"),
    ("curve_pers_1", "heat_curve", "heat_curve_persistent_writes_per_day", 1, "curve_p"),
    ("curve_pers_dwell", "heat_curve", "heat_curve_persistent_min_dwell_minutes", 240, "curve_p"),
    ("curve_pers_band", "heat_curve", "heat_curve_persistent_band_k", 1, "curve_p"),
    ("mqtt_topic", "heat_curve", "ecl110_displace_set_topic", "ecl/set", "mqtt"),
    ("mqtt_qos1_retain", "heat_curve", "ecl110_mqtt_qos", 1, "mqtt", None, None, 2, {"ecl110_mqtt_retain": True}),
    ("vvc", "hot_water_pumps", "vvc_pump_entity", "switch.vvc", "vvc"),
    ("vvc_lead", "hot_water_pumps", "vvc_lead_minutes", 120, "vvc"),
    ("disinf_control", "hot_water_tank", "dhw_disinfection_mode", "control", "meter", {"dhw_disinfection_switch_entity": "switch.dis"}, {"switch.dis": "off"}),
    ("valve_write_indoor", "building", "mixing_valve_write_entity", "number.valve", "valve", {"mixing_valve_mode": "actuated", "mixing_valve_write_entity": "number.valve"}, {"number.valve": "20"}),
    ("circ_pump", "building", "space_circulation_pump_entity", "switch.circ", "valve", None, {"switch.circ": "on"}, 12),
    ("freq_control", "entities_metering", "freq_control_mode", "control", "freq"),
    ("freq_observe", "entities_metering", "freq_control_mode", "observe", "freq"),
]

from datetime import datetime, timezone
import d_oracle as o
SW = {"heat_pump_switch_entity": "switch.hp"}; WARM = {"switch.hp": "on", "sensor.indoor": "23.5", "sensor.dhw": "60"}
T14 = datetime(2026, 1, 15, 14, 30, tzinfo=timezone.utc)
A = [a for a in A if not a[0].startswith(("frost", "disinf", "valve", "circ", "lift", "vvc"))] + [
    *((f"frost_{k}", "entities", f, v, "meter", SW, {**WARM, "sensor.outdoor": od}) for k, f, v, od in (
        ("on_cold", "frost_hold", True, "-3"), ("off_cold", "frost_hold", False, "-3"), ("on_mild", "frost_hold", True, "8"),
        ("below-10_cold", "frost_hold_below_c", -10, "-3"))),
    *((f"lift_{v}", "entities", "flow_min_lift_k", v, "duty", {"space_setpoint_power_feedback": False, **{k: w for k, w in CTX["tariff"]["options"].items() if "peak" in k}},
       {"sensor.dhw": "54"}, 6, None, rig.NOW, "tariffp") for v in (1, 5)),
    *((f"vvc_lead_{v}", "hot_water_pumps", "vvc_lead_minutes", v, "vvc", None, None, 6, None, T14) for v in (0, 90)),
    *((f"disinf_{v}", "hot_water_tank", "dhw_disinfection_mode", v, "meter", {"dhw_disinfection_switch_entity": "switch.dis"}, {"switch.dis": "off"}, 12, None, rig.NOW, "leg") for v in ("control", "observe")),
    *((f"valve_{v}", "building", "mixing_valve_mode", v, "valve", {"mixing_valve_write_entity": "number.valve"}, {"number.valve": "20.5"}, 2) for v in ("smart_write", "manual")),
    ("valve_kind_flow", "building", "mixing_valve_write_target_kind", "flow", "valve", {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "two_zone_mode": "on", "lower_floor_temp_entity": "sensor.low"}, {"number.valve": "20.5", "sensor.low": "20"}, 2),
    ("circ_pump_idle_warm", "building", "space_circulation_pump_entity", "switch.circ", "meter", None, {"switch.circ": "on", "sensor.indoor": "23.5", "sensor.outdoor": "8"}),
    ("circ_pump_cold_house", "building", "space_circulation_pump_entity", "switch.circ", "meter", None, {"switch.circ": "off", "sensor.indoor": "18.5", "sensor.outdoor": "8"}),
]
if __name__ == "__main__":
    import re
    if "--only" in sys.argv: A = [a for a in A if re.search(sys.argv[sys.argv.index("--only") + 1], a[0])]
    with ProcessPoolExecutor(4) as ex: fs = [ex.submit(arm, *a) for a in A]; rs = [f.result() for f in fs]
    for n, k, err, short in rs:
        print(n, k, err, short[:14]); print(f"RESULT writes_{n}={k} count")
    print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
