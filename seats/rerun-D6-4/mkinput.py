import json, os
H = os.environ["HOME"]
d = json.load(open(H + "/FINDINGS.json"))
L = d if isinstance(d, list) else d["findings"]
R = "dev/audit/rounds/round13/D6/"
W = lambda name, cmd: f'sh "$HOME/rerun-D6-4/runlog.sh" {name} {cmd}'
PY = "env PYTHONPATH=tests/hastub python3 " + R
T = {"s8-01": (PY + "s8/claims.py sv", "sv_false"), "s8-02": (PY + "s8/claims.py card", "card_false"),
     "s8-03": (f'env NODE_PATH="$HOME/pwlane/node_modules" PLAYWRIGHT_BROWSERS_PATH="$HOME/.cache/pw-browsers" node {R}s8/picture_fill.mjs', "black_boxes"),
     "s9-01": (PY + "s9/probes.py", "da_contradicted"), "s9-02": (PY + "s9/probes.py", "curve_contradicted"),
     "s9-03": (PY + "s9/probes.py", "automations_contradicted"), "s9-04": (PY + "s9/probes.py", "index_contradicted"),
     "s10-06": (f"env PYTHONPATH=tests/hastub:tests:custom_components python3 {R}s10/count_scan.py", "stale_counts_missed")}
for f in L:
    k = f["id"][3:]
    if k in T:
        cmd, m = T[k]
        n = k.replace("-", "")
        jb = {"run": W("run" + n, cmd), "perturb": W("pert" + n, cmd + " --perturb"), "metric": m,
              "tolerance": f["evidence"]["tolerance"]}
        if k.startswith("s9"):
            jb["null"] = W("null" + n, cmd + " --perturb")
        f["judge_batch"] = jb
json.dump(L, open(H + "/rerun-D6-4/INPUT.json", "w"), indent=1)
json.dump(L, open(H + "/work/d6/all.json", "w"))
print(len(L))
