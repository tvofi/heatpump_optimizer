import json, os
h = os.path.expanduser("~")
F = json.load(open(h + "/FINDINGS.json"))
D = "dev/audit/rounds/round13/D7"
def c(h_, args=""):
    return f"PYTHONPATH=tests/hastub python3 {D}/{h_}{' ' + args if args else ''}"
def w(tag, new, old, cmd):
    return f'python3 "$HOME/rerun-D7-1/w.py" {tag} {new} {old} \'{cmd}\''
# id: (harness, metric, run_args, main_name, perturb(args, name) or None, null(args, name) or None)
S = {
 "D7-s1-01": ("s1/reach_runtime.py", "observed_beside_pairs_unlisted", "--perturb", None, None, None),
 "D7-s1-02": ("s1/protocol_rows.py", "protocol_rows", "base", "name_kept_on_protocol_declarations_base",
              ("declare", "name_kept_on_protocol_declarations_declare"), ("strip", "name_kept_on_protocol_declarations_strip")),
 "D7-s1-03": ("s1/unread.py", "unread_record_fields", "--perturb --ratchet", None,
              ("--perturb --ratchet", "unread_record_fields_perturbed"), None),
 "D7-s1-04": ("s1/foreign_private.py", "foreign_private_sites", "", None, ("", "foreign_private_sites_one_more"), None),
 "D7-s1-71": ("s1-twin/h_onespelling_indirection.py", "baseline_module_reach", "", None, ("", "perturbed_module_reach"), None),
 "D7-s1-72": ("s1-twin/h_static_callee_skip.py", "baseline_read_misbound", "", None, ("", "patched_read_misbound"), None),
 "D7-s1-73": ("s1-twin/h_dotted_view_seam.py", "baseline_seam_cut_total", "", None, ("", "dotted_all_seam_cut_total"), None),
 "D7-s1-74": ("s1-twin/h_const_dynamic_reads.py", "baseline_const_modules_over_50", "", None, ("", "expanded_const_modules_over_50"), None),
 "D7-s1-75": ("s1-twin/h_multiassigned_mutators.py", "baseline_multiassigned", "", None, ("", "with_attr_sub_mutations_multiassigned"), None),
}
for f in F:
    hp, metric, ra, main, pert, null = S[f["id"]]
    i = f["id"]
    jb = {"metric": metric, "tolerance": "exact",
          "run": w(i + "-run", metric, main or "__none__", c(hp, ra))}
    if pert:
        jb["perturb"] = w(i + "-perturb", metric, pert[1], c(hp, pert[0]))
    if null:
        jb["null"] = w(i + "-null", metric, null[1], c(hp, null[0]))
    f["judge_batch"] = jb
json.dump(F, open(h + "/rerun-D7-1/INPUT.json", "w"), indent=1)
