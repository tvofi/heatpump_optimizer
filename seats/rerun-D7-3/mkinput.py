import json, os
H = os.environ["HOME"]
d = json.load(open(H + "/FINDINGS.json"))
L = d if isinstance(d, list) else d["findings"]
R = "dev/audit/rounds/round13/D7/"
# n: (harness, args, perturb args, metric)
T = {
 "01": ("s3/m8_card.mjs", "", "--perturb", "degree_targets_missent"),
 "02": ("s3/m8_rules.py", "--no-plans", "--no-plans --perturb", "weights_changed_by_learning_on"),
 "03": ("s3/m8_card.mjs", "", "--perturb", "running_powers_disagreeing"),
 "04": ("s3/m8_rules.py", "--no-plans", "--no-plans --perturb", "metered_disagreeing"),
 "05": ("s3/m8_card.mjs", "", "--perturb", "stale_verdicts_disagreeing"),
 "06": ("s3/m5_defrost.py", "", "--perturb", "points_lost"),
 "07": ("s3/m6_sentinel.py", "", "--perturb", "never_read_by_the_package"),
 "08": ("s3/m6_params.py", "", "--perturb", "parameters_ignored"),
 "09": ("s3/m9_worth.py", "", "--perturb", "valve_distinct_targets"),
 "10": ("s3/m5_slot_b.py", "features_inputs", "features_actuation --perturb", "slot_b_reads"),
 "11": ("s3/m6_orphans.py", "", "--perturb", "orphan_functions"),
}
for n, m in (("71", "no_living_doc_prose"), ("72", "no_direct_test_import")):
    T[n] = ("s3-twin/m5_added_modules.py", "", "--perturb", m)
for n, m in (("73", "unref_dataclass_fields"), ("74", "write_only_self_no_test"), ("75", "dead_locals"), ("76", "unused_ext_imports")):
    T[n] = ("s3-twin/m6_dead_code.py", "", "--perturb", m)
for n, m in (("77", "disagree_numeric_coercion"), ("78", "disagree_isinstance_bool"), ("79", "disagree_clamp_nan_order"), ("80", "disagree_leaf_sanitizers")):
    T[n] = ("s3-twin/m8_duplicated_shapes.py", "", "--perturb", m)
T["81"] = ("s3-twin/m9_special_cases.py", "", "--perturb", "sc_pre_floor_ha_shim")
for f in L:
    n = f["id"].rsplit("-", 1)[1]
    h, a, p, m = T[n]
    ex = "node" if h.endswith(".mjs") else "env PYTHONPATH=tests/hastub python3"
    c = lambda name, args: f'sh "$HOME/rerun-D7-3/runlog.sh" {name} {ex} {R}{h} {args}'.rstrip()
    jb = {"run": c(f"run{n}", a), "perturb": c(f"pert{n}", p), "metric": m, "tolerance": f["evidence"]["tolerance"]}
    if n == "09":
        jb["null"] = c("null09", a)
        jb["metric"] = m
    f["judge_batch"] = jb
json.dump(L, open(H + "/rerun-D7-3/INPUT.json", "w"), indent=1)
for i, part in enumerate((L[:8], L[8:15], L[15:]), 1):
    json.dump(part, open(f"{H}/work/d7/shard{i}.json", "w"))
print(len(L))
