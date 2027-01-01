import json, os
H = os.environ["HOME"]
d = json.load(open(H + "/FINDINGS.json"))
d = d if isinstance(d, list) else d.get("findings", d)
W = H + "/rerun-D12-3/relabel.py"
def lab(old, new, cmd):
    return f"python3 {W} {old} {new} -- '{cmd}'"
METRIC = {"D12-s3-01": "idle_misbooked_kwh", "D12-s3-02": "over_nameplate_max",
          "D12-s3-71": "failing_checks", "D12-s3-72": "admitted", "D12-s3-73": "leaks",
          "D12-s3-74": "lost_first_boost", "D12-s3-75": "misattributed_roles", "D12-s3-76": "reached_only"}
out = []
for f in d:
    i, cmd, m = f["id"], f["evidence"]["command"], METRIC[f["id"]]
    tol = f["evidence"]["tolerance"]
    if i in ("D12-s3-01", "D12-s3-02"):
        jb = {"run": cmd, "perturb": cmd + " --perturb", "metric": m, "tolerance": tol}
        if i == "D12-s3-01":
            jb["null"] = lab("null_duty_entity_misbooked", m, cmd + " --null")
        else:
            jb["null"] = lab("null_metered", m, cmd)
    else:
        jb = {"run": cmd, "perturb": lab("perturbed_" + m, "baseline_" + m, cmd), "metric": "baseline_" + m, "tolerance": tol}
    out.append({**f, "judge_batch": jb})
json.dump(out, open(H + "/rerun-D12-3/INPUT.json", "w"), indent=1)
json.dump([x for x in out if x["id"] != "D12-s3-76"], open(H + "/work/input_a.json", "w"), indent=1)
json.dump([x for x in out if x["id"] == "D12-s3-76"], open(H + "/work/input_b.json", "w"), indent=1)
