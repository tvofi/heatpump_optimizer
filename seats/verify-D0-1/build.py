"""Writes REPORT.json and REPORT.md from votes_a.py and votes_b.py. RUN python3 $HOME/verify-D0-1/build.py"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import votes_a, votes_b
V = sorted(votes_a.V + votes_b.V, key=lambda v: v["id"])
K = ["id", "vote", "severity", "value", "metric_definition", "method", "attacks", "reproduced", "independent_value", "reachable", "class", "seam_rule_enumerates"]
assert len(V) == 6 and all(set(v) == set(K) and all(v[k] not in ("", None) for k in K) for v in V)
json.dump({"unit": "verify-D0-1", "votes": [{k: v[k] for k in K} for v in V]}, open(H + "/REPORT.json", "w"), indent=1)
names = dict(zip(K, ["", "", "", "My number", "Metric", "Method", "Attacks and outcomes", "V1 reproduced", "V2 independent", "V3 reachable", "V3 class", "V3 seam rule"]))
out = ["# verify-D0-1: votes on six D0 findings, round 13", "",
       "Machine: 4 vCPU Linux container, 15 GB. Every figure is a deterministic count or cost, no timing is claimed; runs shared the box (load1 1.0 to 5.1, thread_factor 1.00).",
       "Harnesses: v2_open.py (races), v2_loop.py and v2_credit.py (closed loop), v2_dhw.py (01), v2_pins.py (73); v2common.py and arms.py are shared. Logs: logs/. Each header says how to run it.",
       "My first perturbation runs of 71, 72 and 74 set the variable on the wrong command and were stopped; logs/p_f71, p_f72 and p_f74 are the valid ones, and the second half of logs/v1_f71, v1_f72_73 and v1_f74 is not a perturbation.",
       "dbg.py is a leftover trace script, not evidence.", "",
       "| finding | vote | severity | my number |", "|---|---|---|---|"] + [f"| {v['id']} | {v['vote']} | {v['severity']} | {v['value']} |" for v in V]
for v in V:
    out += ["", f"## {v['id']}: {v['vote']}, {v['severity']}", ""] + [f"- **{names[k]}**: {v[k]}" for k in K[3:]]
open(H + "/REPORT.md", "w").write("\n".join(out) + "\n")
