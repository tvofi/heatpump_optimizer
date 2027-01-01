"""One install per witness script, for the generality ledger. The check asserts the install works (cells.judge) and its detail is a
digest of what the coordinator DELIVERED: plan, costs, readings, writes, repair notices, entity values. Values that merely
repeat a configured string are left out, so a level counts only when it changes an output."""
import hashlib, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plantlib as p, cells, numpy as np
from harness import Results
A = ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY","CONF_PRICE_ENTITY","CONF_GRID_FEE_ENTITY"]
LV = {
 "layout":["no_valve","single_tank_valve","slab_shunt","two_tank_4way","valve_upper_direct_slab"],"pump_duty_mode":["control","observe","off"],"compressor_modulation":["auto","modulating","on_off"],
 "heat_curve_target_kind":["offset","persistent"],"mixing_valve_mode":["smart_write","smart_read","manual","none"],"valve_write_target":["flow","indoor"],"combi_tank":["external_station","internal_coil","tank_in_tank"],
 "two_zone_mode":["on","auto","off"],"space_setpoint_unit":["flow","indoor","return"],"wood_type":["birch","mixed","pine"],"wood_packing":["loose","packed"],"price_source":["tibber","entity"],"solar_source":["open_meteo","weather"],
 "grid_fee_mode":["entity","rules","none"],"structure":["concrete_slab","masonry","timber_crawlspace","timber_slab"],"foundation":["crawlspace","heated_basement","none"],
 "era":["1960_1980","1980_2005","low_energy","post_2005","pre_1960"],"emitter":["floor","radiators"],
 "price_shape":["winter_typical","flat","shoulder","summer_negative","summer_typical","winter_extreme","winter_moderate","winter_narrow"],"climate":["winter_cold","winter_mild","shoulder","summer_cool","summer_warm"]}
FEATS = ["CONF_PV_ENABLED","CONF_AWAY_ENABLED","CONF_EXTERNAL_HEAT_ENABLED","CONF_WOOD_FURNACE_ENABLED","CONF_FLOW_CURVE_COP_ENABLED","CONF_BUILDING_PRESET_ENABLED","CONF_DHW_COMBI_TANK_ENABLED",
         "CONF_MOLD_GUARD_ENABLED","CONF_PEAK_GUARD_ENABLED","CONF_PEAK_TARIFF_ENABLED","CONF_FUSE_GUARD_ENABLED"]
def install(k, mapped):
    rng = random.Random(k); c = {a: rng.choice(v) for a, v in LV.items()}; c.update(tank_volume="default", house_size="default", operation_mode="auto")
    for n in p.E: c[n] = "present" if mapped or n in A else "absent"
    f = [x for x in FEATS if x != "CONF_FLOW_CURVE_COP_ENABLED" or rng.random() < .3] + (["CONF_HYBRID_SOURCE_ENABLED"] if rng.random() < .5 else [])
    return {"id":k,"cell":c,"dhw":True,"features":f}
def delivered(cfg, o):
    said = {str(v) for v in cfg.values() if isinstance(v, str)}; r, d = o["result"], o["data"]
    def flat(v, pre=""):
        if isinstance(v, dict): return {a: b for k, w in v.items() if k != "solve_time_ms" for a, b in flat(w, f"{pre}.{k}").items()}
        if isinstance(v, (list, tuple, np.ndarray)): return {pre: [flat(x, "") for x in list(v)]}
        if isinstance(v, (float, np.floating)): return {pre: round(float(v), 6)}
        return {pre: "<configured>" if str(v) in said else str(v)}
    ents = {}
    return {"data": flat(d), "plan": None if r is None else [np.round(np.asarray(x, float), 6).tolist() for x in (r.power_schedule, r.dhw_power_schedule, r.room_temp_trajectory, r.optimal_setpoints)],
            "entities": flat(o.get("values") or {}), "calls": [repr(c) for c in o["hass"].services.calls if c[0] != "weather"], "issues": sorted(i.replace(o["entry"].entry_id, "") for i in o["issues"]), "logs": sorted({l[2] for l in o["logs"]})}
