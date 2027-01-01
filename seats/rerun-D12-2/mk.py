import json, os
H = os.environ["HOME"]
d = json.load(open(H + "/FINDINGS.json")); d = d if isinstance(d, list) else d["findings"]
# id suffix: metric, perturbed RESULT, null RESULT
M = {"01": ("saving_equal_energy_mean", "saving_measured_start_max", "saving_flat_max"),
     "02": ("entity_empty_told", "entity_dead_told", "none_booked_cost"),
     "03": ("homes_subscribed_second_planned", "homes_subscribed_first_planned", "homes_single_planned"),
     "04": ("two_kinds_unplanned", "one_kind_unplanned", "control_unplanned"),
     "05": ("unobservable", "unobservable_with_mode_key", "distinct_outputs_over_modes"),
     "71": ("inactive_issues", "gated_inactive_issues", "active_control_issues"),
     "72": ("disabled_slot_problems", "omitted_slot_problems", "omitted_slot_problems"),
     "73": ("mislabeled_sensor_problem", "pert_ctrl_problem", None),
     "74": ("multihome_rows_home0_empty", "multihome_rows_reordered", "single_home_control_rows"),
     "75": ("nan_gets_in_3_cycles", "valid_gets_in_3_cycles", "valid_gets_in_3_cycles"),
     "76": ("missing_entity_axes", "perturbed_levels", None),
     "77": ("blocked_currencies", "perturbed_blocked", "control_sek_eur_blocked"),
     "78": ("dhw_off_issues", "gated_dhw_off_issues", "dhw_on_control_issues")}
for x in d:
    metric, pert, null = M[x["id"].split("-")[-1]]
    h = x["evidence"]["harness_path"]
    pick = lambda src: f"python3 {H}/rerun-D12-2/pick.py {h} {src} {metric}"
    jb = {"run": x["evidence"]["command"], "perturb": pick(pert), "metric": metric,
          "tolerance": x["evidence"]["tolerance"]}
    if null:
        jb["null"] = pick(null)
    x["judge_batch"] = jb
json.dump(d, open(H + "/rerun-D12-2/INPUT.json", "w"), indent=1)
