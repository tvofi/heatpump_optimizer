import json, os
H = os.environ["HOME"]
inp = json.load(open("INPUT.json"))
rows = json.load(open("rows.json")); rows = rows if isinstance(rows, list) else rows["rows"]
R = {r["id"]: r for r in rows}
NA = "not an aggregate"
arith = lambda n: f"{n} (by arithmetic: one counted item dropped; harness prints no leave-one-out arm)"
# perturbation, perturbed, null, null_value, leave_one_out, note
D = {
"01": ("moved", "measured_start 0.00 to 1.52 %; cap 14 kW 5.31 to 36.63 %", "holds", "flat prices -70.54 to -10.82 %", "-24.72 % (printed by the harness, mean with most favourable cell dropped)",
       "batch wrote wrong-direction/void comparing only measured_start max 1.52 (crosses zero) with -27.91; the range equals the finding's observed_value; measured_start mean is not printed. saving_equal_energy_min/max -43.86/-14.65, cells 6 of 8"),
"02": ("moved", "entity_dead_told 2", "holds", "none_booked_cost 4.62 SEK, none_price_published 1", NA, "entity_empty_booked_cost 0.0 SEK for 2.8 kWh"),
"03": ("moved", "homes_subscribed_first_planned 1", "holds", "homes_single_planned 1", NA, "boolean"),
"04": ("moved", "one_kind_unplanned 0 of 18", "holds", "0 of 31 (one kind 0/18, no valve 0/10, control 0/3)", arith(19), "two_kinds_unplanned 20 of 30: manual 5/5, smart read 10/10, smart write 5/5, no valve 0/10"),
"05": ("moved", "unobservable_with_mode_key 36; inert_list_levels_written_as_list 0", "holds", "distinct_outputs_over_modes 4 of 5", arith(40), "levels 240; the finding's title says 42 of 240; harness prints unobservable 41 and inert_list_levels 1"),
"71": ("moved", "gated_inactive_issues 0", "holds", "active_control_issues 3", arith(2), "pv_export_when_off 9.9 ungated, 0.1 gated; gate is the harness's in-memory hook"),
"72": ("moved", "omitted_slot_problems 0", "holds", "omitted_slot_problems 0 (same arm as the perturbation)", arith(6), "silent_control_slots 4"),
"73": ("moved", "pert_ctrl_problem 1 (compared with 0 recorded in the shadow arm: missed_ctrl_problem 1)", "not stated", "finding has no null control", NA,
       "batch wrote not-moved/void comparing pert_ctrl_problem 1 with the row metric mislabeled_sensor_problem 1, a different arm; the perturbed arm's quantity is the control-entity problem, absent in the shadow arm and present when perturbed"),
"74": ("moved", "multihome_rows_reordered 192", "holds", "single_home_control_rows 192", NA, "null_container_attr_errors 3"),
"75": ("moved", "valid_gets_in_3_cycles 2", "holds", "valid_gets_in_3_cycles 2 (same arm as the perturbation)", arith(5), "out_of_range_sent_lat 999.00; malformed_hass_lat_value_error 1"),
"76": ("moved", "perturbed_levels 246 from baseline_levels 240", "not stated", "finding has no null control", arith(2), "batch compared 246 with missing_entity_axes 3; the like-for-like pair is 240 and 246"),
"77": ("moved", "perturbed_blocked 0", "holds", "control_sek_eur_blocked 0", arith(12), "currencies_checked 20"),
"78": ("moved", "gated_dhw_off_issues 0", "holds", "dhw_on_control_issues 1; sibling_on_control_issues 2", NA, "the gate is re-implemented inside the harness, not in production code"),
}
out = []
for f in inp:
    i = f["id"]; r = R[i]; p, pv, n, nv, loo, note = D[i.split("-")[-1]]
    exp = f["evidence"]["value"]; got = float(r["got"])
    tol = f["evidence"]["tolerance"]
    ok = abs(got - exp) <= (abs(exp) * 0.05 if "%" in tol else 0)
    out.append({"id": i, "reproduced": "yes" if ok else "no", "expected": exp, "got": got, "tolerance": tol,
      "perturbation": p, "perturbed": pv, "null": n, "null_value": nv, "leave_one_out": loo,
      "load1": float(r["load1"]), "thread_factor": float(r["thread_factor"]), "how": "hand",
      "command": f["judge_batch"]["run"],
      "note": note + "; expected is the finding's evidence value (batch could not parse one from the header); arms taken from the batch run; tree unchecked (tree is not a git worktree)"})
json.dump({"unit": "rerun-D12-2", "rows": out}, open("REPORT.json", "w"), indent=1)
from collections import Counter
print(Counter(o["reproduced"] for o in out))
