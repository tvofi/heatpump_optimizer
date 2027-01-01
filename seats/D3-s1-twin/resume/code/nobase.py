import json, sys, collections
sys.path.insert(0, "@ROOT@/bin")
import d3_runner as R

W = "@ROOT@/work/"
base = {r["script"] for r in R.rows_of(W + "base.jsonl")}
clo = R.closures()
print("no clean run:", [s for s in sorted(clo) if s.endswith(".py") and s not in base])
rows = R.rows_of(W + "rows.jsonl")
print("rows of scripts with no clean run:", dict(collections.Counter((r["script"], r["status"]) for r in rows if r["script"] not in base)))
