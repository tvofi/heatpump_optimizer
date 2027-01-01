import json, os
h = os.path.expanduser("~"); F = json.load(open(h + "/FINDINGS.json"))
D = "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/"
A = {"01": ("A", "duplication_copies"), "02": ("B", "literal_clone_copies"), "03": ("C", "params_over_10"), "04": ("C", "private_cross_module"), "05": ("D", "card_rule_copies")}
T = {"71": ("c5_view_blindspot", "baseline_private_reach", "mode_view_rewrite_private_reach", "patched_c5_mode_view_private_reach"),
     "72": ("literal_clones_unsound_inline", "baseline_total", "patched_local_specs_total", "control_local_hop_value"),
     "73": ("c3_duplication_census", "gapped_copies", "adjacent_copies", "after_removing_dead_held_limits_copies"),
     "74": ("layering_rank0_glue", "layer_violations", "typed_hass_layer_violations", "null_control_drift_violations"),
     "75": ("private_cross_census", "private_cross_module", "renamed_private_cross_module", "pin_is_free_call_sites"),
     "76": ("target_headroom", "dup_zero_share_of_target", "dup_one_share_of_target", "base_dup_share_of_target"),
     "77": ("genuine_literal_clones", "total_copies", "defrost_dedup_total", "distinct_or_idiom_copies"),
     "78": ("gate_selftest_no_git", "unpatched_raised", "patched_failed", "patched_passed")}
for f in F:
    i, k = f["id"], f["id"][-2:]
    jb = {"tolerance": f["evidence"]["tolerance"]}
    if k in A:
        arm, m = A[k]
        jb["metric"] = m
        jb["run"] = f'python3 "$HOME/rerun-D7-4/wa.py" {i}-run {arm} {m} 0'
        jb["perturb"] = f'python3 "$HOME/rerun-D7-4/wa.py" {i}-perturb {arm} {m} 1'
    else:
        h_, m, p, n = T[k]
        w = lambda tag, new, old: f"python3 \"$HOME/rerun-D7-4/w.py\" {i}-{tag} {new} {old} '{D}{h_}.py'"
        jb["metric"] = m
        jb["run"], jb["perturb"], jb["null"] = w("run", m, "__none__"), w("perturb", m, p), w("null", m, n)
    f["judge_batch"] = jb
json.dump(F, open(h + "/rerun-D7-4/INPUT.json", "w"), indent=1)
