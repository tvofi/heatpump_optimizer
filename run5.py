"""The default interval as Home Assistant runs it: the next cycle starts 30 minutes after the last one ENDED, so the reads wander past the heat's steps."""
import sys
import numpy as np
from multiprocessing import Pool
import own
import room_trust as T
L = dict(heavy=(0., .1), ua=(.7, 2.0)); M = dict()
K = {"true any weight": dict(M), "true light": dict(L), "true any weight, room gets 1.6": dict(M, share=1.6), "true any weight, area left at 140, truly 60-100": dict(M, scale=(60 / 140, 100 / 140)),
     "fans light 1.3, kind not entered": dict(L, conv=1.0, lag=(2 / 60, 5 / 60), hc=(2.8, 4.), share=1.3),
     "bad +0.04": dict(M, near=.04), "bad +0.06": dict(M, near=.06), "bad +0.1": dict(M, near=.1), "bad +0.15": dict(M, near=.15), "bad +0.1, whole degrees": dict(M, near=.1, quant=1.), "bad +0.1, each half hour": dict(M, near=.1, report=1800.)}


def judge(a):
    read, sun, kw, dh, scale, ceiling, off, late, cyc = a
    c = np.concatenate([[0.0], np.cumsum(kw)]); t, starts, stood, top = T.Reading(), [], False, None; at, prev = off, None
    while at / 3 < len(read) - 1:
        i = int(at // 3)
        if prev is not None:
            h = (at - prev) / 60.0; p = int(prev // 3); heat = (c[i] - c[p]) / max(1, i - p) * scale
            t.see(T.Look(h, float(read[i]), float(heat), bool(sun[i] <= 10)), ceiling); s = t.jump(); top = s if top is None else top if s is None else max(top, s)
            if t.misplaced and not stood: starts.append(at / 1440.0)
            stood = t.misplaced
        prev = at; at += cyc + late
    return starts, top


if __name__ == "__main__":
    n, days = int(sys.argv[1]), int(sys.argv[2]); names, n, o = own.sim(K, n, days, seed=23); rng = np.random.default_rng(4)
    with Pool(4) as p:
        for late in ((0., 0.), (3 / 60, 15 / 60), (15 / 60, 60 / 60)):
            jobs = []
            for i, k in enumerate(names):
                for h in range(n):
                    sc = K[k].get("scale", 1.0); sc = float(rng.uniform(*sc)) if isinstance(sc, tuple) else sc; j = i * n + h
                    jobs.append((o["read"][:, j], o["sun"], o["kw"][:, j], None, sc, .14, float(rng.uniform(0, 30)), float(rng.uniform(*late)), 30.0))
            got = p.map(judge, jobs, chunksize=n); print(f"\n{days} days, 30 min after the last one ended, a cycle takes {late[0] * 60:.0f}-{late[1] * 60:.0f} s\nkind | warned of {n} | begun | jump p50 max | first day p50 p90 | judged", flush=True)
            for i, k in enumerate(names):
                v = got[i * n:(i + 1) * n]; t = [x[1] for x in v if x[1] is not None]; f = [x[0][0] for x in v if x[0]]
                print(f"{k:50s} {len(f):3d} | {sum(len(x[0]) for x in v):3d} | " + ("%.3f %.3f" % (np.median(t), max(t)) if t else "-") + " | " + ("%.1f %.1f" % tuple(np.percentile(f, [50, 90])) if f else "-") + f" | {len(t)}", flush=True)
