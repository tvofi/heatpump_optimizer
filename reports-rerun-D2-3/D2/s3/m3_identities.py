"""D2.M3 predicted-cost-sum, penalty-scaling and gradient-fd on every golden scenario.

Metrics (one line each):
  cost_residual  = |predicted_cost - sum((price*P - (price-export)*min(P,surplus))*dt)| over the PUBLISHED schedules
  weight_residual= max |term(price_weight=2) - 2*term(1)| over energy/grid/end_heat, and |term(2)-term(1)| over comfort terms
  grad_relerr    = |g_solver - g_central| / |g_central| (2-norm) at three random points, expected <= 1e-5
  plan bracket   = at the plan, g_solver outside the slopes measured either side of a corner (currency/kW), expected <= 1e-6
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m3_identities.py [--shard i/n] [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (linux x86-64): cost_residual <= 1e-9, weight_residual <= 1e-9.
Key: delivered values (published schedules, scored terms). --perturb drops price_weight from the
terminal refill price, bills every kWh at 1.001 and scales the solver's step gradient by 1.05: all three numbers must rise.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from dataclasses import replace

PERT = "--perturb" in sys.argv
if PERT:
    C = O.HeatPumpOptimizer
    _e = C._energy_cost_fn
    C._energy_cost_fn = lambda self, prices, dt: (lambda f: (lambda p: f(p) * 1.001))(_e(self, prices, dt))
    _t = C._terminal_cost
    def _tc(self, *a, **k):
        cfg = self.config
        self.config = replace(cfg, price_weight=1.0)
        try:
            return _t(self, *a, **k)
        finally:
            self.config = cfg
    C._terminal_cost = _tc
    _g = O._batch_fd_gradient
    O._batch_fd_gradient = lambda *a, **k: _g(*a, **k) * 1.05


def terms(obj, p, d, avail):
    sc = []
    obj(p, d, avail, None, sc) if d is not None else obj(p, scored=sc)
    return sc[0].terms


worst = {"cost": 0.0, "base": 0.0, "save": 0.0, "weight": 0.0}
grads, plan_side = [], []
names = shard(list(G.SCENARIOS))
for name in names:
    rec = golden_rec(name)
    r, opt = rec.result, rec.opt
    gap, h, objs, _, _ = adopted(rec)
    dt, n = h.dt, h.n_steps
    P = np.array(r.power_schedule)
    D_ = np.array(r.dhw_power_schedule) if r.dhw_power_schedule else None
    tot = P if D_ is None else P + D_
    price = np.array(r.prices)
    s = np.zeros(n) if rec.inputs.forecast.pv_surplus is None else np.asarray(rec.inputs.forecast.pv_surplus)[:n]
    bill = lambda q: float(np.sum(price * q - (price - r.pv_export_price) * np.minimum(q, s)) * dt)
    cost_res = abs(r.predicted_cost - bill(tot))
    base_res = abs(r.baseline_cost - bill(np.array(r.baseline_power_schedule)))
    save_res = abs(r.predicted_savings - (r.baseline_cost - r.predicted_cost - r.deferred_energy_cost - sum(r.fuel_cost.values())))

    # penalty scaling: every currency term forced non-zero, at the plan and at two random plans
    cfg0, thr = opt.config, float(np.mean(tot) + 0.0)
    on = replace(cfg0, cycling_cost=cfg0.cycling_cost or 1.0, peak_price_per_kw=cfg0.peak_price_per_kw or 20.0,
                 peak_threshold_kw=min(cfg0.peak_threshold_kw, thr), duty_switch_stop_probability=(0.5, 0.5))
    rng = np.random.default_rng(13)
    pm = opt.model.params.max_electrical_power
    head = np.full(n, pm) if D_ is None else np.maximum(0.0, pm - D_)
    pts = [P] + [rng.uniform(0, 1, n) * head for _ in range(2)]
    wres, live = 0.0, set()
    t = []
    for w in (1.0, 2.0):
        opt.config = replace(on, price_weight=w)
        ob = opt._solve_objectives(h)[1]
        t.append([terms(ob, p, D_, None) for p in pts])
    opt.config = cfg0
    for a, b in zip(*t):
        for key in a:
            want = 2.0 if key[0] in ("energy", "grid", "end_heat") else 1.0
            wres = max(wres, abs(b[key] - want * a[key]) / max(1.0, abs(a[key])))
            if a[key]:
                live.add(key[0])

    # gradient: production's fused value-and-gradient on the pair the multi-start descends on
    ob, obb = objs[1], objs[2]
    f, fb = O._descent_pair(opt, ob, obb)
    args = () if D_ is None else (D_,)
    bounds = [(0.0, float(x)) for x in head]
    vg = O._fused_value_and_gradient(fb, bounds, O._LBFGSB_FD_EPS)
    errs = []
    for k, x in enumerate([P] + [rng.uniform(0.02, 0.98, n) * head for _ in range(3)]):
        x = np.clip(x, 0, head)
        val, g = vg(x, *args)
        free = np.flatnonzero((head > 1e-3) & (x > 1e-3) & (x < head - 1e-3))
        if not free.size:
            continue
        hs = 1e-4
        rows = np.repeat(x[None], 2 * free.size, 0)
        rows[np.arange(free.size), free] += hs
        rows[free.size + np.arange(free.size), free] -= hs
        fv = np.array([float(f(q, *args)) for q in rows]) if k == 1 else np.asarray(fb(rows, *args))
        gc = (fv[:free.size] - fv[free.size:]) / (2 * hs)
        d = g[free] - gc
        i = int(np.argmax(np.abs(d)))
        if k == 0:  # the plan sits on corners (floor, cap, threshold): g must lie between the slopes either side
            m = free.size
            pr = np.repeat(x[None], 4 * m, 0)
            for q, off in enumerate((3, 2, -2, -3)):
                pr[q * m + np.arange(m), free] += off * hs
            fo = np.asarray(fb(pr, *args)).reshape(4, m)
            rt, lf = (fo[0] - fo[1]) / hs, (fo[2] - fo[3]) / hs
            corner = np.abs(d) > 1e-3
            out = np.maximum(np.minimum(rt, lf) - g[free], g[free] - np.maximum(rt, lf))
            plan_side.append((float(np.max(out)), name, int(corner.sum()), int((out[corner] > 1e-3).sum())))
            continue
        errs.append((float(np.linalg.norm(d) / max(np.linalg.norm(gc), 1e-12)), "plan" if k == 0 else f"rnd{k}", int(free[i]), float(d[i]), float(gc[i])))
    ew = max(errs) if errs else (0.0, "none", -1, 0.0, 0.0)
    grads.append((ew[0], name))
    print(f"CELL {name} cost={cost_res:.2e} base={base_res:.2e} save={save_res:.2e} weight={wres:.2e} live={'/'.join(sorted(live))} "
          f"grad={ew[0]:.2e}@{ew[1]} step={ew[2]} d={ew[3]:.3g} gc={ew[4]:.3g} | " + " ".join(f"{e[1]}:{e[0]:.1e}" for e in errs), flush=True)
    for k, v in (("cost", cost_res), ("base", base_res), ("save", save_res), ("weight", wres)):
        worst[k] = max(worst[k], v)
for k, v in worst.items():
    print(f"RESULT max_{k}_residual={v:.3e} currency_or_rel")
print(f"RESULT max_grad_relerr={max(grads)[0]:.3e} ratio ({max(grads)[1]})")
ps = max(plan_side) if plan_side else (0.0, "none", 0, 0)
print(f"RESULT plan_grad_outside_corner_bracket_max={ps[0]:.3e} currency/kW ({ps[1]})")
print(f"RESULT plan_corner_steps={sum(x[2] for x in plan_side)} steps, outside_bracket={sum(x[3] for x in plan_side)}")
print(f"RESULT cells={len(names)} scenarios")
footer()
