"""probe.py <tree> <case ...>: opens the gate of a never-read setting on a curated house and says whether it is read, and what plan and writes follow."""
import json, os, sys, logging, warnings
tree = os.path.abspath(sys.argv[1]); os.chdir(tree); sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree]
import setup_outcomes as S
C, TM = S.C, S.TM
cur = {e["id"]: e for e in S.load_curated_fixtures(S.ROOT)["houses"]}
def base(i="nv_dhw_tank_winter", **k): return {**cur[i]["config"], **k}
SP = dict(pump_duty_mode="control", space_setpoint_entity="number.sp", space_setpoint_unit="flow")
LIM = dict(space_setpoint_low_limit_entity="sensor.lo", space_setpoint_high_limit_entity="sensor.hi")
NUM = {"space_setpoint_entity": "35.0"}
VALVE = "stv_store_dhw_tank"
FAN = [{"kind": "fan_convectors"}]
CASES = {
 "fan_house": (base(zone_emitters={"house": FAN}, lower_fan_entity="binary_sensor.lf"), {"lower_fan_entity": "off"}, ["lower_fan_entity"]),
 "fan_upper": (base("vuds_two_zone_dhw_tank", zone_emitters={"upper": FAN, "lower": FAN}, upper_fan_entity="binary_sensor.uf", lower_fan_entity="binary_sensor.lf"), {"upper_fan_entity": "off", "lower_fan_entity": "on"}, ["upper_fan_entity", "lower_fan_entity"]),
 "unit_control": (base(**SP), NUM, ["space_setpoint_unit"]),
 "unit_observe": (base(**{**SP, "pump_duty_mode": "observe"}), NUM, ["space_setpoint_unit"]),
 "limits_off_state": (base(**SP, **LIM), {}, list(LIM)),
 "limits_number_state": (base(**SP, **LIM), {**NUM, "space_setpoint_low_limit_entity": "25", "space_setpoint_high_limit_entity": "30"}, list(LIM)),
 "limits_wide": (base(**SP, **LIM), {**NUM, "space_setpoint_low_limit_entity": "20", "space_setpoint_high_limit_entity": "60"}, list(LIM)),
 "valve_write": (base(VALVE, mixing_valve_mode="smart_write", mixing_valve_write_entity="number.valve", mixing_valve_write_target_kind="indoor", pump_duty_mode="control"), {"mixing_valve_write_entity": "21"}, ["mixing_valve_write_entity", "mixing_valve_write_target_kind"]),
 "valve_read": (base(VALVE, mixing_valve_mode="smart_read", mixing_valve_write_entity="number.valve", mixing_valve_write_target_kind="indoor", pump_duty_mode="control"), {"mixing_valve_write_entity": "21"}, ["mixing_valve_write_entity", "mixing_valve_write_target_kind"]),
 "scenario_ext": (base(scenario_entity="sensor.sc", scenario_source="external_integration", scenario_savings_enabled=True), {"scenario_entity": "1.0"}, ["scenario_entity"]),
 "scenario_none": (base(scenario_entity="sensor.sc"), {"scenario_entity": "1.0"}, ["scenario_entity"]),
 "hybrid": (base("stv_store_hybrid_dhw_tank", hybrid_source_cost_entity="sensor.hc", hybrid_source_availability_entity="binary_sensor.ha"), {}, ["hybrid_source_cost_entity", "hybrid_source_availability_entity"]),
 "room_a_flag": (base("nv_room_source_a_masonry", room_source_a_flag_entity="binary_sensor.fa"), {}, ["room_source_a_flag_entity", "room_source_a_surface_entity"]),
 "room_a_power": (base("nv_room_source_a_masonry", room_source_a_kind="air-to-air", room_source_a_power_entity="sensor.pa"), {}, ["room_source_a_power_entity"]),
 "room_b_flag": (base("nv_room_source_b_instant", room_source_b_flag_entity="binary_sensor.fb"), {}, ["room_source_b_flag_entity", "room_source_b_power_entity"]),
 "room_b_surface": (base("nv_room_source_b_instant", room_source_b_kind="stove", room_source_b_surface_entity="sensor.sb"), {}, ["room_source_b_surface_entity"]),
 "house_probes": (base(house_flow_meter_entity="sensor.hf", house_supply_temp_entity="sensor.hs", house_return_temp_entity="sensor.hr"), {"house_supply_temp_entity": "38", "house_return_temp_entity": "32"}, ["house_flow_meter_entity", "house_supply_temp_entity", "house_return_temp_entity"]),
 "house_return_only": (base(house_return_temp_entity="sensor.hr"), {"house_return_temp_entity": "32"}, ["house_return_temp_entity"]),
 "pump_probes": (base(flow_meter_entity="sensor.fm", heat_pump_supply_temp_entity="sensor.ps", heat_pump_return_temp_entity="sensor.pr"), {"heat_pump_supply_temp_entity": "38", "heat_pump_return_temp_entity": "32"}, ["flow_meter_entity"]),
 "flow_only": (base(flow_meter_entity="sensor.fm"), {}, ["flow_meter_entity"]),
}
warnings.simplefilter("ignore")
def run(name):
    cfg, st, keys = CASES[name]
    with_, wrote = {}, []
    real = S.make_hass_and_coord; box = {}
    def mk(*a, **k): box["h"] = real(*a, **k); return box["h"]
    S.make_hass_and_coord = mk
    o = S._run_coordinator_cycles(cfg, "winter_cold", "winter_typical", st, n_cycles=1, do_letgo=False)
    calls = [(a, b, {k: v for k, v in dict(c or {}).items()}) for a, b, c in box["h"][0].services.calls if a != "weather"]
    stored = [k for k in keys if k in cfg]
    print(json.dumps({"case": name, "read": {k: k not in o["unread_stored"] and k not in o["unread_ents"] for k in stored}, "stored_unread": [k for k in keys if k in o["unread_stored"]], "ents_unread": [k for k in keys if k in o["unread_ents"]], "status": o["status"], "kwh": o["kwh"], "writes": calls}, default=str), flush=True)
if __name__ == "__main__":
    logging.basicConfig(level=logging.ERROR)
    for n in sys.argv[2:] or CASES:
        try: run(n)
        except Exception as e: print(json.dumps({"case": n, "EXC": repr(e)[:400]}), flush=True)
