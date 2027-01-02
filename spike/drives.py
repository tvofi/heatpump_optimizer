"""Which heat belongs to a reading: the mean of the whole hour's look, or of its last part? COMMAND: python3 drives.py <folder>"""
import sys
import numpy as np
import stream

GOOD = ("true blocks", "light blocks", "leaky light", "true onoff", "light 1 K sensor", "true 1 K sensor", "true airing", "light airing", "true stove with the heat", "light mild", "light cold", "true cycle", "light cycle", "fan", "fan light", "floor")
BAD = ("bad 0.05", "bad 0.1", "bad 0.15", "bad .15 1 K sensor", "bad .15 onoff", "bad .15 cold", "bad .15 cycle", "bad .25 cycle", "fan bad .2", "floor bad .2")
third = lambda v: sorted(v)[len(v) // 3]


def rows(g, j, last, phase=0):
    """Looks an hour apart; the heat is the mean of the last `last` of the five 12-minute reads."""
    k = 5; m = (len(g["read"]) - phase) // k * k; cut = lambda a: a[phase:phase + m]
    r = cut(g["read"][:, j])[k - 1::k]; sun = cut(g["sun"][:, j])[k - 1::k]; kw = cut(g["kw"][:, j]).reshape(-1, k)[:, -last:].mean(1) * 1000 / 120
    out = []
    for i in range(24, len(r)):
        q = kw[max(0, i - 71):i + 1].mean(); dq = kw[i] - kw[i - 1]
        if max(sun[i - 2:i + 1]) <= 10 and abs(dq) > .2 * q:
            out.append((i / 24, dq > 0, (r[i] - 2 * r[i - 1] + r[i - 2]) / dq))
    return out


stream.mid = third
print("heat over the last .. min of the hour: " + " | ".join(f"{12 * n:2d}: p50 max" for n in (5, 3, 2, 1)))
for n in GOOD + BAD:
    g = np.load(f"{sys.argv[1]}/{n.replace(' ', '_')}.npz"); g = {k: g[k] for k in g.files}; line = []
    for last in (5, 3, 2, 1):
        t = [stream.verdicts(rows(g, j, last), 9., 24)[1] for j in range(40)]; line.append(f"{np.percentile(t, 10):.3f} {np.median(t):.3f} {max(t):.3f}")
    print(f"{n:28s} " + " | ".join(line), flush=True)
