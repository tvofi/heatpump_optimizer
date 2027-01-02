"""month.txt (stdin) by season and kind of run: SEK off the truth, smallest to largest over the houses."""
import sys
from collections import defaultdict
rows = defaultdict(list)
for l in sys.stdin:
    if l.startswith("house") or "|" not in l:
        continue
    a, b, c = l.split("|")
    f = a[23:].split()
    rows[f[0], f[1], f[2]].append((float(f[-2]), float(f[-1]), float(b.split()[1]), float(c.split()[1]), a[:22].strip()))
print("| month | run by, night | bill | true saving | today, off by | carried on, off by |\n|---|---|---|---|---|---|")
for (s, c, n), v in rows.items():
    r = lambda i: f"{min(x[i] for x in v):.0f} to {max(x[i] for x in v):.0f}"
    sg = lambda i: f"{min(x[i] for x in v):+.1f} to {max(x[i] for x in v):+.1f}"
    print(f"| {s} | {c}, {n} | {r(0)} | {r(1)} | {sg(2)} | {sg(3)} |")
w = max((abs(x[3]) / x[0], x[4], k) for k, v in rows.items() for x in v)
print(f"\nhouses {len({x[4] for v in rows.values() for x in v})}, rows {sum(map(len, rows.values()))}; largest miss of the carried house {100 * w[0]:.2f} % of the bill: {w[1]} {w[2]}")
