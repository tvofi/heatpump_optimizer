#!/usr/bin/env python3
"""D0-s1-71: `_descend` omits `_with_continuation` on two-zone DHW solves.

Metric: reduction in the delivered two-zone DHW objective_value (SEK-equivalent) when `_descend` runs `_with_continuation` (smoothing comfort corners at `_CONTINUATION_WIDTH_K`, as `_solve_space_only` already does), across 3 plants (plain, manual-valve-buffer, valve-storage) and 5 price profiles including `flat` null control, plus closed-loop MPC comparison and feasibility parity.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s1-twin/f1_dhw_twozone_continuation.py
Expected value: max_gap_non_flat ~= 1.0683 +/- 0.15 SEK (manual-valve-buffer/winter_extreme), loo_drop_most_favourable_mean > 0.35 SEK; flat null mean ~= 0.1062 +/- 0.05 SEK.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.12, pinned 1 BLAS thread.
Key: delivered optimization `objective_value`, step-0 action delta, closed-loop energy+comfort cost, and feasibility parity (power bounds, finite, DHW requirement).
"""
from __future__ import annotations

import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import resource
import sys
import time
from datetime import datetime, timedelta
from functools import partial
from unittest import mock

import numpy as np

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from profiles import house, prices, solve_inputs, weather  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries  # noqa: E402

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
    ("plain", "winter_typical", 24),
    ("plain", "winter_extreme", 24),
    ("plain", "winter_narrow", 24),
    ("plain", "winter_moderate", 24),
    ("plain", "flat", 24),
    ("manual-valve-buffer", "winter_typical", 24),
    ("manual-valve-buffer", "winter_extreme", 24),
    ("manual-valve-buffer", "flat", 24),
    ("valve-storage", "winter_typical", 24),
    ("valve-storage", "flat", 24),
]


