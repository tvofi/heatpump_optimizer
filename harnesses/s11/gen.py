"""Writes rows.tsv and votes.json from run_*_{base,main}.txt. Run from the base tree root with the main tree
given as argv[1] (relative). Asserts every ledger sentence is present (unit id derived from the file text)."""
import json, os, sys, collections
here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(here, "dump.py")).read())
main_root = sys.argv[1]
def unit_ids(root):
    ids = set()
    for f in {o["uid"].split("#")[0] for o in out}:
        ids |= {u[0] for u in T.units_of(f, T.read(root, f), "D6")}
    return ids
in_base, in_main = unit_ids("."), unit_ids(main_root)
def runs(tree):
    r = {}
    for h in ("h", "h2", "h3", "solve"):
        for l in open(os.path.join(here, f"run_{h}_{tree}.txt")):
            n, v, ev = l.rstrip("\n").split(" ", 2)
            if v == "ERR": continue
            r[n] = (v, ev)          # later (executed) arms override source-read ones
    return r
RB, RM = runs("base"), runs("main")
ALIAS = {"price_notice_clears_after_reload": "n_price", "mode_notice_clears_after_reload": "n_mode", "cooling_clears_after_reload": "n_cooling",
 "blocked_clears_when_turned_off": "n_blocked", "off_step_clears_after_reload": "n_off_step", "zone_only_fields": "zone_curve",
 "fee_one_per_line": "fee_newline", "refusal_names_the_layout_in_norwegian": "layout_english", "silent_floor": "silent_floor_text",
 "silent_cap": "silent_measured", "simulate_no_plan_multi": "r_sim_no_plan", "simulate_no_prices_multi": "r_sim_no_prices",
 "runopt_solve_failed_auth": "r_runopt_auth", "runopt_no_prices": "r_runopt_no_prices", "restore_undo_refused": "r_restore_undo",
 "water_too_warm": "sy_warm", "sweep_unit_minutes": "sy_minutes", "sweep_held_count": "sy_held", "probe_ran_long_interval": "sy_probe",
 "drift_collapsed_without_drift": "sy_drift", "dhw_fallback_always": "dhw_fallback", "row_repair": "st_row", "pair_warning": "st_pair",
 "receipt_totals": "st_receipt", "defrost_bucket": "st_bucket", "window_restart": "st_window", "off_domain_message": "st_message",
 "combi_names_a_hot_water_tank": "combi_heading", "off_overlap": "off_overlap", "package_compressor_sensor": "wizard_source"}
def checkname(p): return ALIAS.get(p, "wizard_source" if p.startswith("wizard_") else p)
F = {}
for p in ("price_notice", "mode_notice", "cooling_clears", "blocked_clears", "off_step"): F[p] = "D6-s11-01"
def finding(p):
    for k, v in F.items():
        if p.startswith(k): return v
    for ids, v in ((("zone_only_fields",), 2), (("fee_one_per_line",), 3), (("refusal_names_the_layout_in_norwegian",), 4),
        (("off_observe_never_write", "mode_read_only_unless_control"), 5), (("off_overlap",), 6), (("silent_floor", "silent_cap"), 7),
        (("package_compressor_sensor",), 8), (("simulate_no_plan_multi", "simulate_no_prices_multi", "runopt_solve_failed_auth", "runopt_no_prices", "restore_undo_refused"), 9),
        (("water_too_warm", "sweep_unit_minutes", "sweep_held_count", "probe_ran_long_interval", "drift_collapsed_without_drift"), 10),
        (("dhw_fallback_always",), 11), (("row_repair", "pair_warning", "receipt_totals", "defrost_bucket", "window_restart", "off_domain_message"), 12),
        (("combi_names_a_hot_water_tank",), 13)):
        if p in ids: return f"D6-s11-{v:02d}"
    return "D6-s11-08" if p.startswith("wizard_") else "D6-s11-14"