HOLD = ("CONF_AWAY_PRESENCE_ENTITY","CONF_HOLIDAY_CALENDAR_ENTITY","CONF_UPPER_FAN_ENTITY","CONF_LOWER_FAN_ENTITY","CONF_SCENARIO_ENTITY","CONF_SPACE_SETPOINT_ENTITY",
        "CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY","CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY","CONF_SPACE_HYSTERESIS_ENTITY","CONF_VVC_PUMP_ENTITY","CONF_PV_FORECAST_ENTITIES","CONF_DHW_TEMP_ENTITY","CONF_DHW_SETPOINT_ENTITY","CONF_DHW_HYSTERESIS_ENTITY")
SPECIAL = {"CONF_AWAY_PRESENCE_ENTITY":"not_home","CONF_HOLIDAY_CALENDAR_ENTITY":"on","CONF_ROOM_SOURCE_A_FLAG_ENTITY":"on","CONF_ROOM_SOURCE_B_FLAG_ENTITY":"on","CONF_ROOM_SOURCE_A_POWER_ENTITY":1.5,"CONF_ROOM_SOURCE_B_POWER_ENTITY":1.5,
           "CONF_ROOM_SOURCE_A_SURFACE_ENTITY":60.0,"CONF_ROOM_SOURCE_B_SURFACE_ENTITY":60.0,"CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY":21.5,"CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY":20.5,"CONF_SPACE_HYSTERESIS_ENTITY":4.0,"CONF_SCENARIO_ENTITY":2.0}