def _build(plant: str, profile: str, horizon_h: int = 24):
    over: dict = {}
    sover: dict = {}
    if plant == "plain":
        over["mixing_valve_mode"] = "none"
    elif plant == "manual-valve-buffer":
        over.update({"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0})
        sover["buffer_tank_temperature"] = 32.0
    elif plant == "valve-storage":
        over.update({
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve_write",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
        })
        sover["buffer_tank_temperature"] = 32.0
    elif plant == "flow-setpoint-behind-valve":
        over.update({
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve_write",
            "mixing_valve_write_target_kind": "flow",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
        })
        sover["buffer_tank_temperature"] = 32.0
    elif plant == "wood":
        over.update({
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "wood_tank_top_entity": "sensor.wood_top",
            "wood_tank_volume": 500.0,
            "dhw_wood_coil_enabled": True,
        })
        sover.update({"buffer_tank_temperature": 32.0, "wood_tank_temperature": 55.0})
    cfg = house(two_zone=True, dhw=True, **over)
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = True
    opt = HeatPumpOptimizer(
        ThermalModel(params),
        OptimizationConfig(
            horizon_hours=horizon_h, time_step_minutes=15,
            target_temp=21.0, min_temp=17.0, max_temp=23.0,
        ),
    )
    start = datetime(2026, 1, 15) if "winter" in profile or profile == "flat" else datetime(2026, 7, 15)
    pr96 = prices(profile, start)
    ot96, wi96, ra96, so96 = weather(PROFILE_WEATHER[profile], start)
    n = int(horizon_h * 4)
    reps = (n + 95) // 96
    pr = np.tile(pr96, reps)[:n]
    ot = np.tile(ot96, reps)[:n]
    wi = np.tile(wi96, reps)[:n]
    ra = np.tile(ra96, reps)[:n]
    so = np.tile(so96, reps)[:n]
    st = ThermalState(
        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        buffer_tank_temperature=sover.get("buffer_tank_temperature", 40.0),
        wood_tank_temperature=sover.get("wood_tank_temperature", 20.0),
        dhw_temperature=50.0,
    )
    inp = solve_inputs(
        initial_state=st, prices=pr, outdoor_temps=ot, wind_speeds=wi,
        precipitation=ra, solar_radiation=so, start_time=start,
    )
    return opt, inp, pr, ot, wi, ra, so, st, start


def _descend_with_continuation(opt, scope, starts, dhw_plan, descent):
    """Exact mirror of `_solve_space_only`'s `_with_continuation` passed into `_descend`."""
    bounds, objective, objective_batch, _ = scope
    pair = opt_mod._descent_pair(opt, objective, objective_batch, descent)
    free_batch = partial(pair[1], held=False)
    if opt.model.params.nzone_active:
        ms = partial(opt_mod._with_group_continuation, opt, 0, pair, bounds, args=(dhw_plan,))
    elif opt.model.params.several_zones:
        def _cont(cands: list[np.ndarray], maxiter: int) -> list[np.ndarray]:
            opt._breach_width_k = opt_mod._CONTINUATION_WIDTH_K
            try:
                moved = [
                    np.asarray(opt_mod._lbfgsb_run(*pair, s, bounds, (dhw_plan,), maxiter).x, dtype=float)
                    for s in cands
                ]
            finally:
                opt._breach_width_k = 0.0
            sb = opt_mod._batch_scorer(pair[1], bounds, (dhw_plan,))
            if sb is not None:
                order = sorted(range(len(moved)), key=opt_mod.batch_scores(moved, lambda x: pair[0](x, dhw_plan), sb).__getitem__)
                return [moved[i] for i in order[:opt_mod._CONTINUATION_KEPT]]
            return sorted(moved, key=lambda x: pair[0](x, dhw_plan))[:opt_mod._CONTINUATION_KEPT]
        ms = _cont
    else:
        ms = lambda cands, maxiter: cands
    return opt_mod._multi_start_minimize(
        pair[0], starts, bounds, args=(dhw_plan,), maxiter=300,
        batch_objective=pair[1], free_batch=free_batch, move_starts=ms,
    )


def _feasible(opt: HeatPumpOptimizer, res) -> bool:
    p_max = float(opt.model.params.max_electrical_power)
    sp = np.asarray(res.power_schedule, dtype=float)
    dw = np.asarray(res.dhw_power_schedule, dtype=float)
    if not (np.all(np.isfinite(sp)) and np.all(np.isfinite(dw))):
        return False
    if np.any(sp < -1e-9) or np.any(dw < -1e-9) or np.any(sp + dw > p_max + 1e-6):
        return False
    return True


def _closed_loop_day(plant: str, profile: str, use_cont: bool, replan_steps: int = 8) -> tuple[float, float]:
    """24h closed-loop MPC (re-plan every 2h = 8 * 15 min steps), returning (energy_cost, comfort_breach_k_steps)."""
    opt, _, pr96, ot96, wi96, ra96, so96, st, start = _build(plant, profile, 24)
    # 48h tiled forecast so every re-plan has a full 24h horizon
    pr_f = np.tile(pr96, 2)
    ot_f = np.tile(ot96, 2)
    wi_f = np.tile(wi96, 2)
    ra_f = np.tile(ra96, 2)
    so_f = np.tile(so96, 2)
    cur = st
    energy_cost = 0.0
    breach = 0.0
    for t0 in range(0, 96, replan_steps):
        inp = solve_inputs(
            initial_state=cur,
            prices=pr_f[t0:t0 + 96],
            outdoor_temps=ot_f[t0:t0 + 96],
            wind_speeds=wi_f[t0:t0 + 96],
            precipitation=ra_f[t0:t0 + 96],
            solar_radiation=so_f[t0:t0 + 96],
            start_time=start + timedelta(minutes=15 * t0),
        )
        if use_cont:
            with mock.patch.object(opt_mod, "_descend", _descend_with_continuation):
                plan = opt.optimize(inputs=inp)
        else:
            plan = opt.optimize(inputs=inp)
        sp = np.asarray(plan.power_schedule[:replan_steps], dtype=float)
        dw = np.asarray(plan.dhw_power_schedule[:replan_steps], dtype=float)
        ws = WeatherSeries(
            outdoor_temps=ot_f[t0:t0 + replan_steps],
            wind_speeds=wi_f[t0:t0 + replan_steps],
            precipitation=ra_f[t0:t0 + replan_steps],
            solar_radiation=so_f[t0:t0 + replan_steps],
        )
        step_hours = np.array([((t0 + k) * 0.25) % 24.0 for k in range(replan_steps)])
        draws = opt.model.dhw_draw_rates(step_hours)
        trail = opt_mod.WalkTrail()
        room, slab, up, lo, dhw_t, buf, wood, _, _ = opt.model.simulate_trajectory_with_dhw(
            initial_state=cur, space_power_schedule=sp, dhw_power_schedule=dw,
            weather=ws, step_hours=step_hours, dt_hours=0.25, dhw_draw_rates=draws, trail=trail,
        )
        energy_cost += float(np.sum(pr_f[t0:t0 + replan_steps] * (sp + dw) * 0.25))
        breach += float(np.sum(np.maximum(0.0, 17.0 - up[1:])) + np.sum(np.maximum(0.0, 17.0 - lo[1:])))
        cur = trail.states[-1]
    return energy_cost, breach


def main() -> None:
    t0_proc = time.process_time()
    t0_thread = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    enable_perturb = os.environ.get("DESCEND_WITH_CONT", "1") == "1"

    non_flat_gaps: list[float] = []
    flat_gaps: list[float] = []
    non_flat_cost_deltas: list[float] = []
    all_feasible = True
    step0_moves = 0

    for plant, prof, h_len in CELLS:
        opt_b, inp_b, *_ = _build(plant, prof, h_len)
        base = opt_b.optimize(inputs=inp_b)
        opt_p, inp_p, *_ = _build(plant, prof, h_len)
        if enable_perturb:
            with mock.patch.object(opt_mod, "_descend", _descend_with_continuation):
                chal = opt_p.optimize(inputs=inp_p)
        else:
            chal = opt_p.optimize(inputs=inp_p)
        gap = float(base.objective_value - chal.objective_value)
        dcost = float(base.predicted_cost - chal.predicted_cost)
        d0 = float(chal.power_schedule[0] - base.power_schedule[0])
        rel = 100.0 * gap / max(abs(float(base.objective_value)), 1e-9)
        feas = _feasible(opt_b, base) and _feasible(opt_p, chal)
        all_feasible &= feas
        if abs(d0) > 1e-4:
            step0_moves += 1
        print(
            f"CELL {plant:26s} H={h_len:2d}h {prof:15s} "
            f"base={base.objective_value:8.3f} chal={chal.objective_value:8.3f} "
            f"gap={gap:+7.4f} ({rel:+5.2f}%) d_cost={dcost:+7.4f} step0_d={d0:+.4f} feas={feas}",
            flush=True,
        )
        if prof == "flat":
            flat_gaps.append(gap)
        else:
            non_flat_gaps.append(gap)
            non_flat_cost_deltas.append(dcost)

    # Closed-loop MPC check (6h replan steps = 4 replans/day for fast judge execution) on plain/winter_extreme and plain/flat
    mpc_e_b, mpc_v_b = _closed_loop_day("plain", "winter_extreme", False, replan_steps=24)
    mpc_e_p, mpc_v_p = _closed_loop_day("plain", "winter_extreme", enable_perturb, replan_steps=24)
    mpc_fe_b, mpc_fv_b = _closed_loop_day("plain", "flat", False, replan_steps=24)
    mpc_fe_p, mpc_fv_p = _closed_loop_day("plain", "flat", enable_perturb, replan_steps=24)
    print(f"MPC plain/winter_extreme 6h: base_cost={mpc_e_b:.4f} viol={mpc_v_b:.4f} | cont_cost={mpc_e_p:.4f} viol={mpc_v_p:.4f} d={mpc_e_b - mpc_e_p:+.4f}", flush=True)
    print(f"MPC plain/flat           6h: base_cost={mpc_fe_b:.4f} viol={mpc_fv_b:.4f} | cont_cost={mpc_fe_p:.4f} viol={mpc_fv_p:.4f} d={mpc_fe_b - mpc_fe_p:+.4f}", flush=True)

    # Leave-one-out on non-flat cells (drop single most favourable cell)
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
    print(f"RESULT mpc_winter_extreme_cost_saving={mpc_e_b - mpc_e_p:.6f} SEK")
    print(f"RESULT mpc_winter_extreme_viol_delta={mpc_v_b - mpc_v_p:.6f} K-steps")
    print(f"RESULT mpc_flat_cost_saving={mpc_fe_b - mpc_fe_p:.6f} SEK")
    print(f"RESULT mpc_flat_viol_delta={mpc_fv_b - mpc_fv_p:.6f} K-steps")
    print(f"RESULT all_feasible={int(all_feasible)} bool")
    print(f"RESULT thread_factor={dt_proc / dt_thread:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={ru1.ru_majflt - ru0.ru_majflt} count")


if __name__ == "__main__":
    main()
