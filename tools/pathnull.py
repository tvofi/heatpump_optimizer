"""pathnull.py <base> <arm> <eps10> <eps9> [<rows>]: per row the arm's cost move beside the solver-path null (same law, heat scaled 1+-1e-9..10)."""
import json, sys
def rows(f):
    d = json.load(open(f)); d = d.get("rows", d)
    return d if isinstance(d, dict) else {r.get("row") or r.get("name"): r for r in d}
b, a, e1, e2 = map(rows, sys.argv[1:5])
key = next(k for k in ("cost", "judge_cost", "cost_judge") if k in next(iter(b.values())))
dh = [k for k in next(iter(b.values())) if k.endswith("_dh")]
for r in b:
    if r not in a: continue
    d = lambda x: 100 * (x[r][key] - b[r][key]) / max(abs(b[r][key]), 1e-9)
    n = max(abs(d(e1)), abs(d(e2)))
    w = {k: round(a[r][k] - b[r][k], 3) for k in dh if abs(a[r][k] - b[r][k]) > 0.01}
    if abs(d(a)) > 0.005 or w: print(f"{r:42s} cost {d(a):+6.2f}%  path null {n:5.2f}%  {'PASS' if abs(d(a)) >= 1 and abs(d(a)) > 2*n else '-'} {w or ''}")