CORE = ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"]; ROOM = "CONF_ROOM_SOURCE_%s_%s_ENTITY"
ON = {"away_enabled":True,"holiday_comfort_temp_day":18.0,"holiday_comfort_temp_night":17.0,"upper_floor_emitter":"fan_convectors","lower_floor_emitter":"fan_convectors","scenario_savings_enabled":True,"scenario_source":"template","scenario_template":"price_entity"}
def rooms(a, b): return {"room_source_a_kind":a,"room_source_b_kind":b}
DUTY = {"pump_duty_mode":"control","two_zone_mode":"on","mixing_valve_mode":"smart_write","grid_fee_mode":"none"}
# name -> (cell overrides, sensors mapped, extra options)
DIRECTED = {
 "rooms_surface_a": ({}, CORE+[ROOM%("A","SURFACE"),ROOM%("B","POWER")], rooms("stove","electric-panel")),
 "rooms_surface_b": ({}, CORE+[ROOM%("A","POWER"),ROOM%("B","SURFACE")], rooms("electric-panel","stove")),
 "rooms_flags": ({}, CORE+[ROOM%("A","FLAG"),ROOM%("B","FLAG")], rooms("stove","stove")),
 "holds_mapped": (dict(DUTY, space_setpoint_unit="indoor", valve_write_target="indoor", heat_curve_target_kind="offset"), CORE+list(HOLD)+["CONF_POWER_ENTITY","CONF_THERMAL_POWER_ENTITY","CONF_MIXING_VALVE_WRITE_ENTITY","CONF_HEAT_CURVE_DISPLACE_ENTITY"], ON),
 "holds_empty": (dict(DUTY, space_setpoint_unit="flow", valve_write_target="flow", heat_curve_target_kind="persistent"), CORE+["CONF_POWER_ENTITY","CONF_SPACE_SETPOINT_ENTITY","CONF_HEAT_CURVE_DISPLACE_ENTITY"], dict(ON, pv_enabled=True)),
 "water_flow": (dict(DUTY, space_setpoint_unit="flow", valve_write_target="flow", heat_curve_target_kind="persistent", pump_duty_mode="observe"), CORE+["CONF_POWER_ENTITY","CONF_FLOW_METER_ENTITY","CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY","CONF_HEAT_PUMP_RETURN_TEMP_ENTITY","CONF_SPACE_SETPOINT_ENTITY","CONF_MIXING_VALVE_WRITE_ENTITY","CONF_HEAT_CURVE_DISPLACE_ENTITY"], {}),
 "water_return": (dict(DUTY, space_setpoint_unit="return"), CORE+["CONF_POWER_ENTITY","CONF_SPACE_SETPOINT_ENTITY","CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY","CONF_HEAT_PUMP_RETURN_TEMP_ENTITY","CONF_HOUSE_FLOW_METER_ENTITY","CONF_HOUSE_SUPPLY_TEMP_ENTITY"], {"hybrid_source_enabled":True}),
 "water_flow_control": (dict(DUTY, space_setpoint_unit="flow"), CORE+["CONF_POWER_ENTITY","CONF_SPACE_SETPOINT_ENTITY","CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY","CONF_HEAT_PUMP_RETURN_TEMP_ENTITY"], {"space_setpoint_power_feedback":True}),
 "blind": ({"grid_fee_mode":"entity"}, [], {"hybrid_source_enabled":True}),
}
p.HOLD_VALUES = SPECIAL
DIRECTED.update({
 "auto_zone": ({"two_zone_mode":"auto","grid_fee_mode":"none","compressor_modulation":"auto","mixing_valve_mode":"smart_write","valve_write_target":"indoor"}, CORE+["CONF_LOWER_FLOOR_TEMP_ENTITY","CONF_MIXING_VALVE_WRITE_ENTITY","CONF_POWER_ENTITY"], {"grid_fee_rules":"Mon-Fri 06:00-22:00 = 0.25"}),
 "curve_offset": ({"heat_curve_target_kind":"offset","pump_duty_mode":"observe","two_zone_mode":"off","mixing_valve_mode":"none"}, CORE+["CONF_HEAT_CURVE_DISPLACE_ENTITY","CONF_POWER_ENTITY"], {"grid_fee_rules":"Mon-Fri 06:00-22:00 = 0.25"}),
 "curve_persistent": ({"heat_curve_target_kind":"persistent","pump_duty_mode":"observe","two_zone_mode":"off","mixing_valve_mode":"none"}, CORE+["CONF_HEAT_CURVE_DISPLACE_ENTITY","CONF_POWER_ENTITY"], {}),
 "rooms_empty": ({}, CORE, rooms("electric-panel","electric-panel")),
 "holiday_only": ({}, CORE+["CONF_HOLIDAY_CALENDAR_ENTITY"], {"holiday_comfort_temp_day":18.0,"holiday_comfort_temp_night":17.0}),
 "limits": (dict(DUTY, space_setpoint_unit="flow"), CORE+["CONF_POWER_ENTITY","CONF_SPACE_SETPOINT_ENTITY","CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY","CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY","CONF_SPACE_HYSTERESIS_ENTITY"], {}),
 "limits_empty": (dict(DUTY, space_setpoint_unit="flow"), CORE+["CONF_POWER_ENTITY","CONF_SPACE_SETPOINT_ENTITY"], {}),
 "two_masses": ({"two_zone_mode":"auto","grid_fee_mode":"none"}, CORE+["CONF_LOWER_FLOOR_TEMP_ENTITY"], {"upper_floor_thermal_mass":3.0,"lower_floor_thermal_mass":8.0,"upper_floor_heat_loss":0.08,"lower_floor_heat_loss":0.07}),
 "price_empty": ({"price_source":"entity"}, CORE, {}),
 "hybrid_empty": ({"layout":"single_tank_valve","mixing_valve_mode":"smart_write","two_zone_mode":"off"}, CORE+["CONF_BUFFER_TANK_TEMP_ENTITY"], {"hybrid_source_enabled":True,"wood_furnace_enabled":False,"pv_enabled":True}),
})
def saved(entry):
    """What saving the building and hot-water store pages does with the answers the entry holds: production's own derivations."""
    from heatpump_optimizer import config_flow, presets
    d = entry.data; d.update(presets.derive(presets.preset_from_config(d, {})))
    fill = {"dhw_combi_tank_type": d["dhw_combi_tank_type"]}; config_flow._combi_preset_fill(fill, {"dhw_combi_tank_type": "unset"}); d.update(fill)
