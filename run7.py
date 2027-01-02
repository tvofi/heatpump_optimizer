"""Good houses whose floors' share of the heat is a configured constant and wrong: 0.4 entered, 0.5 to 0.7 true; 30-minute cycles as Home Assistant runs them."""
import sys
import numpy as np
from multiprocessing import Pool
import own, run5
L = dict(heavy=(0., .1), ua=(.7, 2.0)); M = dict()
K = {"true any weight, the floor gets 0.5, entered 0.4": dict(M, scale=.4 / .5), "true light, 0.5 for 0.4": dict(L, scale=.4 / .5),
     "true any weight, 0.6 for 0.4": dict(M, scale=.4 / .6), "true light, 0.6 for 0.4": dict(L, scale=.4 / .6), "true any weight, 0.7 for 0.4": dict(M, scale=.4 / .7), "true light, 0.7 for 0.4": dict(L, scale=.4 / .7)}
if __name__ == "__main__":
    names, n, o = own.sim(K, 40, 21, seed=41); rng = np.random.default_rng(4)
    with Pool(4) as p:
        jobs = [(o["read"][:, i * n + h], o["sun"], o["kw"][:, i * n + h], None, K[k]["scale"], .14, float(rng.uniform(0, 30)), float(rng.uniform(3 / 60, 15 / 60)), 30.) for i, k in enumerate(names) for h in range(n)]
        got = p.map(run5.judge, jobs, chunksize=n)
    for i, k in enumerate(names):
        v = got[i * n:(i + 1) * n]; t = [x[1] for x in v if x[1] is not None]
        print(f"{k:52s} warned {sum(bool(x[0]) for x in v)} of {n}, judged {len(t)}, jump p50 {np.median(t):.3f} max {max(t):.3f}", flush=True)
