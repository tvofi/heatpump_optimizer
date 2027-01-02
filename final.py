"""The counts of RESULT.md: final.py FOLDER (of the .jsonl files day.py wrote). O and P plan like A and G (their tank changes nothing without a valve), so they are left out."""
import json, os, sys
from collections import defaultdict

D = sys.argv[1]
rows = {}
for f in ("today", "obj", "obj1", "obj2", "heavy"):
    if os.path.exists(f"{D}/{f}.jsonl"):
        for l in open(f"{D}/{f}.jsonl"):
            r = json.loads(l)
            if not r.get("error") and r["house"][0] not in "OP":
                rows[r["house"], r["day"], bool(r["dob"]), r["law"], r["by"]] = r


def moves(new, law, k, pick, days):
    out = []
    for (h, d, n, w, by), r in rows.items():
        b = rows.get((h, d, n, "now", 0.0))
        if n == new and w == law and by == 1.0 and h[0] in pick and d in days and b and len(r["days"]) > k and len(b["days"]) > k:
            m = min(x - y for x, y in zip(r["days"][k]["day"], b["days"][k]["day"]))
            out.append((m, 100 * (r["days"][k]["cost"] / b["days"][k]["cost"] - 1), h, d))
    return sorted(out)


SIX, MORE = "ABCDGH", "JKLMNQRSTUVW"
for least in (0.02, 0.05):
    print(f"cooler / within / warmer by {least} K")
    for new, law in ((False, "now"), (True, "now"), (True, "band"), (True, "shift"), (True, "wish")):
        for who, pick in (("six", SIX), ("more", MORE)):
            for k in (0, 1):
                v = moves(new, law, k, pick, ("cs", "cf", "ms", "mf"))
                if v:
                    pc = sorted(x[1] for x in v)
                    print(f"  {'new' if new else 'today':5s} {law:5s} {who:4s} day {k + 1}: n {len(v):2d}  {sum(x[0] <= -least for x in v)} / {sum(abs(x[0]) < least for x in v)} / {sum(x[0] >= least for x in v)}"
                          f"  median {v[len(v) // 2][0]:+.2f} K ({v[0][0]:+.2f} to {v[-1][0]:+.2f})  cost median {pc[len(pc) // 2]:+.1f} %")
by = defaultdict(list)
for new, law in ((True, "now"), (True, "band")):
    for k in (0, 1):
        for m, _, h, d in moves(new, law, k, SIX + MORE, ("cs", "cf", "ms", "mf")):
            if m <= -0.05:
                by[law].append(f"{h[0]} {d}{k + 1} {m:+.2f}")
print("cooler by 0.05 K or more:", {k: v for k, v in by.items()})
kinds = {h[0] for m, _, h, d in moves(True, "now", 1, SIX + MORE, ("cs", "cf", "ms", "mf"))}
bad = {h[0] for k in (0, 1) for m, _, h, d in moves(True, "now", k, SIX + MORE, ("cs", "cf", "ms", "mf")) if m <= -0.05}
print("kinds measured", len(kinds), "".join(sorted(kinds)), "| cooler somewhere", len(bad), "".join(sorted(bad)))
for d in ("cs", "cf", "ms", "mf", "cx"):
    for law in ("now", "band"):
        v = moves(True, law, 1, SIX + MORE, (d,))
        if v:
            pc = sorted(x[1] for x in v)
            print(f"day type {d} {law:5s} n {len(v)} median {v[len(v) // 2][0]:+.2f} K ({v[0][0]:+.2f} {v[0][2][0]} to {v[-1][0]:+.2f} {v[-1][2][0]}) cost {pc[len(pc) // 2]:+.1f} %")
