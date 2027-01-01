import json, os
H = os.path.expanduser("~")
D = H + "/rerun-D4-2"
fs = json.load(open(H + "/FINDINGS.json"))
for f in fs:
    n = f["id"].rsplit("-", 1)[1]
    h = f["evidence"]["harness_path"]
    base = f"PYTHONPATH=tests/hastub python3 $HOME/rerun-D4-2/w.py {n} %s {h}"
    jb = {"run": base % "main", "perturb": base % "perturb", "metric": "v", "tolerance": "exact"}
    if f.get("null_control") and n not in ("05",):
        jb["null"] = base % "null"
    f["judge_batch"] = jb
json.dump(fs, open(D + "/INPUT.json", "w"), indent=1)
json.dump(fs[:9], open(D + "/s1.json", "w"))
json.dump(fs[9:], open(D + "/s2.json", "w"))
print(len(fs))
