import json, os
H = os.environ["HOME"]; O = H + "/rerun-D2-4"
d = json.load(open(H + "/FINDINGS.json")); d = d if isinstance(d, list) else d["findings"]
# id: metric, regex, field, flag, null (regex, field)
S = {"01": ("amp", r"power\..*amplification.*", "2", "--gain1", (r"heat\.plain\.amplification.*", "2")),
 "02": ("rate_ratio", r"ratio\.step0\.5\.white0\.mean.*", "0", "--count-flat", (r"ratio\.step0\.white0\.mean.*", "0")),
 "03": ("scale", r"moved\.outlet\.published_scale_at_reload", "-", "--row", (r"control\.honest_probe\.scale", "-")),
 "04": ("top_ratio", r"censored\.min_top_ratio", "-", "--tol 0.6", (r"uncensored\.top_ratio", "-")),
 "05": ("violations", "violations", "-", "--guard", None),
 "71": ("ua_err", "cop_bias_p20_ua_err_pct", "-", "--perturb", ("slab_clean_ua_err_pct", "-")),
 "72": ("drop_ratio", "quant_attenuation_drop_ratio", "-", "--perturb", ("quant_attenuation_clean", "-")),
 "73": ("n30_err", "aperture_const_clean_n30_err_pct", "-", "--perturb", ("aperture_white_ua100_cop100_scale", "-")),
 "74": ("return_swapped", r".*return.*_swapped_count", "-", "--perturb", None),
 "75": ("due_replayed", "external_station_scenB_due_replayed", "-", "--perturb", None),
 "76": ("admitted_kwh", "external_station_scenC2_frozen_open_admitted_kwh", "-", "--perturb", None),
 "77": ("basis", "pump_est_no_heat_entity_heat_loss_basis_earned", "-", "--perturb", None),
 "78": ("violations", "violations", "-", "--perturb", None),
 "79": ("blocked", "post_lift_blocked_at_276", "-", "--perturb", None)}
def w(tag, rx, fld, out, cmd): return f"python3 {O}/pick.py {tag} '{rx}' {fld} {out} '{cmd}'"
for f in d:
    k = f["id"].split("-")[-1]; c = f["evidence"]["command"]; m, rx, fld, flag, null = S[k]
    j = {"run": w(k + "-run", rx, fld, m, c), "metric": m, "perturb": w(k + "-pert", rx, fld, m, f"{c} {flag}")}
    if null: j["null"] = w(k + "-null", null[0], null[1], m, c)
    f["judge_batch"] = j
json.dump(d, open(O + "/INPUT.json", "w"), indent=1)
ids = sorted(d, key=lambda f: f["id"])
json.dump(ids[:7], open(H + "/work/in1.json", "w")); json.dump(ids[7:], open(H + "/work/in2.json", "w"))
print(len(d), [f["id"] for f in ids[:7]])
