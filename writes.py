"""How many commands a day does a room's thermostat get under the design's C4 and C9?

Part A, the plan's own: the approved design's spike (spike.py, kernel.c of r13-per-room-r5), planned anew every 30 min from
the true state with the week's own weather, a rise written at once, a drop at the next of four blocks a day.
Part B, the flow's: 20 rooms minute by minute, one common lift as soon as shares times openings fall under 1, rounded up to the
step, falling only at a block. Ceilings of part B: half a degree over the wanted temperature in the 12 sunny rooms, a degree in
the others. Metric: commands a room and day (mean, busiest), and the most commands the house sends in any hour.
Usage: python3 -I writes.py <folder with the weather files> <processes>
"""
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import spike as S  # noqa: E402
import wx  # noqa: E402

WX = sys.argv[1]
NAMES = ("equal rooms", "sun in one room", "one small emitter", "two slabs, sun")


def plan_writes(job):
    city, name, start, days, step = job
    S.STEP = step
    tout, sun, _ = wx.load(WX, city)
    h, st, stand, told = S.HOUSES[name], None, None, None
    n = np.zeros((days, S.K), int)
    for p in range(days * S.N):
        k = start * S.N + p
        i0 = wx.see(S, tout, sun, k)
        if k % (S.N // 4) == 0:
            stand = None
        s = S.Case(h, "direct", st=st, i0=i0, cop=3.5, stand=stand)
        _, x, c = s.rule()
        c = np.minimum(np.array(c), s.chi)  # no ceiling taken: open, the top of the band
        c[0] = c[0] if stand is None else np.maximum(c[0], stand)
        stand = c[0].copy()
        if told is not None:
            n[p // S.N] += np.abs(stand - told) > 1e-6
        told = stand
        st = s.eval(x, c, track=True, n=1)[8]
    return job, n[1:]


def lifts(city, start, days, total, step, noise, seed=1):
    """Part B -> commands a room and day, lifts a day, the house's busiest hour."""
    g = np.random.default_rng(seed)
    tout, sun, _ = wx.load(WX, city)
    n, want = 20, 21.0
    share, face = np.full(n, total / n), np.where(np.arange(n) < 12, g.uniform(.3, 1., n), 0.0)
    T = want + g.uniform(-.2, .3, n)
    ceil = np.where(face > 0, want + .5, want + 1.0)
    told, lift, sent, count = ceil.copy(), 0.0, [], 0
    for m in range(days * 1440):
        k = start * S.N + m / 30
        out, sol = np.interp(k, np.arange(len(tout)), tout), np.interp(k, np.arange(len(sun)), sun)
        seen = np.round((T + g.normal(0, noise, n)) / .1) * .1
        need = 0.0
        while (share * np.clip(ceil + need - seen + .5, 0, 1)).sum() < 1 - 1e-9 and need < 8:
            need += .05
        need = np.ceil(need / step - 1e-9) * step
        new = need if m % 360 == 0 else max(lift, need)
        count += new > lift
        lift = new
        cmd = ceil + lift
        changed = int((np.abs(cmd - told) > 1e-6).sum())
        sent += [m] * changed
        told = cmd
        o = np.clip(told - T + .5, 0, 1)
        hot = 21 + 0.8 * .06 * (21 - out) / .1 * 1.3 + 2
        T = T + (o * .1 * np.maximum(hot - T, 0) - .06 * (T - out) + 1.5 * face * sol) / 1.5 / 60
    sent = np.array(sent)
    hour = max((((sent >= a) & (sent < a + 60)).sum() for a in np.unique(sent)), default=0)
    return len(sent) / n / days, count / days, int(hour)


if __name__ == "__main__":
    import json
    first = json.load(open(f"{WX}/munich.json"))["hourly"]["time"][0][:10]
    base = np.datetime64(first)
    at = {d: int((np.datetime64(d) - base).astype(int)) for d in ("2026-01-12", "2026-02-20", "2026-03-20")}
    print("Part B: 20 rooms, 7 days; shares' sum with all open, step, reading noise -> a room and day, lifts a day, busiest hour of the house")
    for total in (1.25, 1.5, 2.0):
        for step, noise in ((.5, 0.0), (.5, .1), (.1, .1)):
            print(f"  {total:4.2f} {step:3.1f} {noise:3.1f}" + "".join("   %s %s %4.1f %4.1f %4d" % ((c, d[5:]) + lifts(c, a, 7, total, step, noise))
                  for c, d, a in (("munich", "2026-01-12", at["2026-01-12"]), ("munich", "2026-02-20", at["2026-02-20"]))), flush=True)
    jobs = [(c, h, at[d], 4, step) for step in (.5, .1) for h in NAMES for c in ("munich", "stockholm") for d in ("2026-01-12", "2026-02-20")]
    with Pool(int(sys.argv[2])) as pool:
        out = pool.map(plan_writes, jobs, chunksize=1)
    print("Part A: the plan's commands a room and day over 3 days after the first: mean, busiest room's mean, most in one day")
    for step in (.5, .1):
        for h in NAMES:
            ns = [n for j, n in out if j[4] == step and j[1] == h]
            a = np.concatenate(ns)
            print(f"  step {step:3.1f} {h:20s}{a.mean():6.1f}{max(n.mean(0).max() for n in ns):6.1f}{a.max():5d}", flush=True)
