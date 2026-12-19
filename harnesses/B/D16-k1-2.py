# Independent (V2) harness for D16-k1-2.
# Metric (one line): over a grid of isolated both steps (space s, hot water d at index k of a 96-step plan, idle
#   elsewhere) whose hot-water share is under the 10-min minimum, the count of (pair, k) cells where
#   duty_legs.plan_legs serves the step as ONE hot-water leg although exact rational arithmetic of the same
#   documented rule (share -> stretched to dhw_min=10 -> heating 15-10=5, whole only if 5 < SPLIT_MIN=5) says split.
#   Oracle: the plan arrays at index k (both > 0 => two legs, dhw then space) and Fraction arithmetic, no arbiter selection.
# Run from worktree root: PYTHONPATH=tests/hastub python3 <this> [--perturb round|tol|dhwmin95|dhwmin105]
import sys, os
sys.path.insert(0, "custom_components")
from fractions import Fraction
import numpy as np
from heatpump_optimizer import duty_legs as dl

P = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
DHW_MIN = {"dhwmin95": 9.5, "dhwmin105": 10.5}.get(P, 10.0)
if P == "round":  # my own minimal fix: run minutes rounded (1e-9) in _mode_runs, comparison untouched
    real = dl._mode_runs
    def _r(*a, **k):
        run, cut, l, r = real(*a, **k)
        return np.round(run, 9), np.round(cut, 9), l, r
    dl._mode_runs = _r
if P == "tol":
    dl.SPLIT_MIN_MINUTES = 5.0 - 1e-9

def exact_split(s, d):
    share = Fraction(15) * Fraction(d) / (Fraction(s) + Fraction(d))
    if share < 5 or 15 - share < 5:
        return False
    dm = Fraction(DHW_MIN)
    dleg = max(share, dm)
    return not (15 - dleg < 5)

rule = dl.LegRule("dhw", None, heat_min=10.0, dhw_min=DHW_MIN, before=dl.IDLE, stopped=True)
pairs = []
for f in (0.4, 0.5, 0.6, 0.7, 0.8):
    for Pm in (3.0, 4.0, 4.5, 6.0):
        if Pm >= 3 * f:
            pairs.append(((f + Pm) / 2, 2 * f))
            pairs.append(((f + Pm) / 2, 2.5 * f))
pairs += [(1.8, 1.5), (2.0, 1.0), (1.5, 0.9)]
cells = bad = 0
per_k_bad = np.zeros(96, int)
exact_split_cells = 0
for s, d in pairs:
    share = 15 * d / (s + d)
    if not (5 <= share < DHW_MIN + 1e-12 or DHW_MIN != 10.0):
        continue
    ex = exact_split(s, d)
    for k in range(96):
        sp = np.zeros(96); dh = np.zeros(96); sp[k] = s; dh[k] = d
        legs = dl.plan_legs(sp, dh, None, rule)[k]
        served_split = len(legs) == 2 and legs[0][0] == "dhw" and legs[1][0] == "space"
        cells += 1
        exact_split_cells += ex
        if served_split != ex:
            bad += 1; per_k_bad[k] += 1
print(f"# perturb={P} dhw_min={DHW_MIN} pairs={len(pairs)}")
print(f"RESULT cells={cells}")
print(f"RESULT exact_split_cells={exact_split_cells}")
print(f"RESULT mismatch_cells={bad}")
print(f"RESULT k_indices_with_any_mismatch={int((per_k_bad > 0).sum())} of 96")
print(f"RESULT k2_k1_mismatch_for_(1.5,1.2)=", end="")
s, d = (0.6 + 3.0) / 2, 1.2
out = []
for k in (1, 2):
    sp = np.zeros(96); dh = np.zeros(96); sp[k] = s; dh[k] = d
    out.append(dl.plan_legs(sp, dh, None, rule)[k])
print(out)
