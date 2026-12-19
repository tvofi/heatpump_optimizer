"""M3 gradient-fd: the L-BFGS-B gradient the solver is handed vs a central finite difference.

Metric (one line): per golden scenario, at K seeded random interior points of the
captured L-BFGS-B bounds, rel_err = ||g_solver - g_central||_2 / ||g_central||_2, where
g_solver is ``optimizer._fused_value_and_gradient(batch_objective, bounds, _LBFGSB_FD_EPS)``
(the exact jac L-BFGS-B receives; there is no analytic/adjoint gradient in the tree) and
g_central is (f(x+h e_i) - f(x-h e_i)) / 2h on the same captured batch objective, h=1e-4
and h=1e-6 (the h=1e-6 arm is the reference; the h=1e-4 arm separates truncation from kinks).
Also reports the worst component (index, |g_s-g_c|, g_c) and the scalar-vs-batch value
parity at each point (the batch objective is the scalar one row for row by contract).
Captured runs: the first and the last ``_lbfgsb_run`` call of each golden solve.

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3grad/gradient_fd.py [scenario ...]
          add --perturb to scale the solver's FD step 1e-4 -> 1e-1 (mock.patch of
          optimizer._LBFGSB_FD_EPS): rel_err must rise.
Expected: median rel_err (h=1e-6 ref) <= 1e-3 on smooth cells; values reported per cell.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674   Machine: shared Linux sandbox (x86_64)
Count key: the value the production jac delivers (``_fused_value_and_gradient`` output).
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys
import time
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
from unittest import mock

import numpy as np

import golden
from heatpump_optimizer import optimizer as O

PERTURB = "--perturb" in sys.argv
argv = [a for a in sys.argv[1:] if not a.startswith("--")]
names = argv or list(golden.SCENARIOS)
K = int(os.environ.get("GRAD_K", "6"))
H_REF = 1e-6
H_MID = 1e-4


def central(batch, args, x, h, free):
    idx = np.flatnonzero(free)
    rows = np.tile(x, (2 * idx.size, 1))
    rows[np.arange(idx.size), idx] += h
    rows[idx.size + np.arange(idx.size), idx] -= h
    f = np.asarray(batch(rows, *args), dtype=float)
    g = np.zeros(x.size)
    g[idx] = (f[: idx.size] - f[idx.size:]) / (2 * h)
    return g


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


def measure(name, run_tag, call, rng):
    objective, batch, x0, bounds, args = call
    lb = np.array([b[0] for b in bounds]); ub = np.array([b[1] for b in bounds])
    free = (ub - lb) > 4 * H_MID
    eps = 1e-1 if PERTURB else O._LBFGSB_FD_EPS
    fused = O._fused_value_and_gradient(batch, bounds, eps)
    out = []
    for k in range(2 * K):
        x = x0.copy()
        if k < K:   # uniform random interior point of the box
            x[free] = lb[free] + 2 * H_MID + rng.random(free.sum()) * (ub[free] - lb[free] - 4 * H_MID)
        else:       # the run's own converged point, jittered by 1e-3 kW, clipped 2h inside the box
            x[free] = np.clip(x0[free] + rng.normal(0, 1e-3, free.sum()), lb[free] + 2 * H_MID, ub[free] - 2 * H_MID)
        if PERTURB:
            # keep the coarse forward step inside the box so it is not flipped
            x[free] = np.minimum(x[free], ub[free] - 0.11)
            x[free] = np.maximum(x[free], lb[free])
        val, gs = fused(x, *args)
        gs = np.array(gs, float)
        sval = float(objective(x, *args))
        gref = central(batch, args, x, H_REF, free)
        gmid = central(batch, args, x, H_MID, free)
        nrm = np.linalg.norm(gref[free])
        d = np.abs(gs - gref); d[~free] = 0.0
        rel = float(np.linalg.norm(d) / nrm) if nrm > 0 else float("nan")
        relmid = float(np.linalg.norm((gmid - gref)[free]) / nrm) if nrm > 0 else float("nan")
        j = int(np.argmax(d))
        out.append(dict(fam="unif" if k < K else "near_opt", rel=rel, relmid=relmid, j=j, dj=float(d[j]), gj=float(gref[j]),
                        gsj=float(gs[j]), parity=abs(val - sval), cos=float(gs[free] @ gref[free] / (np.linalg.norm(gs[free]) * nrm + 1e-300)),
                        nfree=int(free.sum())))
    return out


rng = np.random.default_rng(20261219)
allrel = {}
t0 = time.process_time(); import threading; tt0 = time.thread_time()
for name in names:
    calls = capture_runs(name)
    if not calls:
        print(f"CELL {name} no batched L-BFGS-B run captured")
        continue
    picks = [("first", calls[0])] + ([("last", calls[-1])] if len(calls) > 1 else [])
    cell = []
    for tag, call in picks:
      rs_all = measure(name, tag, call, rng)
      cell += rs_all
      for fam in ("unif", "near_opt"):
        rs = [r for r in rs_all if r["fam"] == fam]
        tag2 = f"{tag}/{fam}"
        rels = [r["rel"] for r in rs]
        w = max(rs, key=lambda r: r["rel"])
        print(f"CELL {name} run={tag2} nfree={rs[0]['nfree']} rel_med={np.nanmedian(rels):.3e} rel_max={np.nanmax(rels):.3e} "
              f"relmid_max={max(r['relmid'] for r in rs):.3e} cos_min={min(r['cos'] for r in rs):.6f} "
              f"worst_j={w['j']} |gs-gc|={w['dj']:.3e} gc={w['gj']:.4e} gs={w['gsj']:.4e} "
              f"parity_max={max(r['parity'] for r in rs):.2e}")
    for fam in ("unif", "near_opt"):
        allrel.setdefault(fam, {})[name] = float(np.nanmax([r["rel"] for r in cell if r["fam"] == fam]))
for fam, d in allrel.items():
    vals = np.array(list(d.values()))
    worst = max(d, key=d.get)
    loo = np.nanmax([v for k, v in d.items() if k != worst]) if len(vals) > 1 else float("nan")
    print(f"RESULT {fam}_cells={len(vals)}")
    print(f"RESULT {fam}_rel_err_max_over_cells={np.nanmax(vals):.4e} ratio")
    print(f"RESULT {fam}_rel_err_median_over_cells={np.nanmedian(vals):.4e} ratio")
    print(f"RESULT {fam}_rel_err_min_over_cells={np.nanmin(vals):.4e} ratio")
    print(f"RESULT {fam}_worst_cell={worst}")
    print(f"RESULT {fam}_rel_err_max_leave_worst_out={loo:.4e} ratio")
print(f"RESULT perturbed={int(PERTURB)}")
tc = time.thread_time() - tt0
print(f"RESULT thread_factor={(time.process_time()-t0)/max(tc,1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open('/proc/vmstat') if l.startswith('pswpin')][0].split()[1]
except Exception:
    sw = "na"
print(f"RESULT swapins={sw}")
