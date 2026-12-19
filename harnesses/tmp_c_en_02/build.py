"""Build rows_c_en_02.tsv: one row per chunk unit, every claim checked by chk.py."""
import pickle, re, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.getcwd())
import chk, issuemap
rows = pickle.load(open(f"{HERE}/rows.pkl", "rb"))  # (idx, uid, keypath, text)
RUN = f"PYTHONPATH=tests/hastub python3 {HERE}/run.py"

NC = "NC"
SPEC = {
 1: NC, 2: "outage_threshold", 3: "open_window", 4: "open_window", 5: "open_window", 6: NC, 7: "immersion", 8: NC, 9: "precip", 10: "precip",
 11: "snow_roof", 12: "snow_roof", 13: NC, 14: "capacity", 15: "capacity", 16: NC, 17: "aperture", 18: NC, 19: "internal_gains_tether",
 20: NC, 21: "curve_rate", 22: "curve_cool_only",
 23: "tibber_err", 24: "URL", 25: "tibber_err", 26: "tibber_err", 27: "tibber_err", 28: NC,
 29: "dhw_windows_example", 30: "dhw_windows_example", 31: "dhw_windows_example", 32: "dhw_windows_example", 33: "dhw_windows_example",
 34: "freq_needs_number", 35: "freq_needs_number", 36: "flow_meter_errs", 37: "flow_meter_errs", 38: "flow_meter_errs", 39: "flow_meter_errs",
 40: "flow_meter_errs", 41: "flow_meter_errs", 42: "house_direct_slab", 43: "house_direct_slab", 44: "silent_short", 45: "silent_short",
 46: "silent_uncapped", 47: NC, 48: "silent_under_floor", 49: "silent_under_floor", 50: "disinfect_needs_entity", 51: "disinfect_needs_entity",
 52: "dhw_min_gap", 53: "grid_fee_errs", 54: "grid_fee_errs", **{i: "cop_map" for i in range(55, 63)}, 63: "grid_fee_errs", 64: "grid_fee_errs",
 65: "grid_fee_errs", 66: "grid_fee_errs", 67: "peak_specs", 68: "peak_specs", 69: "peak_specs", 70: "peak_specs",
 71: "comfort_errs_run", 72: "comfort_errs", 73: "comfort_errs", 74: "comfort_errs", 75: "comfort_errs", 76: "partload", 77: "partload",
 78: "min_power_err", 79: "stored_out_of_range", 80: "stored_out_of_range", 81: "flow_two_zone", 82: "flow_two_zone",
 83: "flow_curve_direct", 84: "flow_curve_direct", 85: "flow_curve_direct", 86: "prefill_unreadable", 87: "prefill_unreadable", 88: "prefill_unreadable",
 89: "day_selector", 90: "day_selector", 91: "combi_needs", 92: NC, **{i: "heat_curve_errs" for i in range(93, 101)},
 101: "too_many", 102: "too_many", **{i: "hybrid_errs" for i in range(103, 112)}, 112: "room_source_errs", 113: "room_source_errs", 114: "room_source_errs",
 115: "no_setting", 116: NC, 117: "scenario_errs", 118: "scenario_errs", 119: "scenario_errs", 120: "scenario_errs", 121: "too_many",
 122: "pv_errs", 123: "pv_errs", 124: "pv_errs", 125: "pv_errs", 126: "assistant_errs", 127: NC, 128: "too_many", 129: "too_many",
 130: "assistant_errs", 131: "assistant_errs", 132: "assistant_errs", 133: "assistant_errs", 134: "assistant_errs", 135: "assistant_errs", 136: "assistant_errs",
 137: "factory_reset_aborts", 138: "factory_svc", 139: "factory_reset_undo", 140: "factory_reset_aborts", 141: NC, 142: "factory_reset_aborts", 143: NC,
 169: "two_zone_auto", 170: "two_zone_auto", 171: "two_zone_auto", 182: "meter_auto", 183: "meter_auto", 184: "meter_auto", 218: "heat_curve_kinds", 219: "heat_curve_kinds", 189: "wood_whatif", 190: "wood_whatif", 191: "wood_whatif", 192: "wood_whatif", 193: "wood_whatif",
 158: "peak_window", 159: "peak_window", 177: "dso_none", 178: "dso_label ellevio_villa_effekt_2026", 179: "dso_label goteborg_energi_effekt_2026",
 # issues: overrides
 269: NC, 273: NC, 274: "restore", 279: NC, 284: NC, 288: "solve_failures", 289: NC, 290: "solve_clear", 295: NC, 300: NC,
 346: NC, 351: "disinfect_needs_entity", 354: NC, 355: "disinfect_reverted", 360: NC, 364: "legionella_retry", 365: NC, 366: "legionella_overdue",
 369: NC, 370: "legionella_retry", 371: "legionella_unreachable", 374: "legionella_retry", 385: NC, 386: NC, 392: NC,
 410: NC, 417: NC, 418: "label_exists Lower floor temperature sensor", 485: NC, 490: NC, 495: NC, 500: NC, 505: NC, 511: NC, 531: NC,
 381: "label_exists Hot water tank temperature sensor", 547: "scenario_errs", 425: "placeholders comfort_band_contradiction coordinator.py comfort_band.py",
 # entities
 548: "climate_name", 549: "climate_presets", 550: "climate_presets",
 # services
 733: "run_opt", 734: "run_opt", 735: "run_opt", 737: "set_away", 738: "set_away", 739: "set_away", 742: "set_away", 744: "set_away", 745: "set_away", 746: "set_away",
 748: "boost_svc", 749: "boost_svc", 750: "boost_svc", 752: "boost_svc", 753: "boost_svc", 758: "boost_svc", 759: "boost_svc", 761: "boost_svc",
 762: "boost_restart", 763: "boost_svc", 765: "boost_svc", 766: "boost_block_cooling", 767: "boost_svc", 769: "boost_svc", 770: "boost_svc",
 772: "set_mode", 775: "set_mode", 778: NC, 779: "zone_refusals", 783: "house_mass_slower", 784: "presets_mass", 785: "zone_refusals", 788: NC, 789: "zone_refusals",
 794: "presets_radiator", 796: "cop_ref", 803: NC, 811: NC, 821: "dhw_cool_ref", 822: "dhw_cool_learn", 824: "buffer_cool_ref", 825: "buffer_cool_ref",
 828: "learned_windows", 830: "svc_windows", 831: "svc_windows", 832: "learned_windows", 833: "svc_windows", 839: "legion_range", 844: "wind_rain", 845: NC,
 848: "wind_rain", 851: "ecl_tau", 858: "silent_fraction", 859: "quiet_rules", 861: "quiet_rules", 862: "quiet_example", 863: "quiet_rules", 864: "quiet_rules",
 865: "quiet_rules", 867: "silent_fraction", 868: "silent_fraction", 873: "simulate", 874: "simulate_delta", 875: "simulate", 876: "simulate",
 899: "learned_windows", 902: "simulate_nowrite", 904: "wood_whatif", 906: "wood_whatif", 908: "wood_price_currency", 910: "wood_eff",
 913: "silent_fraction", 914: "quiet_rules", 916: "quiet_rules", 917: "quiet_example", 918: "quiet_rules", 919: "quiet_rules", 920: "quiet_rules",
 922: "silent_fraction", 923: "silent_fraction", 926: "assign", 927: "assign", 930: "assign_example", 932: "assign", 933: "assign", 934: "assign",
 939: "assign", 940: "valve_target", 941: "assign", 943: "topology_svc", 944: "topology_svc", 945: "topology_svc", 948: "topology_svc",
 951: "positions_cosmetic", 956: "topology_svc", 957: "topology_svc", 958: "topology_svc", 960: "topology_svc", 961: "topology_svc",
 963: "apply_sched_store", 964: "simulate_nowrite", 965: "apply_sched_store", 973: "learned_windows", 978: "apply_sched_store",
 984: "silent_fraction", 985: "quiet_rules", 987: "quiet_rules", 988: "quiet_example", 989: "quiet_rules", 990: "quiet_rules", 991: "quiet_rules",
 993: "silent_fraction", 994: "silent_fraction", 996: "apply_sched_store", 997: "apply_sched_store", 999: "apply_sched_store", 1000: "apply_sched_store",
 1002: "manual_plan", 1003: "manual_plan", 1004: "manual_safety", 1007: "manual_slots", 1010: "manual_slots", 1013: "manual_plan", 1014: "manual_plan",
 1019: "svc clear_manual_plan", 1024: "restore", 1025: NC, 1026: "accuracy_drift", 1027: "restore", 1028: "restore", 1029: "restore", 1030: "factory_reset_undo",
 1036: "restore", 1038: "reset_hl_one", 1039: NC, 1040: "reset_hl", 1041: "reset_hl", 1047: "reset_hl", 1048: "reset_hl",
 1050: "diagnose", 1051: "diagnose", 1052: "diagnose", 1053: "diagnose", 1058: "debug_collect", 1059: "debug_collect", 1060: "debug_collect", 1063: "debug_collect",
 1068: "factory_svc", 1069: "factory_kept", 1070: "factory_reset_undo", 1071: "factory_svc", 1076: "factory_svc",
 1078: "export_brief", 1082: "assistant_entry", 1084: "suggest", 1085: "suggest", 1089: "assistant_entry", 1091: "suggest", 1092: "suggest",
 1095: "suggest", 1096: "ai_task_send", 1098: "suggest",
}

