"""M3 gradient-fd, mechanism probe: a jump discontinuity in the solver's capacity term.

Metric (one line): at the converged point x* of each captured L-BFGS-B run (first and last) of a
golden scenario, for every free step j, the objective jump J_j = |f(x*+t1 e_j) - f(x*+t0 e_j)|
across a sub-interval of [-1e-4, +1e-4] bisected down to width 1e-11 kW (a continuous objective
gives J -> 0; a jump keeps J); reports max J (objective units = price-weighted currency), the
count of steps carrying a jump > 1e-4, and the worst |g_solver_j - g_central_j| / max|g_central|
where g_solver is ``optimizer._fused_value_and_gradient`` (forward FD, eps 1e-4, the jac
L-BFGS-B receives) and g_central the h=1e-6 central difference.
Instrumented: tariff._plateau_aware_topk_sum(_batch) via the captured objective/objective_batch.

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3grad/peak_jump.py [scenario ...]
          (default: capacity_tariff_15min capacity_tariff tariff_plus_two_zone winter_single_no_dhw)
          --perturb: mock.patch tariff._PEAK_TIE_BAND 1e-3 -> -1.0 (smooth arm never taken; the
          term is the exact, continuous top-k everywhere): max J must fall to ~0. The captured
          runs are re-solved under the patch.
Expected: capacity_tariff_15min max J 0.270 (+-0.05) unperturbed (measured 2.7001e-01, step 15, forward
          FD 2.7185e+03 vs central 5.6541); < 1e-6 perturbed (measured 1.9023e-10); 49 other golden cells < 1e-6;
          SURR=1 env adds the surrogate-vs-exact readout across the jump (measured -0.26994 / +0.00000);
          null control winter_single_no_dhw (no capacity tariff) max J < 1e-6 in both arms.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674   Machine: shared Linux sandbox (x86_64)
Count key: values of the production objective_batch at the probed rows.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys
import time
import contextlib
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
from unittest import mock

import numpy as np

import golden
from heatpump_optimizer import optimizer as O
from heatpump_optimizer import tariff as T

PERTURB = "--perturb" in sys.argv
argv = [a for a in sys.argv[1:] if not a.startswith("--")]
names = argv or ["capacity_tariff_15min", "capacity_tariff", "tariff_plus_two_zone", "winter_single_no_dhw"]
EPS = O._LBFGSB_FD_EPS


def capture_runs(name):
    calls = []
    orig = O._lbfgsb_run

    def wrap(objective, batch_objective, x0, bounds, args, maxiter, memo=None):
        res = orig(objective, batch_objective, x0, bounds, args, maxiter, memo)
        if batch_objective is not None:
            calls.append((objective, batch_objective, np.array(res.x, float), list(bounds), args))
        return res

    with mock.patch.object(O, "_lbfgsb_run", wrap):
        golden.capture(name, golden.SCENARIOS[name])
    return calls


def jump_along(batch, args, x, j, lo, hi):
    """Bisect [lo, hi] (offsets on x_j) onto the largest |delta f| and return it at width 1e-11."""
    ts = np.linspace(lo, hi, 41)
    rows = np.tile(x, (ts.size, 1)); rows[:, j] += ts
    f = np.asarray(batch(rows, *args), float)
    k = int(np.argmax(np.abs(np.diff(f))))
    a, b, fa, fb = ts[k], ts[k + 1], f[k], f[k + 1]
    while b - a > 1e-11:
        m = 0.5 * (a + b)
        r = x.copy(); r[j] += m
        fm = float(np.asarray(batch(r[None, :], *args))[0])
        if abs(fm - fa) >= abs(fb - fm):
            b, fb = m, fm
        else:
            a, fa = m, fm
    return abs(fb - fa)


def main():
    t0 = time.process_time(); tt0 = time.thread_time()
    ctx = mock.patch.object(T, "_PEAK_TIE_BAND", -1.0) if PERTURB else contextlib.nullcontext()
    summary = {}
    with ctx:
        for name in names:
            calls = capture_runs(name)
            picks = [("first", calls[0])] + ([("last", calls[-1])] if len(calls) > 1 else [])
            cell_max = 0.0
            for tag, (obj, batch, xs, bounds, args) in picks:
                lb = np.array([b[0] for b in bounds]); ub = np.array([b[1] for b in bounds])
                x = np.clip(xs, lb + 2 * EPS, ub - 2 * EPS)
                free = (ub - lb) > 4 * EPS
                fused = O._fused_value_and_gradient(batch, bounds, EPS)
                _, gs = fused(x, *args); gs = np.asarray(gs, float)
                idx = np.flatnonzero(free)
                rows = np.tile(x, (2 * idx.size, 1))
                rows[np.arange(idx.size), idx] += 1e-6
                rows[idx.size + np.arange(idx.size), idx] -= 1e-6
                f = np.asarray(batch(rows, *args), float)
                gc = np.zeros(x.size); gc[idx] = (f[:idx.size] - f[idx.size:]) / 2e-6
                # screen: a component whose forward difference disagrees with the central by >10x
                # of max|gc| is where a jump can sit; probe every free step anyway (cheap batches)
                J = np.zeros(x.size)
                for j in idx:
                    J[j] = jump_along(batch, args, x, j, -EPS, EPS)
                spike = float(np.max(np.abs(gs - gc)[free]) / max(np.max(np.abs(gc[free])), 1e-12))
                njump = int((J > 1e-4).sum())
                jm = int(np.argmax(J))
                print(f"CELL {name} run={tag} maxJ={J.max():.4e} at_step={jm} x={x[jm]:.5f} n_steps_with_jump={njump} "
                      f"gs={gs[jm]:.4e} gc={gc[jm]:.4e} spike_rel={spike:.3e}")
                cell_max = max(cell_max, float(J.max()))
            summary[name] = cell_max
    for nm, v in summary.items():
        print(f"RESULT maxJ[{nm}]={v:.4e} objective-units")
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-tt0,1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
    except Exception:
        sw = "na"
    print(f"RESULT swapins={sw}")


main()


def surrogate_vs_exact(name="capacity_tariff_15min", j=15):
    """Across the jump at step j of the first run's x*: the solver's capacity term
    (tariff.peak_cost_batch, the batch twin of peak_cost_smooth) vs the exact tariff.peak_cost on
    the same plan. Prints both sides of the jump."""
    calls = capture_runs(name)
    obj, batch, xs, bounds, args = calls[0]
    lb = np.array([b[0] for b in bounds]); ub = np.array([b[1] for b in bounds])
    x = np.clip(xs, lb + 2 * EPS, ub - 2 * EPS)
    seen = []
    orig = O.peak_cost_batch

    def spy(matrix, baseline, bill, hinge=None):
        out = orig(matrix, baseline, bill, hinge)
        seen.append((np.array(matrix), baseline, bill, hinge, np.array(out)))
        return out
    ts = np.linspace(-EPS, EPS, 41)
    rows = np.tile(x, (ts.size, 1)); rows[:, j] += ts
    with mock.patch.object(O, "peak_cost_batch", spy):
        f = np.asarray(batch(rows, *args), float)
    mat, base, bill, hinge, smooth = seen[-1]
    exact = np.array([T.peak_cost(r, base, bill) for r in mat])
    k = int(np.argmax(np.abs(np.diff(f))))
    for i in (k, k + 1):
        print(f"SURR {name} j={j} t={ts[i]:+.2e} f={f[i]:.5f} smooth_term={smooth[i]:.5f} exact_term={exact[i]:.5f} "
              f"smooth-exact={smooth[i]-exact[i]:+.5f} hinge={hinge}")
    print(f"RESULT surrogate_minus_exact_left={smooth[k]-exact[k]:+.5f} currency")
    print(f"RESULT surrogate_minus_exact_right={smooth[k+1]-exact[k+1]:+.5f} currency")
    print(f"RESULT exact_jump={exact[k+1]-exact[k]:+.3e} currency")


if os.environ.get("SURR"):
    surrogate_vs_exact()
