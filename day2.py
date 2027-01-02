from house import *
import json
GR = {"n": 0, "rows": 0}
_f = om._fused_value_and_gradient
def _hf(*a):
    g = _f(*a)
    def one(x, *r): GR["n"] += 1; return g(x, *r)
    return one
om._fused_value_and_gradient = _hf
_q = House.quick
def _quick(s, *a, **k):
    n = GR["n"]; v = _q(s, *a, **k); CN.append((GR["n"] - n, round(s.clk.pi(v[2]), 1))); return v
CN = []; House.quick = _quick
K, kind, w = int(sys.argv[1]), sys.argv[2], sys.argv[3]
kw = dict(a.split("=") for a in sys.argv[4:]); found = kw.pop("found", "open"); slab = kw.pop("slab", "0") == "1"
for k in ("band", "floor"):
    if k in kw: kw[k] = float(kw[k])
if "cop" in kw: kw["cop"] = kw["cop"] == "1"
if found == "open": pass
b = settle(build(K, kind, w, slab)); s = House(b, **kw); pi = lambda c: round(s.clk.pi(c), 1)
out = dict(K=K, kind=kind, w=w, found=found, slab=slab, **kw, whole=pi(s.t_whole))
f = s.free if found == "open" else np.tile(b["want"] + 1.0, (4, 1))
top = np.tile(s.hi, (4, 1)); J0 = s.J(s.today)
out["J_today"], out["J_open_law"] = round(J0, 3), round(s.J(s.today, s.free), 3)
# null of the quick solve in today's physics, and how far it is from a second whole one
xq, jq, c = s.quick(s.today); out["quick_today"] = (round(jq - J0, 3), pi(c))
# first plan: solved until solving again gains nothing
x, j, tot, n = s.today, s.J(s.today, f), 0.0, 0; seq = [round(j, 3)]
CAP = int(os.environ.get('CAP', 2))
while n < CAP:
    x1, j1, c = s.quick(x, f); tot += c; n += 1; seq.append(round(j1, 3))
    if not j1 < j - 1e-4 * abs(j): break
    x, j = x1, j1
out["first"] = dict(J=seq, solves=n, pi=pi(tot)); P = j; xp = x
if os.environ.get("WHOLE"):
    xw, jw, c = s.quick(xp, f, whole=True); out["first_whole"] = (round(jw - P, 3), pi(c))
best = (P, xp, None); cand = []
for name, x0, fr in (("found", xp, f), ("top", None, top)):
    if x0 is None:
        x0, _, c0 = s.quick(s.today, top)
    else: c0 = 0.0
    A = s.air(x0, fr)[:, 1:]; z = np.stack([A[:, s.blk == q].max(1) for q in range(4)])
    st = {}; cc, jz = s.ceilings(x0, z, stat=st); x2, j2, c2 = s.quick(x0, cc)
    cand.append(dict(start=name, held=round(jz - P, 3), gain=round(j2 - P, 3), grads=st["grads"], pi_ceil=pi(st["cpu"]), pi_pump=pi(c2), pi_top=pi(c0)))
    if j2 < best[0]: best = (j2, x2, cc)
out["cand"] = cand; out["gain"] = float(f"{best[0] - P:.3g}"); out["n_sub"] = rt.LOG.get("n_sub")
if best[2] is not None:
    st = {}; ca, _ = s.ceilings(best[1], best[2], stat=st); xa, ja, c = s.quick(best[1], ca)
    out["again"] = dict(gain=round(ja - best[0], 3), pi_ceil=pi(st["cpu"]), pi_pump=pi(c)); out["grads_pi"] = CN
    xf, jf, c = s.quick(xp, f); out["null_again"] = float(f"{jf - P:.3g}")
if best[2] is not None:
    W = []; s.air(best[1], best[2], W); ns = len(W) // s.n
    O = np.array([v[1] for v in W]).reshape(s.n, ns, K).mean(1); up = np.array([v[2] for v in W]).reshape(s.n, ns).mean(1); al = np.array([v[3] for v in W]).reshape(s.n, ns).mean(1); q = np.array([v[4] for v in W]).reshape(s.n, ns).mean(1)
    run = q > 0.05
    out["bind"] = dict(rooms=[round(float(v), 2) for v in (O[run] < 0.95).mean(0)][:8], mean=round(float((O[run] < 0.95).mean()), 3), low_ceil=round(float((best[2] < s.hi - 1e-6).mean()), 2),
                       water=round(float(up[run].max()), 1), shift_max=round(float((up - al)[run].max()), 1), shift_mean=round(float((up - al)[run].mean()), 2), refused=round(float(sum(v[5] for v in W)) * s.h.dt / ns, 2))
if best[2] is not None:
    bill = lambda x: float(s.ref.paid_cost_of(np.asarray(x)))
    out["bill"] = dict(first=round(bill(xp), 2), gain=round(bill(best[1]) - bill(xp), 2), kwh=round(float((best[1] - xp).sum() * s.h.dt), 2))
    def truth(**k):
        keep = s.conf; s.conf = dict(s.conf, **k); v = s.J(best[1], best[2]) - s.J(xp, f); s.conf = keep; return round(v, 2)
    oth = "first" if kw.get("uas", "name") == "name" else "name"
    tr = {"other_ua": truth(uas=b["ua_" + oth]), "ua_split": truth(split="ua"), "both": truth(split="ua", uas=b["ua_" + oth]), "no_cop": truth(cop=False), "band2": truth(band=2.0)}
    p0 = s.o.model.params
    for l in (1.15, 0.85):
        s.o.model.params = replace(p0, house_heat_loss_scale=l); tr[f"loss{l}"] = truth()
    s.o.model.params = p0; out["gain_if"] = tr
    A0, A1 = s.air(xp, f), s.air(best[1], best[2]); w_ = b["want"][:, None]
    out["rooms"] = dict(cold_first=round(float((w_ - 1 - A0).max()), 2), cold_cand=round(float((w_ - 1 - A1).max()), 2), hot_first=round(float((A0 - w_ - 2).max()), 2), hot_cand=round(float((A1 - w_ - 2).max()), 2))
print(json.dumps(out), flush=True)