# verifier judgement: executed behaviour is as measured, the sentence is nevertheless acceptable
NOT = {
 "aperture": "0.3 against 'a third' is a rounded bound (measured clip 0.3..2.0); pedantic",
 "reset_not_loaded_nothing_to_reset": "read with its next sentence ('fix what stopped it and try again') it means nothing can be reset now; pedantic",
 "thermal_only_setup": "the page does hold the raw model numbers; that 6 of its 13 fields are asked at no setup step changes nothing for the reader",
 "holiday_grammar_same": "same syntax is accepted and the text says the list replaces weekday/weekend, so day selectors are not promised",
 "setpoint_is_heating_target": "'heats toward' is a fair reading of a ceiling: 200 L/150 l per day reaches 55 and 65; only 500 L/50 l per day stops at 52.8",
 "run_opt_pipeline": "activation in off/comfort/boost mode is not something a reader of the action expects; the mode is the user's own condition",
 "solve_count": "at the default 30 min interval the plan is let go as the notice appears; at 15 min 'until recently' is early by 45 min and the next sentence states the hand-over rule",
 "blocked_days": "whole days rounded up (1 h late -> 1 day, 25 h -> 2) is a common convention",
 "reset_fresh_state": "the same description enumerates what each choice forgets and keeps; savings and billed peaks are not listed as forgotten",
 "quick_path_prefill_without_device": "'a heat pump device in this installation can answer' is modal and the next line says leave it empty to skip",
 "toggle_until_turned_off": "true as written: at the return time the switch is turned off (expire_override), and it applies until then",
 "silent_floor": "the form that raises this refusal bounds the fraction to >= 0.6, so 'fraction x max power' equals ceiling_kw for every enterable value",
}
rows = []
for o in out:
    p, c = o["probe"], checkname(o["probe"])
    assert o["uid"] in in_base, o["uid"]
    vb, ev = RB[c]
    hold = vb == "FALSE" and p not in NOT
    atm = o["uid"] in in_main and RM[c][0] == "FALSE" and p not in NOT
    why = NOT.get(p, ev)
    where = o["file"] + ":" + (o["keys"][0] if o["file"].endswith("nb.json") else str(o["keys"][0]))
    rows.append((finding(p), where, "HOLDS" if hold else "NOT", why, "yes" if atm else "no", p, o["text"]))
with open(os.path.join(here, "rows.tsv"), "w") as fh:
    fh.write("finding\twhere\tverdict\tevidence\tat_main\tcheck\tquote\n")
    for r in sorted(rows):
        fh.write("\t".join([r[0], r[1], r[2], " ".join(r[3].split())[:300], r[4], r[5], " ".join(r[6].split())]) + "\n")
VOTE = {  # vote, severity, finder number, my number, kind, owner, metric
 1: ("verify", "medium", "5 notices", "5/5 notice kinds stay after a fresh instance sees the condition ended", "behaviour", "coordinator.py, legionella.py, supply_hold.py"),
 2: ("verify", "medium", "22.59 K / 0.00 K", "one zone: floor losses 0.25 move the curve 24.99->34.29 C; house loss 0.4 leaves 24.99", "behaviour", "thermal_model.py"),
 3: ("verify", "medium", "16 of 32 refused", "digit-led second line refused 3/3, others 0/6", "behaviour", "grid_fee.py"),
 4: ("verify", "low", "19 placeholders", "nb install refusal carries English label and requirement", "behaviour", "services.py"),
 5: ("weaken", "low", "2 writes", "1 write of the heating mode in each of off and observe; 0 with no_cooling_circuit off", "text", "translations (supply_hold.py behaviour is opted in and stated by the no_cooling_circuit field)"),
 6: ("verify", "medium", "2 actions", "both actions store dhw_windows 07:00-09:00 over off 06:00-08:00; quiet-field control refused", "behaviour", "services.py"),
 7: ("weaken", "medium", "2 claims", "live idle reading 0.02 kW turns a 0.9 fraction cap 3.6 kW into 2.4 kW; the refusal-text half does not hold", "both", "quiet_windows.py"),
 8: ("verify", "low", "6 fields", "6/6 roles reach the wizard only from device entities at scale 1; no register route", "text", "translations nb.json / strings.json"),
 9: ("weaken", "low", "5 refusals", "5/5 refusal texts name a cause other than the injected one (4 need two entries or an undo point)", "behaviour", "services.py"),
 10: ("verify", "low", "5 reasons", "5/5: 30 min stated for 60 min levels; held 5 of 5 with 3 commands; ran 2.0 h for 3.0 h; warm reason at a 40 C ceiling; drift reason with exact sensors", "both", "sysid.py"),
 11: ("verify", "low", "4 texts", "warning logged, planner then plans (6-10),(17-22) learned windows", "text", "thermal_model.py"),
 12: ("verify", "low", "6 statements", "6/6 differ from the loader (developer-facing strings and one debug line)", "text", "store.py"),
 13: ("verify", "low", "6 languages", "combi overview lists 'Buffer tank: 500 L' and a 'Hot water tank' heading in 6 languages", "text", "topology.py"),
 14: ("weaken", "medium", "54 probes FAILS", None, "both", "translations; behaviour rows below"),
}
RERUN = {1: ("notices", "5", "4 (moves)"), 2: ("f_curve_zone_losses.py [--fix]", "22.59 K / 0.00 K", "0.00 / 7.97 K"),
 3: ("f_fee_rules_newline.py [--fix]", "16", "0"), 4: ("f_topology_splice.py [--fix]", "19", "0 English"), 5: ("f_off_writes_mode.py", "2", "0 with cooling circuit"),
 6: ("f_off_overlap.py [--fix]", "2", "1"), 7: ("f_false_rows.py silent [--perturb]", "2", "1"), 8: ("f_false_rows.py wizard [--perturb]", "6", "5"),
 9: ("f_false_rows.py services [--perturb]", "5", "4"), 10: ("f_false_rows.py sysid [--perturb]", "5", "4"), 11: ("f_dhw_fallback.py", "4", "0 with schedule off"),
 12: ("f_false_rows.py store [--perturb]", "6", "5"), 13: ("f_combi_heading.py", "6", "0 with separate tank"), 14: ("f_false_rows.py text [--perturb]", "54", "53")}
