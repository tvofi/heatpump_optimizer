"""Every charge a solve asks for, by the head's batched bisection and by the base's, compared to the bit.
usage: calls.py <base tree> fuzz|stress|golden    run inside the head's tree"""
import importlib.util
import sys
import time

sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import numpy as np
from heatpump_optimizer import tariff as N

sp = importlib.util.spec_from_file_location("heatpump_optimizer._tariff_base", sys.argv[1] + "/custom_components/heatpump_optimizer/tariff.py")
B = importlib.util.module_from_spec(sp)
sys.modules[sp.name] = B
sp.loader.exec_module(B)
assert "_checked_bracket" not in vars(B) and "_checked_bracket" in vars(N)
new, nw = N._smooth_topk_sum_batch, N._logistic_weights
st = dict(calls=0, rows=0, bad=0, weights=0, wbad=0)
inside = [False]


def batch(v, k, tau):
    keep = v.copy()
    inside[0] = True
    try:
        a = new(v, k, tau)
    finally:
        inside[0] = False
    b = B._smooth_topk_sum_batch(keep, k, tau)
    st["calls"] += 1
    st["rows"] += len(v)
    st["bad"] += (a.tobytes() != b.tobytes()) or (keep.tobytes() != v.tobytes())
    return a


def weights(x, mid, scale):
    a = nw(x, mid, scale)
    if not inside[0]:
        st["weights"] += 1
        st["wbad"] += np.asarray(a).tobytes() != np.asarray(B._logistic_weights(x, mid, scale)).tobytes()
    return a


N._smooth_topk_sum_batch, N._logistic_weights = batch, weights


def tell(name, t):
    print(f"{name}: batched charges {st['calls']}, rows {st['rows']}, differing {st['bad']}; scalar weight arrays {st['weights']}, "
          f"differing {st['wbad']}; {time.process_time() - t:.1f} s", flush=True)
    for k in st:
        st[k] = 0


what = sys.argv[2]
if what == "fuzz":
    rng = np.random.default_rng(11)
    np.seterr(all="ignore")
    for kind in ("gradient", "random", "ties", "huge spread", "near zero", "one row", "duplicates", "nan and inf", "signed zeros"):
        t = time.process_time()
        for _ in range(1500):
            m = int(rng.choice([1, 2, 3, 7, 8, 9, 12, 24, 31, 96, 129, 200]))
            n = int(rng.choice([1, 2, 5, 25, 49, 97]))
            k = int(rng.integers(1, min(m, 6) + 2))
            tau = float(rng.choice([0.05, N._PEAK_SMOOTH_TAU, 0.3]))
            if kind == "gradient":
                x = np.tile(rng.uniform(0, 6, m), (n, 1))
                x[np.arange(n), rng.integers(0, m, n)] += rng.choice([2.5e-5, 1e-4, 1.0, -1e-4])
            elif kind == "random":
                x = rng.uniform(-1, 9, (n, m))
            elif kind == "ties":
                x = np.round(rng.uniform(0, 3, (n, m)) * 2) / 2
            elif kind == "huge spread":
                x = 10.0 ** rng.uniform(-9, 6, (n, m))
            elif kind == "near zero":
                x = rng.uniform(-1e-9, 1e-9, (n, m))
            elif kind == "one row":
                x = rng.uniform(0, 5, (1, m))
            elif kind == "duplicates":
                x = rng.uniform(0, 5, (3, m))[rng.integers(0, 3, n)]
            elif kind == "signed zeros":
                x = rng.choice([0.0, -0.0, 1.0, 2.0], (n, m))
            else:
                x = rng.uniform(0, 5, (n, m))
                x[rng.integers(0, n), rng.integers(0, m)] = rng.choice([np.nan, np.inf, -np.inf])
            if rng.random() < .3:
                x = np.asfortranarray(x)
            batch(x, k, tau)
        tell(kind, t)
elif what == "stress":
    from stress import build_case, sweep_combinations
    for c in sweep_combinations():
        if c.get("tariff"):
            c = dict(c)
            name = c.pop("label")
            t = time.process_time()
            build_case(**c)
            tell(name, t)
elif what == "golden":
    import golden as G
    S = next(v for v in vars(G).values() if isinstance(v, dict) and "capacity_tariff" in v)
    quiet = []
    for name, spec in S.items():
        t = time.process_time()
        G.capture(name, spec)
        if st["calls"] or st["weights"]:
            tell(name, t)
        else:
            quiet.append(name)
    print(len(quiet), "golden scenarios ask no smoothed peak charge:", " ".join(quiet))
