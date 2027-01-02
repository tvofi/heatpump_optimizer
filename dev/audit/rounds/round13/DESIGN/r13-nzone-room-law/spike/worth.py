"""The judge with tomorrow's worth, in the product's own objective. lam = a + M'lam by central differences of the start state; worth.py K kind weather [slab=1 size=.6 mass=..]"""
from house import *
import json
from heatpump_optimizer import slot_drivers as sd
from heatpump_optimizer.zone_groups import with_zone_temperatures
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]; kw = dict(a.split("=") for a in sys.argv[4:])
b = settle(build(K, kind, w, kw.get("slab") == "1", float(kw.get("size", 1)))); s = House(b, uas="law", split="ua"); R = lambda v: round(float(v), 2)
p = b["p"]; sl = np.array([g.emitter_kind == "slab" for g in p.zone_groups]); air0 = b["want"] + np.where(b["want"] < 20, 1., 0.)
nodes = [(0, k) for k in range(K)] + [(1, k) for k in range(K) if sl[k]]
def run(x, c, st=None):
    """the day's cost without its end heat, and where its nodes end"""
    s.on(c); h = s.h if st is None else replace(s.h, initial_state=st); walk, obj, _, _ = s.o._solve_objectives(h); sc = sd.scored(obj, x); tr = walk(x); s.on()
    return sc.total - sc.terms.get(("end_heat", ""), 0.), np.array([tr[("zone_air", "zone_slab")[j]][0][k, -1] for j, k in nodes]), sc.total
def worth(x, f, d=.05):
    a, M, a1 = [], [], []
    for j, k in nodes:
        v = []
        for e in (d, -d):
            q = [air0.copy(), air0 + 3.]; q[j][k] += e; v.append(run(x, f, with_zone_temperatures(p, s.h.initial_state, *q)))
        a.append((v[0][0] - v[1][0]) / (2 * d)); a1.append((v[0][2] - v[1][2]) / (2 * d)); M.append((v[0][1] - v[1][1]) / (2 * d))
    return -np.linalg.solve(np.eye(len(nodes)) - np.array(M), np.array(a)), -np.array(a1)
f = s.free; x, P, _ = s.quick(s.today, f, whole=True); A = s.air(x, f)[:, 1:]; z = np.stack([A[:, s.blk == q].max(1) for q in range(4)])
c, _ = s.ceilings(x, z); x2, J, _ = s.quick(x, c)
t = time.process_time(); lam, l1 = worth(x, f); (r0, e0, j0), (r1, e1, j1) = run(x, f), run(x2, c); g = r1 - r0 - lam @ (e1 - e0); t = time.process_time() - t
print(json.dumps(dict(K=K, kind=kind, w=w, **kw, first=R(P), gain_day=R(J - P), gain_rep=R(g), gain_one=R(r1 - r0 - l1 @ (e1 - e0)), l1=[R(v) for v in l1][:8], lam=[R(v) for v in lam][:8], d_end=[R(v) for v in e1 - e0][:8], ends=[R(v) for v in e0][:6], judge_pi_s=round(s.clk.pi(t), 2))), flush=True)
