"""The rule for the next solve's budget (work.py's second half), and the days it is judged on. No clock: it counts solves.
python3 pace.py : one line per machine, the rule beside today and beside the first round's rule."""
import math
from typing import NamedTuple
TIMEOUT, FIRST, LEAST = 1800.0, 75000.0, 18750.0
WAITS = (2.0, 4.0, 8.0, 24.0)              # hours of shortened plans between two tries of a full solve that is not expected to finish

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
def waits(p: Pace, minutes: float) -> int:
    """The same wait as a count of plans at this entry's own interval (10 to 120 min), never under one."""
    return max(1, round(WAITS[min(p.kills, len(WAITS)) - 1] * 60 / minutes))
def budget(p: Pace, minutes: float = 30.0, refused: str = ""):
    """The next solve's budget; None: a full solve. A refused house is always given the full one, as today."""
    if refused: return None
    if p.row > 1: return LEAST              # two killed in a row
    if p.row: return max(LEAST, min(p.need / 2 if p.need else FIRST, paced(p)))   # never the killed size again
    if not p.kills or p.kills <= 4 and fits(p): return None    # the expectation is trusted four times running, then the schedule rules
    return None if p.waited >= waits(p, minutes) else paced(p)
def after_solve(p: Pace, was, spent, seconds) -> Pace:
    speed = spent / max(seconds, 1e-3)
    if was is None: return Pace(need=spent, speed=speed)
    return p._replace(speed=speed, row=0, waited=p.waited + 1)
def after_timeout(p: Pace, was) -> Pace:
    return p._replace(kills=p.kills + (was is None), row=p.row + 1, waited=0 if was is None else p.waited)

if __name__ == "__main__":
    import random, statistics
    def day(rule, seconds, noise, need=150000.0, days=7, knows=True, hits=(), minutes=30, seed=7):
        """``seconds``: a full solve's time here. ``noise``: its spread, uniform in the logarithm. ``hits``: solves a loaded box makes three times slower."""
        rng = random.Random(seed); cyc = minutes * 60; limit = max(3 * cyc, 5400); p = Pace(need, need / seconds) if knows else Pace(); t = 0.0; end = days * 86400; i = 0
        old = lifted = 0; o = None; c = dict(full=0, short=0, killed=0, stale=0.0); last = 0.0; worst = 0.0; ages = []; first = None
        while t < end:
            b = budget(p, minutes) if rule == "rule" else budget(p, minutes, "refused") if rule == "refused" else None if rule == "today" else o
            slow = (noise ** rng.uniform(-1, 1)) * (3.0 if i in hits else 1.0); i += 1
            units = need if b is None else min(need, max(b, 15000.0)); dur = units / (need / seconds) * slow
            if dur > TIMEOUT:
                c["killed"] += 1; t += TIMEOUT
                if rule in ("rule", "refused"): p = after_timeout(p, b)
                elif rule == "first round": o = FIRST if o is None else LEAST
            else:
                c["full" if b is None else "short"] += 1; done = t + dur; worst = max(worst, done - last); c["stale"] += max(0.0, done - last - limit); last = done; first = first or done
                if rule in ("rule", "refused"): p = after_solve(p, b, units, dur)
                elif rule == "first round" and b is not None: o = None if units == need else max(LEAST, 2.0 ** int(__import__("math").log2(units / dur * 1200)))
                t = max(t + dur, t - t % cyc + cyc)
        c["stale"] += max(0.0, end - last - limit)
        return c["full"], c["short"], c["killed"], c["stale"] / 3600, worst / 60
    KW = [("700 s, killed once", dict(seconds=700, noise=1.2, hits=(5,))), ("1300 s, killed once", dict(seconds=1300, noise=1.2, hits=(5,))), *((f"{x} s, spread 1.36", dict(seconds=x, noise=1.36)) for x in (1500, 1700, 1800, 2000)),
          ("2600 s, never measured", dict(seconds=2600, noise=1.2, knows=False)), ("5000 s, never measured", dict(seconds=5000, noise=1.2, knows=False)), ("20000 s, never measured", dict(seconds=20000, noise=1.2, knows=False)), ("300 s", dict(seconds=300, noise=1.36))]
    for minutes in (30, 10, 120):
        print(f"interval {minutes} min; a week, mean of 50 draws: full / short / killed / hours without a valid plan / longest gap in min (the worst draw)")
        for title, kw in KW:
            for rule in ("today", "refused", "rule"):
                x = [day(rule, minutes=minutes, seed=q, **kw) for q in range(50)]; m = [statistics.mean(c) for c in zip(*x)]
                if rule == "refused": assert x == [day("today", minutes=minutes, seed=q, **kw) for q in range(50)], "a refused house is not as today"; continue
                print(f"  {title:24s} {rule:6s} {m[0]:6.0f} {m[1]:6.0f} {m[2]:6.0f} {m[3]:7.1f} {max(c[4] for c in x):7.0f}")
