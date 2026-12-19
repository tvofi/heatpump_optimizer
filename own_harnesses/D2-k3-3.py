"""V2 own harness for D2-k3-3 (capacity surrogate jump), independent of peak_jump.py.

Metric (one line): (A) unit level: |S(b+) - S(b-)| of tariff._plateau_aware_topk_sum when the
(k+1)-th window crosses the tie-band edge (b = band +- 1e-9 below the peak), vs the same for
_exact_topk_sum; (B) plan level: on each captured L-BFGS-B run's converged x* (and on the
published plan), the surrogate's under-charge U = peak_cost - peak_cost_smooth (which is the
step height an arm switch produces), with n_at_peak, k and the (k+1)-th window's distance to the
band edge; plus the max adjacent change of peak_cost_smooth over a 4001-point sweep of +-1e-4 kW
on each step of the published total plan.
--perturb: tariff._PEAK_TIE_BAND = -1.0 (smooth arm never taken).
Run (repo root): PYTHONPATH=tests/hastub python3 SCR/own/D2-k3-3.py [--perturb]
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import contextlib
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
import numpy as np
import golden
from heatpump_optimizer import optimizer as O, tariff as T

PERTURB = "--perturb" in sys.argv
ctx = mock.patch.object(T, "_PEAK_TIE_BAND", -1.0) if PERTURB else contextlib.nullcontext()

with ctx:
    band = T._PEAK_TIE_BAND
    # (A) unit level
    for k in (1, 2, 3):
        P = 2.0
        def vec(b):
            v = np.array([P] * k + [P - b] + [0.5, 0.3, 0.1])
            return v
        e = 1e-9
        b0 = abs(band) if band > 0 else 1e-3
        s_lo, s_hi = T._plateau_aware_topk_sum(vec(b0 - e), k), T._plateau_aware_topk_sum(vec(b0 + e), k)
        x_lo, x_hi = T._exact_topk_sum(vec(b0 - e), k), T._exact_topk_sum(vec(b0 + e), k)
        bl = T._plateau_aware_topk_sum_batch(np.vstack([vec(b0 - e), vec(b0 + e)]), k)
        print(f"UNIT k={k} surrogate_jump={abs(s_hi - s_lo):.6e} batch_jump={abs(bl[1]-bl[0]):.6e} exact_jump={abs(x_hi - x_lo):.3e} "
              f"(kW of top-k sum)")

    # (B) plan level on capacity_tariff_15min (+ controls)
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or ["capacity_tariff_15min", "capacity_tariff"]
    for name in names:
        cap = {}
        runs_x = []
        real_opt = O.HeatPumpOptimizer.optimize
        real_run = O._lbfgsb_run

        def spy(self, *, inputs):
            cap["opt"], cap["inputs"] = self, inputs
            r = real_opt(self, inputs=inputs)
            cap["res"] = r
            return r

        def wrap(objective, batch_objective, x0, bounds, args, maxiter, memo=None):
            res = real_run(objective, batch_objective, x0, bounds, args, maxiter, memo)
            runs_x.append(np.array(res.x, float))
            return res

        with mock.patch.object(O.HeatPumpOptimizer, "optimize", spy), mock.patch.object(O, "_lbfgsb_run", wrap):
            golden.capture(name, golden.SCENARIOS[name])
        opt, res, inp = cap["opt"], cap["res"], cap["inputs"]
        n = len(res.power_schedule)
        dt = opt.config.dt_hours
        bill = opt._peak_billing(n, dt, inp.start_time)
        base = opt.config.baseline_load_array(n)
        sp = np.asarray(res.power_schedule, float)
        dh = np.asarray(res.dhw_power_schedule, float) if res.dhw_power_schedule else np.zeros(n)

        def describe(tag, total):
            ex = T._capacity_excess(total, base, bill, None) if hasattr(T, "_capacity_excess") else None
            pc, ps = T.peak_cost(total, base, bill), T.peak_cost_smooth(total, base, bill)
            print(f"PLAN {name} {tag}: peak_cost={pc:.6f} smooth={ps:.6f} undercharge={pc - ps:.6f}")

        describe("published", sp + dh)
        for ri, x in enumerate(runs_x):
            if x.size == n:
                describe(f"run{ri}_x*(space)+dhw", x + dh)
            elif x.size == 2 * n:
                describe(f"run{ri}_x*(space+dhw)", x[:n] + x[n:])
        # sweep on the published total
        total = sp + dh
        ts = np.linspace(-1e-4, 1e-4, 4001)
        best = (0.0, -1)
        for j in range(n):
            vals = []
            for t in ts:
                v = total.copy(); v[j] += t
                vals.append(T.peak_cost_smooth(v, base, bill))
            d = float(np.max(np.abs(np.diff(vals))))
            if d > best[0]:
                best = (d, j)
        print(f"RESULT {name} perturb={int(PERTURB)} published_sweep_max_adjacent={best[0]:.4e} at_step={best[1]} n_runs={len(runs_x)}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
