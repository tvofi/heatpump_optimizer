"""Folds the ROW lines of comfort_money.py into one line per arm."""
import sys, collections, numpy as np
d = collections.defaultdict(list); base = {}
for f in sys.argv[1:]:
    for l in open(f):
        t = l.rstrip("\n").split("\t")
        if t[0] != "ROW": continue
        v = list(map(float, t[6:]))
        if t[2] == "base": base[t[1]] = v
        else: d[(t[2], float(t[3]), float(t[4]), float(t[5]))].append((t[1], v))
print(f"scenarios {len(base)}")
print("arm k level weight | n same | cost ratio min med max | moved kWh max | breach added max (where) | margin worst | mean dK min med max | starts sum d")
for (a, k, l, w), rows in sorted(d.items()):
    r = np.array([v[1] for _, v in rows]); m = np.array([v[2] for _, v in rows])
    br = [(v[3] - base[n][3], n) for n, v in rows]; mg = min(v[4] for _, v in rows)
    dt = np.array([v[5] - base[n][5] for n, v in rows]); st = sum(v[6] - base[n][6] for n, v in rows)
    b = max(br)
    print(f"{a:7s}{k:6g}{l:6g}{w:6g} | {len(rows)} {int((m < 1e-9).sum())} | {np.nanmin(r):.3f} {np.nanmedian(r):.3f} {np.nanmax(r):.3f} | {m.max():.2f} | {b[0]:.3f} {b[1]} | {mg:.2f} | {dt.min():+.2f} {np.median(dt):+.2f} {dt.max():+.2f} | {st:+.0f}")
