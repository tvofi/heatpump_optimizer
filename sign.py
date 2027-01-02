"""Does the pull's formula foretell the sign? sign.py FILE.jsonl.. : one-zone homes, today's law, one degree more.

With band b = target - lowest and a room x over the lowest, one degree more strengthens the pull only if x / b > (b + 1) / (2 b + 1)."""
import json, sys

rows = {}
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        if not r.get("error"):
            rows[r["house"], r["day"], r["dob"], r["law"], r["by"]] = r
TARGET, LOW = 21.0, {"Q": 17.0, "R": 20.0}
cells = []
for (h, d, dob, law, by), r in rows.items():
    b = rows.get((h, d, dob, "now", 0.0))
    if law != "now" or by != 1.0 or b is None or " 2z" in h or "three" in h or h[0] == "O":
        continue
    low = LOW.get(h[0], 19.0)
    band = TARGET - low
    for k in range(len(r["days"])):
        x = (b["days"][k]["day"][0] - low) / band
        turn = (band + 1) / (2 * band + 1)
        cells.append((x - turn, r["days"][k]["day"][0] - b["days"][k]["day"][0], h[:22], d, "new" if dob else "today", k + 1))
cells.sort()
print("room's place in the band less the turning place | move of the day's room, K")
for c in cells:
    print(f"{c[0]:+.2f}  {c[1]:+.3f}  {c[2]:22s} {c[3]} {c[4]} day {c[5]}")
for least in (0.0, 0.04, 0.1):
    big = [c for c in cells if abs(c[1]) >= least]
    print(f"moves of {least} K or more: {len(big)}; the sign as foretold in {sum((c[0] > 0) == (c[1] > 0) for c in big)}")
