"""FeeRule.coverage (production) against the mean of FeeRule.applies over minute samples stepped in UTC."""
import datetime as dt, random, time as T, math
from zoneinfo import ZoneInfo
import numpy as np
from custom_components.heatpump_optimizer import grid_fee as G
TZ = ZoneInfo("Europe/Stockholm"); UTC = dt.timezone.utc; MIN = dt.timedelta(minutes=1)
def stepped(rule, a, b):
    t = a.astimezone(UTC); end = b.astimezone(UTC); n = hit = 0
    while t < end:
        hit += rule.applies(t.astimezone(TZ)); n += 1; t += MIN
    return hit / n if n else float(rule.applies(a))
RULES = G.parse_rules("Nov-Mar Mon-Fri 06:00-22:00 = 1\n22:00-06:00 = 1\n23:30-00:30 = 1\n01:00-02:30 = 1\n02:30-03:00 = 1\nSun 00:00-03:00 = 1\nSat-Sun 21:45-02:15 = 1\nOct = 1\n07:07-12:13 = 1")
def starts(rng, seconds):
    anchors = [dt.datetime(2026, 3, 29, 1, tzinfo=UTC), dt.datetime(2026, 10, 25, 1, tzinfo=UTC)]
    for i in range(2000):
        if i < 800: s = anchors[i % 2] + dt.timedelta(minutes=rng.randint(-240, 240))
        elif i < 1200: s = dt.datetime(2026, 1, 1, tzinfo=TZ).astimezone(UTC) + dt.timedelta(days=rng.randrange(365), minutes=rng.randint(-60, 60))
        else: s = dt.datetime(2026, 1, 1, tzinfo=UTC) + dt.timedelta(minutes=rng.randrange(525600))
        if seconds: s += dt.timedelta(seconds=rng.randint(1, 59))
        yield s.astimezone(TZ)
for name, seconds, lengths in (("whole-minute, 15 min", False, [15]), ("whole-minute, 1-180 min", False, None), ("second-level, 15 min", True, [15]), ("second-level, 1-10800 s", True, "s")):
    rng = random.Random(7); worst = (0, None); diffs = []
    for s in starts(rng, seconds):
        d = dt.timedelta(minutes=15) if lengths == [15] else dt.timedelta(minutes=rng.randint(1, 180)) if lengths is None else dt.timedelta(seconds=rng.randint(1, 10800))
        e = (s.astimezone(UTC) + d).astimezone(TZ)
        for k, r in enumerate(RULES):
            c, m = r.coverage(s, e), stepped(r, s, e); x = abs(c - m); diffs.append(x)
            if x > worst[0]: worst = (x, (k, s.isoformat(), e.isoformat(), c, m))
    a = np.array(diffs)
    print(f"{name}: comparisons={len(a)} >1e-9={int((a>1e-9).sum())} mean={a.mean():.2e} max={a.max():.6f} worst={worst[1]}")
ex = (dt.datetime(2026,1,15,12,7,23,tzinfo=TZ), dt.datetime(2026,1,15,12,22,23,tzinfo=TZ))
r = G.parse_rules("12:15-13:00 = 1")[0]; print("12:07:23-12:22:23 vs 12:15 edge: coverage", r.coverage(*ex), "stepped", stepped(r, *ex))
class Stepped(G.GridFeeSchedule):
    def interval_fee(self, a, b, entity_value=None):
        t = a.astimezone(UTC); end = b.astimezone(UTC); n = 0; tot = 0.0
        while t < end:
            w = t.astimezone(TZ)
            for rule in self.rules:
                if rule.applies(w): tot += rule.rate
            n += 1; t += MIN
        return self.fixed + (tot / n if n else 0.0)
for label, spec in (("2 rules", "Nov-Mar Mon-Fri 06:00-22:00 = 0.25\nJul = 0.10"), ("9 rules", None)):
    rules = G.parse_rules(spec) if spec else RULES
    prod = G.GridFeeSchedule(mode="rules", rules=rules); alt = Stepped(mode="rules", rules=rules)
    s = dt.datetime(2026,1,15,6,7,23,tzinfo=TZ); e = (s.astimezone(UTC)+dt.timedelta(minutes=15)).astimezone(TZ)
    def t(f, n):
        best = 9e9
        for _ in range(15):
            a = T.perf_counter()
            for _ in range(n): f()
            best = min(best, (T.perf_counter()-a)/n)
        return best
    print(f"[{label}] one rule call 15 min: coverage {t(lambda: rules[0].coverage(s,e), 2000)*1e6:.1f} us, stepped {t(lambda: stepped(rules[0],s,e), 500)*1e6:.1f} us")
    print(f"[{label}] interval_fee 15 min: prod {t(lambda: prod.interval_fee(s,e),1000)*1e6:.1f} us, stepped {t(lambda: alt.interval_fee(s,e),500)*1e6:.1f} us")
    for n in (96, 192):
        grid = [(dt.datetime(2026,1,15,6,tzinfo=UTC)+dt.timedelta(minutes=15*i)).astimezone(TZ) for i in range(n)]
        diff = np.abs(prod.fee_vector(grid) - alt.fee_vector(grid)).max()
        print(f"[{label}] fee_vector {n} steps: prod {t(lambda: prod.fee_vector(grid),20)*1e3:.2f} ms, stepped {t(lambda: alt.fee_vector(grid),10)*1e3:.2f} ms, max diff {diff:.1e}")
