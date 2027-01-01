#!/usr/bin/env python3
"""Round 13's own reading of the convergence measures this folder can answer.

    python3 dev/audit/rounds/round13/PLAN/convergence.py

A finding counts as product when the group that repairs it edits the package or the blueprints.
"""
import collections
import json
import pathlib

P = pathlib.Path(__file__).parent
plan = json.loads((P / "PLAN.json").read_text())
reg = {v["id"]: v for v in json.loads((P / "REGISTER.json").read_text())["verdicts"]}
roster = {g["group"]: g for g in json.loads((P / "roster/wave-r13-groups.json").read_text())["groups"]}
n = collections.Counter()
for t in plan["triage"]:
    v = reg[t["id"]]
    if v["verdict"] in ("verified", "weakened") and v["stop_rule_class"] == "bug":
        n["product" if roster[t["group"]]["class"] in ("production", "product") else "process", v["severity"]] += 1
for side in ("product", "process"):
    print(side, {s: n[side, s] for s in ("critical", "high", "medium", "low")})
m = collections.Counter()
for x in plan["moves"]:
    m.update(x["metrics"])
print("planned dS", plan["projected_dS"], "of", plan["target_dS"], "| largest share", f"{max(m.values()) / sum(m.values()):.0%}")
print("seams where a move is left:", sum("none" not in s["left"] and "nothing" not in s["left"] for s in plan["seam_search"]), "of", len(plan["seam_search"]))
