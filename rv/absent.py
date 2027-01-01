"""A dead pump and absences, on the note's houses and step(): away by day on weekdays; a return in milder weather; a room that stays where the absence left it. usage: absent.py"""
import numpy as np, houses as H, cold_watch as cw
from datetime import datetime, timedelta
DT, N, M = H.DT, H.N, H.M
work = lambda lo: (lambda t: lo if (t//24) % 7 < 5 and 8 <= t % 24 < 17 else 21.)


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


def line(name, n, f, dead):
    f = f[~np.isnan(f)]
    print(f"{name:52s}", f"found {f.size}, h median/90%/max {np.percentile(f,50):.1f}/{np.percentile(f,90):.1f}/{f.max():.1f}" if dead else f"alarms {n.sum()} in {(n>0).sum()} of {M}", flush=True)


z = datetime(2026, 1, 1)
for room in (15., 13.5, 12.5):
    s = cw.Cold(); at = None
    for i in range(6*24*20):
        s = cw.step(s, z+timedelta(minutes=10*i), room, 15. if i < 6*24*5 else 21.)
        if s.standing and i >= 6*24*5: at = (i-6*24*5)/6; break
    print(f"room stands at {room}, floor 15 for 5 days and then 21: told {at if at is None else round(at,1)} h after the return")
for lo in (21., 18., 16.):
    for dead in (None, 720):
        H.rng = np.random.default_rng(7); X, R = H.traces(-15, work(lo), None, dead)
        line(f"weekdays 8-17 at {lo:.0f}, home 21, {'dead pump' if dead else 'healthy'}", *count(X, [work(lo)(i*DT) for i in range(N)], dead), dead)
w0 = H.w.copy()
for up in (0, 8, 12):
    H.w[:] = w0+up; fl = H.away(15, 21, 10); H.rng = np.random.default_rng(7); X, R = H.traces(-15, fl, None, 720)
    line(f"10 days at 15, back to 21, dead at return, {up} K milder", *count(X, [fl(i*DT) for i in range(N)], 720), 720)
