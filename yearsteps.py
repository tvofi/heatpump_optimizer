"""The stepped law over ten Stockholm years, from steps.out, as year.py. Run: yearsteps.py <steps.out> <weather.json>"""
import json, sys
import numpy as np
G = {}
for l in open(sys.argv[1]):
    if len(l) > 60 and l[20:25].strip().lstrip("-").isdigit(): v = l[25:].split(); G[l[:20].strip(), int(l[20:25])] = [float(v[0])] + [float(v[1 + 4 * i]) for i in range(6)]
T = sorted({o for _, o in G}); N = ("equal 25", "equal steps", "equal 75", "linear 25", "linear steps", "linear 75")
X = np.array([np.nan if v is None else v for v in json.load(open(sys.argv[2]))["hourly"]["temperature_2m"]]); X = X[~np.isnan(X)]; D = X[:len(X) // 24 * 24].reshape(-1, 24); m, low = D.mean(1), D.min(1)
S = lambda i, rs: sum(np.interp(m, T + [15], [G[r, t][i] for t in T] + [0.]) for r in rs)
five = [r for r in dict.fromkeys(r for r, _ in G) if r != "sun, inner room"]; print(T, five)
for rs in [five] + [[r] for r in five] + [["sun, inner room"]]:
    b = S(0, rs).sum(); print(f"{rs[0] if len(rs) == 1 else 'five kinds of room':20s}" + "; ".join(f"{n} {100 * S(1 + i, rs).sum() / b:+.1f}" for i, n in enumerate(N))
          + f"; equal steps, 75 under -5: {100 * np.where(low >= -5, S(2, rs), S(3, rs)).sum() / b:+.1f}; linear steps, 75 under -5: {100 * np.where(low >= -5, S(5, rs), S(6, rs)).sum() / b:+.1f}")
