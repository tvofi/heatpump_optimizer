"""Rules for the part of the surprise the thermostat's house shares, side by side on one real house.

Run from the prototype's tree: PYTHONPATH=tests/hastub:tests:custom_components:<this folder> python3 arms.py [SET ...] [--days 30] [--jobs 4]
The house is the reviewer's (`rev.py`: air, slab, a slow wall the model lacks, people, windows) or the model itself ("exact").
Every rule sees the same real house, commands and weather; the truth is the same house under the plain thermostat. off: SEK shown less true.
"""
import os, sys, math, logging, argparse
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
logging.disable(50)
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
import numpy as np

CLIM = {"jan": (-3., 3., 2.5, 120., 1.1, .8), "apr": (6., 6., 2.5, 600., .9, .6), "jul": (18., 6., 2.5, 750., .5, .4)}


def sky(season, days, seed):
    m, a, sd, s, pr, sw = CLIM[season]; g = np.random.default_rng(seed); off = 0.; O = []; U = []; P = []
    for _ in range(days):
        off = .7 * off + g.normal(0, sd); cl = g.uniform(.15, 1.); lvl = pr * g.uniform(.7, 1.3)
        for q in range(48):
            h = q / 2; O.append(m + off + a * math.sin((h - 9) / 24 * 2 * math.pi)); U.append(s * cl * max(0., math.sin((h - 5) / 15 * math.pi)) if 5 < h < 20 else 0.)
            P.append(max(.05, lvl + pr * sw * (.55 * math.exp(-((h - 8) / 2) ** 2) + .75 * math.exp(-((h - 18.5) / 2.5) ** 2) - .5 * math.exp(-((h - 3) / 3) ** 2))))
    return map(np.array, (O, U, P))


class Mine:
    """Air, slab and a deep wall the model does not have, people, windows with hysteresis (the reviewer's house)."""
    def __init__(s, loss, opens, cop, model, kw, cr=3.5, cw=8.): s.T, s.B, s.W = 21., 23., 20.5; s.k, s.o, s.c, s.m, s.open, s.kw, s.cr, s.cw = loss, opens, cop, model, False, kw, cr, cw
    def run(s, kw, o, u, h, wind):
        q = kw * s.m.compute_cop(o) * s.c
        for i in range(30):
            dt = 1 / 60; hh = (h + i / 60) % 24; ppl = .55 if 17 <= hh < 23 else .2
            if s.o: s.open = s.T > s.o or (s.open and s.T > s.o - .7)
            vent = (.5 * max(0., s.T - o)) if s.open else 0.
            a = .9 * (s.B - s.T); w = s.kw * (s.W - s.T)
            s.T += dt * (a + w + ppl + .0095 * u - .11 * s.k * (s.T - o) - vent) / s.cr; s.B += dt * (q - a) / 5.5; s.W += dt * (-w - .04 * s.k * (s.W - o)) / s.cw
    def state(s, o):
        from heatpump_optimizer.thermal_model import ThermalState
        return ThermalState(room_temperature=s.T, slab_temperature=s.B, upper_floor_temperature=s.T, lower_floor_temperature=s.T, outdoor_temperature=o, buffer_tank_temperature=35.)


class Exact:
    def __init__(s, opt, start): s.opt, s.s = opt, start
    def run(s, kw, o, u, h, wind):
        for _ in range(2): s.s = s.opt.model.simulate_step(s.s, kw, o, wind, 0., u, .25)
    def state(s, o): return replace(s.s, outdoor_temperature=o)


