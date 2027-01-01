#!/usr/bin/env python3
"""D0-s1-74: Unengaged `peak_tariff` solves optimize the unsmoothed peak hinge, leaving cheaper plans unreached.

Metric: reduction in the delivered exact `objective_value` (SEK-equivalent) when a `peak_tariff` solve with `cycling_cost=0` and `clamp_planned_levels=False` uses `DESCENT_HINGE_KW` smooth top-k continuation (as engaged solves do) and polishes from the smoothed point on the exact objective, paired with `flat` null control and leave-one-out.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/f4_peak_tariff_hinge.py
Expected value: max_gap_non_flat ~= 2.9564 +/- 0.20 SEK (dhw=False/winter_extreme), loo_drop_most_favourable_mean > 0.20 SEK; flat null mean ~= 0.0710 +/- 0.05 SEK.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.12, pinned 1 BLAS thread.
Key: exact unsmoothed `objective_value`, `projected_peak_kw`, step-0 delta, and feasibility parity.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import resource
import sys
import time
from datetime import datetime
from unittest import mock

import numpy as np

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from profiles import house, prices, solve_inputs, weather  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

PROFILE_WEATHER = {
    "winter_typical": "winter_cold",
    "winter_extreme": "winter_cold",
    "winter_narrow": "winter_cold",
    "winter_moderate": "winter_mild",
    "shoulder": "shoulder",
    "flat": "winter_cold",
}

CELLS = [
    (False, "winter_extreme"),
    (True, "winter_extreme"),
    (False, "winter_typical"),
    (True, "winter_typical"),
    (False, "winter_narrow"),
    (True, "winter_narrow"),
    (False, "winter_moderate"),
    (True, "shoulder"),
    (False, "flat"),
    (True, "flat"),
]


def _build(dhw: bool, profile: str):
    cfg = house(two_zone=True, dhw=dhw, mixing_valve_mode="none")
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    opt = HeatPumpOptimizer(
        ThermalModel(params),
        OptimizationConfig(
            horizon_hours=24, time_step_minutes=15,
            target_temp=21.0, min_temp=17.0, max_temp=23.0,
            peak_price_per_kw=25.0, peak_threshold_kw=5.0, baseline_load_kw=1.5,
        ),
    )
    start = datetime(2026, 1, 15) if "winter" in profile or profile == "flat" else datetime(2026, 7, 15)
    pr = prices(profile, start)
    ot, wi, ra, so = weather(PROFILE_WEATHER[profile], start)
    st = ThermalState(
        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=40.0, dhw_temperature=50.0,
    )
    inp = solve_inputs(
        initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi,
        precipitation=ra, solar_radiation=so, start_time=start,
    )
    return opt, inp


def _run_hinge_challenger(opt: HeatPumpOptimizer, inp, enable_perturb: bool):
    if not enable_perturb:
        return opt.optimize(inputs=inp)
    orig_ms = opt_mod._multi_start_minimize
    orig_pcs = opt_mod.peak_cost_smooth
    orig_pcb = opt_mod.peak_cost_batch

    def ms_with_hinge_warm(obj, cands, bounds, args=(), maxiter=300, batch_objective=None, move_starts=None, free_batch=None):
        res_base = orig_ms(
            obj, cands, bounds, args=args, maxiter=maxiter, batch_objective=batch_objective,
            **({"move_starts": move_starts} if move_starts is not None else {}),
            **({"free_batch": free_batch} if free_batch is not None else {}),
        )
        # First solve with DESCENT_HINGE_KW active everywhere, then polish on exact unsmoothed objective!
        with mock.patch.object(opt_mod, "peak_cost_smooth", lambda tp, bl, b, h=None: orig_pcs(tp, bl, b, opt_mod.DESCENT_HINGE_KW)), \
             mock.patch.object(opt_mod, "peak_cost_batch", lambda m, bl, b, h=None: orig_pcb(m, bl, b, opt_mod.DESCENT_HINGE_KW)):
            res_sm = orig_ms(
                obj, cands, bounds, args=args, maxiter=maxiter, batch_objective=batch_objective,
                **({"move_starts": move_starts} if move_starts is not None else {}),
                **({"free_batch": free_batch} if free_batch is not None else {}),
            )
        # Polish both res_base.x and res_sm.x on the exact unsmoothed objective and keep lower
        best_r = res_base
        best_v = float(obj(res_base.x, *args))
        lo = np.array([b[0] for b in bounds], dtype=float)
        hi = np.array([b[1] for b in bounds], dtype=float)
        for cand_x in (np.asarray(res_sm.x, dtype=float), np.asarray(res_base.x, dtype=float)):
            for eps, ftol in ((1e-4, 1e-6), (1e-3, 1e-6), (1e-4, 1e-9)):
                if batch_objective is not None and opt_mod._bounds_supported_by_batch(bounds):
                    fg = opt_mod._fused_value_and_gradient(batch_objective, bounds, eps)
                    r = opt_mod._scoped_minimize(fg, np.clip(cand_x, lo, hi), args=args, jac=True, method="L-BFGS-B", bounds=bounds, options={"maxiter": 600, "ftol": ftol, "maxfun": 40000})
                else:
                    r = opt_mod._scoped_minimize(obj, np.clip(cand_x, lo, hi), args=args, method="L-BFGS-B", bounds=bounds, options={"maxiter": 600, "ftol": ftol, "eps": eps, "maxfun": 40000})
                v = float(obj(r.x, *args))
                if v < best_v - 1e-9:
                    best_r, best_v = r, v
        best_r.fun = best_v
        return best_r

    with mock.patch.object(opt_mod, "_multi_start_minimize", ms_with_hinge_warm):
        return opt.optimize(inputs=inp)


def main() -> None:
    t0_proc = time.process_time()
    t0_thread = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    enable_perturb = os.environ.get("PEAK_HINGE_PERTURB", "1") == "1"

    non_flat_gaps: list[float] = []
    flat_gaps: list[float] = []
    step0_moves = 0
    for dhw, prof in CELLS:
        opt_b, inp_b = _build(dhw, prof)
        base = opt_b.optimize(inputs=inp_b)
        opt_p, inp_p = _build(dhw, prof)
        chal = _run_hinge_challenger(opt_p, inp_p, enable_perturb)
        gap = float(base.objective_value - chal.objective_value)
        rel = 100.0 * gap / max(abs(float(base.objective_value)), 1e-9)
        d0 = float(chal.power_schedule[0] - base.power_schedule[0])
        if abs(d0) > 1e-4:
            step0_moves += 1
        print(
            f"CELL dhw={str(dhw):5s} {prof:15s} base={base.objective_value:8.3f} (pk={base.projected_peak_kw:.3f}) "
            f"chal={chal.objective_value:8.3f} (pk={chal.projected_peak_kw:.3f}) gap={gap:+7.4f} ({rel:+5.2f}%) step0_d={d0:+.4f}",
            flush=True,
        )
        if prof == "flat":
            flat_gaps.append(gap)
        else:
            non_flat_gaps.append(gap)

    max_nf = float(np.max(non_flat_gaps))
    min_nf = float(np.min(non_flat_gaps))
    mean_nf = float(np.mean(non_flat_gaps))
    dropped = list(non_flat_gaps)
    dropped.remove(max_nf)
    loo_mean = float(np.mean(dropped))
    max_flat = float(np.max(flat_gaps))
    mean_flat = float(np.mean(flat_gaps))

    dt_proc = max(time.process_time() - t0_proc, 1e-9)
    dt_thread = max(time.thread_time() - t0_thread, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]

    print(f"RESULT max_gap_non_flat={max_nf:.6f} SEK")
    print(f"RESULT min_gap_non_flat={min_nf:.6f} SEK")
    print(f"RESULT mean_gap_non_flat={mean_nf:.6f} SEK")
    print(f"RESULT loo_drop_most_favourable_mean={loo_mean:.6f} SEK")
    print(f"RESULT max_gap_flat_null={max_flat:.6f} SEK")
    print(f"RESULT mean_gap_flat_null={mean_flat:.6f} SEK")
    print(f"RESULT non_flat_cells={len(non_flat_gaps)} count")
    print(f"RESULT flat_cells={len(flat_gaps)} count")
    print(f"RESULT step0_moves={step0_moves} count")
    print(f"RESULT thread_factor={dt_proc / dt_thread:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={ru1.ru_majflt - ru0.ru_majflt} count")


if __name__ == "__main__":
    main()
