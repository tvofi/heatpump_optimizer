"""python bits.py OUT A B: the rows whose plans differ in any bit between two parts."""
import json
import sys
out, a, b = sys.argv[1:4]
A, B = ({(r["row"], r["v"]): r for r in map(json.loads, open(f"{out}/{t}.jsonl"))} for t in (a, b))
moved = [k for k in A if k in B and A[k]["plan"] != B[k]["plan"]]
print(f"### bits: {b} against {a}: {len(A)} solves, {len(moved)} with a plan that differs", *(f"\n   {k[0]} v{k[1]} | bill {A[k]['bill']} -> {B[k]['bill']} missed {A[k]['missed']} -> {B[k]['missed']} over {A[k]['over']} -> {B[k]['over']} under {A[k]['under']} -> {B[k]['under']}" for k in moved))