ISSUE_CHECK = [
 ("price_feed_stale_", lambda k: f"price_stale {k[len('price_feed_stale_'):]}"), ("price_feed_stale", lambda k: "price_stale"),
 ("cop_degradation", "cop_degradation"), ("accuracy_drift", "accuracy_drift"), ("freq_watchdog", "freq_watchdog"),
 ("solve_failures", "solve_failures"), ("solve_worker_fallback", "worker_fallback"), ("floor_return_silent", "floor_return_silent"),
 ("pump_mode_unreadable_", lambda k: f"mode_unreadable {k.rsplit('_', 1)[1]}"), ("dhw_disinfection_switch_lost", "disinfect_lost"),
 ("dhw_disinfection_write_failed", "disinfect_write_failed"), ("dhw_disinfection_reverted", "disinfect_reverted"),
 ("dhw_legionella_mode_blocked", "legionella_mode_blocked"), ("dhw_legionella_overdue", "legionella_overdue"),
 ("dhw_legionella_unreachable", "legionella_unreachable"), ("dhw_legionella_off_step", "legionella_off_step"),
 ("dhw_legionella_unverified", "legionella_unverified"), ("dhw_legionella_above_setpoint", "legionella_above"),
 ("price_currency_mismatch", "currency_mismatch"), ("price_unit_unrecognised", "price_unit"), ("grid_fee_", "grid_fee_issue"),
 ("floor_return_implausible", "floor_implausible"), ("lower_floor_modelled", "lower_floor_modelled"), ("valve_target_above_comfort", "valve_target"),
 ("comfort_band_contradiction", "comfort_contra"), ("dhw_setpoint_below_disinfection", "setpoint_fix"), ("space_setpoint_unreadable", "space_unreadable"),
 ("pump_fault_hold", "fault_hold"), ("pump_mode_cooling", "cooling_hold"), ("pump_write_ignored", "write_ignored"), ("store_version", "store_version"),
 ("quiet_silent_not_enforced", "quiet_not_enforced"), ("dhw_minimum_above_start", "dhw_min_start"), ("scenario_external_offer", "scenario_offer"),
]


