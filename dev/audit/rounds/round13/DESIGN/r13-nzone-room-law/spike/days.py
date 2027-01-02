"""Several closed days in the product's own physics and objective, planned anew every EV/4 h. Arms: first plan; the law with judge `m` (a margin) or `w` (margin and tomorrow's worth).
days.py K kind weather [slab=1|thick] [size=] [days=4] [ev=16] [true=1.0: real emitters over believed]"""
from house import *
import json
from datetime import timedelta
from heatpump_optimizer import slot_drivers as sd
from heatpump_optimizer.optimizer import end_state
from heatpump_optimizer.zone_groups import with_zone_temperatures, zone_temperatures
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]; kw = dict(a.split("=") for a in sys.argv[4:]); EV, ND = int(kw.get("ev", 16)), int(kw.get("days", 4)); tr = float(kw.get("true", 1))
slab = {"1": True, "thick": "thick"}.get(kw.get("slab"), False)
b = settle(build(K, kind, w, slab, float(kw.get("size", 1)))); base = House(b, uas="law", split="ua"); o = b["optimizer"]; p = b["p"]
ser = ("prices", "outdoor", "wind", "rain", "solar"); day = {k: np.asarray(b[k]).copy() for k in ser}; sl = np.array([g.emitter_kind == "slab" for g in p.zone_groups])
nodes = [(0, k) for k in range(K)] + [(1, k) for k in range(K) if sl[k]]


class At(House):
    def __init__(s, state, i0, plan0):
        bb = dict(b, state=state, **{k: np.roll(day[k], -i0) for k in ser}); s.b, s.o, s.K, s.clk, s.conf = bb, o, K, base.clk, base.conf; keep = {}; orig = type(o)._solve_space_only
        def spy(self, h, ref):
            keep.update(h=h, ref=ref); st = om._space_only_starts; om._space_only_starts = lambda *a, **k: [plan0]
            try: return orig(self, h, ref)
            finally: om._space_only_starts = st
        type(o)._solve_space_only = spy
        try: s.res = o.optimize(inputs=solve_inputs(initial_state=state, prices=bb["prices"], outdoor_temps=bb["outdoor"], wind_speeds=bb["wind"], precipitation=bb["rain"], solar_radiation=bb["solar"], start_time=golden.START + timedelta(hours=i0 * .25)))
        finally: type(o)._solve_space_only = orig
        s.h, s.ref, s.n = keep["h"], keep["ref"], keep["h"].n_steps; s.today = np.asarray(s.res.power_schedule, float); s.blk = base.blk; s.free = base.free; s.lo, s.hi = base.lo, base.hi
    def run(s, x, c, st=None):
        s.on(c); h = s.h if st is None else replace(s.h, initial_state=st); walk, obj, _, _ = s.o._solve_objectives(h); sc = sd.scored(obj, x); t = walk(x); s.on()
        return sc.total - sc.terms.get(("end_heat", ""), 0.), np.array([t[("zone_air", "zone_slab")[j]][0][k, -1] for j, k in nodes])
    def worth(s, x, f, d=.05):
        a, M = [], []; air, sb = (np.array(v, float) for v in zone_temperatures(p, s.h.initial_state))
        for j, k in nodes:
            v = []
            for e in (d, -d): q = [air.copy(), sb.copy()]; q[j][k] += e; v.append(s.run(x, f, with_zone_temperatures(p, s.h.initial_state, *q)))
            a.append((v[0][0] - v[1][0]) / (2 * d)); M.append((v[0][1] - v[1][1]) / (2 * d))
        return -np.linalg.solve(np.eye(len(nodes)) - np.array(M), np.array(a))


def real(x, c, st):
    """EV quarters in the real house: the whole day is walked, its first part kept"""
    zp.TRIAL.clear(); zp.TRIAL.update(base.conf, uas=base.conf["uas"] * tr, ceil=c); r = o.model.simulate_trajectory_batch(st, x[None], at.ref.weather, dt_hours=.25, step_hours=at.h.step_hours); zp.TRIAL.clear(); return r["zone_air"][0], r["zone_slab"][0]


def arm(judge):
    global at
    st, plan, last, tot, took, airs, heat = b["state"], base.today, None, 0., 0, [], []
    P0 = None
    for n in range(ND * 96 // EV):
        i0 = n * EV % 96; s = at = At(st, i0, np.roll(plan, -EV) if n else plan)
        x, P, _ = s.quick(s.today if last is None else last[0], s.free, whole=n == 0); c = s.free
        if judge:
            A = s.air(x, s.free)[:, 1:]; z = np.stack([A[:, s.blk == q].max(1) for q in range(4)]); got = []
            for x0, c0 in [(x, z)] + ([] if last is None or last[1] is None else [last]):
                cc, _ = s.ceilings(x0, c0); x2, j2, _ = s.quick(x0, cc); got.append((j2, x2, cc))
            J, x2, cc = min(got, key=lambda g: g[0]); ok = J < P - .01 * abs(P)
            if ok and judge == "w":
                lam = s.worth(x, s.free); (r0, e0), (r1, e1) = s.run(x, s.free), s.run(x2, cc); ok = r1 - r0 - lam @ (e1 - e0) < -.01 * abs(P)
            if ok: x, c = x2, cc; took += 1
        plan = x; last = (np.roll(x, -EV), None if c is s.free else np.roll(c, -((i0 + EV) // 24 - i0 // 24), axis=0) if EV % 24 == 0 else c)
        ce = c[s.blk]; a, sb = real(x, ce, st); m = min(EV, sb.shape[1] - 1)
        airs.append(a[:, 1:EV + 1]); heat.append(x[:EV]); st = with_zone_temperatures(p, b["state"], a[:, EV], sb[:, m])
    X, A = np.concatenate(heat), np.concatenate(airs, axis=1); T = 0.
    for d in range(ND):                                          # the objective's own comfort and bill, day by day on what happened
        q = slice(d * 96, d * 96 + 96); h = base.h; AA = np.concatenate([A[:, max(d * 96 - 1, 0):max(d * 96 - 1, 0) + 1], A[:, q]], axis=1)[None]
        tg = (h.comfort_targets, h.temp_min_bounds, h.temp_max_bounds, np.maximum(h.comfort_targets - h.temp_min_bounds, 1.)); pen, com = o._comfort_terms_batch(AA, *tg)
        T += float(pen[0] + com[0]) + float(base.ref.paid_cost_of(X[q]))
    return T / ND, float(sum(base.ref.paid_cost_of(X[d * 96:d * 96 + 96]) for d in range(ND))) / ND, took, A[:, -1]
t = time.time(); F = arm(None); M = arm("m"); W = arm("w"); R = lambda v: round(float(v), 2)
print(json.dumps(dict(K=K, kind=kind, w=w, **kw, first=R(F[0]), bill=R(F[1]), margin=dict(d=R(M[0] - F[0]), bill=R(M[1] - F[1]), took=M[2]), worth=dict(d=R(W[0] - F[0]), bill=R(W[1] - F[1]), took=W[2]), end=[[R(v) for v in a[3]] for a in (F, M, W)], wall=round(time.time() - t))), flush=True)
