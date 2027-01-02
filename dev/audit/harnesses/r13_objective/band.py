"""plans2.jsonl: mean room by day at a day temperature against 21, now and with the band held; each the mean of targets 0.01 K apart."""
import json
import sys
from collections import defaultdict
M = defaultdict(list)
for line in open(sys.argv[1]):
    r = json.loads(line)
    if r["day"] != "cold+5":
        M[r["label"], r["house"], r["day"], r["day_temp"]].append((r["room"], r["paid"], r["miss"], r["under"], r["over"], r["hash"]))


def mean(k, i):
    return sum(v[i] for v in M[k]) / len(M[k])


spread = [max(v[0] for v in V) - min(v[0] for v in V) for k, V in M.items() if len(V) > 2]
spread.sort()
print(f"spread of three targets 0.01 K apart: median {spread[len(spread) // 2]:.3f} K, 90 % {spread[int(.9 * len(spread))]:.3f}, max {spread[-1]:.3f}")
same = [sorted(x[5] for x in M[("band", h, d, 21.0)]) == sorted(x[5] for x in M[("base", h, d, 21.0)]) for l, h, d, t in M if l == "band" and t == 21.0]
print("at 21 within 0.01 (targets that are not 21; at 21 itself see the arm band above): cells with the same plans", sum(same), "of", len(same))
for t in (20.0, 22.0):
    for lab in ("base", "band"):
        rows = sorted((mean((lab, h, d, t), 0) - mean(("base", h, d, 21.0), 0), h, d, mean((lab, h, d, t), 1) / mean(("base", h, d, 21.0), 1) - 1)
                      for l, h, d, tt in M if l == lab and tt == t and ("base", h, d, 21.0) in M)
        print(f"{t} {lab}: {len(rows)} cells, warmer by 0.05 {sum(r[0] > .05 for r in rows)}, cooler by 0.05 {sum(r[0] < -.05 for r in rows)}, mean {sum(r[0] for r in rows) / len(rows):+.3f} K, "
              f"paid {100 * sum(r[3] for r in rows) / len(rows):+.1f} %; lowest {[(round(r[0], 2), r[1], r[2]) for r in rows[:4]]}; highest {[(round(r[0], 2), r[1], r[2]) for r in rows[-3:]]}")
        ks = [(lab, r[1], r[2], t) for r in rows]
        print("     hot water missed", round(sum(mean(k, 2) for k in ks), 3), "cold", round(sum(mean(k, 3) for k in ks), 2), "over the ceiling", round(sum(mean(k, 4) for k in ks), 3))
