"""Equivalence evidence: tariff.py smooth top-k mutants (802/812/871 CLAMP_DROP, 805/807/863/867 CMP_BOUND, 837 CMP_BOUND).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/tariff_smooth_topk_equiv_check.py
Drives _smooth_topk_sum / _smooth_topk_sum_batch (the solver's capacity-tariff surrogate on tied peaks) on
4000 random excess vectors (tie plateaus, tiny peaks down to 1e-8 kW where the unclipped logit reaches
|z| ~ 1e9, mixed signs), k in 1..5, and compares each mutant's output bit-for-bit with the original.
Prints the count of differing outputs per mutant, the overflow RuntimeWarnings each raised, and a null.
"""
import os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
import numpy as np  # noqa: E402

F = "custom_components/heatpump_optimizer/tariff.py"
MUTS = {
    802: ("        z = np.clip((x - mid) / scale, -60.0, 60.0)", "        z = ((x - mid) / scale)"),
    812: ("    z = np.clip((x - mid) / scale, -60.0, 60.0)", "    z = ((x - mid) / scale)"),
    871: ("    z = np.clip((x - mid[:, None]) / scale[:, None], -60.0, 60.0)", "    z = ((x - mid[:, None]) / scale[:, None])"),
    805: ("        if abs(count - k) < 1e-6:", "        if abs(count - k) <= 1e-6:"),
    807: ("        if count > k:", "        if count >= k:"),
    863: ("        close = np.abs(count - k) < 1e-6", "        close = np.abs(count - k) <= 1e-6"),
    867: ("        over = count > k", "        over = count >= k"),
    837: ("    if m == 0 or k <= 0:", "    if m == 0 or k < 0:"),
}
rng = np.random.default_rng(7)
cases = []
for i in range(4000):
    m = int(rng.integers(2, 97))
    mag = 10.0 ** rng.uniform(-8, 1.5)
    x = rng.uniform(0, 1, m) * mag
    if i % 3 == 0:
        x[: int(rng.integers(2, m + 1))] = mag  # plateau
    if i % 5 == 0:
        x -= mag * 0.5  # mixed signs
    cases.append((x, int(rng.integers(1, 6))))
batch = [np.vstack([c[0][:2] for c in cases[j:j + 50] if c[0].size >= 2]) for j in range(0, 4000, 50)]


def run(mod):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        s = [mod._smooth_topk_sum(x, k, 0.05) for x, k in cases]
        b = [mod._smooth_topk_sum_batch(B, k, 0.05) for B in batch for k in (1, 2)]
        b0 = mod._smooth_topk_sum_batch(batch[0], 0, 0.05)  # k=0: production callers clamp k>=1
    return s, b, b0, sum(1 for x in w if issubclass(x.category, RuntimeWarning))


base = _mut.load(F, 802, MUTS[802][0], None)
s0, b0_, z0, w0 = run(base)
print(f"RESULT orig.runtime_warnings={w0}")
for line, (old, new) in list(MUTS.items()) + [(802, (MUTS[802][0], MUTS[802][0] + "  # probe-null"))]:
    tag = "null" if new.endswith("probe-null") else f"mutant_{line}"
    s, b, z, w = run(_mut.load(F, line, old, new))
    ds = sum(1 for p, q in zip(s, s0) if not (p == q or (np.isnan(p) and np.isnan(q))))
    db = sum(int(np.sum(p != q)) for p, q in zip(b, b0_))
    print(f"RESULT {tag}.scalar_diffs={ds}/4000 batch_diffs={db} k0_batch_equal={bool(np.array_equal(z, z0))} runtime_warnings={w}")
