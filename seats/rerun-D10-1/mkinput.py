import json, os
H = os.environ["HOME"]; O = H + "/rerun-D10-1"
d = json.load(open(H + "/FINDINGS.json")); d = d if isinstance(d, list) else d["findings"]
BS = "PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 dev/audit/rounds/round13/D10/s1-twin/bronze_silver_checks.py"
twin = {"71": ("appropriate_polling_flow_fields", "appropriate-polling"), "72": ("config_flow_name_field_present", "config-flow-name"),
        "73": ("required_price_entity_in_options", "price-entity-data"), "74": ("reauth_accepts_other_account", "reauth-mismatch"),
        "75": ("action_setup_shape_violations", "action-setup-shape"), "76": ("unpinned_manifest_requirements", "manifest-exact-pins"),
        "77": ("redundant_platform_in_unique_id", "unique-id-strip")}
def wrap(src, dst, cmd): return f"python3 {O}/rename.py {src} {dst} '{cmd}'"
for f in d:
    k = f["id"].split("-")[-1]; c = f["evidence"]["command"]
    if k == "01":
        f["judge_batch"] = {"run": c, "metric": "fail_warnings_dhw", "perturb": wrap("perturbed_warnings_dhw", "fail_warnings_dhw", c),
                            "null": wrap("control_healthy_warnings_dhw", "fail_warnings_dhw", c)}
    elif k == "02":
        f["judge_batch"] = {"run": c, "metric": "missed_reauth", "perturb": wrap("perturbed_missed_reauth", "missed_reauth", c),
                            "null": wrap("control_503_auth", "missed_reauth", c)}
    elif k in twin:
        m, p = twin[k]; f["judge_batch"] = {"run": c, "metric": m, "perturb": f"{BS} --perturb {p}"}
    else:
        s = "$HOME/venv-typing/bin/python3 dev/audit/rounds/round13/D10/s1-twin/typing_ruler_stubs_check.py"
        f["judge_batch"] = {"run": s, "metric": "check_pins_accepts_shadowed_env", "perturb": s + " --perturb drop-shadow-stubs"}
json.dump(d, open(O + "/INPUT.json", "w"), indent=1)
json.dump([f for f in d if not f["id"].endswith("78")], open(H + "/work/in1.json", "w"))
json.dump([f for f in d if f["id"].endswith("78")], open(H + "/work/in2.json", "w"))
print(len(d))
