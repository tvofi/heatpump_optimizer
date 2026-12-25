"""One line per house, arm and tree: the four starts of the given prices, and how far the starts with moved prices fall from them."""
import json
import os
import sys
from collections import defaultdict

rows = [json.loads(line) for line in open(sys.argv[1])]
want = int(os.environ.get("WANT", len(rows)))
by = defaultdict(dict)
for r in rows:
    by[r["house"], r["arm"], r["tree"]][r["start"], r["seed"]] = r
FIELDS = ("even", "bill", "kwh_hot", "kwh_heat", "under", "over", "room", "gap", "room_min", "lowtop", "short_kwh", "cut_kwh", "starts", "need_kwh", "cool_l", "tap_min", "low_share", "written")
print("sum over the starts; room is a mean, room_min the lowest; null: the widest gap one start's money makes under moved prices")
for (house, arm, tree), got in sorted(by.items()):
    base = [r for (_s, k), r in sorted(got.items()) if not k]
    if not base:
        continue
    out = {f: (min if f in ("room_min", "tap_min") else sum)(r[f] for r in base) / (len(base) if f in ("room", "gap", "low_share", "written") else 1) for f in FIELDS}
    null = max((abs(r["even"] - got[s, 0]["even"]) for (s, k), r in got.items() if k and (s, 0) in got), default=0.0)
    print(f"{house} | {arm:6s}| {tree:6s}| " + " ".join(f"{f}={out[f]:.2f}" for f in FIELDS) + f" | null={null:.2f} | even by start " + " ".join(f"{r['even']:.1f}" for r in base))
print(f"{len(rows)} lives of {want}, {want - len(rows)} failed: {'COMPLETE' if len(rows) >= want else 'INCOMPLETE'}")
