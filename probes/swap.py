"""The worst houses of peaks.py on the later tree, with its tie rule and with the earlier one put back: is the one line the whole difference?

usage: swap.py <tree>
"""
import runpy, sys
import numpy as np
g = runpy.run_path("peaks.py", run_name="probe")
tariff, solve = g["tariff"], g["solve"]
head = tariff._plateau_aware_topk_sum_batch


def base(x, k):
    s = np.sort(x, axis=1)
    exact = s[:, -1] if k == 1 else tariff.row_sums(s[:, -k:])
    if x.shape[1] <= k:
        return exact
    out = exact.copy()
    weight = tariff._tie_blend(s[:, -1] - s[:, -k - 1])
    need = np.flatnonzero(weight)
    if need.size:
        out[need] = (1.0 - weight[need]) * exact[need] + weight[need] * tariff._smooth_topk_sum_batch(x[need], k, tariff._PEAK_SMOOTH_TAU)
    return out


for steps, two, dhw, load, k in ((96, 0, 0, "flat", 2), (48, 0, 0, "flat", 2), (96, 0, 0, "flat", 3), (48, 1, 1, "twin", 3), (48, 0, 0, "spike", 5), (48, 1, 1, "flat", 2)):
    for name, rule in (("its own rule", head), ("the base's rule", base)):
        tariff._plateau_aware_topk_sum_batch = rule
        cost, obj, exact, soft, cold, e, cpu = solve(steps, 30, k, False, 60.0, 2.0, bool(two), bool(dhw), load, "winter_cold")
        print(f"{steps}x30 two={two} dhw={dhw} {load} k={k} {name}: bill {cost:.4f} objective {obj:.4f} peak {exact:.4f} read {soft:.4f}", flush=True)
