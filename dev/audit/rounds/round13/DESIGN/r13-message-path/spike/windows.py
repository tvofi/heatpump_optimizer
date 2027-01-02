"""Which Off windows leave a dead pump unfound: the rule for `cold_unwatched` against the real step(). usage: windows.py <tree with the sketch>"""
import os
for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
import sys; sys.path.insert(0, sys.argv[1]+"/custom_components")
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import cold_watch as cw, quiet_windows as q
MON = datetime(2026, 1, 5, tzinfo=timezone.utc)


def off_steps(spec):
    """A week of 15 min steps, Monday first: True where the owner's Off window stands."""
    found = q.step_actions(MON, 7*96, .25, None, spec)
    return [False]*(7*96) if found is None else [int(a) == q.ACTION_OFF for a in found]


def watched(spec, interval_min):
    """Every day some stretch without an Off window lasts the hold and two cycles: one to read, one to be past it."""
    off, need, run, best = off_steps(spec), cw.HOLD/timedelta(minutes=15)+2*interval_min/15, 0, [0]*7
    for i, closed in enumerate(off+off):  # twice round, so Sunday's stretch runs into Monday
        run = 0 if closed else run+1
        if i >= 7*96: best[i//96-7] = max(best[i//96-7], run)
    return min(best) >= need


def found(spec, interval_min, offset_min):
    """A house falling 0.1 K an hour from its floor for eight days: the hour its alarm comes, or None."""
    off, s = off_steps(spec), cw.Cold()
    for i in range(8*24*60//interval_min):
        m = i*interval_min+offset_min
        s = cw.step(s, MON+timedelta(minutes=m), max(5., 20-.1*m/60), 20., not off[m//15 % (7*96)])
        if s.standing: return round(m/60, 1)


def every(p, l): return ",".join(f"{h:02d}:00-{h+l:02d}:00" for h in range(0, 24, p))
print(f"{'Off windows':22s} cycle  watched  dead pump found after, h (the cycle's first minute 0, 5, 10)")
bad = 0
for name, spec in (("none", None), ("22:00-06:00", "22:00-06:00"), ("2 h in 8", every(8, 2)), ("1 h in 6", every(6, 1)), ("2 h in 6", every(6, 2)), ("1 h in 4", every(4, 1)), ("2 h in 4", every(4, 2))):
    for minutes in (10, 30, 60, 120):
        w = watched(spec, minutes); hours = [found(spec, minutes, o) for o in (0, 5, 10)]; bad += w and None in hours
        print(f"{name:22s} {minutes:4d}   {str(w):7s}", hours)
print("watched houses whose dead pump is not found:", bad)
