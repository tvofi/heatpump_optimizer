"""A crash in real weather: Stockholm, 1 July 2015 to 30 June 2025, hourly (Open-Meteo archive). A valve may be lowered only while the reading and the
next 24 h stay at or over the limit (the forecast taken as perfect). Crash every 12 h; nobody comes for 3, 7 or 14 days; the weather goes on.
No sun, no people; pump's last order 6 K low. The room: 70 % emitter, worst of four emitters. Run: after.py <weather.json>"""
import json, sys
import numpy as np
from multiprocessing import Pool
from ownhouse import *
X = np.array([np.nan if v is None else v for v in json.load(open(sys.argv[1]))["hourly"]["temperature_2m"]]); X = X[~np.isnan(X)]
H = 336; FWD = np.lib.stride_tricks.sliding_window_view(X, 25).min(1)
START = np.arange(0, len(X) - H - 25, 12)


def many(em, f, door, ix, rooms=1, size=.7, shift=-6., air=8., wall=40., dt=.5):
    S, K = len(ix), 4; fl = np.ones((1, K)); fl[:, :rooms] = f; sz = np.ones((1, K)); sz[:, 0] = size; o0 = X[ix][:, None]
    T = np.full((S, K), WANT); M = T - .35 * (T - o0); low = np.full(S, 99.); at = {}; gi, go = 2 / 3 / .35, 2 / 3 / .65
    for i in range(int(H / dt)):
        o = X[ix + int(i * dt)][:, None]; W = WANT + (em[0] - WANT) * (np.clip(WANT - o, 0, None) / (WANT - DES)) ** (1 / em[2]) + shift
        q = emitter(W, T, em, sz, fl) * (WANT - DES); mean = (T.sum(1, keepdims=True) - T) / (K - 1)
        T = T + dt / air * (q - (T - o) / 3 - gi * (T - M) + door * (mean - T)); M = M + dt / wall * (gi * (T - M) - go * (M - o))
        low = np.minimum(low, T[:, 0])
        if (i + 1) * dt in (72, 168, 336): at[int((i + 1) * dt)] = low.copy()
    return at


def row(a):
    name, f, limit, rooms = a; ix = START[FWD[START] >= limit]; cold = X[ix + 0] < 15; ix = ix[cold]; line = f"{name:26s}{limit:6.0f}{rooms:6d}{100 * np.mean((FWD < limit) & (X[:len(FWD)] < 15)) / np.mean(X < 15):10.0f}"
    for d in ("door open", "door shut, inner wall", "no warm neighbour"):
        r = [many(EMIT[e], f, DOOR[d], ix, rooms) for e in ("45/35", "55/35")]
        for h in (72, 168, 336): line += f"{min(x[h].min() for x in r):7.1f}{100 * max(np.mean(x[h] < 5) for x in r):6.1f}"
    return line


if __name__ == "__main__":
    print("coldest the room gets, C, and % of the crashes that bring it under 5 C, within 3 / 7 / 14 days; 'held': % of the heating hours (under 15 C) in which the limit keeps the valve open\n"
          + f"{'valve':26s}{'limit':>6s}{'rooms':>6s}{'held %':>10s}" + "".join(f"{d:>39s}" for d in ("door open", "door shut, inner wall", "no warm neighbour")))
    print("outdoors:", " ".join(f"{q}%:{np.percentile(X, q):.1f}" for q in (0, .1, 1, 5, 25, 50)))
    e = VALVE["equal percentage at 25 %"]; e75 = float(eq(np.array(.75)))
    jobs = [(n, f, l, r) for n, f, ls in (("shut", 0., (-5, 0, 2, 5, 8)), ("equal percentage at 25 %", e, (-5, 0, 2, 5)), ("linear at 25 %", .25, (-99, -5, 0)), ("equal percentage at 75 %", e75, (-99,))) for l in ls for r in (1, 2)]
    with Pool(4) as p:
        for l in p.imap(row, jobs, 1): print(l, flush=True)
