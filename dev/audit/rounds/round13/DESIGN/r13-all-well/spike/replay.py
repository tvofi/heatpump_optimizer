"""A healthy year and a year with each kind of fault, against the line: on how many days is it wrong?

The houses are those of the message path's replay (r13-message-path/spike/years.py): six kinds of house, three
climates, the plan stood in for by its worst healthy behaviour, and every healthy disturbance at once (airing, cool
nights, thermometer trips, raised floors, holidays). Four faults a house-year, one a quarter, two to eight days each.
The cold watch is the production one. A day is wrong when the line was wrong for an hour or more of it.
usage: PYTHONPATH=.:tests/hastub:<this folder> python3 replay.py <arm>... ; no arm: all
"""
import sys, time
from datetime import datetime, timedelta
from functools import lru_cache
import numpy as np
from custom_components.heatpump_optimizer import cold_watch as cw
from custom_components.heatpump_optimizer.inputs import max_age_for
from custom_components.heatpump_optimizer import const as K
import all_well as aw

DT = 1 / 6; N = int(365 * 24 / DT); CYC = 3                       # 10 min physics, 30 min cycle
H = {'light': (.15, 3, .0, 0), 'leaky': (.35, 12, 0, 0), 'tight': (.12, 4, 0, 0), 'default': (.15, 10, 0, 0),
     'slab': (.15, 10, 8, .8), 'heavy slab': (.10, 18, 14, .8)}
C = {'north': (2, 14), 'middle': (6, 10), 'coast': (9, 7)}
LAY = ('one sensor', 'listed rooms', 'two floors', 'no room sensor')
cells = [(h, c, l) for h in H for c in C for l in LAY]; M = len(cells)
Z = datetime(2026, 1, 1)
ROOM, TANK, OUT = K.CONF_INDOOR_TEMP_ENTITY, K.CONF_DHW_TEMP_ENTITY, K.CONF_OUTDOOR_TEMP_ENTITY
LIMIT = {k: max_age_for(k, 1.0, on_change=True) / 60 for k in (ROOM, TANK, OUT)}
ARMS = ('healthy', 'healthy, sensors drop out', 'pump stops, no signal', 'pump stops, notice ignored', 'pump reports a fault',
        'pump fault, restart every day', 'pump left in cooling', 'room sensor gone', 'room sensor silent, value kept',
        'room sensor stuck, still reports', 'tank sensor gone', 'outdoor sensor silent, value kept', 'prices gone', 'weather gone',
        'solver fails', 'update fails', 'cycle hangs', 'disinfection switch lost', 'hot water never heated', 'second floor gets no heat')
RULES = ('the design', 'notices only')
EXTRA = {'zone': 'with the cold watch on each measured zone', 'tank': 'with the cold watch on the tank'}


@lru_cache(maxsize=None)
def said(heard, planned, tried, measured, silent, notices, away, rule):
    f = aw.Facts(heard=heard, planned=planned, tried=tried, measured=measured, silent=silent, notices=dict(notices), away=away)
    if rule == 'notices only':     # the smallest thing that could be built: the notices that are up, nothing else
        f = aw.Facts(notices={k: False for k, ign in notices if not ign}, away=away, measured=True)
    return aw.line(f).state