class Rule:
    """The room's gap under one rule; `own` is the part of the room's surprise (K) the thermostat's house does not see."""
    def __init__(s, name): s.name, s.g, s.P, s.th, s.kw, s.dh = name, None, np.eye(3) * 1e2, np.zeros(3), 0., 0.; s.b = 0.; s.open = False
    q = np.zeros(5); ridge = 1.
    def r(s):  # the slope of the surprise on the room's modelled change, drawn to 0 while little is known
        w, x, y, xx, xy = s.q
        return 0. if w < 1 else float(np.clip((xy - x * y / w) / (xx - x * x / w + s.ridge), 0., 5.))
    def own(s, sur, moved, gap, room, slab, out, gslab):
        n = s.name
        if n == "shared": return 0.
        if n == "loss":  # a loss in a house warmer than the thermostat's is its own until they meet
            return max(sur, min(0., moved)) if sur < 0 > moved else 0.
        if n == "close": return (max(sur, moved) if sur < 0 > moved else min(sur, moved) if sur > 0 < moved else 0.)
        if n.startswith("big"):  # the loss rule, for a loss larger than N hundredths of a degree an interval
            return max(sur, min(0., moved)) if sur < -float(n[3:]) / 100 and moved < 0 else 0.
        if n == "window":  # the loss rule, while a window is known to be open
            return max(sur, min(0., moved)) if s.open and sur < 0 > moved else 0.
        if n == "bank":  # the loss rule, and what was kept so is given back by the next gain
            if sur < 0 > moved: own = max(sur, moved); s.b -= own; return own
            if sur > 0: back = min(sur, s.b); s.b -= back; return back
            return 0.
        if n.startswith("speed"):  # bigN, and one learned number: how much quicker the room answers than the model says
            first = max(sur, min(0., moved)) if sur < -.3 and moved < 0 else 0.; days_, _, rg = n[5:].partition("r"); s.ridge = float(rg or 10) / 10
            dr, dg = s.dreal, s.dref; own = first - s.r() * (dg - dr)
            if sur > -.3:
                f = math.exp(-.5 / 24 / float(n[5:].partition("r")[0])); s.q = s.q * f + np.array([1., dr, sur, dr * dr, dr * sur])
            return own
        if n.startswith("even") or n.startswith("flat"):  # where the houses stand apart the surprise is shared as its day's mean; even: a large loss first as bigN
            first = max(sur, min(0., moved)) if n[0] == "e" and sur < -.3 and moved < 0 else 0.
            rest = sur - first; mean = s.b; s.b += (rest - s.b) * (1 - math.exp(-.5 / 24))
            return first + min(1., abs(gap) / (float(n[4:]) / 10)) * (rest - mean)
        if n == "ratio": return -sur * gap / max(3., room - out)
        if n.startswith("fade"):  # the gap fades with a time constant of its own, h
            return moved * (1 - math.exp(-.5 / float(n[4:])))
        if n.startswith("learn"):  # the surprise's slope on the house's own warmth, least squares that forgets in 10 days
            x = np.array([1., room - 21., slab - 23. if n == "learn2" else 0.])
            own = -(s.th[1] * gap + s.th[2] * gslab)
            f = math.exp(-.5 / 240); K = s.P @ x / (f + x @ s.P @ x)
            s.th = s.th + K * (sur - x @ s.th); s.P = (s.P - np.outer(K, x @ s.P)) / f
            s.P = np.minimum(s.P, 1e3) if np.trace(s.P) > 1e4 else s.P
            return own
        raise KeyError(n)


