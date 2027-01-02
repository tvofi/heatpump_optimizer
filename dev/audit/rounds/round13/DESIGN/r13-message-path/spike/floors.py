"""Where the cold alarm's floor comes from: the real step(), the 100 houses of houses.py, and the integration's own floors.

The house is heated to the floor the solve holds (``OptimizationConfig.get_temp_bounds`` of the bands ``away`` gives it); the
alarm is given the payload's ``min_temperature`` (the rule before), or ``away.delivered_floors_c`` (the rule now).
usage: floors.py <tree of the repair of delivered_floors_c> <arm> ...; no arm: all
"""
import os
for _pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_pin, "1")
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
tree = sys.argv[1]; sys.path[:0] = [tree+'/tests/hastub', tree+'/custom_components']; picked = sys.argv[2:]; sys.argv = sys.argv[:1]
import cold_watch as cw, houses as H
from heatpump_optimizer import away
from heatpump_optimizer.optimizer import OptimizationConfig
from heatpump_optimizer.zone_solver import ZoneComfort, zone_configs
DT, N, M, Z = H.DT, H.N, H.M, datetime(2026, 1, 1, tzinfo=timezone.utc)
DATES = frozenset((Z+timedelta(days=d)).date() for d in (20, 21, 22))
HOUSE = OptimizationConfig(target_temp=21., min_temp=19., max_temp=23., comfort_temp_day=21., comfort_temp_night=19.5)
HOLIDAY = replace(HOUSE, holiday_comfort_day=16., holiday_comfort_night=16.)
zoned = lambda opt, *days: replace(opt, zones=tuple(ZoneComfort(f'z{i}', day_c=d, from_house=True) for i, d in enumerate(days)))
gone = lambda c: away.AwayState(active=True, setback_temperature=c, target_temperature=c)
home = lambda t: None
trip = lambda c: lambda t: gone(c) if 480 <= t < 720 else None
work = lambda c: lambda t: gone(c) if (t//24) % 7 < 5 and 8 <= t % 24 < 17 else None
#: name: (configuration, holiday dates, away by hour)
ARMS = {
    'plain': (HOUSE, frozenset(), home), 'night 3 K lower': (replace(HOUSE, night_min_offset=3.), frozenset(), home),
    'holiday dates at 16': (HOLIDAY, DATES, home), '10 days away at 15': (HOUSE, frozenset(), trip(15.)),
    'weekday absences at 16': (HOUSE, frozenset(), work(16.)), 'absences and holiday dates': (HOLIDAY, DATES, work(16.)),
    'first zone at 16.5': (zoned(HOUSE, 16.5, 21.), frozenset(), home), 'first zone at 16.5, holiday': (zoned(HOLIDAY, 16.5, 21.), DATES, home),
    'first zone at 16.5, away': (zoned(HOUSE, 16.5, 21.), frozenset(), trip(15.)), 'first zone at 22': (zoned(HOUSE, 22., 18.), frozenset(), home),
    'list mean, zones 21 and 12': (zoned(HOUSE, 21., 12.), frozenset(), home), 'list mean, holiday': (zoned(HOLIDAY, 21., 12.), DATES, home),
}


def floors(opt, dates, state):
    """Per hour: each zone's floor as the solve holds it, as the rails hold it, and the payload's."""
    held, rails, pay = [], [], []
    for h in range(int(N*DT)+1):
        when = Z+timedelta(hours=h); st = state(h); cfg = replace(opt, holiday_dates=dates, **away._planned_fields(opt, st, ()))
        held.append([c.get_temp_bounds(float(when.hour), when)[0] for c in (zone_configs(cfg) or (cfg,))])
        rails.append(away.delivered_floors_c(opt, st, when, dates, 0., lambda _: None)); low = away.setback_floor_c(opt, st); pay.append(opt.min_temp if low is None else low)
    return np.array(held), np.array(rails), np.array(pay)


def count(X, floor, dead):
    n = np.zeros(M, int); before = np.zeros(M, bool); first = np.full(M, np.nan); start = datetime(2026, 1, 1); fl = [float(floor[int(i*DT+1e-9)]) for i in range(N)]
    for j in range(M):
        s = cw.Cold()
        for i, x in enumerate(X[:, j].tolist()):
            s2 = cw.step(s, start+timedelta(minutes=10*i), x, fl[i])
            if i*DT <= (dead or 72): before[j] = s2.standing
            if s2.standing and not s.standing and i*DT >= 72:
                n[j] += 1
                if dead and i*DT >= dead and np.isnan(first[j]): first[j] = i*DT-dead
            s = s2
    f = first[~np.isnan(first)]
    up = f", standing before {before.sum()}" if before.any() else ''
    return (f"found {f.size}, h median/90%/max {np.percentile(f, 50):.1f}/{np.percentile(f, 90):.1f}/{f.max():.1f}" if f.size else 'found 0')+up if dead else f"alarms {n.sum():3d} in {(n > 0).sum():3d} of {M} houses{up}"


for name in picked or ARMS:
    opt, dates, state = ARMS[name]; held, rails, pay = floors(opt, dates, state); mean = name.startswith('list mean')
    for dead in (None, 480, 720) if 'holiday' in name else (None, 720):
        xs = []
        for z in range(held.shape[1] if mean else 1):
            H.rng = np.random.default_rng(7); xs.append(H.traces(-15, lambda t: held[int(t+1e-9), z], None, dead)[0])
        X = np.round(sum(xs)/len(xs), 1); what = f"{'dead pump at h '+str(dead) if dead else 'healthy':19s}"
        rules = {'payload': pay, 'delivered': rails[:, 0]} | ({'delivered, mean': rails.mean(axis=1)} if mean else {})
        done = {}
        for rule, fl in rules.items():
            if dead and rule == 'payload' and 'zone at 22' not in name: continue  # how soon a pump is found: the rule now
            key = fl.tobytes(); done[key] = done.get(key) or count(X, fl, dead)
            print(f"{name:28s} {what} {rule:16s} {fl.min():4.1f}..{fl.max():4.1f}  {done[key]}", flush=True)