def physics(arm):
    rng = np.random.default_rng(13)
    ua, cr, cs, ks = [np.array([H[h][i] for h, _, _ in cells], float) for i in range(4)]
    mean, sw = [np.array([C[c][i] for _, c, _ in cells], float) for i in range(2)]
    has = cs > 0; csd = np.where(has, cs, 1)
    noise = np.zeros((366, M)); e = rng.normal(0, 2., (366, M))
    for d in range(1, 366): noise[d] = .8 * noise[d - 1] + e[d]
    U = lambda p: rng.random((366, M)) < p
    size = ua * (21 - (mean - sw - 14)) * 1.15
    dear = rng.integers(0, 24, (366, M)); dearlen = rng.integers(2, 7, (366, M)); dhw = rng.integers(0, 23, (366, M))
    air_d = U(.5); air_h = rng.integers(6, 22, (366, M)); air_len = rng.choice([.17, .5, 1, 2], (366, M), p=[.5, .3, .15, .05])
    nightair = U(.3); trip = U(.01); trip_h = rng.integers(0, 22, (366, M)); raised = U(.03); away = np.zeros((366, M), bool)
    for m in range(M):
        for s in rng.integers(0, 355, 4): away[s:s + rng.integers(2, 9), m] = True
    bad = np.zeros((N, M), bool)
    for m in range(M):
        for q in range(4):
            a = int((q * 91 + rng.integers(8, 75)) * 24 / DT + rng.integers(0, 144)); b = a + int(rng.integers(2, 9) * 24 / DT)
            if not arm.startswith('healthy'): bad[a:b, m] = True
    gaps = np.zeros((3, N, M), bool)                                # room, tank, outdoor: a radio sensor's drop-outs
    if arm == 'healthy, sensors drop out':
        for k in range(3):
            for m in range(M):
                for s in rng.integers(0, N - 50, 26): gaps[k, s:s + max(1, int(rng.lognormal(np.log(.25), 1.) / DT)), m] = True
    stop = arm.startswith('pump')
    T = np.full(M, 21.); T2 = T.copy(); SL = np.full(M, 24.); SL2 = SL.copy(); W = np.full(M, 50.); kept = T.copy()
    X = np.zeros((N // CYC, M)); X2 = X.copy(); FL = X.copy(); TW = X.copy(); TR = X.copy()
    for i in range(N):
        t = i * DT; d = int(t // 24); h = t % 24; b = bad[i]
        To = mean - sw * np.cos(2 * np.pi * (t / 24 - 20) / 365) + noise[d] - 3.5 * np.cos(2 * np.pi * (h - 3) / 24)
        fl = np.where(away[d], 16., 20.)
        if h >= 8: fl = np.where(raised[d] & (fl == 20), fl + 2, fl)
        want = fl + .3 + (.5 if 6 <= h < 22 else 0)
        def heat(temp):
            q = np.clip((want - temp) * ua * 6 + ua * (want - To), 0, size)
            q = np.where(((h - dear[d]) % 24 < dearlen[d]) & (temp > fl + .1), 0, q); q = np.where((h >= dhw[d]) & (h < dhw[d] + 1), 0, q)
            return np.where(To < 5, -.3 * size, q) if i % 9 == 0 else q
        q, q2 = heat(T), heat(T2)
        if stop: q = np.where(b, 0, q); q2 = np.where(b, 0, q2)
        if arm == 'second floor gets no heat': q2 = np.where(b, 0, q2)
        u = ua + np.where(air_d[d] & (h >= air_h[d]) & (h < air_h[d] + air_len[d]), .30, 0)
        if h >= 22 or h < 6: u = u + np.where(nightair[d] & (To > 8) & (mean + noise[d] - sw * np.cos(2 * np.pi * (d - 20) / 365) > 12), .15, 0)
        q1 = np.where(has, ks * (SL - T), q); q3 = np.where(has, ks * (SL2 - T2), q2)
        SL = np.where(has, SL + (q - q1) * DT / csd, SL); SL2 = np.where(has, SL2 + (q2 - q3) * DT / csd, SL2)
        T, T2 = T + (q1 + .35 + ua * .5 * (T2 - T) - u * (T - To)) * DT / cr, T2 + (q3 + .35 + ua * .5 * (T - T2) - u * (T2 - To)) * DT / cr
        # the tank: 180 l, two draws a day, heated back from 44 degrees at 12 K an hour
        W = np.maximum(W - .2 * DT - np.where((abs(h - 7) < .01) | (abs(h - 19) < .01), rng.uniform(4, 14, M), 0), 15.)
        W = W + np.where((W < 44) & ~(b & (stop | (arm == 'hot water never heated'))), 12 * DT, 0)
        if i % CYC: continue
        c = i // CYC
        x = np.round(T + rng.normal(0, .05, M), 1); x = np.where(trip[d] & (h >= trip_h[d]) & (h < trip_h[d] + 1), 12., x)
        if 'kept' in arm or 'stuck' in arm:
            kept = np.where(b, kept, x); x = np.where(b & arm.startswith('room'), kept, x)
        X[c], X2[c], FL[c], TW[c], TR[c] = x, np.round(T2, 1), fl, np.round(W, 1), T
    return X, X2, FL, TW, TR, bad, gaps, away


def judge(arm, world, rule, extra=None):
    X, X2, FL, TW, TR, bad, gaps, away = world; lay = np.array([LAY.index(l) for _, _, l in cells])
    if arm.startswith('room'): bad = bad & (lay != 3)               # a house without a room sensor has none to lose
    wrong = np.zeros((366, M)); false = np.zeros((366, M)); short = np.zeros((366, M)); spoke = []; clear = []; kinds = {}
    for j in range(M):
        cold = cw.Cold(); other = cw.Cold(); since = began = ended = None; listed = lay[j] == 1
        for c in range(N // CYC):
            i = c * CYC; t = i * DT; d = int(t // 24); now = Z + timedelta(minutes=30 * c); b = bool(bad[i, j])
            if b and since is None: since = began = t; ended = None
            if not b and since is not None: since = None; ended = t
            age = t - since if since is not None else 0.
            sil = []; meas = None if lay[j] == 3 else True; room = float(X[c, j])
            quiet = b and (arm == 'room sensor gone' or arm == 'room sensor silent, value kept' and age > LIMIT[ROOM]) or gaps[0, i, j]
            if quiet and meas:
                room = None
                if listed: meas = False
                else: sil.append(ROOM)
            if gaps[1, i, j] or b and arm == 'tank sensor gone': sil.append(TANK)
            if gaps[2, i, j] or b and arm == 'outdoor sensor silent, value kept' and age > LIMIT[OUT]: sil.append(OUT)
            if b and arm == 'weather gone': sil.append('weather_entity')
            floor = float(FL[c, j])
            cold = cw.step(cold, now, room if meas is not None else None, floor, True)
            start = c % 672 == 0 or b and arm == 'pump fault, restart every day' and c % 48 == 0
            up = {}
            if cold.standing: up['house_cold'] = arm == 'pump stops, notice ignored'
            if extra == 'zone' and lay[j] == 2:
                other = cw.step(other, now, float(X2[c, j]), floor, True)
                if other.standing: up['house_cold'] = False
            if extra == 'tank':
                other = cw.step(other, now, float(TW[c, j]), 40., True)
                if other.standing: up['hot_water_cold'] = False
            if b and age > 0:
                # a fault latches 10 min after a run first reads it, so a cycle late after each start; the outbox remembers it
                if arm == 'pump reports a fault' or arm == 'pump fault, restart every day' and (rule == 'the design' or not start): up['pump_fault_hold'] = False
                if arm == 'pump left in cooling': up['pump_mode_cooling_cool'] = False
                if arm == 'solver fails' and age >= 1.5: up['solve_failures'] = False
            if b and arm == 'prices gone': up['price_feed_stale_network'] = False
            if b and arm == 'disinfection switch lost': up['dhw_disinfection_switch_lost'] = False
            heard = not (b and (arm == 'update fails' or arm == 'prices gone' and age > 24 or arm == 'cycle hangs' and age > 1.5))
            planned = not (b and arm == 'solver fails' and age > 1.5 or start)
            s = said(heard, planned, not start, meas, tuple(sil), tuple(sorted(up.items())), bool(away[d, j]), rule)
            asks = s in aw.ASKS; gap = bool(gaps[:, i, j].any())
            if b and not asks: wrong[d, j] += .5
            right = s == 'too_cold' and (TR[c, j] < floor or extra == 'zone' and lay[j] == 2 and X2[c, j] < floor)                 # the pump is back and the house still is too cold: no false word
            if not b and asks and not right and (ended is None or t - ended > 24):
                (short if gap else false)[d, j] += .5
                if not gap: kinds[s] = kinds.get(s, 0) + .5
            if b and asks and began is not None: spoke.append((t - began, lay[j])); began = None
            if not b and began is not None: spoke.append((np.inf, lay[j])); began = None
            if ended is not None and not asks: clear.append(t - ended); ended = None
    day = np.array([bad[d * 144:(d + 1) * 144].any(0) for d in range(365)])
    return dict(faulty=int(day.sum()), wrong=int((wrong >= 1).sum()), false=int((false >= 1).sum()), short=int((short > 0).sum()), spoke=spoke,
                clear=clear, kinds=kinds, by={LAY[k]: (int((wrong[:, lay == k] >= 1).sum()), int(day[:, lay == k].sum())) for k in range(4)})


if __name__ == '__main__':
    todo = [a for a in ARMS if not sys.argv[1:] or a in sys.argv[1:]]
    print(f'{M} houses a year each, {len(LAY)} layouts; age limits, h: { {k: round(v, 1) for k, v in LIMIT.items()} }', flush=True)
    for arm in todo:
        t0 = time.time(); world = physics(arm)
        runs = [(r, None) for r in RULES]
        if arm in ('healthy', 'second floor gets no heat', 'pump stops, no signal'): runs.append(('the design', 'zone'))
        if arm in ('healthy', 'hot water never heated', 'pump stops, no signal'): runs.append(('the design', 'tank'))
        for rule, extra in runs:
            r = judge(arm, world, rule, extra); s = np.array([x for x, _ in r['spoke']]); f = np.isfinite(s)
            p = '/'.join(f'{v:.1f}' for v in np.percentile(s[f], [50, 90, 100])) if f.any() else '-'
            print(f"{arm} | {rule}{', ' + EXTRA[extra] if extra else ''} | faulty days {r['faulty']}, called fine {r['wrong']}"
                  f" | healthy days called trouble {r['false']} {r['kinds'] or ''}| days with a short cannot-see {r['short']}"
                  f" | faults {len(s)} named {int(f.sum())}, after h p50/p90/max {p} | cleared within h {max(r['clear'], default=0):.1f}"
                  f" | by layout {r['by'] if r['wrong'] else ''}", flush=True)
        under = (world[2] - world[4] > 1).sum() * .5 / M
        print(f'   hours a house-year over 1 K under the floor {under:.0f}; {time.time() - t0:.0f} s', flush=True)
