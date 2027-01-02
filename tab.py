"""tab.py FILE.jsonl..: per cell what one step of the slider did; then the counts. Rooms are the coolest-moving zone's."""
import json, sys
from collections import defaultdict

rows, seen = [], {}
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        seen[r["house"], r["day"], r["dob"], r["law"], r["by"]] = r
rows = list(seen.values())
bad = [(r["house"], r["day"], r["law"], r["by"], r["error"][:120]) for r in rows if r.get("error")]
base = {(r["house"], r["day"], r["dob"]): r for r in rows if r["by"] == 0 and not r.get("error")}
cells = defaultdict(list)
for r in rows:
    b = base.get((r["house"], r["day"], r["dob"]))
    if r.get("error") or r["by"] == 0 or b is None or len(r["days"]) < 2:
        continue
    out = []
    for d, e in zip(r["days"], b["days"]):
        out += [min((x - y for x, y in zip(d["day"], e["day"])), key=lambda v: v * r["by"]), min(d["low"]) - min(e["low"]), d["cost"] - e["cost"], e["cost"], d["skwh"] - e["skwh"]]
    cells["new" if r["dob"] else "today", r["law"], r["by"]].append((r["house"], r["day"], out))
for k in sorted(cells):
    print("==", *k)
    for h, d, o in sorted(cells[k], key=lambda c: (c[0], c[1])):
        print(f"{h[:26]:26s} {d}  day1 room {o[0]:+.2f} coldest {o[1]:+.2f} cost {o[2]:+6.2f} of {o[3]:6.2f} | day2 room {o[5]:+.2f} coldest {o[6]:+.2f} cost {o[7]:+6.2f} of {o[8]:6.2f} ({100 * o[7] / max(o[8], .01):+.0f} %)")
print("==== counts: n, cooler by 0.02 K or more (day 1, day 2), within 0.02, warmer; median and range of the room's move on day 2, K; median cost of day 2, %")
for k in sorted(cells):
    for who, pick in (("six", "ABCDGH"), ("others", "JKLMNOPQRSTUVW"), ("heavy", "EFI")):
        c = [o for h, d, o in cells[k] if h[0] in pick]
        if not c:
            continue
        s = 1 if k[2] > 0 else -1
        d2 = sorted(s * o[5] for o in c)
        pc = sorted(100 * o[7] / max(o[8], .01) for o in c)
        print(f"{k[0]:5s} {k[1]:5s} {k[2]:+.1f} {who:6s} n {len(c):2d}  against {sum(s * o[0] <= -.02 for o in c)}, {sum(s * o[5] <= -.02 for o in c)}  still {sum(abs(o[5]) < .02 for o in c)}  with {sum(s * o[5] >= .02 for o in c)}"
              f"  median {d2[len(d2) // 2]:+.2f} ({d2[0]:+.2f} to {d2[-1]:+.2f})  cost {pc[len(pc) // 2]:+.1f} % ({pc[0]:+.1f} to {pc[-1]:+.1f})")
if bad:
    print("ERRORS", *bad[:12], sep="\n")
