#!/usr/bin/env python3
"""D14.M1/M5 over every class of the ledger: is each entry's status what the tree carries?
Metric: classes whose status, counts, named paths or gate home contradict the tree (one row per class).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ledger_check.py
Hooks: dev/audit/config/bugclasses.json entries against tests/run.sh, .github/workflows and class_ratchet.json.
Perturbation: drop one instance from an entry in memory: contradictions +1 (printed as perturbed).
Baseline 9b111749abb5; pure read. Counts, contention-immune.
"""
import copy, json, re
from pathlib import Path
L = json.load(open("dev/audit/config/bugclasses.json")); R = json.load(open("dev/audit/config/class_ratchet.json"))["classes"]
gate = Path("tests/run.sh").read_text() + "".join(p.read_text() for p in Path(".github/workflows").glob("*.yml"))
K = {k: v for k, v in L.items() if isinstance(v, dict) and "status" in v}
paths = lambda t: set(re.findall(r"(?:tests|tools|dev|custom_components|\.github)/[\w./-]+?\.(?:py|mjs|sh|json|yml|md)\b", t))
# a barrier's prose names its file by path, by basename or by module (merge_train.classify)
names = lambda t: set(re.findall(r"[\w-]+\.(?:py|mjs|sh)\b", t)) | {m + ".py" for m in re.findall(r"\b([a-z_]{6,})\.[a-z_]+", t)}
def judge(k, v):
    bad = []
    if len(v.get("instances", [])) != v.get("total"): bad.append("total")
    if sum(v.get("per_round", {}).values()) != v.get("total"): bad.append("per_round")
    d, b = str(v.get("detector") or ""), str(v.get("barrier") or "")
    miss = [p for p in paths(d + " " + b) if not Path(p).exists()]
    if miss: bad.append(f"missing {miss}")
    st = v["status"]
    if st == "barriered" and not b: bad.append("barriered without barrier")
    if st == "detector" and not d: bad.append("detector without command")
    if st in ("open", "prototype-only") and b: bad.append(f"{st} with a barrier")
    if st == "barriered" and not any(n in gate for n in names(d + " " + b)): bad.append("no barrier file named by run.sh or a workflow")
    return bad
n = 0
for k, v in sorted(K.items()):
    b = judge(k, v); n += bool(b)
    print(f"CLASS {k} status={v['status']} total={v.get('total')} detector={'yes' if v.get('detector') else 'none'} ratcheted={k in R} {b or 'ok'}")
p = copy.deepcopy(K); k0 = next(k for k in sorted(p) if p[k].get("instances") and not judge(k, p[k])); p[k0]["instances"].pop()
print(f"RESULT classes={len(K)} count\nRESULT contradictions={n} count\nRESULT perturbed={sum(bool(judge(k, v)) for k, v in p.items())} count")
print("RESULT barriered_without_detector_command=%d count" % sum(v["status"] == "barriered" and not v.get("detector") for v in K.values()))
