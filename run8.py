"""The brief's houses in one table: the default 30 minutes, each cycle starting 30 minutes after the last ended (3-15 s), 21 days, 40 houses a kind."""
import numpy as np
from multiprocessing import Pool
import own, run5
L = dict(heavy=(0., .1), ua=(.7, 2.0)); M = dict(); F = dict(conv=1.0, lag=(2 / 60, 5 / 60), hc=(2.8, 4.))
K = {"true any weight": dict(M), "true light": dict(L), "true light, panel with fins": dict(L, conv=(.8, .9)),
     "fans any weight, entered so": dict(M, **F, ceiling=.21), "fans light, entered so": dict(L, **F, ceiling=.21), "fans any weight, kind not entered": dict(M, **F), "fans light, kind not entered": dict(L, **F),
     "whole degrees": dict(M, quant=1.), "whole degrees, light": dict(L, quant=1.), "a value each half hour": dict(M, report=1800.), "a value each half hour, light": dict(L, report=1800.), "half hour and whole degrees, light": dict(L, report=1800., quant=1.),
     "fireplace 6 days of 10": dict(M, stove=.6), "fireplace, light": dict(L, stove=.6), "fireplace with the heat, light": dict(L, stove=.9, stove_sync=1.), "open plan": dict(M, share=1.4, a=(.4, .6), door=(10., 20.)), "open plan, light": dict(L, share=1.4, a=(.4, .6), door=(10., 20.)),
     "airing twice a day, light": dict(L, airing=2.), "strong sun, light": dict(L, sunny=.15), "the sensor's room gets 1.3": dict(M, share=1.3), "the sensor's room gets 1.6": dict(M, share=1.6), "the sensor's room gets 2": dict(M, share=2.0, a=(.1, .3)),
     "area left at 140, truly 60-100": dict(M, scale=(60 / 140, 100 / 140)), "area left at 140, truly 90-130": dict(M, scale=(90 / 140, 130 / 140)),
     "bad +0.02": dict(M, near=.02), "bad +0.04": dict(M, near=.04), "bad +0.06": dict(M, near=.06), "bad +0.08": dict(M, near=.08), "bad +0.1": dict(M, near=.1), "bad +0.15": dict(M, near=.15), "bad +0.06, heavy": dict(heavy=(.7, 1.), near=.06),
     "valve head +0.06 (0.5 K, on change)": dict(M, near=.06, quant=.5, change=.5), "valve head +0.1": dict(M, near=.1, quant=.5, change=.5), "valve head +0.15": dict(M, near=.15, quant=.5, change=.5)}
if __name__ == "__main__":
    names, n, o = own.sim(K, 40, 21, seed=57); rng = np.random.default_rng(4)
    with Pool(4) as p:
        jobs = []
        for i, k in enumerate(names):
            for h in range(n):
                sc = K[k].get("scale", 1.0); sc = float(rng.uniform(*sc)) if isinstance(sc, tuple) else sc; j = i * n + h
                jobs.append((o["read"][:, j], o["sun"], o["kw"][:, j], None, sc, K[k].get("ceiling", .14), float(rng.uniform(0, 30)), float(rng.uniform(3 / 60, 15 / 60)), 30.))
        got = p.map(run5.judge, jobs, chunksize=n)
    print("kind | warned of 40 | begun | judged | jump p50 max | first day p50")
    for i, k in enumerate(names):
        v = got[i * n:(i + 1) * n]; t = [x[1] for x in v if x[1] is not None]; f = [x[0][0] for x in v if x[0]]
        print(f"{k:38s} {len(f):3d} | {sum(len(x[0]) for x in v):3d} | {len(t)} | " + ("%.3f %.3f" % (np.median(t), max(t)) if t else "-") + f" | {np.median(f) if f else float('nan'):.1f}", flush=True)
