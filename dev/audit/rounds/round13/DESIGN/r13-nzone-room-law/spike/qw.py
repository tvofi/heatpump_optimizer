"""Quick against whole, the product's own solver with the law hung in: qw.py K kind weather [slab=1]. Two cycles half an hour apart."""
from house import *
import json
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]; kw = dict(a.split("=") for a in sys.argv[4:])
b = settle(build(K, kind, w, kw.get("slab") == "1")); s = House(b, uas="law", split="ua"); R = lambda v: round(float(v), 3); pi = lambda c: round(s.clk.pi(c), 1)
out = dict(K=K, kind=kind, w=w, **kw, n_sub=None, whole_today=pi(s.t_whole))
def plans(s, x0, c0, whole):
    """first plan and candidate, every pump solve quick or whole; x0, c0: the last plan, or today's alone"""
    sec = 0.; f = s.free; starts = [s.today] + ([] if x0 is None else [x0]); got = []
    for x in starts:
        x1, j1, c = s.quick(x, f, whole=whole); sec += c; got.append((j1, x1))
        if whole: break
    P, xp = min(got, key=lambda g: g[0]); A = s.air(xp, f)[:, 1:]; z = np.stack([A[:, s.blk == q].max(1) for q in range(4)])
    cand = []
    for x, c in [(xp, z)] + ([] if x0 is None else [(x0, c0)]):
        st = {}; cc, jz = s.ceilings(x, c, stat=st); x2, j2, c2 = s.quick(x, cc, whole=whole); sec += c2 + st["cpu"]; cand.append((j2, jz, x2, cc))
    j2, jz, x2, cc = min(cand, key=lambda g: g[0]); return dict(P=P, xp=xp, J=j2, x=x2, c=cc, held=jz, sec=sec)
q, g = plans(s, None, None, False), plans(s, None, None, True)
out["n_sub"] = rt.LOG.get("n_sub"); out["J_today_law"] = R(s.J(s.today, s.free))
say = lambda a: dict(first=R(a["P"]), held=R(a["held"] - a["P"]), gain=R(a["J"] - a["P"]), J=R(min(a["J"], a["P"])), pi=pi(a["sec"]))
out["quick"], out["whole"] = say(q), say(g); out["quick_minus_whole"] = R(min(q["J"], q["P"]) - min(g["J"], g["P"]))
print(json.dumps(out), flush=True)
