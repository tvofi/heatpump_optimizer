"""The law beside a day with hot water: the shipped hot-water plan stands, the space solve is `_solve_space` with that plan. hw.py K kind weather"""
from house import *
import json, inspect
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]; mk = golden.make
golden.make = lambda **k: mk(**{**k, "dhw": True})
b = settle(build(K, kind, w)); clk = Clock(); pi = lambda c: round(clk.pi(c), 1); R = lambda v: round(float(v), 3)
o = b["optimizer"]; cls = type(o); keep = {}; o1, o2 = cls._solve_with_dhw, cls._solve_space
def s1(self, h, planner, ref):
    r = o1(self, h, planner, ref); keep.update(h=h, ref=ref, plan=r.plan); return r
def s2(self, *a, **k): keep["space"] = a; return o2(self, *a, **k)
cls._solve_with_dhw, cls._solve_space = s1, s2
t = time.process_time(); res = o.optimize(inputs=inputs(b)); whole = time.process_time() - t
cls._solve_with_dhw, cls._solve_space = o1, o2
h, ref, plan, a = keep["h"], keep["ref"], keep["plan"], keep["space"]; dhw, avail = plan.dhw, plan.avail
n = h.n_steps; blk = np.arange(n) * 4 // n; lo, hi = b["want"] + .5, b["want"] + 2.
conf = dict(split="ua", uas=b["ua_law"], band=1., floor=0., cop=True, water_max=55.)
def on(c): zp.TRIAL.clear(); c is not None and zp.TRIAL.update(conf, ceil=np.asarray(c)[..., blk, :])
def J(x, c): on(c); v = float(ref.objective_batch(np.asarray(x)[None], dhw, avail)[0]); on(None); return v
def solve(x, c, whole=False):
    on(c); t = time.process_time()
    r = o._solve_space(dhw, None if whole else np.asarray(x), h if not whole else replace(h, extra_starts=(np.asarray(x),)), *a[3:8]); on(None)
    assert not r.status.startswith("failed"), r.status
    return np.asarray(r.space), float(r.objective_value), time.process_time() - t
def air(x, c): on(c); r = ref.walk_of(np.asarray(x), dhw)["zone_air"][0]; on(None); return r
def ceilings(x, start):
    from scipy.optimize import minimize
    L, H, e = np.tile(lo, 4), np.tile(hi, 4), 1e-3; order = np.arange(4 * K)[::-1]
    def f(z):
        rows = np.tile(z, (4 * K + 1, 1)); rows[np.arange(1, 4 * K + 1), order] += e; on(rows.reshape(-1, 4, K))
        v = ref.objective_batch(np.tile(x, (len(rows), 1)), dhw, avail); d = np.zeros(4 * K); d[order] = (v[1:] - v[0]) / e; return float(v[0]), d
    t = time.process_time(); r = minimize(f, np.clip(start.ravel(), L, H), jac=True, method="L-BFGS-B", bounds=list(zip(L, H)), options=dict(maxiter=60, ftol=1e-6)); on(None)
    return np.minimum(np.ceil(r.x / .5 - 1e-9) * .5, H).reshape(4, K), time.process_time() - t
free = np.full((4, K), 40.); out = dict(K=K, kind=kind, w=w, hot_water=True, kwh_hot=R(dhw.sum() * h.dt), whole_today=pi(whole))
for how in (False, True):
    xp, P, c1 = solve(plan.space, free, how); A = air(xp, free)[:, 1:]; z = np.stack([A[:, blk == q].max(1) for q in range(4)])
    c, c2 = ceilings(xp, z); held = J(xp, c); x2, j2, c3 = solve(xp, c, how)
    out["whole" if how else "quick"] = dict(first=R(P), held=R(held - P), gain=R(j2 - P), J=R(min(P, j2)), pi=pi(c1 + c2 + c3))
print(json.dumps(out), flush=True)