def one(job):
    name, season, kind, ctl, o_, days, rules = job
    o = {"loss": 1., "opens": None, "cop": 1., "up": 1., "down": 1., "seed": 11, "night": 19.5, "kw": .7, "noise": 0., "step": 0., "cr": 3.5, "cw": 8., **o_}
    from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries, ThermalState
    from heatpump_optimizer import saving_house as SH
    from profiles import solve_inputs
    import kinds
    opt, _c, _g = kinds.build({"two_zone": False, "dhw": False, "buffer_tank_volume": 0.}, {})
    if o.get("mass"): opt.model = ThermalModel(replace(opt.model.params, room_thermal_mass=o["mass"], slab_thermal_mass=5.5, slab_heat_transfer=.9))
    lead, wind, WATER = 3, 2., .2
    O, U, P = sky(season, days + lead + 2, o["seed"])
    hr = np.arange(48) / 2; want = np.where((hr >= 22) | (hr < 6.5), o["night"], 21.)
    s0 = ThermalState(room_temperature=21., slab_temperature=22., upper_floor_temperature=21., lower_floor_temperature=21., buffer_tank_temperature=35.)
    mk = (lambda: Mine(o["loss"], o["opens"], o["cop"], opt.model, o["kw"], o["cr"], o["cw"])) if kind == "mine" else (lambda: Exact(opt, s0))
    a, b = mk(), mk(); heat = opt._stored_thermal_energy; rng = np.random.default_rng(3)
    def seen(st):  # what the sensor reports
        t = st.room_temperature + (rng.normal(0, o["noise"]) if o["noise"] else 0.)
        t = round(t / o["step"]) * o["step"] if o["step"] else t
        return replace(st, room_temperature=t, upper_floor_temperature=t, lower_floor_temperature=t)
    ser = lambda x, y: WeatherSeries(outdoor_temps=np.full(2, x), wind_speeds=np.full(2, wind), precipitation=np.zeros(2), solar_radiation=np.full(2, y))
    thermo = lambda st, x, y, t, start: opt._compute_baseline_power(ser(x, y), st, .25, np.full(2, t), start=start)
    R = [Rule(r) for r in rules]; tot = dict.fromkeys("paid kwh twin dh today th".split(), 0.); cops = []; res = None; s = seen(a.state(float(O[0])))
    import time; t0 = time.time()
    for k in range((days + lead) * 48):
        q = k % 48; x, y, pr = float(O[k]), float(U[k]), float(P[k]); book = k >= lead * 48; t = b.state(x); goal = float(want[q])
        if ctl == "solver":
            goal = 21.
            if k % 8 == 0:
                w = slice(k, k + 48); from datetime import datetime, timedelta
                res = opt.optimize(inputs=solve_inputs(initial_state=s, prices=P[w], outdoor_temps=O[w], wind_speeds=np.full(48, wind), precipitation=np.zeros(48), solar_radiation=U[w], start_time=datetime(2026, {"jan": 1, "apr": 4, "jul": 7}[season], 1) + timedelta(minutes=30 * k)))
            kw = float(res.power_schedule[k % 8])
        else:
            day = P[k - q:k - q + 48]; r = np.argsort(np.argsort(day, kind="stable"), kind="stable")[q]
            aim = goal + (0. if ctl == "plain" else o["up"] if r < 16 else -o["down"] if r >= 32 else 0.)
            kw = float(np.mean(thermo(s, x, y, aim, s)[0]))
        ts = seen(t) if (o["noise"] or o["step"]) else t
        tkw = float(np.mean(thermo(ts, x, y, goal, ts)[0])); held = float(np.mean(thermo(s, x, y, goal, None)[0]))
        pred = s
        for _ in range(2): pred = opt.model.simulate_step(pred, kw, x, wind, 0., y, .25)
        a.run(kw, x, y, q / 2, wind); b.run(tkw, x, y, q / 2, wind)
        nx = float(O[k + 1]); e, f = seen(a.state(nx)), b.state(nx); E = .5 * pr; sur = e.room_temperature - pred.room_temperature
        for r in R:
            r.open = getattr(a, "open", False)
            g = r.g or {n: 0. for n in ("room_temperature", "slab_temperature")}
            st = SH.beside(s, g); pw, end = thermo(s, x, y, goal, st)
            m = {n: getattr(end, n) - getattr(pred, n) for n in g}
            r.dreal, r.dref = pred.room_temperature - s.room_temperature, end.room_temperature - st.room_temperature
            m["room_temperature"] -= r.own(sur, m["room_temperature"], g["room_temperature"], s.room_temperature, s.slab_temperature, x, g["slab_temperature"])
            if book: r.kw += float(np.mean(pw)) * E; r.dh += heat(e) - heat(s) - heat(SH.beside(e, m)) + heat(st)
            r.g = m
        if book:
            tot["paid"] += (kw + WATER) * E; tot["kwh"] += (kw + WATER) * .5; tot["twin"] += tkw * E + WATER * E; tot["today"] += (held + WATER) * E
            tot["dh"] += heat(e) - heat(s) - heat(f) + heat(t); tot["th"] += heat(pred) - heat(s); cops.append(opt.model.compute_cop(x)); tot["w"] = tot.get("w", 0.) + WATER * E
        s = e
    each = tot["paid"] / tot["kwh"] / np.mean(cops); true = tot["twin"] - tot["paid"] + tot["dh"] * each
    out = {"today": tot["today"] - tot["paid"] + tot["th"] * each - true, **{r.name: r.kw + tot["w"] - tot["paid"] + r.dh * each - true for r in R}}
    return name, tot["paid"], true, out, time.time() - t0


