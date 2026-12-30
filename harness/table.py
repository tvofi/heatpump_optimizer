"""table.py <old> <head> <new>: per scenario the CPU ms, split of head over old into evaluations and cost per evaluation, and the patch. Medians."""
import json, sys, statistics as st
from collections import defaultdict
D = []
for f in sys.argv[1:4]:
    d = defaultdict(list)
    for r in map(json.loads, open(f)): d[r["label"]].append(r)
    D.append(d)
m = lambda rs, k: st.median(r[k] for r in rs)
print("| scenario | old CPU ms | head | patch | evals old | evals head = patch | more work | dearer per eval, head | dearer per eval, patch | ms/batch old | head | patch | patch/head | patch/old |\n|" + "---|" * 14)
S = [0, 0, 0]
for l in D[0]:
    o, h, n = (d[l] for d in D); c = [m(x, "cpu") for x in (o, h, n)]; S = [a + b for a, b in zip(S, c)]
    e = o[0]["evals"], h[0]["evals"]; b = [m(x, "batch_ms") / max(1, x[0]["batches"]) for x in (o, h, n)]
    if n[0]["evals"] != e[1]: print("EVALS DIFFER", l)
    print(f"| {l} | {c[0]:.0f} | {c[1]:.0f} | {c[2]:.0f} | {e[0]} | {e[1]} | {e[1]/e[0]:.2f} | {c[1]/e[1]/(c[0]/e[0]):.2f} | {c[2]/e[1]/(c[0]/e[0]):.2f} | {b[0]:.2f} | {b[1]:.2f} | {b[2]:.2f} | {c[2]/c[1]:.2f} | {c[2]/c[0]:.2f} |")
print(f"| sum | {S[0]:.0f} | {S[1]:.0f} | {S[2]:.0f} | | | | | | | | | {S[2]/S[1]:.2f} | {S[2]/S[0]:.2f} |")
