"""gates.py <tree> <results...>: for each stored key and house, does the closed gate predict 'unread'? Then the test's verdict under the corrected rules."""
import json, os, sys, collections
tree = os.path.abspath(sys.argv[1]); os.chdir(tree); sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree]
import setup_outcomes as S
M = S.M; rows = M.houses()["houses"]; _, _, spec = M.load_population()
cfgs = {f"house:{i:03d}": M.gate_switches_by_forms(M.house_config(r, spec, apply_sizing=True, use_day=True))[0] for i, r in enumerate(rows)}
cfgs.update({f"cur:{e['id']}": dict(e["config"]) for e in S.load_curated_fixtures(S.ROOT)["houses"]})
W = ("flow", "return"); never = lambda c: False
smart = lambda c: c.get("mixing_valve_mode") == "smart_write" and bool(c.get("mixing_valve_write_entity"))
house3 = lambda c: all(c.get(k) for k in ("house_flow_meter_entity", "house_supply_temp_entity", "house_return_temp_entity"))
kind = lambda s, ks: lambda c: c.get(f"room_source_{s}_kind") in ks
ST, IN = ("masonry", "stove", "fireplace", "other-stored"), ("air-to-air", "electric-panel", "other-instant")
pvon = lambda c: bool(c.get("pv_enabled")); hyb = lambda c: bool(c.get("hybrid_source_enabled"))
G = {  # key: (gate open?, why)
 "away_enabled": (never, "old key: migration removes it, no form shows it"), "building_preset_enabled": (never, "acts when the form is saved"),
 "dhw_combi_tank_type": (never, "acts when the form is saved"), "open_window_relax_enabled": (never, "event: open window"), "outage_recovery_enabled": (never, "event: restart after an outage"),
 "peak_guard_enabled": (never, "read at set-up, which the test skips"), "system_identification_enabled": (never, "event: identification armed"),
 "tibber_token": (lambda c: not c.get("price_entity"), "a price entity is used"), "grid_fee_rules": (lambda c: c.get("grid_fee_mode") == "rules", "fee mode is not rules"),
 "grid_fee_fixed": (lambda c: c.get("grid_fee_mode", "none") != "none", "fee mode none"), "mixing_valve_write_entity": (smart, "valve mode is not smart_write"), "mixing_valve_write_target_kind": (smart, "valve not written"),
 "heat_curve_target_kind": (lambda c: bool(c.get("heat_curve_displace_entity")), "no heat-curve entity"), "dhw_quantile_targets_enabled": (lambda c: bool(c.get("dhw_enabled", True) and c.get("dhw_schedule_enabled")), "no hot-water schedule"),
 "space_setpoint_low_limit_entity": (never, "test gives the setpoint entity the state 'off'"), "space_setpoint_high_limit_entity": (never, "test gives the setpoint entity the state 'off'"),
 "space_setpoint_unit": (lambda c: bool(c.get("space_setpoint_entity")) and c.get("pump_duty_mode") == "control", "no setpoint entity or pump not controlled"),
 "hybrid_source_availability_entity": (hyb, "hybrid source off"), "hybrid_source_cost_entity": (hyb, "hybrid source off"), "upper_fan_entity": (never, "no fan convectors"), "lower_fan_entity": (never, "no fan convectors"),
 "scenario_entity": (lambda c: c.get("scenario_source") == "external_integration", "scenario source not external"), "pv_forecast_entities": (pvon, "PV off"), "pv_production_entity": (pvon, "PV off"),
 "pv_export_price": (lambda c: pvon(c) and not c.get("pv_export_price_entity"), "an export price entity is used"), "heat_pump_thermal_power_entity": (lambda c: not c.get("heat_pump_heat_energy_entity"), "heat energy meter goes first"),
 "flow_meter_entity": (lambda c: not c.get("heat_pump_heat_energy_entity") and not c.get("heat_pump_thermal_power_entity") and all(c.get(k) for k in ("heat_pump_supply_temp_entity", "heat_pump_return_temp_entity")), "another heat meter goes first, or no pair of temperatures"),
 "house_return_temp_entity": (house3, "the three house probes are not all there"), "house_flow_meter_entity": (house3, "same, and no loop check"), "house_supply_temp_entity": (house3, "same, or a valve outlet probe goes first"),
 **{f"room_source_{s}_{e}_entity": (kind(s, k), "no room source of that kind") for s in "ab" for e, k in (("surface", ST), ("power", IN), ("flag", ST + IN))}}
rs = {r["job"]: r for r in map(json.loads, open(sys.argv[2])) if r["job"] in cfgs}
wrong = collections.defaultdict(list); n = collections.Counter(); closed_read = collections.Counter()
for j, r in rs.items():
    un = set(r["out"]["unread_stored"]) | set(r["out"]["unread_ents"])
    for k in un:
        n[k] += 1
        if k not in G or G[k][0](cfgs[j]): wrong[k].append(j)
    for k in cfgs[j]:
        if k in G and k not in un and not G[k][0](cfgs[j]): closed_read[k] += 1
print(len(rs), "houses;", len(n), "keys")
for k, c in n.most_common(): print(f"{k} | {c} | {G.get(k, (0, '?'))[1]} | not explained {len(wrong[k])} {wrong[k][:4]} | read though closed {closed_read[k]}")
print("tp_diff", collections.Counter(k for r in rs.values() for k in r["out"]["tp_diff"]), "oc", sum(bool(r["out"]["oc_diff"]) for r in rs.values()), "ec", sum(bool(r["out"]["ec_diff"]) for r in rs.values()), "cap", sum(r["out"]["cap_diff"] for r in rs.values()))
for f in sys.argv[2:]:
    red = {}
    for r in map(json.loads, open(f)):
        if r["job"] not in cfgs: continue
        o = r["out"]; e = []
        for nm, x in (("", o), ("cold:", o.get("cold_rerun")), ("twin:", (o.get("twin") or {}).get("twin_res"))):
            if not x: continue
            if x["status"] != "optimal": e.append(f"{nm}status={x['status']}")
            if set(x["tp_diff"]) - {"valve_curve_shift_k"} or x["oc_diff"] or x["ec_diff"] or x["cap_diff"] or x["unknown"]: e.append(nm + "differs")
        e += [x for x in r["errs"] if not x.endswith("refused")]
        if any(k not in G or G[k][0](cfgs[r["job"]]) for k in set(o["unread_stored"]) | set(o["unread_ents"])): e.append("unread")
        if e: red[r["job"]] = e
    print("corrected rules:", os.path.basename(f), len(red), "red", red)
