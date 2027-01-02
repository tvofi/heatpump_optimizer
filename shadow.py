"""On how many winter days does a plan have ceilings, and what does "7 of the last 10 days" make of them?

The approved design's spike (spike.py, kernel.c of r13-per-room-r5), heat-told pump, one plan a day at 06:00 over the next 24 h
with the day's own weather, rooms at their wanted temperature. A day counts when the judge of part 1 takes a plan with
ceilings (Case.rule). Usage: python3 -I shadow.py <folder with the weather files> <processes>
"""
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import spike as S  # noqa: E402
import wx  # noqa: E402

WX, CITIES = sys.argv[1], ("stockholm", "copenhagen", "amsterdam", "munich")
NAMES = ("equal rooms", "sun in one room", "one small emitter", "one room wanted at 17")


def day(job):
    city, name, d = job
    tout, sun, _ = wx.load(WX, city)
    i0 = wx.see(S, tout, sun, d * S.N + 12)
    s = S.Case(S.HOUSES[name], "direct", i0=i0, cop=3.5)
    r, _, c = s.rule()
    return job, float(s.open[0][0]), float(r[0][0]), c is not s.free


def count(days, need, of, leave):
    """Days under control and changes of state: in at `need` of the last `of` days, out under `leave` of them."""
    on, held, flips = False, 0, 0
    for d in range(len(days)):
        past = sum(days[max(0, d - of):d])
        new = past >= (leave if on else need)
        flips, on = flips + (new != on), new
        held += on
    return held, flips


if __name__ == "__main__":
    n = len(wx.load(WX, CITIES[0])[0]) // S.N - 2
    jobs = [(c, h, d) for h in NAMES for c in CITIES for d in range(n)]
    with Pool(int(sys.argv[2])) as pool:
        out = pool.map(day, jobs, chunksize=8)
    took = {}
    gain = {}
    for (c, h, d), first, rule, t in out:
        took.setdefault((h, c), []).append(t)
        gain.setdefault((h, c), []).append((first - rule) / first)
    print(f"{n} days from {wx.load(WX, CITIES[0])[2][0][:10]}. Per cell: days under control, and changes of state")
    rules = (("7 of 10, out under 7", 7, 10, 7), ("7 of 10, out under 1", 7, 10, 1), ("7 of 30, out under 1", 7, 30, 1))
    print(f"{'house':23s}{'city':11s}{'days with':>10s}{'over 1 %':>9s}{'first 7th':>10s}" + "".join(f"{r[0]:>22s}" for r in rules))
    for (h, c), days in took.items():
        seventh = next((d + 1 for d in range(n) if sum(days[:d + 1]) == 7), 0)
        print(f"{h:23s}{c:11s}{sum(days):10d}{sum(g > .01 for g in gain[h, c]):9d}{seventh:10d}"
              + "".join("%18d%4d" % count(days, *r[1:]) for r in rules))
