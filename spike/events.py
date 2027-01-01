"""Event form: how far a reading jumps, against its own trend, when the heat steps. COMMAND: python3 events.py <folder> [step_h] [big]"""
import glob
import sys
import numpy as np

AREA = 120.0


def mid(v):
    """The middle half's mean: an airing or a stove that hit one step in four does not move it."""
    v = np.sort(np.asarray(v)); k = len(v) // 4
    return float(np.mean(v[k:len(v) - k])) if len(v) else np.nan


def jumps(r, x, sun, kw, minutes, step_h, heat, area=AREA, big=.5):
    """(ratios of the rises, of the falls) in K per W/m2; a water drive is scaled to the mean heat."""
    k = max(1, int(round(step_h * 60 / minutes))); m = len(r) // k * k
    kwm = kw[:m].reshape(-1, k).mean(1) * 1000 / area
    r, x, sun = r[k - 1:m:k], x[k - 1:m:k], sun[k - 1:m:k]
    over = np.maximum(x - r, 0)
    q = kwm if heat else over * np.nanmean(kwm) / max(1e-6, np.nanmean(over))
    dq = np.diff(q)[1:]; dd = np.diff(r)[1:] - np.diff(r)[:-1]; dark = (sun[2:] <= 10) & (sun[:-2] <= 10) & np.isfinite(dd) & np.isfinite(dq)
    lim = big * np.nanmean(q); up, dn = dark & (dq > lim), dark & (dq < -lim)
    return dd[up] / dq[up], dd[dn] / dq[dn]


if __name__ in ("__main__",):
    folder = sys.argv[1]; st = float(sys.argv[2]) if len(sys.argv) > 2 else .4; big = float(sys.argv[3]) if len(sys.argv) > 3 else .5
    print("lower of (rise, fall), K per W/m2:  min   p10   p50   p90   max | events a day p10 p50 | houses with none")
    for f in sorted(glob.glob(folder + "/*.npz")):
        g = np.load(f); g = {k: g[k] for k in g.files}; n = g["read"].shape[1]; name = f.split("/")[-1][:-4].replace("_", " ")
        for x in ("water", "kw"):
            v, c = [], []
            for j in range(n):
                a, b = jumps(g["read"][:, j], g[x][:, j], g["sun"][:, j], g["kw"][:, j], 12, st, x in ("kw",), big=big)
                c.append(min(len(a), len(b)) / 21); v.append(min(mid(a), mid(b)) if min(len(a), len(b)) >= 6 else np.nan)
            w = [q for q in v if np.isfinite(q)]
            p = np.percentile(w, [0, 10, 50, 90, 100]) if w else [np.nan] * 5
            print(f"{name:26s} {x:5s}        " + "".join(f"{q:6.3f}" for q in p) + f" | {np.percentile(c, 10):4.1f} {np.median(c):4.1f} | {n - len(w)}", flush=True)
