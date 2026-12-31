"""D2 M3 predicted-cost-sum, operating-point sweep: every tests/golden.py SCENARIOS entry re-solved
with a learned run approach (SolveInputs.approach, which the coordinator fills from
draw_range.solve_approach in production), comparing predicted_cost with the energy the plan's own
model says the grid draws.

Metric (one line): per scenario,
  E_ship = sum_k money_price[k] * (power_schedule[k] + dhw[k]) * dt                (published levels)
  E_recv = sum_k money_price[k] * (runs.received(power_schedule, dhw, approach)[k] + dhw[k]) * dt
           (the draw the objective's energy term and the trajectory simulation use, _shipped_and_received)
  resid_ship = predicted_cost - E_ship, resid_recv = predicted_cost - E_recv  (PV scenarios use the
  piecewise price on optimizer._pv_surplus for both).
Count key: path in {space_only, dhw} x which of resid_ship / resid_recv is zero (|.| <= 1e-9).
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (the finding): on the DHW path
resid_recv == 0 and resid_ship > 0; on the space-only path resid_ship == 0 and resid_recv < 0, i.e. the
two solve paths book predicted_cost on different power arrays (received vs shipped).
--no-approach: the null arm (approach None) -> both residuals 0 on every scenario.
--perturb: mock.patch.object(optimizer, '_shipped_and_received') so the received draw equals the shipped
  level (approach ignored) -> the DHW-path resid_ship returns to 0 (count dhw_ship_mismatch -> 0).

Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m3cost/predicted_cost_approach.py [--only NAME] [--no-approach] [--perturb]
Instrumented symbols: custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_space_only
  (predicted_cost = paid_cost_of(optimal_power)) and dhw_planner.DhwPlanner._baseline_dhw_economics
  (predicted_cost = energy_cost_of(heat_space + optimal_dhw)), runs.received.
Approach used: entry levels (1, 1, 1) x p_max and ramp levels (0.3, 0.2, 0.1) x p_max per 5-minute bin, age_h=0.0 (no live run).
Machine: the seat sandbox (linux).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
import argparse
import dataclasses
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402

import golden  # noqa: E402
from heatpump_optimizer import optimizer as optmod  # noqa: E402
from heatpump_optimizer import runs  # noqa: E402

TOL = 1e-9


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--no-approach", action="store_true")
    ap.add_argument("--perturb", action="store_true")
    a = ap.parse_args()
    names = [a.only] if a.only else list(golden.SCENARIOS)

    cap = {}
    real_opt = optmod.HeatPumpOptimizer.optimize
    real_sr = optmod._shipped_and_received

    def spy(self, *, inputs):
        pmax = float(self.model.params.max_electrical_power)
        appr = None if a.no_approach else runs.Approach(
            np.array([pmax, pmax, pmax]), np.array([0.3 * pmax, 0.2 * pmax, 0.1 * pmax]), 0.0, 5.0 / 60.0)
        inputs = dataclasses.replace(inputs, approach=appr)
        res = real_opt(self, inputs=inputs)
        cap.update(res=res, opt=self, appr=appr)
        return res

    def sr_flat(opt, space, dhw, avail, descent=None):
        saved = opt._approach
        opt._approach = None
        try:
            return real_sr(opt, space, dhw, avail, descent)
        finally:
            opt._approach = saved

    patches = [mock.patch.object(optmod.HeatPumpOptimizer, "optimize", spy)]
    if a.perturb:
        patches.append(mock.patch.object(optmod, "_shipped_and_received", sr_flat))
    for p in patches:
        p.start()
    t0p, t0t = time.process_time(), time.thread_time()
    counts = {"dhw_ship_mismatch": 0, "dhw_recv_mismatch": 0, "space_ship_mismatch": 0,
              "space_recv_mismatch": 0, "dhw_cells": 0, "space_cells": 0}
    gaps = []
    try:
        for name in names:
            golden.capture(name, golden.SCENARIOS[name])
            res, opt, appr = cap["res"], cap["opt"], cap["appr"]
            dt = float(opt.config.dt_hours)
            price = np.asarray(res.prices, float)
            n = len(price)
            sp = np.asarray(res.power_schedule, float)
            has_dhw = bool(res.dhw_power_schedule)
            dh = np.asarray(res.dhw_power_schedule, float) if has_dhw else np.zeros(n)
            pmax = float(opt.model.params.max_electrical_power)
            recv = runs.received(sp, dh, appr, dt=dt, p_max=pmax)
            recv = np.asarray(recv, float)
            surplus = opt._pv_surplus
            pv_on = surplus is not None and np.any(surplus > 1e-6)

            def price_of(tot):
                c = float(np.sum(price * tot) * dt)
                if pv_on:
                    s = np.asarray(surplus, float)[:n]
                    c -= float(np.sum((price - float(opt.config.pv_export_price)) * np.minimum(tot, s)) * dt)
                return c

            e_ship, e_recv = price_of(sp + dh), price_of(recv + dh)
            pc = float(res.predicted_cost)
            rs, rr = pc - e_ship, pc - e_recv
            path = "dhw" if has_dhw else "space"
            counts[f"{path}_cells"] += 1
            bs = abs(rs) > TOL * max(1.0, abs(pc))
            br = abs(rr) > TOL * max(1.0, abs(pc))
            counts[f"{path}_ship_mismatch"] += bs
            counts[f"{path}_recv_mismatch"] += br
            gap = e_recv - e_ship
            gaps.append((name, path, gap, gap / max(abs(e_ship), 1e-9)))
            print(f"CELL {name}: path={path} predicted={pc:.10g} E_ship={e_ship:.10g} E_recv={e_recv:.10g} "
                  f"resid_ship={rs:.3e} resid_recv={rr:.3e} recv_minus_ship={gap:.4f} "
                  f"({100 * gap / max(abs(e_ship), 1e-9):.2f}%) entry_kwh_extra={float(np.sum(recv - sp) * dt):.4f}")
    finally:
        for p in patches:
            p.stop()
    pcpu, tcpu = time.process_time() - t0p, time.thread_time() - t0t
    for k, v in counts.items():
        print(f"RESULT {k}={v}")
    # leave-one-out over the share of booked energy cost the two arrays disagree by (per path)
    for path in ("dhw", "space"):
        rel = [g[3] for g in gaps if g[1] == path]
        if rel:
            rel_s = sorted(rel)
            print(f"RESULT {path}_recv_minus_ship_rel_mean={100 * np.mean(rel):.3f} % over {len(rel)} cells")
            print(f"RESULT {path}_recv_minus_ship_rel_range={100 * rel_s[0]:.3f}..{100 * rel_s[-1]:.3f} %")
            if len(rel) >= 5:
                print(f"RESULT {path}_recv_minus_ship_rel_mean_drop_max={100 * np.mean(rel_s[:-1]):.3f} %")
    print(f"RESULT thread_factor={pcpu / max(tcpu, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
    except Exception:
        sw = "na"
    print(f"RESULT swapins={sw}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
