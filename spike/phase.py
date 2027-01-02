"""Looks that do not fall on the hour the heat steps at: the reading at one instant against the mean of the look's reads. COMMAND: python3 phase.py <folder>"""
import sys
import numpy as np
import stream

GOOD = ("true blocks", "light blocks", "leaky light", "true onoff", "light 1 K sensor", "true airing", "light cycle", "fan light", "true blocks tank", "true onoff tank")
BAD = ("bad 0.05", "bad 0.1", "bad 0.15", "bad 0.2", "bad .15 1 K sensor", "bad .15 onoff", "bad .15 cold", "bad .15 cycle", "fan bad .2", "bad .15 blocks tank", "bad .15 onoff tank")
stream.mid = lambda v: sorted(v)[len(v) // 3]


def rows(g, j, phase, averaged, tank):
    k = 5; m = (len(g["read"]) - phase) // k * k; cut = lambda a: a[phase:phase + m].reshape(-1, k)
    R, sun, kw = cut(g["read"][:, j]), cut(g["sun"][:, j])[:, -1], cut(g["kw"][:, j]).mean(1) * 1000 / 120
    r = R.mean(1) if averaged else R[:, -1]; W = cut(g["water"][:, j]); over = np.maximum((W - R).mean(1) if averaged else W[:, -1] - r, 0); out = []
    for i in range(24, len(r)):
        lo = max(0, i - 71); q = kw[lo:i + 1].mean()
        dq = (over[i] - over[i - 1]) * q / max(1e-6, over[lo:i + 1].mean()) if tank else kw[i] - kw[i - 1]
        if max(sun[i - 2:i + 1]) <= 10 and abs(dq) > .2 * q:
            out.append((i / 24, dq > 0, (r[i] - 2 * r[i - 1] + r[i - 2]) / dq))
    return out


print("highest judged value, p10 p50 max, by minutes after the hour: the reading at the look's end | the mean of its five reads")
for n in GOOD + BAD:
    g = np.load(f"{sys.argv[1]}/{n.replace(' ', '_')}.npz"); g = {k: g[k] for k in g.files}; line = []
    for averaged in (False, True):
        for phase in (0, 1, 2, 4):
            t = [stream.verdicts(rows(g, j, phase, averaged, "tank" in n), 9., 24)[1] for j in range(40)]
            line.append(f"{12 * phase:2d}: {np.percentile(t, 10):.3f} {np.median(t):.3f} {max(t):.3f}")
    print(f"{n:22s} " + " ".join(line[:4]) + " | " + " ".join(line[4:]), flush=True)
