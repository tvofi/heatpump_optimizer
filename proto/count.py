"""Rows of plant.out that get worse than a reference, per rule; paired on the same plant draws, so the null
(a rule against itself) moves by exactly 0. python3 count.py plant.out"""
import re, sys
B = dict(under=0.25, over=0.10, cost_mean=0.30, cost_cheap=0.30, starts=1.0)
KEYS = ("under", "over", "cost_mean", "cost_cheap", "starts", "stop", "off")
rows = [l for l in open(sys.argv[1]) if l[1:4] == "way"]
right = lambda l: "4way open" in l or "3way shut" in l
def cell(l, lab): return dict(zip(KEYS, map(float, re.search(r"\| " + lab + r" +([^|]+)", l)[1].split())))
for ref, lab in (("today", "today"), ("today", "draw"), ("today", "after"), ("driven", "after")):
    bad = {l.split("|")[0].strip(): [f"{k} {cell(l, ref)[k]:g}->{cell(l, lab)[k]:g}" for k in B if cell(l, lab)[k] > cell(l, ref)[k] + B[k]] for l in rows}
    by = {k: sum(any(w.startswith(k + " ") for w in v) for v in bad.values()) for k in B}
    print(f"{lab} against {ref}: rows worse by measure {by}; plumbing right only { {k: sum(any(w.startswith(k + ' ') for w in bad[l.split('|')[0].strip()]) for l in rows if right(l)) for k in B} } of {len(rows)} / {sum(map(right, rows))}")
    if lab == "after":
        for k, v in bad.items():
            v = [w for w in v if not (ref == "driven" and w.startswith("starts"))]
            if v: print("   ", k, "; ".join(v))
for k in ("under", "over", "cost_mean", "cost_cheap", "starts", "off"):
    print(f"summed {k:10s}", {lab: round(sum(cell(l, lab)[k] for l in rows), 1) for lab in ("driven", "today", "draw", "after")})
