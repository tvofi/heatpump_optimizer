"""D9-s1 solves_per_cycle / B1: solver CPU of ONE main solve when a duty
switch is priced (compressor_cycling_cost > 0 and a learned stop), against
D9-criteria.md B1 (60 Pi s per cycle, F = 5 assumed -> 12 host s).

Metric: process CPU (time.process_time, threads pinned to 1) of
HeatPumpOptimizer.optimize on one 24 h solve, and the entries into
optimizer._multi_start_minimize it makes, per cell; expressed as
reference solves (tests/stress.py:reference_solve, median of 5, the
contention-robust ruler) beside the B1 budget in the same unit
(12 host s / reference_solve). Keyed on entries into the production
symbol and on the CPU of the production call, never on config fields.

Grid: pump {two_zone_dhw 6 kW-class default, two_zone_dhw p_max 3 kW}
x price {winter_typical, winter_extreme, winter_moderate, shoulder, flat}
-> 10 cells, each run duty ON (cycling_cost 2.0, stop probability 0.5 both
directions, off 300 s: what duty_switch.planner_fields hands a solve once
the learner has measured stops) and duty OFF (cycling_cost 0, the default:
the null control, where the priced-switch stages must vanish).

Command (from the export root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D9/s1/h_duty_b1.py
    [--perturb drop_unpriced] [--mode clamp]

Perturbation (in memory, one-line production equivalent):
optimizer._relaxed_plans called with arm=_OPERAND whenever it is called
with the default arm (drops the second, unpriced multi-start descent) ->
duty ON msm entries and CPU must go DOWN; duty OFF must not move.

Expected (host, quiet): duty ON median >= 2x duty OFF CPU; the costliest
duty ON cells above the B1 line in reference solves. CPU provisional
(timing on a shared box), msm counts exact.
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: cloud container,
4 vCPU, x86_64.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import statistics  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d9s1lib as L  # noqa: E402

DUTY = dict(cycling_cost=2.0, duty_switch_stop_probability=(0.5, 0.5),
            duty_switch_off_seconds=(300.0, 300.0))
# --mode clamp: a clamped install (clamp_planned_levels, cannot duty-cycle)
# with NO configured cycling cost; OptimizationConfig.start_price then reads
# CLAMPED_DEFAULT_START_PRICE, so a learned stop is priced with no option set.
CLAMP = dict(clamp_planned_levels=True, cycling_cost=0.0,
             duty_switch_stop_probability=(0.5, 0.5), duty_switch_off_seconds=(300.0, 300.0))
CLAMP_OFF = dict(clamp_planned_levels=True, cycling_cost=0.0)
PUMPS = {"p6": {}, "p3": {"max_electrical_power": 3.0}}
PRICES = ("winter_typical", "winter_extreme", "winter_moderate", "shoulder", "flat")
F = 5.0
B1_HOST_S = 60.0 / F


def run(pump, price, duty, perturb, mode=""):
    from heatpump_optimizer import optimizer as om
    wx = "shoulder" if price == "shoulder" else "winter_cold"
    opt, inp, _ = L.make_solve("two_zone_dhw", 24, price=price, wx=wx)
    arm = (CLAMP if duty else CLAMP_OFF) if mode == "clamp" else (DUTY if duty else {})
    for k, v in arm.items():
        setattr(opt.config, k, v)
    for k, v in PUMPS[pump].items():
        setattr(opt.model.params, k, v)
    n_msm = [0]
    real_msm = om._multi_start_minimize
    real_rp = om._relaxed_plans

    def msm(*a, **k):
        n_msm[0] += 1
        return real_msm(*a, **k)

    def rp(o, rescope, scope, headroom, starts, dhw_plan, arm=om._BOTH):
        if arm == om._BOTH:
            arm = om._OPERAND
        return real_rp(o, rescope, scope, headroom, starts, dhw_plan, arm)

    om._multi_start_minimize = msm
    if perturb == "drop_unpriced":
        om._relaxed_plans = rp
    t0 = time.process_time()
    try:
        res = opt.optimize(inputs=inp)
    finally:
        cpu = time.process_time() - t0
        om._multi_start_minimize = real_msm
        om._relaxed_plans = real_rp
    return cpu, n_msm[0], str(res.status).replace(" ", "_")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", default="", choices=["", "drop_unpriced"])
    ap.add_argument("--mode", default="", choices=["", "clamp"],
                    help="clamp: clamp_planned_levels on, cycling_cost 0, stops learned vs none")
    a = ap.parse_args()
    clock = L.Clock()
    swap0 = L.swapins()
    ref = L.ref_ms() / 1000.0
    budget_ref = B1_HOST_S / ref
    tag0 = ("perturbed." if a.perturb else "") + (f"{a.mode}." if a.mode else "")
    on_cpu, off_cpu, over = [], [], 0
    for pump in PUMPS:
        for price in PRICES:
            for duty in (True, False):
                cpu, nm, st = run(pump, price, duty, a.perturb, a.mode)
                t = f"{tag0}{pump}.{price}.{'duty_on' if duty else 'duty_off'}"
                L.result(f"{t}.msm_entries", nm, "count")
                L.result(f"{t}.solve_cpu_s", cpu, "s")
                L.result(f"{t}.ref_solves", cpu / ref, "ref_solves")
                L.result(f"{t}.pi_s", cpu * F, "s")
                L.result(f"{t}.status", st, "enum")
                (on_cpu if duty else off_cpu).append(cpu / ref)
                if duty and cpu / ref > budget_ref:
                    over += 1
    ref2 = L.ref_ms() / 1000.0
    L.result("reference_solve_cpu_ms", ref * 1000, "ms")
    L.result("reference_solve_cpu_ms_after", ref2 * 1000, "ms")
    L.result("b1_budget_ref_solves", budget_ref, "ref_solves")
    L.result(f"{tag0}cells", len(on_cpu), "count")
    L.result(f"{tag0}duty_on.ref_solves_max", max(on_cpu), "ref_solves")
    L.result(f"{tag0}duty_on.ref_solves_max_drop1", sorted(on_cpu)[-2], "ref_solves")
    L.result(f"{tag0}duty_on.ref_solves_min", min(on_cpu), "ref_solves")
    L.result(f"{tag0}duty_on.ref_solves_median", statistics.median(on_cpu), "ref_solves")
    L.result(f"{tag0}duty_off.ref_solves_max", max(off_cpu), "ref_solves")
    L.result(f"{tag0}duty_off.ref_solves_median", statistics.median(off_cpu), "ref_solves")
    L.result(f"{tag0}duty_on_over_off_median",
             statistics.median(on_cpu) / statistics.median(off_cpu), "1")
    L.result(f"{tag0}duty_on.cells_over_b1", over, "count")
    L.tail(clock, swap0=swap0)


if __name__ == "__main__":
    main()
