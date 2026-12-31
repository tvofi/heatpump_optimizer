"""D2 M3 predicted-cost-sum: published predicted_cost vs a recomputation from the plan's own
published per-step power and prices, on every tests/golden.py SCENARIOS entry.

Metric (one line): per scenario, resid = predicted_cost - R, where
  R_plain = sum_k prices[k] * (power_schedule[k] + dhw_power_schedule[k]) * dt
  R_pv    = R_plain - sum_k (prices[k] - pv_export_price) * min(P_total[k], pv_surplus[k]) * dt
(R_pv is the documented piecewise-PV price, on the solve's exact surplus optimizer._pv_surplus;
 equal to R_plain off a PV scenario; the published result.pv_surplus is rounded to 3 dp and its
 recomputation is printed separately as resid_pub_rounded_pv),
all read from the published OptimizationResult (result.prices, result.power_schedule,
result.dhw_power_schedule, result.pv_surplus, config.dt_hours). Count key: |resid| > TOL.
Also reported (not part of the identity): capacity peak_cost, start count x start_price, fuel cost
and whether predicted_cost carries them.

Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3cost/predicted_cost_sum.py [--only NAME] [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674: RESULT fails=0 of 50, max |resid| <= 1e-9 (TOL 1e-9 currency).
--perturb: mock.patch.object(dhw_planner.DhwPlanner, '_baseline_dhw_economics') to add the published
  plan's capacity peak_cost into predicted_cost (a plan that billed the capacity tariff) -> fails must rise
  on the capacity scenarios (capacity_tariff, capacity_tariff_15min, ...).
Instrumented symbol: custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize
  (the result it returns), via tests/golden.py:capture.
Machine: the seat sandbox (linux).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
import argparse
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402

import golden  # noqa: E402
from heatpump_optimizer import optimizer as optmod  # noqa: E402
from heatpump_optimizer import dhw_planner  # noqa: E402

TOL = 1e-9


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--perturb", action="store_true")
    a = ap.parse_args()
    names = [a.only] if a.only else list(golden.SCENARIOS)

    captured = {}
    real_opt = optmod.HeatPumpOptimizer.optimize

    def spy(self, *args, **kw):
        res = real_opt(self, *args, **kw)
        captured["res"], captured["opt"] = res, self
        return res

    patches = [mock.patch.object(optmod.HeatPumpOptimizer, "optimize", spy)]
    if a.perturb:
        real_econ = dhw_planner.DhwPlanner._baseline_dhw_economics

        def econ(self, *args, **kw):
            bd, bc, pc, dc = real_econ(self, *args, **kw)
            return bd, bc, pc + 1.0, dc  # a one-unit extra charge folded into predicted_cost
        patches.append(mock.patch.object(dhw_planner.DhwPlanner, "_baseline_dhw_economics", econ))

    t0p, t0t = time.process_time(), time.thread_time()
    fails, worst, rows = 0, 0.0, []
    pub_worst = [0.0]
    for p in patches:
        p.start()
    try:
        for name in names:
            golden.capture(name, golden.SCENARIOS[name])
            res, opt = captured["res"], captured["opt"]
            dt = float(opt.config.dt_hours)
            price = np.asarray(res.prices, float)
            n = len(price)
            sp = np.asarray(res.power_schedule, float)
            dh = np.asarray(res.dhw_power_schedule, float) if res.dhw_power_schedule else np.zeros(n)
            tot = sp + dh
            r_plain = float(np.sum(price * tot) * dt)
            surplus = getattr(res, "pv_surplus", None)
            r_pv = r_plain
            if surplus:
                s = np.asarray(surplus, float)[:n]
                margin = price - float(opt.config.pv_export_price)
                r_pv = r_plain - float(np.sum(margin * np.minimum(tot, s)) * dt)
            # The published pv_surplus is rounded to 3 decimals (_pv_surplus_list); the exact
            # series the solve priced is opt._pv_surplus. resid uses the exact one; resid_pub
            # shows what a consumer of the published rounded series would recompute.
            r_exact = r_plain
            if opt._pv_surplus is not None and np.any(opt._pv_surplus > 1e-6):
                s_ex = np.asarray(opt._pv_surplus, float)[:n]
                r_exact = r_plain - float(np.sum((price - float(opt.config.pv_export_price))
                                                  * np.minimum(tot, s_ex)) * dt)
            resid_pub = float(res.predicted_cost) - r_pv
            resid = float(res.predicted_cost) - r_exact
            pub_worst[0] = max(pub_worst[0], abs(resid_pub))
            starts = getattr(res, "compressor_starts", None)
            start_money = (starts or 0) * float(opt.config.start_price)
            peak = float(getattr(res, "peak_cost", 0.0) or 0.0)
            fuel = float(sum((res.fuel_cost or {}).values()))
            bad = abs(resid) > TOL * max(1.0, abs(r_exact))
            fails += bad
            worst = max(worst, abs(resid))
            print(f"CELL {name}: predicted={res.predicted_cost:.12g} R_plain={r_plain:.12g} R_pv={r_pv:.12g} "
                  f"resid={resid:.3e} resid_pub_rounded_pv={resid_pub:.3e} pv={'y' if surplus else 'n'} peak_cost={peak:.4g} "
                  f"starts={starts} start_money={start_money:.4g} fuel={fuel:.4g} "
                  f"ext_heat={'y' if name in golden.EXTERNAL_HEAT_SCENARIOS else 'n'} "
                  f"dhw={'y' if res.dhw_power_schedule else 'n'} {'FAIL' if bad else 'ok'}")
            rows.append((name, resid))
    finally:
        for p in patches:
            p.stop()
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT fails={fails} of {len(names)}")
    print(f"RESULT max_abs_resid={worst:.3e} currency")
    print(f"RESULT max_abs_resid_published_rounded_pv={pub_worst[0]:.3e} currency")
    print(f"RESULT thread_factor={pc / max(tc, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
    except Exception:
        sw = "na"
    print(f"RESULT swapins={sw}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
