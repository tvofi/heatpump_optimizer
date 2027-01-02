"""The same plan and ceilings read with both emitter figures: the command's shift, and how much heat a pump told that water gives."""
from house import *
import json
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]
b = settle(build(K, kind, w)); s = House(b, split="ua", uas="first"); x, P, _ = s.quick(s.today, s.free); x, P, _ = s.quick(x, s.free)
A = s.air(x, s.free)[:, 1:]; c, _ = s.ceilings(x, np.stack([A[:, s.blk == q].max(1) for q in range(4)])); c = np.tile(s.lo, (4, 1)) if "low" in sys.argv else c
out = dict(K=K, kind=kind)
for name in ("name", "first"):
    s.conf["uas"] = b["ua_" + name]; W = []; s.air(x, c, W); q = np.array([v[4] for v in W]); run = q > .3
    out[name] = dict(water_open=round(float(np.mean([v[2] for v in W], where=run)), 1), shift_mean=round(float(np.mean([v[2] - v[3] for v in W], where=run)), 2), shift_max=round(float(max((v[2] - v[3] for v, r in zip(W, run) if r))), 1))
# the same temperatures (true walk), the shift by each figure; heat that arrives when the pump holds today's water plus the nameplate's shift
s.conf["uas"] = F = b["ua_first"]; N = b["ua_name"]; W = []; T = s.air(x, c, W); ns = len(W) // s.n; miss = tot = 0.; d = []
for i in range(s.n):
    o = np.mean([W[i * ns + j][1] for j in range(ns)], 0); q = W[i * ns][4]; t = T[:, i]
    if q < .3: continue
    need = lambda G, g: (q + (g * t).sum()) / g.sum()
    sN, sF = need(N, N * o) - need(N, N), need(F, F * o) - need(F, F); d.append((sN, sF))
    water = min(need(F, F) + sN, 55.); miss += q - min(q, max(0., (F * o * (water - t)).sum())); tot += q
d = np.array(d); out["same_temps"] = dict(shift_nameplate=round(float(d[:, 0].mean()), 2), shift_first=round(float(d[:, 1].mean()), 2), heat_missing_pct=round(100 * miss / tot, 1))
print(json.dumps(out))
