"""Two pairings that do not depend on the clock. HEAT: only a step that held, an hour steady before it and an hour steady after, both counted from
the step itself. WATER: reading and water at one instant, an hour apart. Every phase, cycles of 12 and 24 min. COMMAND: python3 held.py <folder> [all]"""
import glob
import sys
import numpy as np
import stream

GOOD = ("true blocks", "light blocks", "leaky light", "true onoff", "true modulate", "light 1 K sensor", "true airing", "light airing", "true stove with the heat", "light sun with the heat", "light cycle", "light cold", "light mild", "floor", "fan", "fan light", "true blocks tank", "true onoff tank")
BAD = ("bad 0.05", "bad 0.1", "bad 0.15", "bad 0.2", "bad .15 1 K sensor", "bad .15 onoff", "bad .15 modulate", "bad .15 cold", "bad .15 cycle", "fan bad .2", "bad .15 blocks tank", "bad .15 onoff tank")
stream.mid = lambda v: sorted(v)[len(v) // 3]


def held(g, j, c, phase, steady=.25, big=.5):
    """`c` reads of 12 min to a cycle."""
    m = (len(g["read"]) - phase) // c * c; cut = lambda a: a[phase:phase + m].reshape(-1, c)
    r, sun, kw = cut(g["read"][:, j])[:, -1], cut(g["sun"][:, j])[:, -1], cut(g["kw"][:, j]).mean(1) * 1000 / 120
    n = max(1, round(5 / c)); hour = n * c / 5; day = 120 // c; out = []; cs = np.concatenate([[0], np.cumsum(kw)])
    for i in range(day, len(r) - n):                       # the step is between cycle i and i + 1
        q = (cs[i + 1] - cs[max(0, i + 1 - 3 * day)]) / min(i + 1, 3 * day); a, b = kw[i - n + 1:i + 1], kw[i + 1:i + n + 1]
        dq = b.mean() - a.mean()
        if abs(dq) > big * q and np.ptp(a) <= steady * q and np.ptp(b) <= steady * q and max(sun[i - n], sun[i], sun[i + n]) <= 10:
            out.append(((i + n) / day, dq > 0, (r[i + n] - 2 * r[i] + r[i - n]) / dq / hour))
    return out


def water(g, j, c, phase):
    m = (len(g["read"]) - phase) // 5 * 5; cut = lambda a: a[phase:phase + m].reshape(-1, 5)
    r, sun, w, kw = (cut(g[k][:, j])[:, -1] for k in ("read", "sun", "water", "kw")); kw = cut(g["kw"][:, j]).mean(1) * 1000 / 120
    over = np.maximum(w - r, 0); out = []
    for i in range(24, len(r)):
        lo = max(0, i - 71); q = kw[lo:i + 1].mean(); dq = (over[i] - over[i - 1]) * q / max(1e-6, over[lo:i + 1].mean())
        if max(sun[i - 2:i + 1]) <= 10 and abs(dq) > .2 * q:
            out.append((i / 24, dq > 0, (r[i] - 2 * r[i - 1] + r[i - 2]) / dq))
    return out


if __name__ in ("__main__",):
    print("highest judged value of 40 houses: p10 p50 max (houses with evidence) | HEAT cycle 12 | HEAT cycle 24, in step | HEAT cycle 24, 12 min off | WATER 0 | WATER 24 | WATER 48 min past")
    for n in GOOD + BAD:
        g = np.load(f"{sys.argv[1]}/{n.replace(' ', '_')}.npz"); g = {k: g[k] for k in g.files}; line = []
        for f, c, ph in ((held, 1, 0), (held, 2, 0), (held, 2, 1), (water, 1, 0), (water, 1, 2), (water, 1, 4)):
            t = [stream.verdicts(f(g, j, c, ph), 9., 24)[1] for j in range(40)]; t = [x for x in t if x > -1]
            line.append(f"{np.percentile(t, 10):.3f} {np.median(t):.3f} {max(t):.3f} ({len(t)})" if t else "none")
        print(f"{n:24s} | " + " | ".join(line), flush=True)
