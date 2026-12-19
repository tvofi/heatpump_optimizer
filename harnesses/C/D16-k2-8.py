# D16-k2-8 independent (V2, group C). Run from the worktree root:
#   PYTHONPATH=tests/hastub python3 $S/indep/C/D16-k2-8.py [--perturb none|interp|fine]
# Metric (one line): over 200 plan steps whose power_schedule[k] (+ dhw 0) is drawn uniformly inside the
#   pump's reachable band, mean of 100*(kW_pump(Hz_cmd) - power_schedule[k])/power_schedule[k], where Hz_cmd is
#   production FrequencyMap.recommend(power_schedule[k]) after the map is taught through production observe()
#   with noisy samples of MY pump: convex kW(Hz) = 0.3 + 4.2*((Hz-25)/75)**1.3 over a 25..100 Hz entity, then
#   rounded to a 1 Hz entity step. Steady-state draw at the commanded Hz (no dynamics).
# Perturbations: "interp" (mine: linear interpolation between evidenced (mid, predicted) pairs);
#   "fine" (FREQ_DECILES=40: finer buckets, the same first-reaching rule).
import argparse
import random

from heatpump_optimizer import freq_control as fc

ap = argparse.ArgumentParser()
ap.add_argument("--perturb", default="none", choices=("none", "interp", "fine"))
a = ap.parse_args()
LO, HI = 25.0, 100.0


def kw(hz):
    return 0.3 + 4.2 * ((hz - LO) / (HI - LO)) ** 1.3


if a.perturb == "fine":
    fc.FREQ_DECILES = 40
m = fc.FrequencyMap()
rng = random.Random(7)
for _ in range(6000):
    hz = rng.uniform(LO, HI)
    m.observe(hz, kw(hz) * (1 + rng.gauss(0, 0.03)), LO, HI)


def rec(target):
    if a.perturb != "interp":
        return m.recommend(target, LO, HI)
    c = m._evidenced(LO, HI)
    if target <= c[0][1]:
        return c[0][0]
    for (m0, p0), (m1, p1) in zip(c, c[1:]):
        if p0 <= target <= p1:
            return m0 + (target - p0) * (m1 - m0) / (p1 - p0)
    return HI


plan_power = [rng.uniform(kw(35.0), kw(95.0)) for _ in range(200)]   # the plan: index k
errs = []
for k in range(len(plan_power)):
    hz = round(rec(plan_power[k]))
    errs.append(100 * (kw(hz) - plan_power[k]) / plan_power[k])
srt = sorted(errs, key=abs)
print(f"RESULT k28_bias_pct={sum(errs) / len(errs):+.2f}")
print(f"RESULT k28_steps_over_1pct={sum(e > 1 for e in errs)} of {len(errs)}")
print(f"RESULT k28_steps_under_-1pct={sum(e < -1 for e in errs)} of {len(errs)}")
print(f"RESULT k28_max_err_pct={max(errs):+.2f} min={min(errs):+.2f}")
print(f"RESULT k28_bias_loo_pct={sum(srt[:-1]) / (len(srt) - 1):+.2f}")
print(f"RESULT k28_mean_abs_kw={sum(abs(e) / 100 * p for e, p in zip(errs, plan_power)) / len(errs):.3f}")
