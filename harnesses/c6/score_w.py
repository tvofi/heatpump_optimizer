#!/usr/bin/env python3
"""C1: score.py's docstring states the weight rule 'w = log2(1 + defect cost in hours) of the
register class the metric guards, 1.0 for a metric that guards none'. Count the score metrics
whose weight from score.weights() differs from that stated rule over weights.json (0 when the
docstring no longer states the rule). usage: score_w.py ROOT"""
import sys as _s; _s.dont_write_bytecode = True
import ast, json, math, sys
root = sys.argv[1]
sys.path.insert(0, root + "/tools/audit")
from archscore import score
doc = " ".join((ast.get_docstring(ast.parse(open(f"{root}/tools/audit/archscore/score.py").read())) or "").split())
stated = "w = log2(1 + defect cost in hours) of the register class the metric guards" in doc
spec = json.load(open(f"{root}/tools/audit/archscore/weights.json"))
rule = {m: spec["floor"] for m in score.SCORE_METRICS}
for c in spec["classes"].values():
    for m in c["metrics"]:
        rule[score.WEIGHT_KEY.get(m, m)] = math.log2(1 + c["cost_h"])
live = score.weights()
diff = [m for m in rule if abs(rule[m] - live[m]) > 1e-9]
for m in diff:
    print(f"{m}: stated rule {rule[m]:.3f}, score.weights() {live[m]:.3f}")
print(f"RESULT score_weight_rule_mismatch={len(diff) if stated else 0}")
