"""D0.M1/M2: which single extra start, added to production's own set, closes a race.py gap.

METRIC  close[seed] = plan score of optimize() minus the score with that ONE start added at `_multi_start_minimize`'s
        first call (production ranking score; positive = cheaper plan found), per cell.
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/which_seed.py CELL [CELL ...]
PERTURB the row's own seeds are the perturbation: production plus the named start must score lower.
SHA 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4 vCPU Linux container. No timing is claimed.
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D0/s1")
from cells import build, total, om  # noqa: E402  (pins threads before numpy)
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402
import race  # noqa: E402

NAMES = ("ranked0.1", "ranked0.6", "ranked1.5", "below_q50", "below_q75", "early", "level", "noisy_best", "rolled_best")
MORE = {"max_when_paid": lambda pr, lo, hi, best: np.where(pr < 0, hi, lo), "ranked3": None, "ranked6": None}


def run(cell, pick=None):
    opt, inp = build(cell)
    pr = np.asarray(inp.forecast.prices, float)
    seen, depth = [], [0]

    def seam(objective, candidates, bounds, *a, **k):
        if depth[0]:
            return race.REAL(objective, candidates, bounds, *a, **k)
        depth[0] = 1
        try:
            cands = [np.asarray(c, float) for c in candidates]
            if pick is None or seen:
                res = race.REAL(objective, candidates, bounds, *a, **k)
            else:
                res = race.REAL(objective, [*candidates, pick(cands, bounds, pr)], bounds, *a, **k)
            seen.append((cands, np.array(res.x)))
            return res
        finally:
            depth[0] = 0
    with mock.patch.object(om, "_multi_start_minimize", seam):
        r = opt.optimize(inputs=inp)
    return total(r), seen, r


for cell in sys.argv[1:]:
    base, seen, r0 = run(cell)
    best = seen[0][1]

    def nth(i):
        return lambda c, b, pr: race.extras(c, b, pr, best, np.random.default_rng(13))[i]

    def big(f):
        def make(c, b, pr):
            lo, hi = np.array(b, float).T
            x, left = lo.copy(), f * float(np.median([v.sum() for v in c if v.sum() > 0] or [hi.sum() * .3]))
            for i in np.argsort(pr[:len(hi)], kind="stable"):
                x[i] = min(hi[i], max(left, lo[i]))
                left -= x[i]
            return x
        return make
    picks = {n: nth(i) for i, n in enumerate(NAMES)}
    picks.update(ranked3=big(3.0), ranked6=big(6.0), max_when_paid=lambda c, b, pr: np.where(pr[:len(b)] < 0, np.array(b, float)[:, 1], np.array(b, float)[:, 0]))
    out = {}
    for n, p in picks.items():
        out[n] = round(base - run(cell, p)[0], 3)
    print(f"RESULT close[{cell}] base={base:.3f} energies={[round(float(c.sum()) * .25, 1) for c in seen[0][0]]} found={best.sum() * .25:.1f} {out}", flush=True)
import os, time  # noqa: E402,E401
from cells import swapins  # noqa: E402
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swapins()}")
