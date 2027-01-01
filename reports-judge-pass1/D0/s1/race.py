"""D0.M1-M3: capture every `_multi_start_minimize` call of a production solve and race better searches on it.

METRIC  gap_final = production's plan score minus the challenger's, both by production's own ranking score
        (`objective_value` + ranked hot-water breach, `_better_objective`), over cells of enumerate.py d0-grid.
        Arms: `starts` (same optimize() with 9 extra structured starts at the seam), `polish` (L-BFGS-B from the
        shipped seam plan, ftol 1e-11, maxfun 1e6, eps 1e-5; seam objective), `de` (differential evolution, 6 h
        cells, seam objective), `dhw` (moves of hot-water blocks at fixed space, scored by `_played_plan`).
PARITY  a challenger counts only if comfort K*h under/over the band, hot-water shortfall K, and
        the seam bounds are no worse than production's (+1e-3) and max(space+dhw) <= the pump's 6 kW; otherwise it is recorded as refused.
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/race.py \
            --shard 0/4 --out DIR [--filter SUBSTR] [--cells a,b]
        PERTURBATION --drop-seeds: production's own candidates are cut to the first one, the gap must go up.
SHA 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4 vCPU Linux container. Counts and ratios only.
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D0/s1")
from cells import build, total, om, swapins  # noqa: E402  (pins threads before numpy)
import argparse, json, os, subprocess, time, warnings  # noqa: E402,E401
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402
from scipy.optimize import differential_evolution, minimize  # noqa: E402

warnings.filterwarnings("ignore")
REAL, PLAYED = om._multi_start_minimize, om._played_plan


def extras(cands, bounds, prices, best, rng):
    lo, hi = np.array(bounds, float).T
    n = len(lo)
    pr = np.asarray(prices, float)[:n]
    e = [float(np.sum(c)) for c in cands]
    ref = float(np.median([x for x in e if x > 0] or [0.3 * hi.sum()]))

    def ranked(f, key=pr):
        x, left = np.zeros(n), ref * f
        for i in np.argsort(key, kind="stable"):
            x[i] = min(hi[i], max(left, 0.0))
            left -= x[i]
        return x
    level = ref / n
    out = [ranked(f) for f in (0.1, 0.6, 1.5)]
    out += [np.where(pr <= np.quantile(pr, q), level / max(q, .1), 0.0) for q in (0.5, 0.75)]
    out += [ranked(1.0, np.arange(n)), np.full(n, level)]
    out += [best + rng.normal(0, 0.15 * hi.max(), n), best * 0.0 + np.roll(best, 2)]
    return [np.clip(x, lo, hi) for x in out]


class Seam:
    """The patched seam: records each outer call; `strong` also runs the extra starts and returns the lower."""
    def __init__(self, prices, strong=False, drop=False):
        self.prices, self.strong, self.drop, self.calls, self.depth = prices, strong, drop, [], 0
        self.rng = np.random.default_rng(13)

    def __call__(self, objective, candidates, bounds, *a, **k):
        if self.depth:
            return REAL(objective, candidates, bounds, *a, **k)
        self.depth += 1
        try:
            cands = [np.asarray(c, float).copy() for c in candidates]
            res = REAL(objective, candidates[:1] if self.drop else candidates, bounds, *a, **k)
            args = k.get("args", a[0] if a else ())
            row = dict(obj=objective, bounds=list(bounds), args=args, k=k, x=np.array(res.x), fun=float(res.fun), cands=cands, gain=0.0)
            if self.strong:
                k2 = {q: v for q, v in k.items() if q != "move_starts"}
                try:
                    alt = REAL(objective, extras(cands, bounds, self.prices, row["x"], self.rng), bounds, *a, **k2)
                    row["gain"] = float(res.fun) - float(alt.fun)
                    if alt.fun < res.fun:
                        alt.ends = np.vstack([alt.ends, res.ends])
                        res = alt
                except Exception as err:  # a failed challenger is no challenger
                    row["err"] = repr(err)[:120]
            self.calls.append(row)
            return res
        finally:
            self.depth -= 1


def feas(opt, r):
    """(K*h under floor, K*h over ceiling, worst hot-water shortfall K summed, max total kW) of a plan."""
    c = opt.config
    n = len(r.power_schedule)
    b = np.array([c.get_temp_bounds(t.hour + t.minute / 60.0, t) for t in r.timestamps[:n]], float)
    rooms = [x for x in (r.upper_temp_trajectory, r.lower_temp_trajectory) if x is not None and len(x)]
    if not (opt.model.params.several_zones and rooms):
        rooms = [r.room_temp_trajectory]
    u = o = 0.0
    for t in rooms:
        t = np.asarray(t, float)[-n:]
        u += float(np.maximum(b[:len(t), 0] - t, 0).sum() * .25)
        o += float(np.maximum(t - b[:len(t), 1], 0).sum() * .25)
    d = np.zeros(n) if not r.dhw_power_schedule else np.asarray(r.dhw_power_schedule, float)
    req = getattr(opt, "_dhw_requirement", None)
    s = 0.0 if req is None or r.dhw_temp_trajectory is None or not len(r.dhw_temp_trajectory) else float(
        np.sum(np.maximum(0, om.hot_water_gaps(req, r.dhw_temp_trajectory))))
    return [u, o, s, float(np.max(np.asarray(r.power_schedule) + d))]


def parity(ch, pr):
    return all(c <= p + 1e-3 for c, p in zip(ch[:3], pr[:3])) and ch[3] <= max(6.0, pr[3]) + 2e-3


def dhw_moves(opt, cap, budget):
    """Greedy block moves of the shipped hot-water plan, space fixed, scored by production's `_played_plan`."""
    a = cap["args"]
    h, space, dhw = a[1], np.array(a[5], float), np.array(a[6], float)
    pmax = opt.model.params.max_electrical_power
    hw_max = opt.model.params.max_electrical_power
    opt._space_avail, opt._dhw_requirement = cap["state"]
    req = cap["state"][1]

    def score(d):
        s, dd, heat = om._walk_inputs(opt, space, d, pmax)
        p = PLAYED(opt, h, a[2], a[3], a[4], s, dd, heat)
        tank = np.asarray(p.walk[4], float)
        gaps = float(np.sum(np.maximum(0, om.hot_water_gaps(req, tank)))) if req is not None else 0.0
        return p.objective_value + p.dhw_breach_cost, gaps, float(tank.max()), float((s + dd).max()), float(tank[-1]), float(dd.sum() * .25), float(np.sum(tank))
    base = score(dhw)
    rng = np.random.default_rng(3)
    best, d0, used = base, dhw, 1
    n = len(dhw)
    improved = True
    while improved and used < budget:
        improved = False
        on = np.where(d0 > 1e-6)[0]
        if not len(on):
            break
        blocks = np.split(on, np.where(np.diff(on) > 1)[0] + 1)
        trial = []
        for b in blocks:
            trial.append((b, None))
            trial += [(b, s) for s in range(0, n - len(b) + 1, 2)]
            trial += [(b[-1:], s) for s in range(0, n, 2) if d0[s] < 1e-6] + [(b[:1], s) for s in range(1, n, 2) if d0[s] < 1e-6]
        trial += [(b, ("scale", g)) for b in blocks for g in (0.75, 0.9, 1.1, 1.25)]
        for j in rng.permutation(len(trial)):  # a budget cut then samples every block alike
            b, s = trial[j]
            d = d0.copy()
            v = d[b].copy()
            d[b] = 0
            if isinstance(s, tuple):
                d[b] = np.minimum(v * s[1], pmax)
            elif s is not None:
                tgt = np.arange(s, s + len(b))
                if (d[tgt] > 1e-6).any():
                    continue
                d[tgt] = v
            if (space + d > max(pmax, (space + dhw).max()) + 1e-6).any() or d.max() > hw_max:
                continue
            q = score(d)
            used += 1
            if q[0] < best[0] - 1e-6 and q[1] <= base[1] + 1e-3 and q[2] <= base[2] + 0.05:
                best, keep, improved = q, d, True
            if used >= budget:
                break
        if improved:
            d0 = keep
    moved0 = bool(abs(d0[0] - dhw[0]) > 0.05)
    return base[0] - best[0], used, moved0, dict(tank_end=[base[4], best[4]], kwh=[base[5], best[5]], before=np.round(dhw, 3).tolist(), after=np.round(d0, 3).tolist())


