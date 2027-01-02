"""Reads rec.jsonl (head as it is) and cap.jsonl (commit 2's line) against each other. read.py"""
import json, os
from statistics import mean
D = os.path.dirname(os.path.abspath(__file__))
R = {(a, r["house"], r["day"], r["day_temp"], r["away"]): r for a in ("rec", "cap") for r in map(json.loads, open(f"{D}/{a}.jsonl"))}
T = {21: (21.0, 20.99, 20.98), 22: (22.0, 22.01, 22.02), 23: (23.0, 22.99, 22.98)}
for c in sorted({k[1:3] for k in R}):
    low = [k[3:] for k in R if k[0] == "rec" and k[1:3] == c and (k[3] <= 21 or k[4]) and ("cap", *k[1:]) in R]
    same = sum(R["rec", *c, *k]["hash"] == R["cap", *c, *k]["hash"] for k in low)
    print(c, f"21 and below and away: {same} of {len(low)} the same to the bit;", "19.5/20/21/away", [R["rec", *c, *k]["hash"] == R["cap", *c, *k]["hash"] for k in ((19.5, False), (20.0, False), (21.0, False), (21.0, True)) if ("cap", *c, *k) in R and ("rec", *c, *k) in R])
    for a in ("rec", "cap"):
        for t in (22, 23):
            if all((a, *c, x, False) in R for x in T[t] + T[21]):
                m = lambda u, f: mean(R[a, *c, x, False][f] for x in T[u])
                lo = [R[a, *c, x, False]["room"] for x in T[21]]
                print("   ", a, t, "room %+.2f K (21 spreads %.3f) paid %+.1f %%" % (m(t, "room") - m(21, "room"), max(lo) - min(lo), 100 * m(t, "paid") / m(21, "paid") - 100),
                      "under %+.2f over %+.2f miss %+.2f" % tuple(m(t, f) - m(21, f) for f in ("under", "over", "miss")), "failed", sum(R[a, *c, x, False]["failed"] for x in T[t]))
