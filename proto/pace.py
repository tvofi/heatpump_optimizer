"""The rule for the next solve's budget (work.py's second half), and the days it is judged on. No clock: it counts solves.
python3 pace.py : one line per machine, the rule beside today and beside the first round's rule."""
import math
from typing import NamedTuple
TIMEOUT, FIRST, LEAST = 1800.0, 75000.0, 18750.0
WAITS = (4, 8, 16, 48)                     # shortened solves between two tries of a full one that is not expected to finish

class Pace(NamedTuple):
    """One entry's memory. ``need``: units the last finished full solve took. ``speed``: units per second of the last finished solve."""
    need: float = 0.0
    speed: float = 0.0
    kills: int = 0                         # full solves killed since a full one last finished
    row: int = 0                           # solves killed in a row, whatever their budget
    waited: int = 0                        # shortened plans since the last kill of a full one

def fits(p: Pace) -> bool: return bool(p.need and p.speed) and p.need / p.speed <= TIMEOUT
def paced(p: Pace) -> float:
    """What the machine did per second, times two thirds of the timeout, down to a power of two; without a speed, FIRST."""
    return max(LEAST, 2.0 ** int(math.log2(max(1.0, p.speed * TIMEOUT * 2 / 3)))) if p.speed else FIRST
def budget(p: Pace):
    """The next solve's budget; None: a full solve."""
    if p.row > 1: return LEAST              # two killed in a row
    if p.row: return max(LEAST, min(p.need / 2 if p.need else FIRST, paced(p)))   # never the killed size again
    if not p.kills or p.kills <= 4 and fits(p): return None    # the expectation is trusted four times running, then the schedule rules
    return None if p.waited >= WAITS[min(p.kills, len(WAITS)) - 1] else paced(p)
def after_solve(p: Pace, was, spent, seconds) -> Pace:
    speed = spent / max(seconds, 1e-3)
    if was is None: return Pace(need=spent, speed=speed)
    return p._replace(speed=speed, row=0, waited=p.waited + 1)
def after_timeout(p: Pace, was) -> Pace:
    return p._replace(kills=p.kills + (was is None), row=p.row + 1, waited=0 if was is None else p.waited)

if __name__ == "__main__":
    import random, statistics
    def day(rule, seconds, noise, need=150000.0, days=7, knows=True, hits=()):
        """``seconds``: a full solve's time here. ``noise``: its spread, uniform in the logarithm. ``hits``: solves a loaded box makes three times slower."""
        rng = random.Random(7); p = Pace(need, need / seconds) if knows else Pace(); t = 0.0; end = days * 86400; i = 0
        old = lifted = 0; o = None; c = dict(full=0, short=0, killed=0, stale=0.0); last = 0.0; worst = 0.0; ages = []; first = None
        while t < end:
            b = budget(p) if rule == "rule" else None if rule == "today" else o
            slow = (noise ** rng.uniform(-1, 1)) * (3.0 if i in hits else 1.0); i += 1
            units = need if b is None else min(need, max(b, 15000.0)); dur = units / (need / seconds) * slow
            if dur > TIMEOUT:
                c["killed"] += 1; t += TIMEOUT
                if rule == "rule": p = after_timeout(p, b)
                elif rule == "first round": o = FIRST if o is None else LEAST
            else:
                c["full" if b is None else "short"] += 1; done = t + dur; worst = max(worst, done - last); c["stale"] += max(0.0, done - last - 5400); last = done; first = first or done
                if rule == "rule": p = after_solve(p, b, units, dur)
                elif rule == "first round" and b is not None: o = None if units == need else max(LEAST, 2.0 ** int(__import__("math").log2(units / dur * 1200)))
                t = max(t + dur, t - t % 1800 + 1800)
        c["stale"] += max(0.0, end - last - 5400)
        return f"{c['full']:4d} full {c['short']:4d} short {c['killed']:4d} killed, no valid plan {c['stale'] / 3600:6.1f} h, longest gap {worst / 60:5.0f} min, first plan {first / 60 if first else -1:5.0f} min"
    for title, kw in (("700 s, killed once", dict(seconds=700, noise=1.2, hits=(5,))), ("1300 s, killed once", dict(seconds=1300, noise=1.2, hits=(5,))), ("1500 s, spread 1.36", dict(seconds=1500, noise=1.36)),
                      ("1700 s, spread 1.36", dict(seconds=1700, noise=1.36)), ("2000 s, spread 1.36", dict(seconds=2000, noise=1.36)), ("2600 s, never measured", dict(seconds=2600, noise=1.2, knows=False)),
                      ("5000 s, never measured", dict(seconds=5000, noise=1.2, knows=False)), ("20000 s, never measured", dict(seconds=20000, noise=1.2, knows=False)), ("300 s", dict(seconds=300, noise=1.36))):
        for rule in ("today", "first round", "rule"): print(f"{title:26s} {rule:12s} {day(rule, **kw)}")
