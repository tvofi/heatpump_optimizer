"""D14-s3 M1/M2/M5: consistency of the class ledger with itself, the tree and the finding schema.
Metric: count of ledger rows breaking one rule (total != len(instances), per_round sum, detector/barrier path missing, status vs barrier, schema enum).
Command: python3 dev/audit/rounds/round13/D14/s3/ledger_check.py [ledger.json]
Hooks: dev/audit/config/bugclasses.json through tools/audit/enumerate.py:d14. Perturbation: pass an edited copy.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; any machine; counts only."""
import json, re, sys, pathlib, os
R = pathlib.Path(__file__).resolve().parents[6]
L = json.loads(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else R / "dev/audit/config/bugclasses.json").read_text())
C = {k: v for k, v in L.items() if isinstance(v, dict) and v.get("status")}
S = json.dumps(json.loads((R / "dev/audit/config/finding.schema.json").read_text()))
bad = {k: [] for k in ("total", "per_round", "max", "rounds", "path", "status_barrier", "enum")}
for k, v in C.items():
    n = len(v["instances"]); pr = v["per_round"] or {}
    if v["total"] != n: bad["total"].append((k, v["total"], n))
    if sum(pr.values()) != v["total"]: bad["per_round"].append((k, sum(pr.values()), v["total"]))
    if (max(pr.values()) if pr else 0) != v["max_per_round"]: bad["max"].append((k, v["max_per_round"]))
    if v["status"] == "barriered" and not v["barrier"]: bad["status_barrier"].append((k, "barriered, no barrier"))
    if v["status"] == "detector" and not v["detector"]: bad["status_barrier"].append((k, "detector, none"))
    if v["status"] == "open" and v["barrier"]: bad["status_barrier"].append((k, "open, has barrier"))
    if f'"{k}"' not in S: bad["enum"].append(k)
    for f in ("detector", "barrier"):
        for p in set(re.findall(r"(?<![\w/.])(?:tests|tools|dev|custom_components|\.github|\.claude)/[\w./-]+\.(?:py|mjs|json|sh|js|yml|md|tsv)", str(v[f] or ""))):
            if not (R / p).exists(): bad["path"].append((k, f, p))
print("RESULT classes=%d classes" % len(C))
for k, v in bad.items(): print(f"RESULT bad_{k}={len(v)} rows", v[:12])
last = {}
for k, v in C.items():
    for r in v["per_round"] or {}: last.setdefault(r, []).append(k)
for r in sorted(last, key=lambda x: int(re.sub(r"\D", "", x) or 0)): print(f"RESULT classes_gaining_in_{r}={len(last[r])} classes")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
