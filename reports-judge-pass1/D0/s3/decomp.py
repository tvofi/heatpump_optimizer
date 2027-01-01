"""D0.M7: the hot-water/space decomposition and the terminal credit, per grid cell.

Metric: iter_gain = J(production) - J(`_co_optimize` repeated to its fixed point, at
  most 6 passes); move_gain = J(shipped) - J(best plan reached by moving single
  hot-water steps, space re-clipped to its headroom), J = objective_value +
  dhw_breach_cost of production's own `_played_plan`; a move is admitted only if
  the tank never ends lower nor dips lower under its floor. term_* = what the plan
  does with `_terminal_cost` scaled to 0 against with it (docstring's claim).
Hooks: heatpump_optimizer.optimizer:HeatPumpOptimizer._co_optimize, _played_plan,
  HeatPumpOptimizer._terminal_cost.
Perturbation: `--no-coopt` replaces `_co_optimize` by the identity; J must go UP
  on cells where the pass is adopted, and iter_gain with it.
Null control: the `flat` price cells of the same grid.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/decomp.py
  [--out FILE] [--jobs 4] [--filter SUBSTR] [--no-coopt]
Expected: see results/decomp_summary.txt. Tolerance +-0.2 pct points (BLAS build).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import argparse, json, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import d0s3_lib as L
from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
WIN = parse_windows("06:00-08:30, 17:00-22:00")
om = L.om
HPO = om.HeatPumpOptimizer
CO = HPO._co_optimize
TERM = HPO._terminal_cost
PLAYED = om._played_plan

def J(r):
    return float(r.objective_value) + float(r.dhw_breach_cost or 0.0)

def solve(b, inp=None):
    r = b["optimizer"].optimize(inputs=inp or L.inputs_of(b))
    if r.status != "optimal":
        raise RuntimeError(f"status {r.status!r}")
    return r

def identity(self, h, *, space_power, dhw_power, status, **kw):
    return space_power, dhw_power, status

def iterate(count):
    def co(self, h, *, space_power, dhw_power, status, best_score, solve_space, **kw):
        last = [None]
        def ss(d, w):
            last[0] = solve_space(d, w)
            return last[0]
        for k in range(6):
            ns, nd, st = CO(self, h, space_power=space_power, dhw_power=dhw_power, status=status,
                            best_score=best_score, solve_space=ss, **kw)
            if nd is dhw_power:
                break
            count.append(k)
            space_power, dhw_power, status, best_score = ns, nd, st, last[0][2]
        return space_power, dhw_power, status
    return co

def moves(b, budget=240, inp=None):
    """Single-step hot-water moves on the shipped pair, scored by production's own `_played_plan`."""
    opt, seen = b["optimizer"], []
    def rec(*a, **k):
        out = PLAYED(*a, **k); seen.append((a, k, out)); return out
    with mock.patch.object(om, "_played_plan", rec):
        r = solve(b, inp)
    dhw = np.asarray(r.dhw_power_schedule, dtype=float); space = np.asarray(r.power_schedule, dtype=float)
    hits = [a for a, k, o in seen if len(a[6]) == len(dhw) and np.allclose(a[6], dhw) and np.allclose(a[5], space)]
    if not hits or dhw.max(initial=0) <= 1e-6:
        return r, dict(move="no hot water planned" if hits else "shipped pair not seen", move_gain=0.0, evals=0, pair=(space, dhw))
    o_, h, objective, weather, draws = hits[-1][:5]
    pmax = opt.model.params.max_electrical_power
    extra = {}
    def score(s, d):
        s, d, heat = om._walk_inputs(opt, s, d, pmax)
        p = PLAYED(opt, h, objective, weather, draws, s, d, heat)
        tank = np.asarray(p.walk[4], dtype=float)
        extra.update(breach=float(p.dhw_breach_cost), obj=float(p.objective_value)); return p.objective_value + p.dhw_breach_cost, tank, s, d
    j0, t0, _, _ = score(space, dhw); e0 = dict(extra)
    win = np.array([hour_in_windows(q % 24.0, WIN) for q in (np.asarray(h.step_hours, dtype=float) + 0.25)])
    req = opt._dhw_requirement
    best, bs, bd, n = j0, space, dhw, 0
    price = np.asarray(h.prices, dtype=float)
    improved, tb, eb = True, t0, e0
    while improved and n < budget:
        improved = False
        on = [i for i in np.argsort(-price, kind="stable") if bd[i] > 1e-6]
        off = [j for j in np.argsort(price, kind="stable") if bd[j] <= 1e-6]
        for i in on:
            for j in off[:24]:
                if n >= budget:
                    break
                d = bd.copy(); d[j], d[i] = d[i], 0.0
                s = bs.copy(); s[j] = min(s[j], max(0.0, pmax - d[j]))
                for sp in ((s,) if s[j] == bs[j] else (s, _swap(s, bs, i, j, pmax - d[i]))):
                    v, t, s2, d2 = score(sp, d); n += 1
                    if v < best - 1e-6 and t[-1] >= t0[-1] - 0.01 and t.min() >= t0.min() - 0.01:
                        best, bs, bd, improved, tb, eb = v, sp, d, True, t, dict(extra)
                        break
                if improved:
                    break
            if improved:
                break
    return r, dict(pair=(bs, bd), move="ran", move_gain=j0 - best, j_replay=j0, evals=n, moved_kwh=float(np.abs(bd - dhw).sum() * 0.125),
                   step0_dhw=(float(dhw[0]), float(bd[0])), breach=(e0["breach"], eb["breach"]), obj=(e0["obj"], eb["obj"]),
                   window_min=(float(t0[1:][win].min(initial=99.0)), float(tb[1:][win].min(initial=99.0))), dhw_sek=(float((dhw * price).sum() * 0.25), float((bd * price).sum() * 0.25)),
                   moved_plan=[[int(i), round(float(bd[i]), 3)] for i in np.where(bd > 1e-6)[0]] if j0 - best > 1e-3 else None)

