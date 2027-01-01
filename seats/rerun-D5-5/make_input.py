import json, os
src = json.load(open(os.path.expanduser("~/FINDINGS.json")))
src = src if isinstance(src, list) else src["findings"]
for f in src:
    cmd = f["evidence"]["command"]
    assert "claims.py --only " in cmd, (f["id"], cmd)
    f["judge_batch"] = {"run": cmd, "perturb": cmd + " --perturb", "metric": "false_units_total", "tolerance": "exact"}
json.dump(src, open("INPUT.json", "w"), indent=1, ensure_ascii=False)
print(len(src))
