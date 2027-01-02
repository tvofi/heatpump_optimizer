"""What does the step of the command cost? The approved design's spike on every ninth day of a winter, one plan a day at 06:00.

Metric: bill and comfort (the spike's J) summed over the days, with every thermostat open and with the rule's ceilings sent on
steps of 0.1, 0.5 and whole degrees, rounded up. Control: the house of equal rooms, where no step may change anything.
Usage: python3 -I steps.py <folder with the weather files> <processes>
"""
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spike as S  # noqa: E402
import wx  # noqa: E402

WX, STEPS = sys.argv[1], (.1, .5, 1.)


def day(job):
    city, name, d = job
    tout, sun, _ = wx.load(WX, city)
    i0 = wx.see(S, tout, sun, d * S.N + 12)
    s, out = S.Case(S.HOUSES[name], "direct", i0=i0, cop=3.5), []
    for S.STEP in STEPS:
        out.append(float(s.rule()[0][0][0]))
    return job, float(s.open[0][0]), out


if __name__ == "__main__":
    jobs = [(c, h, d) for h in ("equal rooms", "sun in one room", "one small emitter", "one room wanted at 17") for c in ("stockholm", "munich") for d in range(0, 180, 9)]
    with Pool(int(sys.argv[2])) as pool:
        got = pool.map(day, jobs, chunksize=2)
    print(f"{'house':23s}{'city':11s}{'open':>9s}" + "".join(f"{f'step {x}':>10s}" for x in STEPS) + "   share of the gain at 0.1 kept at 0.5 and at 1")
    for h in ("equal rooms", "sun in one room", "one small emitter", "one room wanted at 17"):
        for c in ("stockholm", "munich"):
            rows = [(o, r) for j, o, r in got if j[0] == c and j[1] == h]
            base, by = sum(o for o, _ in rows), [sum(r[i] for _, r in rows) for i in range(3)]
            g = base - by[0]
            print(f"{h:23s}{c:11s}{base:9.1f}" + "".join(f"{v:10.1f}" for v in by) + (f"   {(base - by[1]) / g:5.2f} {(base - by[2]) / g:5.2f}" if g > .01 * base else "   no gain"))
