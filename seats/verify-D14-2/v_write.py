"""verify-D14-2: writes REPORT.json and REPORT.md from the votes below. Run: python3 v_write.py"""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; V = []
def v(i, vote, sev, value, metric, method, attacks, rep, ind, reach, cls, seam):
    V.append(dict(id="D14-s3-" + i, vote=vote, severity=sev, value=value, metric_definition=metric, method=method, attacks=attacks, reproduced=rep, independent_value=ind, reachable=reach, **{"class": cls}, seam_rule_enumerates=seam))
exec((H / "votes.py").read_text())
(H / "REPORT.json").write_text(json.dumps({"unit": "verify-D14-2", "votes": V}, indent=1))
N = {k: sum(x["vote"] == k for x in V) for k in ("verify", "weaken", "refute", "unresolved")}
M = ["# verify-D14-2: D14, 14 findings of seat D14-s3", "", "Counts: " + ", ".join(f"{k} {n}" for k, n in N.items()) + ".",
     "All runs on a shared 4-vCPU box, load1 2 to 9; counts and money are exact there, CPU ratios are provisional. My harnesses: `v_receipt.py`, `v_receipt_mc.py`, `v_gap.py`, `v_replay.py`, `v_mutants.sh`, `v_ledger.py`, `v_calls.py`, `v_seams.sh`.", ""]
for x in V:
    M += [f"## {x['id']}: {x['vote']}, {x['severity']}", ""] + [f"- **{k}**: {x[f]}" for k, f in (("My number", "value"), ("Metric", "metric_definition"), ("Method", "method"), ("Attacks", "attacks"), ("Reproduced (V1)", "reproduced"), ("Independent (V2)", "independent_value"), ("Reachable (V3)", "reachable"), ("Class (V3)", "class"), ("Seam rule (V3)", "seam_rule_enumerates"))] + [""]
(H / "REPORT.md").write_text("\n".join(M)); print(len(V), N, [x["id"] for x in V for k, y in x.items() if y in ("", None)])
