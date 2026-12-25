"""Joins the census to the judged groups: one row per item, none left over.
usage: python3 table.py census.tsv census_card.tsv groups.json > table.tsv   (exit 1 when an item has no group)"""
import csv, json, re, sys
from collections import Counter

# (group, file regex, where regex, text regex): the first that matches takes the item.
RULES = [
    # hot water in a combi store
    ("C7b", "thermal_model", "", r"dhw_combi_tank_enabled and self.combi_tank_active"),
    ("C1", "optimizer", r"_held_at_limit", ""), ("C1", "optimizer", "arm_through", r"np.array_equal\(held"),
    ("C2", "optimizer", r"_unrefused|_taken_kw", ""), ("C2", "optimizer", "arm_through", r"np.any\(full"),
    ("C2", "optimizer", "_tighten_buffer_caps", ""),
    ("C4", "dhw_charges", "off_after_charges|descend_quietened", ""), ("C4", "optimizer", r"_relaxed_plans.*(quieten|descend)", ""),
    ("C4b", "dhw_charges", "CAP_REPAIR_WORK|repair_caps.spent", ""), ("C3", "dhw_charges", "repair_caps|cap_round", ""),
    ("C6", "optimizer", "_combi_flux_exchange|_COMBI_EXCHANGE_ROUNDS", ""),
    ("C5", "optimizer", r"_served_arm|_shipped_arm|_at_exo|_beside_key|_store_short|_walked_breach|/serve|/again|store_requirement", ""),
    ("C5", "optimizer", "arm_through", ""),
    ("W2", "dhw_charges|dhw_planner", r"known_build|^DhwPlanner$", ""), ("W3", "dhw_charges", "walk_to_shortfall|WALK_STEPS", ""),
    ("W1", "optimizer", r"_descend\b|_DescentMemo|/memo|solve_space", ""),
    ("C7", "thermal_model", "pump_heat_stop_c", ""), ("C7", "valve_store", "tank_charge_rate", ""),
    ("C7", "thermal_model", "buffer_store_max_c", ""),
    ("C8", "thermal_model", "dhw_everyday_max_c|_combi_effectiveness", ""),
    ("C9", "thermal_model", "_combi_step_net_kw|_space_net_kw|combi_dhw_net", ""), ("C9", "dhw_planner", "_dhw_legionella_ceilings", ""),
    # the solver's search
    ("S1", "optimizer", "_CONTINUATION|_with_continuation|/width", ""), ("S1", "batchmath", "rounded_hinge", ""),
    ("S2", "optimizer", "_with_group_continuation", ""),
    ("S2", "optimizer", "_optimize_space_only", "nzone_active"), ("S2", "fd_gradient", "", ""),
    ("S3", "lockstep", "", ""), ("S3", "optimizer", "_one_blas_thread|_multi_start_minimize", ""),
    ("S4", "tariff", "", ""), ("S5", "optimizer", "_start_anchor", ""),
    ("S6", "optimizer", r"_emitter_need|_thermostat_demand$", ""),
    # the reference and what heat is worth
    ("R2", "valve_store", "_nzone_steady|_settled_groups", ""), ("R2", "valve_store", "settled_floors", "nzone|group"),
    ("R1", "valve_store", "settled_floors|HELD_BISECTIONS", ""), ("R1", "ledger", "", ""),
    ("R1", "optimizer", "_level_held_state|_first_step_weather|_thermostat_held_state|_held_reference|_held_at_valve_top|_baseline_targets", ""),
    ("R4", "optimizer", "_deferred_energy_cost", "not p.buffer_is_store"),
    ("R3", "heat_price", "", ""),
    ("R3", "optimizer", r"_tank_cop|_terminal_row_cost|_terminal_cost|_deferred_energy_cost|_stored_thermal_energy|stored_at|_settlement_caps", ""),
    # zones
    ("Z3", "zone_solver", "demand_terms", r"len\(rows\)"), ("Z4", "zone_solver", "shortfall_kw", "nzone_active"),
    ("Z1", "zone_solver", r"^(Target|StepWeather|Zone|zone_table|per_zone|zone_state|zone_room_heat|_exchange_kw|comfort_terms.*|stores|stored_heat_kwh.*"
                          r"|zone_caps|demand_terms|thermostat_demand_kw|shortfall_kw|held_zones|schedule_targets|widened_floor|<module>)$", ""),
    ("Z2", "zone_solver", "", ""), ("Z2", "away", "", ""),
    ("Z2", "optimizer", r"_zone_walk|/zone_walk|/zone_lifts|\.target$", ""),
    ("Z2", "optimizer", "", r"zone_walk|zone_lifts|zone_temps|nzone_active|config\.zones|^groups$|isinstance\(target|zone\.slab|^slabs$|zone_air is not None|^series\[0\]|comfort is not None|floors\.ndim|len\(floors\)|rk\.ndim|room_heat_series"),
    ("Z1", "optimizer", r"_comfort_terms_batch|_cost_terms_batch|_build_comfort_bounds|_judged|_comfort_bounds|_COMFORT_PULL|_space_only_starts|_settlement_schedule|_build_result", ""),
    ("Z5", "pump_schedule|manual_plan", "", ""), ("Z5", "coordinator", "_floor_rails", ""),
    ("Z5", "comfort_floor", "", ""),
    ("Z2", "early_cutoff|rooms|slot_drivers|price_tiles|entry_config|coordinator", r"_thermometer|_targets|_other_zone_cold|_planned_room|arm|on_room_event|_resolve_groups|_lift_series|resolve|floor_limits|away_floor_drops|degree|_GroupIds|_ZONE_NAME|_known_zones|house_level|_sim_coldest|_open_loop_plan_value", ""),
    ("Z2", "room_source", "_zone_weights|_residual_weight", ""),
    ("M1", "early_cutoff|inputs", "_reading|room_temperature_c", ""),
    ("M1", "thermal_model", "two_floors", ""), ("M1", "coordinator", "", ""),
    ("M1", "room_source|room_history", "", ""),
    ("M1", "published_plan", "", ""),
    ("M1", "optimizer", r"_plus_term|_shipped_and_received|_pv_surplus_list|HeatPumpOptimizer.optimize$|OptimizationResult", ""),
    ("U1", "card", "", ""),
]


