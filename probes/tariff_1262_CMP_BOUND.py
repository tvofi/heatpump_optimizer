"""Probe: tariff.py:1262 CMP_BOUND (peak_cost_batch, `np.any(excess > 0, axis=1)` -> `>= 0`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/tariff_1262_CMP_BOUND.py
Instrumented: custom_components/heatpump_optimizer/tariff.py:peak_cost_batch (hard hinge, hinge_kw None),
  against its scalar twin peak_cost_smooth (the parity the docstring and features.py:74363 pin).
Rows: A = a plan under the 3 kW threshold everywhere with one NaN step (no positive excess);
  B = the same plan without the NaN (all-zero excess); C = features.py's own NaN row shape (chargeable).
Metric keys: batch_A / scalar_A, batch_B, batch_C, cpu-ish: smooth_calls (plateau path entered for B).
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer import tariff as T  # noqa: E402

F = "custom_components/heatpump_optimizer/tariff.py"
L = 1262
OLD = "    above = np.flatnonzero(np.any(excess > 0, axis=1))"
ARMS = {"orig": None, "mutant": "    above = np.flatnonzero(np.any(excess >= 0, axis=1))", "null": OLD + "  # probe-null"}
n = 96
rng = np.random.default_rng(7)
a = rng.uniform(0.0, 1.0, size=n); a[5] = np.nan
b = rng.uniform(0.0, 1.0, size=n)
c = rng.uniform(1.0, 4.0, size=n); c[5] = np.nan
rows = np.vstack([a, b, c]); base = np.full(n, 1.5)
bill = T.PeakBilling(3.0, 20.0, 60, 0.25, 3, 0)
for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    calls = {"n": 0}
    orig_topk = mod._plateau_aware_topk_sum_batch
    def spy(x, k, _f=orig_topk):
        calls["n"] += x.shape[0]
        return _f(x, k)
    mod._plateau_aware_topk_sum_batch = spy
    got = mod.peak_cost_batch(rows, base, bill)
    want = [mod.peak_cost_smooth(r, base, bill) for r in rows]
    print(f"RESULT {arm}.batch_A={got[0]!r} scalar_A={want[0]!r} parity_A={np.float64(got[0]).tobytes()==np.float64(want[0]).tobytes()}")
    print(f"RESULT {arm}.batch_B={got[1]!r} batch_C={got[2]!r} topk_rows_entered={calls['n']}")
