#!/usr/bin/env python3
"""form.py EVIDENCE CHURN.json OUT.json [boot=200]: (1) for the arms with support, which shape carries the signal: present or not, the
log of the count, or the count; (2) presence against amount for the footprint; (3) after an arm FELL in a function between two
openings, is it touched by fewer fixes in the next round than one whose arm stayed (the nearest thing to cause here); (4) what
removing the PIN's whole stock is worth, beside the dS today's formula pays for it; (5) the share of the footprint's slope that
is only 'this file'."""
import json, sys
import numpy as np
from s1lib import *
from weigh import fit, TAU
EV, CH, OUT = sys.argv[1:4]; B = int(sys.argv[4]) if len(sys.argv) > 4 else 200
p = Panel(EV, CH); touch = prs_of(EV); D7 = {(d["round"], x) for d in rows(f"{EV}/data/defects.jsonl") if d["id"].startswith(("D7", "ARCH")) for x in d["prs"]}
Y = p.Y(touch); Yb = p.Y({k: v for k, v in touch.items() if k not in D7}); X = p.base; rng = np.random.default_rng(5); out = {}
def slopes(Z, Y, X=X, pen=.05):
    k = X.shape[1]; Q = np.hstack([X, Z]); P = np.r_[np.full(k, 1e-3), np.full(Z.shape[1], pen)]; y = Y.sum(0); b = poisson(Q, y, pen=P)
    bs = [poisson(Q, rng.multinomial(len(Y), np.full(len(Y), 1 / len(Y))) @ Y, pen=P, b=b)[k:] for _ in range(B)]
    ci = np.percentile(bs, [2.5, 97.5], axis=0); return b, [[round(float(v), 3) for v in (b[k + j], ci[0, j], ci[1, j])] for j in range(Z.shape[1])]
d0 = lambda Y: dev(Y.sum(0), np.exp(X @ poisson(X, Y.sum(0))))
out["shape_deviance_gain"] = {}
for a in ("coord_footprint", "coordinator_multiassigned_attrs", "private_cross_module", "literal_clone_copies", "duplication_copies"):
    x = p.raw[:, ARMS.index(a)]; r = {}
    for n, z in (("present", x > 0), ("log", L(x)), ("count", x / x.max())):
        z = z.astype(float)[:, None]; r[n] = [round(d0(q) - dev(q.sum(0), np.exp(np.hstack([X, z]) @ poisson(np.hstack([X, z]), q.sum(0), pen=np.r_[np.full(X.shape[1], 1e-3), .05]))), 1) for q in (Y, Yb)]
    out["shape_deviance_gain"][a] = r
f = p.raw[:, 0]; _, s = slopes(np.column_stack([f > 0, np.where(f > 0, L(f) - L(f)[f > 0].mean(), 0)]).astype(float), Yb)
out["footprint_presence_then_amount"] = dict(zip(("present", "amount_given_present"), s))
other = np.where(f == 0, L(2 ** p.S[:, 1] - 1), 0)
inc = (p.file == "coordinator.py").astype(float); _, s = slopes(np.column_stack([p.A[:, 0], inc]), Yb); out["footprint_beside_coordinator_py"] = dict(zip(("footprint", "in_coordinator_py"), s))
# (3) falls
out["after_a_fall"] = {}
nx = {10: 9, 11: 10, 12: 11}; pos = np.array([p.at.get((nx.get(r, 0), n), -1) for r, n in zip(p.rd, p.names)])
for a in ("coord_footprint", "coordinator_multiassigned_attrs", "duplication_copies", "hub_solve_writes", "shared_inplace_writes", "literal_clone_copies", "shape_copies"):
    j = ARMS.index(a); k = np.flatnonzero(pos >= 0); k = k[p.raw[pos[k], j] > 0]; now, was = p.raw[k, j], p.raw[pos[k], j]
    fell = (now < was).astype(float); yk = Yb[:, k]; n = int(fell.sum()); t = int(yk.sum(0)[fell > 0].sum())
    if n < 8: out["after_a_fall"][a] = {"functions_fell": n}; continue
    Xk = p.base[k]; Xk = np.hstack([Xk[:, Xk.any(0)], L(was)[:, None]]); own = yk.any(1)
    changed = (p.S[k, 3] > p.S[pos[k], 3]).astype(float)   # control: the function was changed at all between the openings
    _, s = slopes(np.column_stack([fell, changed]), yk[own], X=Xk, pen=1.); out["after_a_fall"][a] = {"functions": len(k), "functions_fell": n, "touches_in_fell": t, "log_rate_ratio_fell": s[0], "log_rate_ratio_changed": s[1]}