def issue_default(key, text):
    if "{" in text:
        return f"placeholders {key} {issuemap.files_for(key)}"
    if text.startswith("Until version 5.1.7"):
        return "slider_517"
    if text.startswith("Nothing is broken"):
        return "soft_bounds"
    for p, c in ISSUE_CHECK:
        if key.startswith(p):
            return c(key) if callable(c) else c
    return f"issuekey {key}"


def spec_for(idx, path, text):
    if idx in SPEC:
        return SPEC[idx]
    parts = path.split(".")
    if parts[0] == "options" and parts[1] == "error":
        return f"errkey {parts[2]}"
    if parts[0] == "selector":
        return f"opt {parts[3]}"
    if parts[0] == "issues":
        key = parts[1]
        if parts[-1] == "title" and len(parts) == 3:
            if key.startswith("pump_mode_unreadable"):
                return "issuekey pump_mode_unreadable"
            if any(key.startswith(f + "_") for f in ("price_feed_stale", "comfort_band_contradiction", "pump_mode_cooling")):
                return f"variant_key {key}"
            return f"issuekey {key}"
        if "fix_flow" in parts:
            if "{" in text:
                return f"placeholders {key} {issuemap.files_for(key)}"
            return "scenario_offer" if key.startswith("scenario") else "setpoint_fix"
        return issue_default(key, text)
    if parts[0] == "entity":
        plat, key = parts[1], parts[2]
        if "state" in parts:
            return f"estate {key} {parts[-1]}"
        if "(next 24 h)" in text:
            return f"horizon24 {key}"
        return f"entity {plat} {key}"
    if parts[0] == "services":
        svc = parts[1]
        if text == "Only an administrator can run this action.":
            return f"admin {svc}"
        if parts[2] == "name":
            return f"svc {svc}"
        if parts[2] == "description":
            return f"svc {svc}"
        if parts[2] == "fields":
            return f"svcfield {svc} {parts[3]}"
    return "UNMAPPED"