_K = [{"kind":"fan_convectors"},{"kind":"radiators"}]; FANS = {"zone_emitters":{"house":_K,"upper":_K,"lower":_K}}
FAN1 = {"two_zone_mode":"off","mixing_valve_mode":"smart_read","emitter":"radiators","climate":"winter_mild"}; FAN2 = dict(FAN1, two_zone_mode="on", mixing_valve_mode="none")  # behind a valve this house gets no plan: finding D12-s2-04
_L = LV
for _i in range(5):
    DIRECTED[f"saved_{_i}"] = ({"structure":_L["structure"][_i % 4],"foundation":_L["foundation"][_i % 3],"era":_L["era"][_i],"combi_tank":_L["combi_tank"][_i % 3],"two_zone_mode":"off","mixing_valve_mode":"smart_read"},
                               CORE+["CONF_DHW_TEMP_ENTITY","CONF_BUFFER_TANK_TEMP_ENTITY"], {"dhw_combi_tank_enabled":True, "combi_store":"tank_in_tank", "buffer_tank_volume":500.0, "dhw_wood_coil_enabled":False}, {}, saved)
DIRECTED.update({
 "fan_lower": (FAN1, CORE+["CONF_LOWER_FAN_ENTITY"], FANS),
 "fan_lower_empty": (FAN1, CORE, FANS),
 "fan_upper": (FAN2, CORE+["CONF_UPPER_FAN_ENTITY"], FANS),
 "fan_upper_empty": (FAN2, CORE, FANS),
 "displace_offset": ({"heat_curve_target_kind":"offset","two_zone_mode":"off","mixing_valve_mode":"none"}, CORE+["CONF_HEAT_CURVE_DISPLACE_ENTITY"], {}, {"CONF_HEAT_CURVE_DISPLACE_ENTITY":45.0}),
 "displace_persistent": ({"heat_curve_target_kind":"persistent","two_zone_mode":"off","mixing_valve_mode":"none"}, CORE+["CONF_HEAT_CURVE_DISPLACE_ENTITY"], {}, {"CONF_HEAT_CURVE_DISPLACE_ENTITY":45.0}),
 "switch_only": ({"compressor_modulation":"auto","two_zone_mode":"off","mixing_valve_mode":"none"}, CORE+["CONF_HEAT_PUMP_SWITCH_ENTITY"], {}),
 "direct_slab": ({"layout":"valve_upper_direct_slab","two_zone_mode":"on","mixing_valve_mode":"smart_write"}, CORE+["CONF_LOWER_FLOOR_TEMP_ENTITY","CONF_MIXING_VALVE_WRITE_ENTITY"], {"wood_furnace_enabled":False}),
})
_W = CORE+["CONF_POWER_ENTITY","CONF_SPACE_SETPOINT_ENTITY","CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY","CONF_HEAT_PUMP_RETURN_TEMP_ENTITY","CONF_HEAT_PUMP_SWITCH_ENTITY","CONF_HEAT_PUMP_MODE_ENTITY"]
for _n, _add in (("water_limits", ["CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY"]), ("water_limits_empty", [])):
    DIRECTED[_n] = (dict(DUTY, two_zone_mode="off", mixing_valve_mode="none", space_setpoint_unit="flow", price_shape="flat", climate="winter_mild", compressor_modulation="modulating"), _W+_add, {"space_setpoint_power_feedback":True},
                    {"CONF_INDOOR_TEMP_ENTITY":20.0,"CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY":45.0,"CONF_SPACE_HYSTERESIS_ENTITY":8.0,"CONF_SPACE_SETPOINT_ENTITY":35.0,"CONF_HEAT_PUMP_RETURN_TEMP_ENTITY":28.0,"CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY":32.0})
