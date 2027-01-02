"""Houses in hard winters against the real cold_watch.step(), every house: a return from away, a dead pump, Off windows, restarts.

Two-node houses, 10 min steps, 150 winter days, pumps that just hold 21 C at a stated outdoor temperature (after the sim.py of the first design review).
usage: houses.py <arm> [cold_watch constant=value ...]; arms: see ARMS
"""
import os
for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
import sys, numpy as np
from datetime import datetime, timedelta
import cold_watch as cw
for a in sys.argv[2:]:
    k, v = a.split('='); was = getattr(cw, k); setattr(cw, k, timedelta(hours=float(v)) if isinstance(was, timedelta) else float(v))
DT = 1/6; N = int(150*24/DT); rng = np.random.default_rng(7)
TYPES = {'light': (.15,3,0,0), 'leaky': (.35,12,0,0), 'default': (.15,10,0,0), 'slab': (.15,10,8,.8), 'heavy slab': (.10,18,14,.8)}
names = [t for t in TYPES for _ in range(20)]; M = len(names); ua, cr, cs, ks = np.array([TYPES[t] for t in names], float).T
has = cs > 0; csd = np.where(has, cs, 1); e = rng.normal(0, 2.2, (151, M)); w = np.zeros((151, M))
for d in range(1, 151): w[d] = .8*w[d-1]+e[d]
away = lambda lo, hi, days: (lambda t: float(lo) if 480 <= t < 480+24*days else float(hi))
every = lambda p, l: (lambda t: (t % p) < l)
#: name: (outdoor temperature the pump holds 21 C at, floor by hour, Off by hour, the hour the pump dies)
ARMS = {
    'calm': (-15, lambda t: 20., None, None), 'dead': (-15, lambda t: 20., None, 720), 'small': (-8, lambda t: 20., None, None),
    'away10': (-15, away(15, 21, 10), None, None), 'away10big': (-20, away(15, 21, 10), None, None), 'away3': (-15, away(15, 21, 3), None, None),
    'away12': (-15, away(12, 20, 10), None, None), 'away16': (-15, away(16, 20, 10), None, None),
    'deadreturn': (-15, away(15, 21, 10), None, 720), 'deadafter': (-15, away(15, 21, 10), None, 732), 'deadlater': (-15, away(15, 21, 10), None, 792),
    'raised': (-15, lambda t: 20. if t < 720 else 23., None, None), 'deadraised': (-15, lambda t: 20. if t < 720 else 23., None, 720),
}
for p, l in ((24, 8), (8, 2), (6, 2), (4, 1), (4, 2)):
    ARMS[f'off{l}in{p}'] = (-15, lambda t: 20., every(p, l), None); ARMS[f'deadoff{l}in{p}'] = (-15, lambda t: 20., every(p, l), 720)


def traces(size_at, floor, off, dead):
    size = ua*(21-size_at); T = np.full(M, 21.); S = np.full(M, 25.); X = np.empty((N, M)); R = np.empty((N, M))
    for i in range(N):
        t = i*DT; d = int(t//24); h = t % 24; To = -2-6*np.sin(np.pi*d/150)+w[d]-3*np.cos(2*np.pi*(h-3)/24); fl = floor(t)
        q = np.clip((fl+.3-T)*ua*6+ua*(fl+.3-To), 0, size)
        if (off and off(t)) or (dead is not None and t >= dead): q = q*0
        q1 = np.where(has, ks*(S-T), q); T = T+(q1+.3-ua*(T-To))*DT/cr; S = np.where(has, S+(q-ks*(S-T))*DT/csd, S)
        X[i] = np.round(T+rng.normal(0, .05, M), 1); R[i] = T
    return X, R


if __name__ == '__main__':
    arm = sys.argv[1]; size, floor, off, dead = ARMS[arm]; X, R = traces(size, floor, off, dead); z = datetime(2026, 1, 1)
    n = np.zeros(M, int); first = np.full(M, np.nan); room = np.full(M, np.nan); at = []; stand = np.zeros(M, bool)
    FL = [floor(i*DT) for i in range(N)]; OK = [not (off and off(i*DT)) for i in range(N)]
    for j in range(M):
        s = cw.Cold(); xs = X[:, j].tolist()
        for i, x in enumerate(xs):
            s2 = cw.step(s, z+timedelta(minutes=10*i), x, FL[i], OK[i])
            if s2.standing and not s.standing and i*DT >= 72:
                n[j] += 1; at.append(i*DT-720)
                if dead is not None and i*DT >= dead and np.isnan(first[j]): first[j], room[j] = i*DT-dead, R[i, j]
            if dead is not None and i*DT < dead: stand[j] = s2.standing
            s = s2
    by = {t: int(sum(n[j] for j in range(M) if names[j] == t)) for t in TYPES}
    f = first[~np.isnan(first)]
    print(f"{arm:12s} {' '.join(sys.argv[2:]):32s} alarms {n.sum():4d} in {(n > 0).sum():3d} of {M} houses", by if n.sum() and dead is None else '',
          f"| found {f.size}, standing before {stand.sum()}, h median/90%/max {np.percentile(f, 50):.1f}/{np.percentile(f, 90):.1f}/{f.max():.1f}, room median/min {np.nanmedian(room):.1f}/{np.nanmin(room):.1f}" if f.size else ('| found 0' if dead else ''), flush=True)
