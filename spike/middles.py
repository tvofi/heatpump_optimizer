"""Two in three against the mean of the middle half, over the same steps (24-minute cycles, 12 minutes off the clock; 12-minute ones in step).
COMMAND: python3 middles.py <folder>"""
import sys
import numpy as np
import held
import stream

third = stream.mid
half = lambda v: float(np.mean(sorted(v)[len(v) // 4:len(v) - len(v) // 4]))
print("warned at 0.14 (fans 0.21), highest: two in three | mean of the middle half; 12 min in step, then 24 min off")
for n in ("true airing", "light airing", "true stove", "light stove", "light 1 K sensor", "light blocks", "fan light", "bad 0.05", "bad 0.1", "bad 0.15"):
    g = np.load(f"{sys.argv[1]}/{n.replace(' ', '_')}.npz"); g = {k: g[k] for k in g.files}; line = []; lim = .21 if "fan" in n else .14
    for c, ph in ((1, 0), (2, 1)):
        for m in (third, half):
            stream.mid = m; t = [stream.verdicts(held.held(g, j, c, ph), 9., 24)[1] for j in range(40)]
            line.append(f"{sum(x > lim for x in t):2d} {max(t):.3f}")
    print(f"{n:18s} " + " | ".join(line), flush=True)