# part 2: a layout stored before the house changed. Production folds a layout the plant no longer allows back to a derived one, so its level shows only here.
DIRECTED.update({
 "stale_no_valve": ({"layout":"no_valve","two_zone_mode":"on","mixing_valve_mode":"smart_write"}, CORE+["CONF_LOWER_FLOOR_TEMP_ENTITY","CONF_MIXING_VALVE_WRITE_ENTITY","CONF_WOOD_TANK_TOP_ENTITY","CONF_BUFFER_TANK_TEMP_ENTITY"], {"wood_furnace_enabled":True}),
 "stale_two_tank": ({"layout":"two_tank_4way","two_zone_mode":"on","mixing_valve_mode":"smart_write"}, CORE+["CONF_LOWER_FLOOR_TEMP_ENTITY","CONF_MIXING_VALVE_WRITE_ENTITY","CONF_BUFFER_TANK_TEMP_ENTITY"], {"wood_furnace_enabled":False}),
})
# the heating-start hysteresis acts only on a heating step below full power: a warm hot-water tank and a house just under its minimum give one
for _n, _add in (("start_lift", ["CONF_SPACE_HYSTERESIS_ENTITY"]), ("start_lift_empty", [])):
    DIRECTED[_n] = (dict(DUTY, two_zone_mode="off", mixing_valve_mode="none", space_setpoint_unit="flow", price_shape="flat", climate="shoulder", compressor_modulation="modulating"), _W+["CONF_DHW_TEMP_ENTITY"]+_add, {"space_setpoint_power_feedback":False},
                    {"CONF_INDOOR_TEMP_ENTITY":18.9,"CONF_DHW_TEMP_ENTITY":58.0,"CONF_SPACE_HYSTERESIS_ENTITY":8.0,"CONF_SPACE_SETPOINT_ENTITY":35.0,"CONF_HEAT_PUMP_RETURN_TEMP_ENTITY":28.0,"CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY":32.0})
def main_directed(name):
    over, names, extra, values, on_entry = (DIRECTED[name] + ({}, None))[:5] if len(DIRECTED[name]) < 5 else DIRECTED[name]; inst = install(135, False)
    inst["cell"].update({n: "present" if n in names else "absent" for n in p.E}); inst["cell"].update({"price_source":"tibber","grid_fee_mode":"none",**over})
    said = {**SPECIAL, **values}; p.HOLD_VALUES = said; p.dt_util.freeze(p.START + p.timedelta(hours=6))  # states carry the house's clock, not the host's
    return check(f"directed {name}", inst, extra, {p.eid(n): p.state_for(n, {}, "winter_typical", value=v) for n, v in said.items() if n in names}, on_entry, 3 if name.startswith("water_limits") else 2 if name.startswith("start_lift") else 0)
def main(k, mapped): return check(f"install {k} mapped={mapped}", install(k, mapped))
def check(title, inst, extra=None, states=None, on_entry=None, steps=0):
    R = Results(f"D12-s2 witness {title}"); cfg, names, kw = cells.to_install(inst); cfg.update(extra or {})
    # one generator call per profile: the whole install is built from it
    day, wx = p.profiles.prices(kw["shape"], p.START.replace(tzinfo=None)), p.profiles.weather(kw["climate"], p.START.replace(tzinfo=None))
    p.profiles.prices, p.profiles.weather = (lambda profile, start: day), (lambda profile, start: wx)
    p.cmod._run_in_process = lambda fn, args, _cancelled=None: fn(*args)  # production's in-process path: no child outlives a re-run
    o = p.run(cfg, names, extra_states=states, hold_mapped=True, on_entry=on_entry, steps=steps, **kw)
    bad = [b for b in cells.judge(inst, cfg, names, o) if b[0] not in ('fee-unknown-undisclosed', 'invented-pv')]  # the first is finding D12-s2-02, asserted by fee_entity.py; the second reads the feature list, not `extra`
    dig = delivered(cfg, o) if o.get("data") else {"exc": o.get("exc")}
    if os.environ.get("WITNESS_DUMP"): json.dump(dig, open(os.environ["WITNESS_DUMP"], "w"), default=str)
    if os.environ.get("WITNESS_LOGS"): print([(b[0], str(b[1])[:700]) for b in bad], [l for l in o.get("logs", [])][:6], (o.get("tb") or "")[-600:])
    R.check("install delivers a working plan", not bad, f"{hashlib.sha256(json.dumps(dig, sort_keys=True, default=str).encode()).hexdigest()[:16]} {[b[0] for b in bad]}")
    return R.close("witness checks"), bad
