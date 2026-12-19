"""Append/replace one batch3 verdict row: python3 _b3row.py '<json>' (keyed by anchor+new)."""
import json, sys, os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "batch3_verdicts.jsonl")
KEYS = ["anchor", "line", "new", "verdict", "reason", "probe", "probe_command", "orig_reading",
        "mutant_reading", "null_reading", "should_have_failed", "slow_script_coverage", "consequence", "severity"]
row = json.loads(sys.argv[1])
src = {(m["line"], m["new"]): m for m in json.load(open(os.path.join(os.path.dirname(P), "batch3.json")))}
m = src[(row["line"], row["new"])]
row["anchor"] = m["anchor"]
full = {k: row.get(k) for k in KEYS}
rows = []
if os.path.exists(P):
    rows = [json.loads(l) for l in open(P) if l.strip()]
rows = [r for r in rows if not (r["anchor"] == full["anchor"] and r["new"] == full["new"])] + [full]
with open(P, "w") as fh:
    for r in rows:
        fh.write(json.dumps(r) + "\n")
print(len(rows), "rows")
