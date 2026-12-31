"""forms.py <tree> <results.jsonl>: each unread key split by whether the settings form shows it in that house, and what the shown ones have in common."""
import json, os, sys, collections
tree, res = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.chdir(tree); sys.path[:0] = [tree + "/tests/hastub", tree + "/tests", tree]
import setup_outcomes as S
from custom_components.heatpump_optimizer import config_flow as F
M = S.M; rows = M.houses()["houses"]; _, _, spec = M.load_population()
cfgs = {f"house:{i:03d}": M.gate_switches_by_forms(M.house_config(r, spec, apply_sizing=True, use_day=True))[0] for i, r in enumerate(rows)}
cfgs.update({f"cur:{e['id']}": dict(e["config"]) for e in S.load_curated_fixtures(S.ROOT)["houses"]})
steps = {r.step for r in F._OPTION_FIELDS}; infrm = {r.key for r in F._OPTION_FIELDS}
G = ["pump_duty_mode","space_setpoint_unit","space_setpoint_entity","mixing_valve_mode","grid_fee_mode","hybrid_source_enabled","pv_enabled","scenario_source","scenario_template","dhw_schedule_enabled","dhw_enabled","price_source","price_entity","heat_pump_heat_energy_entity","heat_pump_thermal_power_entity","combi_store","room_source_a_kind","room_source_b_kind","zone_emitters","heat_curve_displace_entity","house_flow_meter_entity","house_supply_temp_entity","house_return_temp_entity"]
shown = collections.defaultdict(list); hidden = collections.Counter(); n = 0
for l in open(res):
    r = json.loads(l); j = r["job"]
    if j not in cfgs or "out" not in r: continue
    n += 1; c = cfgs[j]; vis = {x.key for s in steps for x in F._page_rows(s, c)}
    for k in set(r["out"]["unread_stored"]) | set(r["out"]["unread_ents"]):
        (shown[k].append(j) if k in vis else hidden.update([k]))
print(n, "houses")
for k in sorted(set(shown) | set(hidden)):
    print(f"{k}: hidden by the form {hidden[k]}, shown {len(shown[k])}{'' if k in infrm else '  (no row in the options form)'}")
    if shown[k]:
        for g in G:
            v = collections.Counter(repr(cfgs[j].get(g))[:40] for j in shown[k])
            if len(v) == 1 and g != k: print(f"      all shown ones have {g}={next(iter(v))}")