# (4)
q = Panel(EV, CH, rounds=("pin",)); X12 = np.hstack([np.tile([0, 0, 0, 1.], (len(q.names), 1)), q.S]); T = q.raw.sum(0); today = json.load(open("../proposed_weights.json"))["arms"]
out["remove_whole_pin_stock"] = {}
pin_vec = json.load(open("../data/pin_vector.json"))
bb = [fit(X, p.A, rng.multinomial(len(Yb), np.full(len(Yb), 1 / len(Yb))) @ Yb) for _ in range(B)]; b0 = fit(X, p.A, Yb.sum(0)); K = X.shape[1]
def gone(b): mu = np.exp(X12 @ b[:K] + q.A @ b[K:]); return 100 * np.array([(mu * (1 - np.exp(-b[K + j] * q.A[:, j]))).sum() for j in range(len(ARMS))]) / mu.sum()
g0, g = gone(b0), np.percentile([gone(b) for b in bb], [2.5, 97.5], axis=0)
for j, a in enumerate(ARMS):
    if T[j]: out["remove_whole_pin_stock"][a] = {"pin": pin_vec[a], "dS_today": round(float(1) * today[a]["today"] * float( np.log2(pin_vec[a] + 1)), 2), "dS_proposed": round(float(1) * today[a]["proposed"] * float( np.log2(pin_vec[a] + 1)), 2), "defects_avoided_pct": [round(float(v), 2) for v in (g0[j], g[0, j], g[1, j])]}
# (6) today's weights rest on a register class per arm: do that class's fixes go to functions holding the arm?
out["class_behind_the_weight"] = {}
cls = {}
for d in rows(f"{EV}/data/defects.jsonl"):
    if d["fixed"]:
        for c in d["class"]: cls.setdefault(c, set()).add((d["round"], min(d["prs"])))
for a, cs in (("duplication_copies", ("P2", "P3")), ("hub_solve_writes", ("N-shared-config",)), ("shared_inplace_writes", ("N-shared-config",)), ("literal_clone_copies", ("P2", "P3", "N-duplicated-rule")), ("shape_copies", ("P2", "P3", "N-duplicated-rule"))):
    t = {k: v for k, v in touch.items() if k in set().union(*(cls.get(c, set()) for c in cs))}; rest = {k: v for k, v in touch.items() if k not in t}
    z = (p.raw[:, ARMS.index(a)] > 0).astype(float); T1, T0 = p.Y(t), p.Y(rest); _, s = slopes(z[:, None], T1)
    out["class_behind_the_weight"][a] = {"classes": cs, "class_prs": len(T1), "class_prs_touching_arm": int((T1 @ z > 0).sum()), "other_prs": len(T0), "other_prs_touching_arm": int((T0 @ z > 0).sum()), "log_rate_ratio_present_beyond_size": s[0]}
# (7) the footprint read as 'coupled or not': what decoupling half of the coupled functions is worth at the PIN
Zp, K = np.hstack([X, (f > 0).astype(float)[:, None]]), X.shape[1]; Q = np.hstack([X12, (q.raw[:, 0] > 0).astype(float)[:, None]]); P = np.r_[np.full(K, 1e-3), TAU ** -2]
def half(Y, n):
    v = []
    for i in range(n + 1):
        y = Y.sum(0) if not i else rng.multinomial(len(Y), np.full(len(Y), 1 / len(Y))) @ Y
        b = poisson(Zp, y, pen=P); mu = np.exp(Q @ b); v.append(50 * (mu * Q[:, -1]).sum() * (1 - np.exp(-b[-1])) / mu.sum())
    return [round(float(x), 2) for x in (v[0], *np.percentile(v[1:], [2.5, 97.5]))]
out["decouple_half_of_the_coupled_functions"] = {"coupled_at_pin": int((q.raw[:, 0] > 0).sum()), "functions_at_pin": len(q.names), "defects_avoided_pct_behaviour": half(Yb, B), "defects_avoided_pct_all": half(Y, B)}
json.dump(out, open(OUT, "w"), indent=1)
for k, v in out.items():
    print(k); [print("  ", a, x) for a, x in v.items()]
