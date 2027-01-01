import json, os
H = os.path.expanduser("~")
D = H + "/rerun-D16-3"
fs = json.load(open(H + "/FINDINGS.json"))
for f in fs:
    n = f["id"].rsplit("-", 1)[1]
    base = f"PYTHONPATH=tests/hastub python3 $HOME/rerun-D16-3/w.py {n} %s {f['evidence']['harness_path']}"
    f["judge_batch"] = {"run": base % "main", "perturb": base % "perturb", "metric": "v", "tolerance": "exact"}
    if f.get("null_control"):
        f["judge_batch"]["null"] = base % "null"
json.dump(fs, open(D + "/INPUT.json", "w"), indent=1)
json.dump(fs[:7], open(D + "/s1.json", "w"))
json.dump(fs[7:], open(D + "/s2.json", "w"))
print(len(fs))