def one(cell, drop=False, dhw_budget=800):
    t0 = time.process_time()
    opt, inp = build(cell)
    price = np.asarray(inp.forecast.prices, float)
    seam, played = Seam(price, drop=drop), []

    def rec_played(o, *a, **k):
        r = PLAYED(o, *a, **k)
        played.append(dict(args=(o, *a), state=(o._space_avail, o._dhw_requirement), tot=r.objective_value + r.dhw_breach_cost))
        return r
    with mock.patch.object(om, "_multi_start_minimize", seam), mock.patch.object(om, "_played_plan", rec_played):
        p = opt.optimize(inputs=inp)
    t1 = time.process_time()
    fp, tp = feas(opt, p), total(p)
    row = dict(cell=cell, prod=tp, status=p.status, cost=float(p.predicted_cost), deferred=float(p.deferred_energy_cost or 0), feas=fp,
               ncalls=len(seam.calls), nstarts=[len(c["cands"]) for c in seam.calls], cpu=round(t1 - t0, 2))
    # --- starts
    opt2, inp2 = build(cell)
    s2 = Seam(price, strong=True)
    with mock.patch.object(om, "_multi_start_minimize", s2):
        q = opt2.optimize(inputs=inp2)
    fq = feas(opt2, q)
    row["starts"] = dict(gap=tp - total(q), ok=parity(fq, fp), feas=fq, cost=float(q.predicted_cost), deferred=float(q.deferred_energy_cost or 0),
                         seam_gain=[c["gain"] for c in s2.calls], err=[c["err"] for c in s2.calls if "err" in c],
                         step0=[float(p.power_schedule[0]), float(q.power_schedule[0])],
                         dplan=float(np.abs(np.asarray(p.power_schedule) - np.asarray(q.power_schedule)).sum() * .25))
    # --- polish / de on the first recorded call
    if seam.calls:
        c = seam.calls[0]
        f = lambda x: float(c["obj"](x, *c["args"]))  # noqa: E731
        lo, hi = np.array(c["bounds"], float).T
        batch = c["k"].get("batch_objective")
        f0 = f(c["x"])
        if batch is not None:
            def fg(x, e=1e-5):
                m = len(x)
                st = np.where(x + e <= hi, e, -e)
                B = np.vstack([x, x + np.diag(st)])
                v = np.asarray(batch(B, *c["args"]), float)
                return float(v[0]), np.where(hi > lo, (v[1:] - v[0]) / st, 0.0)
            z = minimize(fg, c["x"], jac=True, bounds=c["bounds"], method="L-BFGS-B", options=dict(maxiter=400, maxfun=10**6, ftol=1e-11, gtol=1e-9))
        else:
            z = minimize(f, c["x"], bounds=c["bounds"], method="L-BFGS-B", options=dict(maxiter=400, maxfun=10**6, ftol=1e-11, eps=1e-5))
        row["polish"] = f0 - f(np.clip(z.x, lo, hi))
        row["seam0"] = f0
        if cell.endswith("/6h") and batch is not None and (hi > lo).any():
            free = hi > lo
            def vec(Y):
                X = np.repeat(lo[None], Y.shape[1], 0)
                X[:, free] = Y.T
                return np.asarray(batch(X, *c["args"]), float)
            k = int(free.sum())
            init = np.clip(np.random.default_rng(5).uniform(lo[free], hi[free], (60, k)), lo[free], hi[free])
            for j, x in enumerate(c["cands"][:20]):
                init[j] = np.clip(x, lo, hi)[free]
            g = differential_evolution(vec, list(zip(lo[free], hi[free])), init=init, vectorized=True, updating="deferred", maxiter=300, tol=1e-8, seed=7, polish=False)
            x = lo.copy()
            x[free] = g.x
            row["de"] = f0 - f(x)
    # --- hot-water moves
    if played and "/dhw/" in cell and dhw_budget:
        pick = min(played, key=lambda r: abs(r["tot"] - tp))
        gain, used, moved0, info = dhw_moves(opt, pick, dhw_budget)
        row["dhw"] = dict(gap=gain, used=used, step0=moved0, matched=abs(pick["tot"] - tp), **(info if gain > 1e-3 else {}))
    row["cpu_all"] = round(time.process_time() - t0, 2)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", default="0/1")
    ap.add_argument("--out", required=True)
    ap.add_argument("--filter", default="")
    ap.add_argument("--cells", default="")
    ap.add_argument("--drop-seeds", action="store_true")
    ap.add_argument("--dhw-budget", type=int, default=0, help="local hot-water moves; dhw_dp.py is the bound that replaced them")
    a = ap.parse_args()
    cells = a.cells.split(",") if a.cells else [c for c in subprocess.run(
        [sys.executable, "tools/audit/enumerate.py", "d0-grid"], capture_output=True, text=True, check=True).stdout.split() if a.filter in c]
    i, m = map(int, a.shard.split("/"))
    order = np.random.default_rng(0).permutation(len(cells))  # mixed, so any prefix is a fair spread
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"s{i}of{m}.jsonl")
    done = {json.loads(x)["cell"] for x in open(path)} if os.path.exists(path) else set()
    with open(path, "a") as fh:
        for j in order[i::m]:
            if cells[j] in done:
                continue
            try:
                row = one(cells[j], a.drop_seeds, a.dhw_budget)
            except Exception as err:
                import traceback
                row = dict(cell=cells[j], error=traceback.format_exc()[-700:])
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            if a.cells and "error" not in row:
                print(f"RESULT starts_gap[{cells[j]}]={row['starts']['gap']:.4f} score (parity_ok={row['starts']['ok']}, polish={row.get('polish', 0):.4f}, de={row.get('de', 0):.4f}, production {row['prod']:.3f})")

    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swapins()}")


if __name__ == "__main__":
    main()
