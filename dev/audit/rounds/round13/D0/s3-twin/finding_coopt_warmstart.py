#!/usr/bin/env python3
"""Standalone harness for D0-s3-73: DHW<->space re-solves pass warm_start=space, dropping _dhw_space_starts.

Metric: gap_ms = shipped_total_obj - multistart_rescore_obj (objective units; exact same DHW schedule,
        requirement, availability, and objective, replacing warm_start=space with warm_start=None in
        _solve_space called from _co_optimize / _self_priced_rounds / _avoid_priced_switches).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/finding_coopt_warmstart.py
Expected: Positive gap_ms on wood/valve-storage/plain DHW cells (e.g. winter_extreme/winter_cold/tz=1/wood);
          compared directly against the flat-price null control.
          Perturbation: --perturb-multistart forces warm_start=None inside _solve_space and moves gap_ms -> 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, 4 vCPU, 15 GiB RAM (shared box; timings provisional).
Instrumented symbol: heatpump_optimizer.optimizer:HeatPumpOptimizer._solve_space
"""
from __future__ import annotations

import os
import sys

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import argparse
from unittest import mock

import d0_s3_common as C

C.setup_paths()

import numpy as np  # noqa: E402

from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.dhw_planner import hot_water_breach_cost  # noqa: E402
from heatpump_optimizer.thermal_model import WeatherSeries  # noqa: E402
from profiles import DT, solve_inputs  # noqa: E402


def eval_cell(profile: str, weather_p: str, plant: str, tz: bool, perturb_ms: bool) -> dict:
    ctx = C.build_grid_cell(profile, weather_p, tz, True, plant, 24)
    opt = ctx["opt"]
    n = ctx["n_h"]
    pr = ctx["prices"][:n]
    ot = ctx["outdoor_temps"][:n]
    wi = ctx["wind_speeds"][:n]
    ra = ctx["precipitation"][:n]
    so = ctx["solar_radiation"][:n]
    inp = solve_inputs(
        initial_state=ctx["state"], prices=pr, outdoor_temps=ot,
        wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=ctx["start"],
    )

    cap = {"n_warm": 0}
    orig_ss = opt_mod.HeatPumpOptimizer._solve_space
    orig_dhw = opt_mod._dhw_build

    def hk_dhw(planner, h, p_max, **kw):
        cap["h"] = h
        cap["p_max"] = p_max
        res_d = orig_dhw(planner, h, p_max, **kw)
        cap["draws"] = res_d[0].draw_rates
        return res_d

    def hk_ss(self, dhw_plan, warm_start, h, p_max, init_base, ref_p, obj, obj_b, arm="both"):
        cap["obj"] = obj
        cap["obj_b"] = obj_b
        cap["init_base"] = init_base
        cap["ref_p"] = ref_p
        cap["h"] = h
        cap["p_max"] = p_max
        if warm_start is not None:
            cap["n_warm"] += 1
        use_ws = None if perturb_ms else warm_start
        return orig_ss(self, dhw_plan, use_ws, h, p_max, init_base, ref_p, obj, obj_b, arm=arm)

    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_solve_space", hk_ss), \
         mock.patch.object(opt_mod, "_dhw_build", hk_dhw):
        res = opt.optimize(inputs=inp)

    sp = np.asarray(res.power_schedule, float)
    dhw = np.asarray(res.dhw_power_schedule or np.zeros(n), float)
    h = cap["h"]
    obj = cap["obj"]
    obj_b = cap["obj_b"]
    kept_req = opt._dhw_requirement
    kept_avail = opt._space_avail
    draws = cap.get("draws")

    def score(s_arr, d_arr, avail):
        sc = float(obj(s_arr, d_arr, avail))
        tank = opt.model.simulate_trajectory_with_dhw(
            initial_state=h.initial_state, space_power_schedule=s_arr, dhw_power_schedule=d_arr,
            dt_hours=h.dt, weather=WeatherSeries.from_horizon(h), step_hours=h.step_hours,
            dhw_draw_rates=draws, valve_targets=h.valve_targets,
        )[4]
        br = hot_water_breach_cost(kept_req, tank, h.prices) * opt.config.price_weight
        return sc + br

    shipped_tot = score(sp, dhw, kept_avail)
    ms_sp, ms_st, _ = orig_ss(opt, dhw, None, h, cap["p_max"], cap["init_base"], cap["ref_p"], obj, obj_b)
    ms_tot = score(ms_sp, dhw, opt._space_avail) if not opt_mod._failed(ms_st) else shipped_tot
    opt._space_avail = kept_avail
    opt._dhw_requirement = kept_req
    gap = shipped_tot - ms_tot
    s0_diff = float(abs(ms_sp[0] - sp[0]))
    bill_ship = float(np.sum((sp + dhw) * pr * DT))
    bill_ms = float(np.sum((ms_sp + dhw) * pr * DT))
    return {
        "n_warm": cap["n_warm"],
        "shipped": shipped_tot,
        "ms": ms_tot,
        "gap": gap,
        "pct": 100.0 * gap / max(abs(shipped_tot), 1e-6),
        "s0_diff": s0_diff,
        "bill_diff": bill_ship - bill_ms,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb-multistart", action="store_true")
    args = ap.parse_args()
    _ = np.zeros(1)
    meter = C.Meter()

    cases = [
        ("winter_extreme", "winter_cold", "wood", True),
        ("winter_typical", "winter_cold", "wood", True),
        ("winter_moderate", "winter_cold", "wood", True),
        ("shoulder", "winter_cold", "wood", True),
        ("summer_negative", "winter_cold", "wood", True),
        ("summer_typical", "winter_cold", "wood", True),
        ("flat", "winter_cold", "wood", True),
        ("winter_extreme", "winter_cold", "valve-storage", True),
        ("shoulder", "winter_cold", "valve-storage", True),
    ]
    gaps = []
    nonflat_gaps = []
    flat_gap = 0.0
    for pp, wp, pl, tz in cases:
        r = eval_cell(pp, wp, pl, tz, args.perturb_multistart)
        gaps.append(r["gap"])
        if pp == "flat":
            flat_gap = r["gap"]
        else:
            nonflat_gaps.append(r["gap"])
        print(f"CASE {pp}/{wp}/tz={int(tz)}/{pl} n_warm={r['n_warm']} ship={r['shipped']:.4f} ms={r['ms']:.4f} gap={r['gap']:+.4f} ({r['pct']:+.3f}%) s0diff={r['s0_diff']:.4f} bill_diff={r['bill_diff']:+.4f}")

    gs = sorted(nonflat_gaps, reverse=True)
    loo = float(np.mean(gs[1:])) if len(gs) > 1 else 0.0
    print(f"RESULT cases={len(gaps)} count")
    print(f"RESULT max_gap_obj={max(gaps):.6f} obj")
    print(f"RESULT nonflat_min_gap_obj={min(nonflat_gaps):.6f} obj")
    print(f"RESULT nonflat_max_gap_obj={max(nonflat_gaps):.6f} obj")
    print(f"RESULT nonflat_loo_mean_gap_obj={loo:.6f} obj")
    print(f"RESULT flat_gap_obj={flat_gap:.6f} obj")
    print(f"RESULT positive_gaps={sum(1 for g in gaps if g > 0.01)} count")
    meter.report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