def main():
    items = [(x["file"], x["line"], x["kind"], x["where"], x["text"], int(x["lines"]), x["state"])
             for x in csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE)]
    items += [("www/card", x["line"], x["kind"], x["where"], x["text"], int(x["lines"]), x["state"])
              for x in csv.DictReader(open(sys.argv[2]), delimiter="\t", quoting=csv.QUOTE_NONE)]
    judged, lost, used = json.load(open(sys.argv[3])), [], Counter()
    cols = ["serves", "reason", "term", "effect", "without", "general_rule", "verdict"]
    print("\t".join(["n", "place", "kind", "item", "text", "group", "lines", "state", *cols]))
    for n, (f, line, kind, where, text, lines, state) in enumerate(items, 1):
        hit = next((g for g, a, b, c in RULES if re.search(a, f) and re.search(b, where) and re.search(c, text)), None)
        if hit is None:
            lost.append((f, line, kind, where, text)); continue
        used[hit] += 1
        g = judged.get(hit, {})
        print("\t".join([str(n), f"{f}:{line}", kind, where, text or "-", hit, str(lines), state, *(g.get(c, "?") for c in cols)]))
    verdicts = Counter()
    for g, c in used.items():
        verdicts[judged.get(g, {}).get("verdict", "?").split(":")[0]] += c
    print("EXAMINED", sum(used.values()), "of", len(items), "| groups", dict(sorted(used.items())), "| verdicts", dict(verdicts), file=sys.stderr)
    for x in lost:
        print("NO GROUP", *x, file=sys.stderr)
    sys.exit(bool(lost))


main()
