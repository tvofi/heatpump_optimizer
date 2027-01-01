#!/usr/bin/env python3
"""D0-s1-73: `_space_only_starts` and `_dhw_space_starts` emit un-clipped seeds scored before clipping in `ranked_starts`.

Metric: count of candidate starts outside pinned bounds and start-score distortion (raw minus clipped objective) passed to `ranked_starts`, plus rank inversions under `work_budget`.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/f3_unclipped_pin_start_ranking.py
Expected value: max_score_distortion_abs > 10000 SEK-eq, rank_inversions >= 2 (null control without pins = 0, perturbed clip-before-rank = 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.12, pinned 1 BLAS thread.
Key: candidate vectors handed into `_multi_start_minimize` / `ranked_starts` relative to `bounds` and the resulting objective rank order.
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import resource
import sys
import time
from dataclasses import replace
from datetime import datetime
from unittest import mock

import numpy as np

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from profiles import house, prices, solve_inputs, weather  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402


def _build(dhw: bool, profile: str, space_pins=None, dhw_pins=None, power_caps_extra=None, off_steps=None, work_budget=None):
    cfg = house(two_zone=True, dhw=dhw, mixing_valve_mode="none")
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    opt = HeatPumpOptimizer(
        ThermalModel(params),
        OptimizationConfig(
            horizon_hours=24, time_step_minutes=15,
            target_temp=21.0, min_temp=17.0, max_temp=23.0,
        ),
    )
    start = datetime(2026, 1, 15)
    pr = prices(profile, start)
    ot, wi, ra, so = weather("winter_cold", start)
    st = ThermalState(
        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=40.0,
    )
    inp = solve_inputs(
        initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi,
        precipitation=ra, solar_radiation=so, start_time=start,
        space_pins=space_pins, dhw_pins=dhw_pins,
        power_caps_extra=power_caps_extra, off_steps=off_steps,
    )
    if work_budget is not None:
        inp = replace(inp, limits=replace(inp.limits, work_budget=work_budget))
    return opt, inp


def _probe_case(label: str, dhw: bool, profile: str, clip_perturbation: bool = False, **kw):
    opt, inp = _build(dhw, profile, **kw)
    stats = {"unclipped": 0, "total_cands": 0, "max_abs_distort": 0.0, "rank_inversion": 0, "top1_changed": 0, "guess_rank_raw": -1, "guess_rank_clip": -1}
    orig_ms = opt_mod._multi_start_minimize

    def spy_ms(obj, cands, bounds, args=(), maxiter=300, batch_objective=None, move_starts=None, free_batch=None):
        lo = np.array([b[0] for b in bounds], dtype=float)
        hi = np.array([b[1] for b in bounds], dtype=float)
        used_cands = [np.clip(np.asarray(c, dtype=float), lo, hi) for c in cands] if clip_perturbation else list(cands)
        unclip = sum(1 for c in used_cands if np.any(np.asarray(c) < lo - 1e-9) or np.any(np.asarray(c) > hi + 1e-9))
        s_raw = [float(obj(np.asarray(c, dtype=float), *args)) for c in used_cands]
        s_clip = [float(obj(np.clip(np.asarray(c, dtype=float), lo, hi), *args)) for c in used_cands]
        if len(stats) and unclip >= 0:
            stats["unclipped"] += unclip
            stats["total_cands"] += len(used_cands)
            distort = max(abs(a - b) for a, b in zip(s_raw, s_clip)) if s_raw else 0.0
            stats["max_abs_distort"] = max(stats["max_abs_distort"], distort)
            ord_raw = np.argsort(s_raw, kind="stable").tolist()
            ord_clip = np.argsort(s_clip, kind="stable").tolist()
            if ord_raw != ord_clip:
                stats["rank_inversion"] += 1
            if ord_raw and ord_raw[0] != ord_clip[0]:
                stats["top1_changed"] += 1
            if stats["guess_rank_raw"] == -1 and 0 in ord_raw:
                stats["guess_rank_raw"] = ord_raw.index(0)
                stats["guess_rank_clip"] = ord_clip.index(0)
        return orig_ms(
            obj, used_cands, bounds, args=args, maxiter=maxiter, batch_objective=batch_objective,
            **({"move_starts": move_starts} if move_starts is not None else {}),
            **({"free_batch": free_batch} if free_batch is not None else {}),
        )

    with mock.patch.object(opt_mod, "_multi_start_minimize", spy_ms):
        res = opt.optimize(inputs=inp)
    print(
        f"CASE {label:32s} clip={int(clip_perturbation)} unclip={stats['unclipped']}/{stats['total_cands']} "
        f"max_distort={stats['max_abs_distort']:.3f} inv={stats['rank_inversion']} top1={stats['top1_changed']} "
        f"guess_rank={stats['guess_rank_raw']}->{stats['guess_rank_clip']} obj={res.objective_value:.4f} dropped={res.work_dropped}"
    )
    return stats, float(res.objective_value)


def main() -> None:
    t0_proc = time.process_time()
    t0_thread = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)

    n = 96
    pins_off = np.full(n, np.nan)
    pins_off[0:24] = 0.0
    pins_off[28:40] = 0.0
    pins_on = np.full(n, np.nan)
    pins_on[20:28] = 1.0
    caps_ex = np.full(n, 6.0)
    caps_ex[16:28] = 1.5
    off_m = np.zeros(n, dtype=bool)
    off_m[0:16] = True

    cases = [
        ("space_only_pins_off_winter", False, "winter_typical", dict(space_pins=pins_off, work_budget=25000.0)),
        ("dhw_pins_off_winter", True, "winter_typical", dict(dhw_pins=None, space_pins=pins_off, work_budget=25000.0)),
        ("dhw_pins_on_winter", True, "winter_typical", dict(space_pins=pins_on, work_budget=25000.0)),
        ("dhw_caps_extra_winter", True, "winter_typical", dict(power_caps_extra=caps_ex, work_budget=25000.0)),
        ("dhw_off_steps_winter", True, "winter_typical", dict(off_steps=off_m, work_budget=25000.0)),
        ("dhw_pins_off_flat", True, "flat", dict(space_pins=pins_off, work_budget=25000.0)),
        ("space_only_pins_off_flat", False, "flat", dict(space_pins=pins_off, work_budget=25000.0)),
    ]

    total_unclip = 0
    total_inv = 0
    total_top1 = 0
    max_distort = 0.0
    obj_deltas: list[float] = []
    perturb_unclip = 0
    perturb_inv = 0

    for label, dhw, prof, kw in cases:
        s_base, obj_base = _probe_case(label, dhw, prof, clip_perturbation=False, **kw)
        s_pert, obj_pert = _probe_case(label, dhw, prof, clip_perturbation=True, **kw)
        total_unclip += s_base["unclipped"]
        total_inv += s_base["rank_inversion"]
        total_top1 += s_base["top1_changed"]
        max_distort = max(max_distort, s_base["max_abs_distort"])
        obj_deltas.append(obj_base - obj_pert)
        perturb_unclip += s_pert["unclipped"]
        perturb_inv += s_pert["rank_inversion"]

    # Null control: no pins / no caps / no off_steps
    s_null_so, _ = _probe_case("null_no_pins_space_only", False, "winter_typical", clip_perturbation=False)
    s_null_dhw, _ = _probe_case("null_no_pins_dhw", True, "winter_typical", clip_perturbation=False)

    dt_proc = max(time.process_time() - t0_proc, 1e-9)
    dt_thread = max(time.thread_time() - t0_thread, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]

    print(f"RESULT unclipped_candidates_baseline={total_unclip} count")
    print(f"RESULT unclipped_candidates_perturbed={perturb_unclip} count")
    print(f"RESULT rank_inversions_baseline={total_inv} count")
    print(f"RESULT rank_inversions_perturbed={perturb_inv} count")
    print(f"RESULT top1_changed_baseline={total_top1} count")
    print(f"RESULT max_score_distortion_abs={max_distort:.6f} SEK")
    print(f"RESULT max_budgeted_obj_gain={max(obj_deltas):.6f} SEK")
    print(f"RESULT null_no_pins_unclipped={s_null_so['unclipped'] + s_null_dhw['unclipped']} count")
    print(f"RESULT null_no_pins_distort={max(s_null_so['max_abs_distort'], s_null_dhw['max_abs_distort']):.6f} SEK")
    print(f"RESULT thread_factor={dt_proc / dt_thread:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={ru1.ru_majflt - ru0.ru_majflt} count")


if __name__ == "__main__":
    main()
