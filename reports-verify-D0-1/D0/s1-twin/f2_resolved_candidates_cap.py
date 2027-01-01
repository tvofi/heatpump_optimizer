#!/usr/bin/env python3
"""D0-s1-72: `_RESOLVED_CANDIDATES = 2` in `_best_runs` drops cheaper committed run masks.

Metric: objective reduction (SEK-equivalent) when `_best_runs` re-solves every distinct candidate mask instead of only the top 2 by un-re-solved score, paired with `flat` null control and leave-one-out across cells.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/f2_resolved_candidates_cap.py
Expected value: max_gap_non_flat ~= 1.9560 +/- 0.15 SEK, drop_most_favourable_mean > 0.45 SEK (flat null ~= 0.1748 +/- 0.05 SEK).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.12, pinned 1 BLAS thread.
Key: delivered optimization objective_value and feasibility parity (realizable {0} U [p_min, p_max], power bounds, finite).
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
    "summer_typical": "summer_warm",
    "summer_negative": "summer_warm",
    "shoulder": "shoulder",
    "flat": "winter_cold",
}

CELLS = [
    ("manual-valve-buffer", True, False, "winter_typical", 0.5),
    ("manual-valve-buffer", True, False, "winter_typical", 1.5),
    ("plain", True, False, "winter_narrow", 1.5),
    ("plain", True, False, "winter_narrow", 0.5),
    ("plain", True, True, "winter_narrow", 1.5),
    ("plain", True, False, "winter_typical", 1.5),
    ("plain", True, False, "winter_moderate", 1.5),
    ("plain", True, False, "flat", 0.5),
    ("plain", True, False, "flat", 1.5),
    ("manual-valve-buffer", True, False, "flat", 0.5),
]


def _build(plant: str, two_zone: bool, dhw: bool, profile: str, cycling_cost: float):
    over: dict = {}
    buf_init = 40.0
    if plant == "plain":
        over["mixing_valve_mode"] = "none"
    elif plant == "manual-valve-buffer":
        over.update({"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0})
        buf_init = 32.0
    cfg = house(two_zone=two_zone, dhw=dhw, **over)
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    opt = HeatPumpOptimizer(
        ThermalModel(params),
        OptimizationConfig(
            horizon_hours=24, time_step_minutes=15,
            target_temp=21.0, min_temp=17.0, max_temp=23.0,
            clamp_planned_levels=True, cycling_cost=cycling_cost,
        ),
    )
    start = datetime(2026, 1, 15) if "winter" in profile or profile == "flat" else datetime(2026, 7, 15)
    pr = prices(profile, start)
    ot, wi, ra, so = weather(PROFILE_WEATHER[profile], start)
    st = ThermalState(
        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=buf_init,
    )
    inp = solve_inputs(
        initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi,
        precipitation=ra, solar_radiation=so, start_time=start,
    )
    return opt, inp


def _feasible(opt: HeatPumpOptimizer, res) -> bool:
    p_max = float(opt.model.params.max_electrical_power)
    p_min = float(opt.model.params.min_electrical_power)
    sp = np.asarray(res.power_schedule, dtype=float)
    dw = np.asarray(res.dhw_power_schedule, dtype=float) if res.dhw_power_schedule else np.zeros_like(sp)
    tot = sp + dw
    if not np.all(np.isfinite(tot)):
        return False
    if np.any(sp < -1e-9) or np.any(dw < -1e-9) or np.any(tot > p_max + 1e-6):
        return False
    return bool(np.all((tot <= 1e-9) | (tot >= p_min - 1e-6)))


def main() -> None:
    t0_proc = time.process_time()
    t0_thread = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    perturb_cap = int(os.environ.get("RESOLVED_CAP_PERTURB", "99"))

    non_flat_gaps: list[float] = []
    flat_gaps: list[float] = []
    all_feasible = True
    step0_moves = 0
    candidate_counts: list[int] = []

    orig_best_runs = opt_mod._best_runs

    def spy_best_runs(*a, **kw):
        return orig_best_runs(*a, **kw)

    orig_resolved = opt_mod._resolved_runs

    def spy_resolved(opt, dhw, maxiter, scoped):
        candidate_counts.append(len(scoped))
        return orig_resolved(opt, dhw, maxiter, scoped)

    for plant, tz, dhw, prof, cyc in CELLS:
        opt_b, inp_b = _build(plant, tz, dhw, prof, cyc)
        with mock.patch.object(opt_mod, "_best_runs", spy_best_runs), \
             mock.patch.object(opt_mod, "_resolved_runs", spy_resolved):
            base = opt_b.optimize(inputs=inp_b)
        opt_p, inp_p = _build(plant, tz, dhw, prof, cyc)
        with mock.patch.object(opt_mod, "_RESOLVED_CANDIDATES", perturb_cap):
            chal = opt_p.optimize(inputs=inp_p)
        gap = float(base.objective_value - chal.objective_value)
        rel = 100.0 * gap / max(abs(float(base.objective_value)), 1e-9)
        d0 = float(chal.power_schedule[0] - base.power_schedule[0])
        feas = _feasible(opt_b, base) and _feasible(opt_p, chal)
        all_feasible &= feas
        if abs(d0) > 1e-4:
            step0_moves += 1
        print(
            f"CELL {plant:20s} dhw={str(dhw):5s} cyc={cyc} {prof:15s} "
            f"base={base.objective_value:8.4f} chal={chal.objective_value:8.4f} "
            f"gap={gap:+7.4f} ({rel:+5.2f}%) pred_d={base.predicted_cost - chal.predicted_cost:+7.4f} "
            f"step0_d={d0:+.4f} feas={feas}",
            flush=True,
        )
        if prof == "flat":
            flat_gaps.append(gap)
        else:
            non_flat_gaps.append(gap)

    # Leave-one-out on non-flat cells
    mean_nf = float(np.mean(non_flat_gaps))
    max_nf = float(np.max(non_flat_gaps))
    min_nf = float(np.min(non_flat_gaps))
    dropped = list(non_flat_gaps)
    dropped.remove(max_nf)
    loo_mean = float(np.mean(dropped))
    mean_flat = float(np.mean(flat_gaps))
    max_flat = float(np.max(flat_gaps))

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
    print(f"RESULT all_feasible={int(all_feasible)} bool")
    print(f"RESULT baseline_resolved_cap={opt_mod._RESOLVED_CANDIDATES} count")
    print(f"RESULT perturb_resolved_cap={perturb_cap} count")
    print(f"RESULT max_resolved_tried_baseline={max(candidate_counts) if candidate_counts else 0} count")
    print(f"RESULT thread_factor={dt_proc / dt_thread:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={ru1.ru_majflt - ru0.ru_majflt} count")


if __name__ == "__main__":
    main()