BEHAVIOUR14 = [
 "dso_edit_survives: config_flow._apply_dso_catalog rewrites an edited fee rule on the next save (medium)",
 "recovery_bought_cheapest: away.py gives the solve the full floor from step 0; 15 kWh bought at 10x price, 15 kWh in the next cheap 3 h (medium)",
 "cap_breach_on_sensors: coordinator/sensor publish no power_cap_breach_c; 137 entity reads, 0 carry it (medium)",
 "economy_never_below_15: away.solve_bands raises a 14 C minimum to 15 in Economy (low)",
 "restore_all_learners: coordinator snapshot omits the duty-switch learner (low)",
 "reset_menu_not_applied_nothing_changed: a refused reset leaves an undo point that the restore action then targets (low)",
 "storing_window_turns_on_dhw: options pre-fill save leaves dhw_enabled False (low)",
 "cooling_rewrite_every_5_min: without a power switch the mode is rewritten once per cycle only (low)",
 "block_all_with_length: all+extend with no live block does nothing (low)"]
votes = []
for n, (vote, sev, fnum, mnum, kind, owner) in VOTE.items():
    fid = f"D6-s11-{n:02d}"
    mine = [r for r in rows if r[0] == fid]
    holds = sum(r[2] == "HOLDS" for r in mine)
    st = collections.OrderedDict()
    for r in mine: st.setdefault(r[5], r[2])
    if n == 14:
        mnum = f"{sum(v == 'HOLDS' for v in st.values())} of {len(st)} statements do not hold in the code; {len(st) - sum(v == 'HOLDS' for v in st.values())} are acceptable"
    nh = [{"where": r[1], "quote": r[6], "why": r[3]} for r in mine if r[2] == "NOT"]
    am = sum(r[4] == "yes" for r in mine)
    attacks = [{"attack": "contention", "outcome": "counts/values from driven code; immune"},
               {"attack": "perturbation", "outcome": "moves as stated"},
               {"attack": "reachable in real Home Assistant", "outcome": {1: "entry reload keeps non-persistent issues; a HA restart clears them (workaround)",
                  2: "curve feeds the duty-control fallback write and opt-in flow-curve COP; not traced further", 3: "field is a multiline TextSelector, so two lines are enterable",
                  7: "needs a configured heat-pump power sensor and a silent window", 8: "wizard shows a field only when an entity was suggested; all six roles are name- or table-reachable",
                  9: "multi-entry cases need two heat pumps", 14: "stub-driven; no row depends on FakeHass executor or coroutine behaviour that was identified"}.get(n, "yes: production entry points, no stub-only behaviour identified")}]
    if n == 14:
        attacks.append({"attack": "perturbation validity", "outcome": "the group's only perturbation (SOLAR_APERTURE_MIN) moves the aperture row, which this verifier judges pedantic; it shows the harness is live, not that the other 53 are sound"})
    votes.append({"id": fid, "seat": "s11", "vote": vote, "severity": sev, "finder_number": fnum, "my_number": mnum,
        "metric_definition": "ledger sentences of the finding whose stated fact my own executed check contradicts and which a normal reader would not accept",
        "method": "own checks h.py, h2.py, h3.py, solve.py driving production symbols on base and main; rows.tsv",
        "rerun": {"command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/" + (RERUN[n][0] if RERUN[n][0].startswith("f_") else "f_false_rows.py " + RERUN[n][0]),
                  "result": RERUN[n][1], "perturbation_result": RERUN[n][2], "load1": "0.6-6.8", "thread_factor": "1.000-1.001"},
        "attacks": attacks, "sentences_total": len(mine), "sentences_hold": holds, "sentences_not_hold": nh, "sentences_not_checked": [],
        "still_at_main": "yes" if am == holds else ("partly" if am else "no"), "still_at_main_detail": f"{am} of {holds} holding sentences present and reproduced at d61fb33c",
        "kind": kind, "behaviour_rows": BEHAVIOUR14 if n == 14 else (sorted({r[5] for r in mine if r[2] == "HOLDS"}) if kind != "text" else []), "owner_module": owner})
json.dump(votes, open(os.path.join(here, "votes.json"), "w"), indent=1, ensure_ascii=False)
for v in votes: print(v["id"], v["vote"], v["severity"], v["sentences_hold"], "/", v["sentences_total"], v["still_at_main"], v["my_number"] if v["id"].endswith("14") else "")
