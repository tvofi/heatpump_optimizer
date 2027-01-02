"""The next cycle: quick from the law's own last plan (moved on) and today's new one, against whole. next.py K kind weather [slab=1] : 30 min and 6 h on."""
from house import *
import json
from datetime import timedelta
from heatpump_optimizer.zone_groups import with_zone_temperatures
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]; kw = dict(a.split("=") for a in sys.argv[4:])
b = settle(build(K, kind, w, kw.get("slab") == "1")); s0 = House(b, uas="law", split="ua"); R = lambda v: round(float(v), 3); o = s0.o
def one(s, starts, whole):
    """first plan from `starts`, ceilings from it and from the last ones, candidate"""
    t = 0.; got = []
    for x in (starts[:1] if whole else starts):
        x1, j1, c = s.quick(x[0], s.free, whole=whole); t += c; got.append((j1, x1))
    P, xp = min(got, key=lambda g: g[0]); A = s.air(xp, s.free)[:, 1:]; z = np.stack([A[:, s.blk == q].max(1) for q in range(4)])
    c0 = [(xp, z)] + [(x, c) for x, c in starts if c is not None]; cand = []
    for x, c in c0:
        st = {}; cc, _ = s.ceilings(x, c, stat=st); x2, j2, c2 = s.quick(x, cc, whole=whole); t += c2 + st["cpu"]; cand.append((j2, x2, cc))
    j, x, c = min(cand, key=lambda g: g[0]); return P, j, x, c, xp, t
P, j, x, c, xp, t = one(s0, [(s0.today, None)], True)
out = dict(K=K, kind=kind, w=w, **kw, first_whole=dict(P=R(P), gain=R(j - P), pi=round(s0.clk.pi(t), 1)))
use, uc = (x, c) if j < P else (xp, s0.free)
p = b["p"]; s0.on(uc); r = o.model.simulate_trajectory_batch(s0.h.initial_state, use[None], s0.ref.weather, dt_hours=.25, step_hours=s0.h.step_hours); s0.on()
ser = ("prices", "outdoor", "wind", "rain", "solar"); day = {k: np.asarray(b[k]).copy() for k in ser}
for on in (2, 24):
    S = r["zone_slab"][0]; st = with_zone_temperatures(p, b["state"], r["zone_air"][0][:, on], S[:, min(on, S.shape[1] - 1)])
    bb = dict(b, state=st, **{k: np.roll(day[k], -on) for k in ser}); s = House.__new__(House); s.b, s.o, s.K, s.clk, s.conf = bb, o, K, s0.clk, s0.conf
    keep = {}; orig = type(o)._solve_space_only
    def spy(self, h, ref): keep.update(h=h, ref=ref); return orig(self, h, ref)
    type(o)._solve_space_only = spy
    res = o.optimize(inputs=solve_inputs(initial_state=st, prices=bb["prices"], outdoor_temps=bb["outdoor"], wind_speeds=bb["wind"], precipitation=bb["rain"], solar_radiation=bb["solar"], start_time=golden.START + timedelta(hours=on / 4)))
    type(o)._solve_space_only = orig
    s.h, s.ref, s.n = keep["h"], keep["ref"], keep["h"].n_steps; s.today = np.asarray(res.power_schedule, float); s.blk, s.free, s.lo, s.hi = s0.blk, s0.free, s0.lo, s0.hi
    last = np.roll(use, -on); lc = np.roll(uc, -(on // 24), axis=0) if j < P else None
    for tag, starts, whole in (("quick", [(s.today, None), (last, lc)], False), ("only_last", [(last, lc)], False), ("whole", [(s.today, None)], True)):
        a = one(s, starts, whole); out[f"{tag}_{on}"] = dict(P=R(a[0]), J=R(min(a[0], a[1])), pi=round(s.clk.pi(a[5]), 1))
print(json.dumps(out), flush=True)
