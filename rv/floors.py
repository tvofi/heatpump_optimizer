"""Healthy houses whose plan holds a floor under the payload's min_temperature: the note's step() and its own houses (houses.py).
The cold watch is given the payload's floor (the note), or the floor the solve holds at that hour (get_temp_bounds). usage: floors.py"""
import sys, numpy as np
from datetime import datetime, timedelta
import cold_watch as cw, houses as H
DT, N, M = H.DT, H.N, H.M
night = lambda t: not 7 <= t % 24 < 22          # DEFAULT_DAY_START_HOUR, DEFAULT_DAY_END_HOUR
hol = lambda t: 480 <= t < 480+24*3              # three holiday dates
#: name: (payload floor, the floor the solve holds by hour)
SETS = {'night offset 0.5 (default)': (19., lambda t: 19.-.5*night(t)), 'night offset 2.5': (19., lambda t: 19.-2.5*night(t)), 'night offset 3': (19., lambda t: 19.-3*night(t)),
        'economy, night offset 0.5': (19., lambda t: 17.5-.5*night(t)), 'economy, night offset 1': (19., lambda t: 17.5-1*night(t)),
        'holiday dates at 16': (19., lambda t: 16. if hol(t) else 19.-.5*night(t))}


def count(X, floors, dead=None):
    z = datetime(2026, 1, 1); n = np.zeros(M, int); first = np.full(M, np.nan)
    for j in range(M):
        s = cw.Cold()
        for i, x in enumerate(X[:, j].tolist()):
            s2 = cw.step(s, z+timedelta(minutes=10*i), x, floors[i])
            if s2.standing and not s.standing and i*DT >= 72:
                n[j] += 1
                if dead and i*DT >= dead and np.isnan(first[j]): first[j] = i*DT-dead
            s = s2
    return n, first


for name, (pay, held) in SETS.items():
    for dead in (None, 720):
        np.random.seed(0); H.rng = np.random.default_rng(7); X, R = H.traces(-15, held, None, dead)
        for rule, fl in (('payload', [pay]*N), ('held', [held(i*DT) for i in range(N)])):
            n, f = count(X, fl, dead); f = f[~np.isnan(f)]
            print(f"{name:28s} {'dead pump' if dead else 'healthy  '} floor={rule:8s}", f"found {f.size}, h median/90%/max {np.percentile(f,50):.1f}/{np.percentile(f,90):.1f}/{f.max():.1f}" if dead and f.size else f"alarms {n.sum():4d} in {(n>0).sum():3d} of {M} houses", flush=True)
