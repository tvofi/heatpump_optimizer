"""Verifier A (D9 lens 2), independent measure for D9-k1-1.

Metric (mine): per ONE HeatPumpOptimizer.optimize call built by
tests/stress.py:build_case (building presets, not the finder's profiles
builder), count (a) entries into optimizer._multi_start_minimize, by
immediate caller, (b) L-BFGS-B runs through optimizer._scoped_minimize and
their nfev+njev (stress.SolverWork), and (c) process CPU of the call,
expressed in reference solves (tests/stress.py:reference_solve median of 5,
taken before and after; the ratio uses their mean). B1 line in the same
unit = (60 Pi s / F=5) / ref.

Arms (config fields set on the solve's own OptimizationConfig just before
optimize, i.e. what duty_switch.planner_fields hands a solve):
  off        cycling_cost 0, no stop (default install; null control)
  cost_only  cycling_cost 2.0, no stop learned  (start priced, switch NOT)
  duty       cycling_cost 2.0, stop (0.5,0.5), off 300 s
  duty_lo    cycling_cost 0.5, stop (0.1,0.1), off 120 s (weaker learned stop)
  clamp_off  clamp_planned_levels, cycling_cost 0, no stop
  clamp      clamp_planned_levels, cycling_cost 0, stop (0.5,0.5), off 300 s
             -> start_price reads CLAMPED_DEFAULT_START_PRICE
Run: PYTHONPATH=tests/hastub python3 <this> [--perturb drop_unpriced]
from the worktree root.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse
import collections
import statistics
import sys
import time

ROOT = os.getcwd()
for _p in ("custom_components", "tests", "tests/hastub"):
    sys.path.insert(0, os.path.join(ROOT, _p))

import stress  # noqa: E402
from heatpump_optimizer import optimizer as om  # noqa: E402

ARMS = {
    "off": {},
    "cost_only": dict(cycling_cost=2.0),
    "duty": dict(cycling_cost=2.0, duty_switch_stop_probability=(0.5, 0.5),
                 duty_switch_off_seconds=(300.0, 300.0)),
    "duty_lo": dict(cycling_cost=0.5, duty_switch_stop_probability=(0.1, 0.1),
                    duty_switch_off_seconds=(120.0, 120.0)),
    "clamp_off": dict(clamp_planned_levels=True, cycling_cost=0.0),
    "clamp": dict(clamp_planned_levels=True, cycling_cost=0.0,
                  duty_switch_stop_probability=(0.5, 0.5),
                  duty_switch_off_seconds=(300.0, 300.0)),
}
CELLS = [
    dict(season="winter", building="typical_slab"),
    dict(season="winter", building="heavy_old"),
    dict(season="winter", building="light_new"),
    dict(season="shoulder", building="typical_slab"),
    dict(season="winter_extreme", building="typical_slab", two_zone=True),
    dict(season="flat", building="heavy_old"),
]
F = 5.0


def ref_s():
    return statistics.median(stress.reference_solve()[1] for _ in range(5)) / 1000.0


def run(cell, arm_fields, perturb):
    callers = collections.Counter()
    real_msm, real_opt, real_rp = om._multi_start_minimize, om.HeatPumpOptimizer.optimize, om._relaxed_plans

    def msm(*a, **k):
        callers[sys._getframe(1).f_code.co_name] += 1
        return real_msm(*a, **k)

    def opt_wrap(self, *a, **k):
        for key, v in arm_fields.items():
            setattr(self.config, key, v)
        self._a_start_price = self.config.start_price
        return real_opt(self, *a, **k)

    def rp(o, rescope, scope, headroom, starts, dhw_plan, arm=om._BOTH):
        return real_rp(o, rescope, scope, headroom, starts, dhw_plan,
                       om._OPERAND if arm == om._BOTH else arm)

    om._multi_start_minimize = msm
    om.HeatPumpOptimizer.optimize = opt_wrap
    if perturb:
        om._relaxed_plans = rp
    try:
        r = stress.build_case(**cell)
    finally:
        om._multi_start_minimize, om.HeatPumpOptimizer.optimize, om._relaxed_plans = real_msm, real_opt, real_rp
    return dict(cpu=r["solve_cpu_ms"] / 1000.0, msm=sum(callers.values()), callers=dict(callers),
                calls=r["solver_calls"], evals=r["solver_evals"],
                start_price=r["optimizer"]._a_start_price, status=str(r["result"].status))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--arms", default=",".join(ARMS))
    a = ap.parse_args()
    arms = a.arms.split(",")
    print("load1_start", open("/proc/loadavg").read().split()[0])
    p0, t0 = time.process_time(), time.thread_time()
    ref0 = ref_s()
    rows = []
    for ci, cell in enumerate(CELLS):
        for arm in arms:
            r = run(cell, ARMS[arm], a.perturb)
            r.update(cell=ci, arm=arm)
            rows.append(r)
            print(f"cell{ci} {cell} arm={arm} sp={r['start_price']} msm={r['msm']} "
                  f"lbfgsb={r['calls']} evals={r['evals']} cpu={r['cpu']:.3f}s "
                  f"callers={r['callers']} status={r['status']}", flush=True)
    ref1 = ref_s()
    ref = (ref0 + ref1) / 2
    b1 = (60.0 / F) / ref
    print(f"ref_ms before={ref0*1000:.1f} after={ref1*1000:.1f}; B1 line={b1:.1f} ref solves")
    for arm in arms:
        rs = [r for r in rows if r["arm"] == arm]
        refs = sorted(r["cpu"] / ref for r in rs)
        print(f"ARM {arm}: msm={[r['msm'] for r in rs]} lbfgsb={[r['calls'] for r in rs]} "
              f"evals_median={statistics.median(r['evals'] for r in rs):.0f} "
              f"cpu_s={[round(r['cpu'],2) for r in rs]} ref_median={statistics.median(refs):.1f} "
              f"ref_max={refs[-1]:.1f} drop1={refs[-2]:.1f} over_B1={sum(x > b1 for x in refs)}/{len(refs)}")
    base = {r["cell"]: r for r in rows if r["arm"] == "off"}
    for arm in arms:
        if arm == "off" or not base:
            continue
        ratios = [r["cpu"] / base[r["cell"]]["cpu"] for r in rows if r["arm"] == arm]
        er = [r["evals"] / max(1, base[r["cell"]]["evals"]) for r in rows if r["arm"] == arm]
        print(f"RATIO {arm}/off cpu median={statistics.median(ratios):.2f} evals median={statistics.median(er):.2f}")
    print(f"thread_factor={(time.process_time()-p0)/(time.thread_time()-t0):.3f} "
          f"load1_end={open('/proc/loadavg').read().split()[0]}")


if __name__ == "__main__":
    main()