J, A, L = "jan", "apr", "jul"
SETS = {
    "null": [("jan plain", J, "mine", "plain", {}), ("apr plain opens 22", A, "mine", "plain", {"opens": 22.}), ("jul plain opens 23", L, "mine", "plain", {"opens": 23.}), ("jan shift, model as house", J, "exact", "shift", {}), ("apr shift, model as house", A, "exact", "shift", {"up": 2.})],
    "jan": [("jan shift", J, "mine", "shift", {}), ("jan shift 21 flat", J, "mine", "shift", {"night": 21.}), ("jan shift seed 5", J, "mine", "shift", {"seed": 5}), ("jan shift +2/-1", J, "mine", "shift", {"up": 2.}), ("jan loss x1.25 +2/-1", J, "mine", "shift", {"up": 2., "loss": 1.25}), ("jan loss x0.8 +2/-1", J, "mine", "shift", {"up": 2., "loss": .8}), ("jan pump +25%", J, "mine", "shift", {"cop": 1.25}), ("jan pump -20%", J, "mine", "shift", {"cop": .8})],
    "mass": [(f"jan model mass {m}", J, "mine", "shift", {"mass": m}) for m in (2., 3.5, 5., 7., 11.5)],
    "wall": [(f"jan wall {w}", J, "mine", "shift", {"kw": w}) for w in (0., .35, 1.5, 3.)],
    "win": [(f"apr +{u:g}/-1 opens {w} seed {z}", A, "mine", "shift", {"opens": w, "up": u, "seed": z}) for z in (11, 5) for u in (1., 2.) for w in (None, 23., 22.)] + [("jul shift opens 23", L, "mine", "shift", {"opens": 23., "night": 21.})],
    "noise": [("jan shift, sensor 0.1 K steps", J, "mine", "shift", {"step": .1}), ("jan shift, sensor 0.5 K steps", J, "mine", "shift", {"step": .5}), ("jan shift, noise 0.1 K", J, "mine", "shift", {"noise": .1}), ("jan shift, noise 0.05 K", J, "mine", "shift", {"noise": .05}), ("jan exact, noise 0.05 K", J, "exact", "shift", {"noise": .05}), ("apr exact, noise 0.05 K", A, "exact", "shift", {"up": 2., "noise": .05}), ("apr exact, noise 0.1 K", A, "exact", "shift", {"up": 2., "noise": .1}), ("jan exact, noise 0.1 K", J, "exact", "shift", {"noise": .1}), ("jan plain, noise 0.1 K", J, "mine", "plain", {"noise": .1})],
    "solver": [("jan solver 8 d", J, "mine", "solver", {}), ("jan solver seed 5", J, "mine", "solver", {"seed": 5}), ("apr solver opens 23", A, "mine", "solver", {"opens": 23.}), ("jan solver, mass 3.5", J, "mine", "solver", {"mass": 3.5})],
}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("sets", nargs="*", default=list(SETS)); ap.add_argument("--days", type=int, default=30); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--rules", default="shared,big30,loss,ratio,fade24,even10,learn1,speed10r1"); o = ap.parse_args(); rules = o.rules.split(",")
    jobs = [(*j, 8 if z == "solver" else o.days, rules) for z in o.sets for j in SETS[z]]
    print(f"{'SEK off the truth':32s} {'bill':>6s} {'true':>6s} | " + " ".join(f"{n:>7s}" for n in ["today", *rules]))
    with ProcessPoolExecutor(o.jobs) as ex:
        for n, bill, true, out, sec in ex.map(one, jobs): print(f"{n:32s} {bill:6.0f} {true:6.1f} | " + " ".join(f"{out[r]:+7.1f}" for r in ["today", *rules]) + f" {sec:4.0f}s", flush=True)
