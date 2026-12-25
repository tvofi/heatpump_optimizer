"""eff_cycle.py: energy booked per half-hour cycle by the production cycle_draw against the true draw.

Metric: mean over 336 half-hour cycles (a week) of |booked kWh - true kWh| / mean true kWh, percent; and the week's bias, percent.
Booked = cycle_draw.mean_kw(coord, closing reading) x 0.5 h. Key: the value mean_kw returns. Range over 5 phase seeds = null spread.
Command: cd <tree> && PYTHONPATH=tests/hastub:custom_components python3 <this file>
CLOSING=1 is the arm without the module: the closing reading stands for the cycle.
Rows: onoff20/onoff50 (runs of 20/50 min, idle 25/70), modulating (new level each 15 min), long (6 h runs), steady (null: constant draw),
dropout (meter unread a third of the time), missed (one change in five never heard).
"""
import os, random
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import cycle_draw as cd
T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
class C: pass
def changes(row, r):
    t, out = r.uniform(-60, 0), []
    while t < 336 * 30:
        if row in ("onoff20", "dropout", "missed"): seg = [(r.uniform(15, 25), 2.0), (r.uniform(20, 30), 0.05)]
        elif row == "onoff50": seg = [(r.uniform(40, 60), 2.0), (r.uniform(60, 80), 0.05)]
        elif row == "modulating": seg = [(15.0, round(r.uniform(0.8, 2.5), 2))]
        elif row == "long": seg = [(r.uniform(300, 420), 2.0), (r.uniform(200, 300), 0.05)]
        else: seg = [(600.0, 1.3)]
        for d, kw in seg: out.append((t, kw)); t += d
    return out
def run(row, seed):
    r = random.Random(seed); ch = changes(row, r); coord = C(); err = tot = bias = 0.0
    draw = cd.draw_of(coord); i = 0; kw = ch[0][1]; heard = kw
    at = lambda m: T0 + timedelta(minutes=m)
    gaps = [(g, g + r.uniform(5, 15)) for g in range(7, 336 * 30, 33)] if row == "dropout" else []
    ev = sorted([(t, "k", v) for t, v in ch] + [(a, "off", 0) for a, _ in gaps] + [(b, "on", 0) for _, b in gaps] + [(30.0 * k, "z", 0) for k in range(337)])
    out = False; last = 0.0; e = 0.0; j = 0
    for t, kind, v in ev:
        e += kw * max(0.0, t - max(last, 0.0)) / 60; last = t
        if kind == "k":
            kw = v
            if not out and not (row == "missed" and r.random() < 0.2): draw.note(at(t), kw)
        elif kind == "off": out = True; draw.note(at(t), None)
        elif kind == "on": out = False; draw.note(at(t), kw)
        else:
            reading = None if out else kw; draw.close(at(t), reading); m = reading if os.environ.get('CLOSING') else cd.mean_kw(coord, reading)
            if t > 0 and m is not None: err += abs(m * .5 - e); bias += m * .5 - e; tot += e; j += 1
            e = 0.0
    return 100 * err / tot, 100 * bias / tot, j
for row in ("onoff20", "onoff50", "modulating", "long", "steady", "dropout", "missed"):
    v = [run(row, s) for s in range(5)]; a = [x[0] for x in v]; b = [x[1] for x in v]
    print(f"RESULT {row} abs_err_pct={sum(a)/5:.2f} [{min(a):.2f}..{max(a):.2f}] bias_pct={sum(b)/5:+.2f} [{min(b):+.2f}..{max(b):+.2f}] cycles={v[0][2]}")
