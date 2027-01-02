"""What is left of the yearly gain for the alternatives: the plant's gain rows laid over the same ten years. Run: yearalt.py <spike folder> <wx.json> <flow40.out>"""
import json, sys, os
import numpy as np
X = np.array([v for v in json.load(open(sys.argv[2]))["hourly"]["temperature_2m"] if v is not None], float); ARM = ("75eq", "75lin", "25eq", "25eqh", "25lin", "25linh", "q", "proven", "half"); G = {}; E = {}
for f in ("gain-limits.out", "gain-warm.out"):
    for l in open(os.path.join(sys.argv[1], "out", f)):
        if "  J  " in l and not l.startswith("room"): G[l[:20].strip(), int(l[20:25])] = [float(v) for v in l.split(" J ")[1].split()]
for l in open(sys.argv[3]):
    if "  J  " in l: E[l[:20].strip(), int(l[20:25])] = [float(v) for v in l.split(" J ")[1].split()]
T = sorted({t for _, t in G}); R = [r for r in dict.fromkeys(r for r, _ in G) if r != "sun, inner room"]
W = lambda h: np.lib.stride_tricks.sliding_window_view(X, h + 1).min(1); D = (len(X) - 170) // 24; mean = X[:D * 24].reshape(D, 24).mean(1)
def val(r, g, i): return np.interp(mean, T + [15], [g[r, t][i] for t in T] + [0.]) / 2
def share(l, ahead, bias): n = D * 24; return ((X[:n] >= l) & (W(ahead)[:n] + bias >= l)).reshape(D, 24).mean(1)
def gain(rooms, warm, cold, l, ahead=24, bias=0.):
    w = share(l, ahead, bias); return -100 * sum((w * val(r, G, 1 + ARM.index(warm)) + (0 if cold is None else (1 - w) * val(r, G, 1 + ARM.index(cold)))).sum() for r in rooms) / sum(val(r, G, 0).sum() for r in rooms)
def flow(rooms, i): return -100 * sum(val(r, E, i).sum() for r in rooms) / sum(val(r, E, 0).sum() for r in rooms)
print("gain a year, % of today's cost plus discomfort; in brackets without the room wanted at 17 C")
Q = [r for r in R if r != "wanted at 17"]; two = lambda f, *a: f"{f(R, *a):5.1f} ({f(Q, *a):.1f})"
for n, w, c, l in (("open or shut", "half", None, 5.), ("equal percentage", "25eq", "75eq", 2.), ("linear", "25lin", "75lin", 2.)):
    print(f"{n:18s} as designed {two(gain, w, c, l)}   7 days ahead {two(gain, w, c, l, 168)}   forecast 3 K too warm {two(gain, w, c, l, 24, 3.)}   7 days, 3 K too warm {two(gain, w, c, l, 168, 3.)}   no limit {two(gain, 'proven' if c is None else w, None, -99.) if c is None else two(gain, w, w, -99.)}")
print(f"40 % flow always, a position valve of either curve: 58 % of the heat {two(flow, 1)}, 67 % {two(flow, 2)}; his 50 % {two(flow, 3)}")
