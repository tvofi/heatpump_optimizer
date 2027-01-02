"""lv.py ARM FILES...: replanned days of ARM against base, each row the mean over the nudges both have, beside each tree's own spread (max - min)."""
import json
import math
import sys
R = {}
for f in sys.argv[2:]:
    for line in open(f):
        r = json.loads(line)
        if r["label"] in ("base", sys.argv[1]):
            R[r["label"] != "base", r["day"], r["house"], r["nudge"]] = r
for day in sorted({k[1] for k in R}):
    diffs, inside, n = [], 0, 0
    print(f"{day}: house | nudges | settled before, change | spread before, after | paid change | peak kW | cold K h | missed K h | over K h | room K | work")
    for h in sorted({k[2] for k in R if k[1] == day}):
        ks = [k for k in range(9) if (False, day, h, k) in R and (True, day, h, k) in R]
        if not ks:
            continue
        B, S = ([R[a, day, h, k] for k in ks] for a in (False, True))

        def m(V, c):
            return sum(v[c] for v in V) / len(V)

        def w(V):
            return max(v["settled"] for v in V) - min(v["settled"] for v in V)
        d = m(S, "settled") - m(B, "settled")
        diffs += [s["settled"] - b["settled"] for s, b in zip(S, B)]
        n += 1
        inside += abs(d) <= max(w(B), w(S))
        print(f"  {h:24s} {len(ks)} | {m(B, 'settled'):8.2f} {d:+6.2f} | {w(B):5.2f} {w(S):5.2f} | {m(S, 'paid') - m(B, 'paid'):+6.2f} | " + " | ".join(f"{m(B, c):.2f} {m(S, c):.2f}" for c in ("kw", "under", "miss", "over", "room")))
    if diffs:
        q = sum(diffs) / len(diffs)
        sd = math.sqrt(sum((x - q) ** 2 for x in diffs) / max(1, len(diffs) - 1))
        print(f"  {n} houses, {inside} inside their own spread; mean change {q:+.3f} +- {sd / math.sqrt(len(diffs)):.3f} SEK over {len(diffs)} pairs, {sum(x < -.01 for x in diffs)} lower, {sum(x > .01 for x in diffs)} higher")