def _swap(s, bs, i, j, cap):
    """The space power displaced at j moves to i, as the hot water moved from i to j."""
    s = s.copy(); s[i] = min(cap, s[i] + (bs[j] - s[j])); return s

def noterm(self, *a, **k):
    cost, batch = TERM(self, *a, **k)
    return (lambda *x, **y: 0.0 * cost(*x, **y)), (lambda *x, **y: 0.0 * batch(*x, **y))

def tail(r, b):
    z = [np.asarray(x, dtype=float) for x in (r.room_temp_trajectory, r.upper_temp_trajectory, r.lower_temp_trajectory) if x is not None and len(x)]
    lo = float(b["optimizer"].config.min_temp)
    p = np.asarray(r.power_schedule, dtype=float)
    return dict(end_room=float(min(t[-1] for t in z)), end_slab=float(r.slab_temp_trajectory[-1]),
                end_buf=float(r.buffer_temp_trajectory[-1]) if r.buffer_temp_trajectory is not None and len(r.buffer_temp_trajectory) else None,
                tail_kwh=float(p[-8:].sum() * 0.25), kwh=float(p.sum() * 0.25), min_room=float(min(t.min() for t in z)),
                floor=lo, deferred=float(r.deferred_energy_cost or 0.0), cost=float(r.predicted_cost), savings=float(r.predicted_savings))

def one(args):
    name, nocoopt = args
    t0, w0 = time.process_time(), time.thread_time()
    out = dict(cell=name)
    try:
        dhw = L.parse(name)["dhw"]
        base_co = identity if nocoopt else CO
        with mock.patch.object(HPO, "_co_optimize", base_co):
            b = L.build(name)
            if dhw:
                r, mv = moves(b); mv.pop("pair"); out.update(mv)
            else:
                r = solve(b)
        out.update(J=J(r), cost=float(r.predicted_cost), term=tail(r, b))
        if dhw:
            count = []
            with mock.patch.object(HPO, "_co_optimize", iterate(count)):
                b2 = L.build(name); r2 = solve(b2)
            out.update(iter_gain=J(r) - J(r2), passes_adopted=len(count), max_pass=max(count, default=-1),
                       iter_l1=float(np.abs(np.asarray(r2.dhw_power_schedule) - np.asarray(r.dhw_power_schedule)).sum() * 0.25))
        with mock.patch.object(HPO, "_terminal_cost", noterm):
            b3 = L.build(name); out["noterm"] = tail(solve(b3), b3)
    except Exception as e:  # noqa: BLE001 - a cell that cannot run is reported by name
        out["error"] = f"{type(e).__name__}: {e}"
    out["tf"] = (time.process_time() - t0) / max(1e-9, time.thread_time() - w0)
    return out

def universe():
    return subprocess.run([sys.executable, "tools/audit/enumerate.py", "d0-grid"], capture_output=True, text=True, check=True).stdout.split()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "results", "decomp.jsonl")); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--filter", default=""); ap.add_argument("--no-coopt", action="store_true")
    a = ap.parse_args()
    done = {json.loads(l)["cell"] for l in open(a.out)} if os.path.exists(a.out) else set()
    # 24 h first, then 6 h, then 48 h: a run cut short keeps whole horizon planes
    order = {"24h": 0, "6h": 1, "48h": 2}
    todo = sorted((c for c in universe() if a.filter in c and c not in done), key=lambda c: order[c.split("/")[5]])
    with ProcessPoolExecutor(a.jobs) as ex, open(a.out, "a") as f:
        for fu in as_completed([ex.submit(one, (c, a.no_coopt)) for c in todo]):
            f.write(json.dumps(fu.result()) + "\n"); f.flush()
    rows = [json.loads(l) for l in open(a.out)]
    good = [r for r in rows if "error" not in r]
    print(f"RESULT cells={len(rows)} count\nRESULT errors={len(rows) - len(good)} count")
    print(f"RESULT J_sum={sum(r['J'] for r in good):.4f} objective-units")
    print(f"RESULT iter_gain_sum={sum(max(0, r.get('iter_gain', 0)) for r in good):.4f} objective-units")
    print(f"RESULT move_gain_sum={sum(r.get('move_gain', 0) for r in good):.4f} objective-units")
    print(f"RESULT thread_factor={max((r['tf'] for r in good), default=0):.3f} ratio\nRESULT load1={L.load1():.2f} load\nRESULT swapins={L.swapins()} count")
