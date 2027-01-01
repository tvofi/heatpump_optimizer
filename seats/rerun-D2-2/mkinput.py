import json, os
H = os.environ["HOME"]; O = H + "/rerun-D2-2"
d = json.load(open(H + "/FINDINGS.json")); d = d if isinstance(d, list) else d["findings"]
def wrap(src, dst, cmd): return f"python3 {O}/rename.py {src} {dst} '{cmd}'"
# in the s2-twin harnesses both arms run at once: run = the control arm, perturb = the perturbed arm
arms = {"71": ("eta_control", "eta_clamped"), "72": ("nonfinite_nameplate", "nonfinite_map"),
        "73": ("poisoned_cop_control", "poisoned_cop_perturbed"), "75": ("abs_err_control", "abs_err_perturbed"),
        "76": ("cap_drop_humid_kw", "cap_drop_dry_pl0_kw"), "77": ("silent_cap_power_kw", "silent_cap_hz_kw"),
        "78": ("samples_high_rejected", "samples_low_accepted")}
for f in d:
    k = f["id"].split("-")[-1]; c = f["evidence"]["command"]
    if k == "01":
        f["judge_batch"] = {"run": c, "metric": "understated_max", "perturb": c + " --perturb",
                            "null": wrap("null_dry_max", "understated_max", c)}
    elif k == "74":
        f["judge_batch"] = {"run": c, "metric": "dhw_55_ratio", "perturb": f"PYTHONPATH=tests/hastub python3 {O}/lift74.py"}
    else:
        a, b = arms[k]; f["judge_batch"] = {"run": wrap(a, b, c), "metric": b, "perturb": c}
json.dump(d, open(O + "/INPUT.json", "w"), indent=1)
print(len(d))
