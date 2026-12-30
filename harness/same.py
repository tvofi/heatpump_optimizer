import json, sys
a, b = ({(r["label"], r["rep"]): r for r in map(json.loads, open(f))} for f in sys.argv[1:3])
bad = [k for k in a if any(a[k][f] != b.get(k, {}).get(f) for f in ("plan", "evals", "steps", "batches", "rows", "cost", "obj"))]
print(f"{len(a)} against {len(b)} solves; not equal to the bit in plan, objective, cost, evaluations, batches and rows: {len(bad)} {bad[:5]}")