cache = {}
out = []
counts = {}
for idx, uid, path, text in rows:
    sp = spec_for(idx, path, text)
    if sp == NC:
        out.append([uid, "0", "no-claim", "", "", "-", ""])
        counts["-"] = counts.get("-", 0) + 1
        continue
    if sp == "URL":
        out.append([uid, "0", "claim", "curl -sI https://developer.tibber.com", "proxy answered HTTP/2 403 (no anonymous HEAD)", "unverifiable", "the link could not be fetched from this environment; its existence is not confirmed here"])
        counts["unverifiable"] = counts.get("unverifiable", 0) + 1
        continue
    if sp == "UNMAPPED":
        raise SystemExit(f"unmapped {idx} {path}")
    name, *args = sp.split()
    if sp not in cache:
        cache[sp] = chk.C[name](*args)
    res, verdict, truth = cache[sp]
    # unit-specific verdict corrections
    if verdict == "false" and name == "internal_gains_tether":
        verdict = "stale"
    if idx == 425:
        verdict, truth = "stale", ("no code raises this text: comfort_band.variant_key always picks a comfort_band_contradiction_<variant> key, "
                                    "whose placeholders are the finding's numbers and count; {problem} is never supplied")
    clean = lambda s: " ".join(str(s).replace("\t", " ").split())[:400]
    out.append([uid, "0", "claim", f"{RUN} {sp}", clean(res), verdict, clean(truth)])
    counts[verdict] = counts.get(verdict, 0) + 1

with open(sys.argv[1], "w", encoding="utf-8") as fh:
    for r in out:
        fh.write("\t".join(r) + "\n")
print(len(out), counts)
for (idx, uid, path, text), r in zip(rows, out):
    if r[5] not in ("true", "-"):
        print(idx, path, r[5], "|", text[:90], "|", r[6][:120])
