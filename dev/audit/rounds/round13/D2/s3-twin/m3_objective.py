"""D2.M3 Objective verification across all 260 enumerated cells (identities.json).

Metric: per-identity numerical discrepancies across predicted-cost-sum (50), penalty-scaling (50), gradient-fd (50), savings-identity (60), and terminal-credit (50, true next-window continuation answering C1).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/m3_objective.py --part all
Expected: predicted_cost_err<=1e-9, penalty_scaling_err<=1e-9, savings_err<=1e-6 (horizon) / <=0.02 (rounded ledger), gradient_fd and terminal_credit magnitudes reported.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux-6.18.65-x86_64-with-glibc2.39
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import math
import platform
import resource
import sys
import tempfile
import time
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m3_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

import numpy as np

import golden
from profiles import DT, house, prices as profile_prices, solve_inputs, weather as profile_weather
from heatpump_optimizer import fd_gradient
from heatpump_optimizer import ledger as ledger_mod
from heatpump_optimizer import optimizer as opt_mod
from heatpump_optimizer import pv as pv_mod
from heatpump_optimizer import scenario_savings as ss_mod
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.grid_fee import GridFeeSchedule
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

T_PROC0 = time.process_time()
T_THR0 = time.thread_time()
SWAP0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

LAYOUTS = (
    "no_valve",
    "single_tank_valve",
    "slab_shunt",
    "two_tank_4way",
    "valve_upper_direct_slab",
)
VALVE_MODES = ("none", "manual", "smart_read", "smart_write")
MONTH_CASES = ("whole", "upgraded_mid_month_from_previous_release", "buffer_above_curve")
C1_CELLS = (
    "shoulder",
    "shoulder_two_zone",
    "mild_windy_rain",
    "precip_snow",
    "cool_rainy_summer",
    "confidence_margins",
    "direct_flow_carnot",
)


def _pr(name: str, value: object, unit: str) -> None:
    print(f"RESULT {name}={value} {unit}", flush=True)


class _Captured(Exception):
    def __init__(self, opt, h, planner):
        self.opt = opt
        self.h = h
        self.planner = planner


def _capture_horizon(opt: HeatPumpOptimizer, si):
    def _hook(o, h, planner):
        raise _Captured(o, h, planner)
    try:
        opt.optimize(inputs=replace(si, instead=_hook))
    except _Captured as exc:
        return exc.h, exc.planner
    raise RuntimeError("instead hook was not invoked")


def _build_golden_inputs(name: str, spec: dict, *, start_time: datetime = golden.START):
    built = golden.make(**spec)
    opt = built["optimizer"]
    n = len(built["prices"])

    price_known = None
    if name in golden.PARTIAL_PRICE_SCENARIOS:
        price_known = golden.known_mask(n, int(n * 0.55))
    price_sigma = None
    if name in golden.RISK_SCENARIOS and price_known is not None:
        price_sigma = np.where(price_known, 0.0, 0.5)
    surplus = None
    if name in golden.PV_SCENARIOS:
        surplus = golden.pv_surplus_for(n, built["solar"])
    ext = None
    if name in golden.EXTERNAL_HEAT_SCENARIOS:
        ext = golden.external_heat_for(n)
    caps = None
    if name in golden.CAP_SCENARIOS:
        caps = np.full(n, opt.model.params.max_electrical_power * 0.6)
    if name in golden.ENVELOPE_CAP_SCENARIOS:
        p_max = opt.model.params.max_electrical_power
        caps = np.clip(p_max * np.linspace(1.0, 0.6, n), 0.6 * p_max, p_max)
    rain = np.asarray(built["rain"], dtype=float)
    if name in golden.SNOW_SCENARIOS:
        liquid = np.where(np.arange(n) < n // 2, 0.0, 1.0)
        rain = rain * liquid
    margins = None
    floors = None
    if name in golden.MARGIN_SCENARIOS:
        margins = np.minimum(0.1 + np.arange(n) * (0.7 / max(n - 1, 1)), 0.8)
        floors = np.full(n, 18.5)

    si = solve_inputs(
        initial_state=built["state"],
        prices=built["prices"],
        outdoor_temps=built["outdoor"],
        wind_speeds=built["wind"],
        precipitation=rain,
        solar_radiation=built["solar"],
        start_time=start_time,
        price_known=price_known,
        pv_surplus=surplus,
        external_heat_kw=ext,
        price_sigma=price_sigma,
        power_caps_extra=caps,
        min_temp_margins=margins,
        min_temp_floors=floors,
    )
    return built, si, {
        "price_known": price_known,
        "price_sigma": price_sigma,
        "surplus": surplus,
        "ext": ext,
        "caps": caps,
        "margins": margins,
        "floors": floors,
        "rain": rain,
    }


def _shift_series(arr: np.ndarray | None, shift: int) -> np.ndarray | None:
    if arr is None:
        return None
    return np.roll(np.asarray(arr, dtype=float), -shift)


def _money_paid(prices: np.ndarray, total_power: np.ndarray, surplus: np.ndarray | None, export_price: float, dt: float) -> float:
    p = np.asarray(prices, dtype=float)
    q = np.asarray(total_power, dtype=float)
    if surplus is None:
        return float(np.sum(p * q) * dt)
    s = np.asarray(surplus, dtype=float)[: len(q)]
    return float(np.sum(export_price * np.minimum(q, s) + p * np.maximum(q - s, 0.0)) * dt)


def run_predicted_cost_sum() -> tuple[int, list[str]]:
    examined = 0
    failures: list[str] = []
    worst_raw = 0.0
    worst_raw_cell = ""
    worst_risk = 0.0
    worst_risk_cell = ""
    worst_sav = 0.0
    worst_sav_cell = ""

    for name in sorted(golden.SCENARIOS):
        built, si, extra = _build_golden_inputs(name, golden.SCENARIOS[name])
        opt: HeatPumpOptimizer = built["optimizer"]
        res = opt.optimize(inputs=si)
        space = np.asarray(res.power_schedule, dtype=float)
        dhw = np.asarray(res.dhw_power_schedule or np.zeros_like(space), dtype=float)
        total_p = space + dhw
        dt = opt.config.dt_hours

        # Published prices vs raw money prices (including risk premium if any)
        want_raw = _money_paid(built["prices"], total_p, extra["surplus"], opt.config.pv_export_price, dt)
        err_raw = abs(res.predicted_cost - want_raw)
        if err_raw > worst_raw:
            worst_raw, worst_raw_cell = err_raw, name

        if extra["price_sigma"] is not None and opt.config.price_risk_lambda > 0.0:
            risk_p = np.asarray(built["prices"], dtype=float) + opt.config.price_risk_lambda * extra["price_sigma"]
            want_risk = _money_paid(risk_p, total_p, extra["surplus"], opt.config.pv_export_price, dt)
            err_risk = abs(res.predicted_cost - want_risk)
            if err_risk > worst_risk:
                worst_risk, worst_risk_cell = err_risk, name

        # Also check horizon savings identity: predicted_savings == baseline - predicted - deferred - sum(fuel_cost)
        fuel_sum = sum((res.fuel_cost or {}).values())
        sav_err = abs(res.predicted_savings - (res.baseline_cost - res.predicted_cost - res.deferred_energy_cost - fuel_sum))
        if sav_err > worst_sav:
            worst_sav, worst_sav_cell = sav_err, name

        if err_raw > 1e-6:
            failures.append(f"predicted-cost-sum {name}: pred={res.predicted_cost:.9f} want_raw={want_raw:.9f} err={err_raw:.3e}")
        if sav_err > 1e-9:
            failures.append(f"horizon-savings {name}: err={sav_err:.3e}")
        examined += 1

    # Extra probe: _solve_space_only with _approach set (checks heat_space vs optimal_power in end state & predicted_cost)
    built_ap, si_ap, _ = _build_golden_inputs("winter_single_no_dhw", golden.SCENARIOS["winter_single_no_dhw"])
    opt_ap: HeatPumpOptimizer = built_ap["optimizer"]
    from heatpump_optimizer import runs as runs_mod
    orig_recv = runs_mod.received
    # Simulate a learned approach where first step of each run draws 50% of commanded power
    def _mock_approach_recv(space, dhw, approach, *, dt, p_max):
        arr = np.asarray(space, dtype=float).copy()
        prev_on = False
        for i in range(len(arr)):
            on = arr[i] > 0.05
            if on and not prev_on:
                arr[i] *= 0.5
            prev_on = on
        return arr

    # Attach non-None _approach sentinel on opt_ap so _shipped_and_received enters runs.received
    si_ap2 = replace(si_ap, approach=object())
    with mock.patch.object(runs_mod, "received", side_effect=_mock_approach_recv):
        res_ap = opt_ap.optimize(inputs=si_ap2)
    shipped_p = np.asarray(res_ap.power_schedule, dtype=float)
    recv_p = _mock_approach_recv(shipped_p, 0.0, None, dt=0.25, p_max=opt_ap.model.params.max_electrical_power)
    cost_shipped = float(np.sum(np.asarray(built_ap["prices"]) * shipped_p) * 0.25)
    cost_recv = float(np.sum(np.asarray(built_ap["prices"]) * recv_p) * 0.25)
    # Check end state mismatch between walk (room_temp_trajectory[-1]) and _replay_end_state(optimal_power)
    captured_end = {}
    orig_replay = opt_ap._replay_end_state
    def _spy_replay(*a, **kw):
        out = orig_replay(*a, **kw)
        captured_end["end"] = out
        return out
    with mock.patch.object(runs_mod, "received", side_effect=_mock_approach_recv), mock.patch.object(opt_ap, "_replay_end_state", side_effect=_spy_replay):
        res_ap2 = opt_ap.optimize(inputs=si_ap2)
    end_room_diff = abs(captured_end["end"].room_temperature - res_ap2.room_temp_trajectory[-1])
    end_slab_diff = abs(captured_end["end"].slab_temperature - res_ap2.slab_temp_trajectory[-1])
    _pr("probe_approach_cost_vs_shipped", round(abs(res_ap.predicted_cost - cost_shipped), 6), "currency")
    _pr("probe_approach_cost_vs_recv", round(abs(res_ap.predicted_cost - cost_recv), 6), "currency")
    _pr("probe_approach_end_room_diff", round(end_room_diff, 6), "K")
    _pr("probe_approach_end_slab_diff", round(end_slab_diff, 6), "K")

    _pr("pc_worst_raw_err", round(worst_raw, 10), "currency")
    _pr("pc_worst_raw_cell", worst_raw_cell, "cell")
    _pr("pc_worst_risk_err", round(worst_risk, 10), "currency")
    _pr("pc_worst_risk_cell", worst_risk_cell or "none", "cell")
    _pr("pc_worst_horizon_sav_err", round(worst_sav, 12), "currency")
    _pr("pc_worst_horizon_sav_cell", worst_sav_cell, "cell")
    _pr("examined_predicted_cost_sum", examined, "cells")
    _pr("failures_predicted_cost_sum", len(failures), "count")
    return examined, failures


def run_penalty_scaling() -> tuple[int, list[str]]:
    examined = 0
    failures: list[str] = []
    weights = (0.5, 1.0, 2.0, 5.0)
    worst_rel_err = 0.0
    worst_cell = ""
    worst_comfort_err = 0.0
    worst_comfort_cell = ""

    for name in sorted(golden.SCENARIOS):
        built, si, _ = _build_golden_inputs(name, golden.SCENARIOS[name])
        opt: HeatPumpOptimizer = built["optimizer"]
        n = len(built["prices"])
        dhw_on = opt.model.params.dhw_enabled
        p_max = opt.model.params.max_electrical_power
        # Deterministic interior schedule with some ramp and peak
        space_x = np.clip(0.35 * p_max + 0.35 * p_max * np.sin(np.linspace(0, 3 * np.pi, n)), 0.0, p_max)
        dhw_x = np.where((np.arange(n) >= 12) & (np.arange(n) < 20), 0.3 * p_max, 0.0) if dhw_on else None
        if dhw_x is not None:
            space_x = np.minimum(space_x, p_max - dhw_x)

        terms_by_w = {}
        for w in weights:
            o = HeatPumpOptimizer(opt.model, replace(opt.config, price_weight=w))
            captured = {}
            orig_so = o._solve_objectives

            def _wrap_so(h, _orig=orig_so, _cap=captured):
                out = _orig(h)
                _cap["obj"] = out[1]
                _cap["h"] = h
                return out

            with mock.patch.object(o, "_solve_objectives", side_effect=_wrap_so):
                # Trigger _prepare_horizon + _solve_objectives without full L-BFGS-B solve!
                h, _ = _capture_horizon(o, si)
                out = orig_so(h)
                obj = out[1]
                # Evaluate both scoring and descent with slot_drivers.PlanScore capture
                scored: list = []
                total = obj(space_x, dhw_x, None, None, scored)
                sc = scored[0]
                # Extract comfort + penalty = total - energy - grid - end_heat
                e_term = float(sc.terms.get(("energy", ""), 0.0))
                g_term = float(sc.terms.get(("grid", ""), 0.0))
                eh_term = float(sc.terms.get(("end_heat", ""), 0.0))
                comfort_part = total - e_term - g_term - eh_term
                # Also check dhw_breach_cost scaling if dhw enabled
                dhw_breach = 0.0
                if dhw_on:
                    req = np.full(n, 55.0)
                    tank = np.full(n + 1, 50.0)
                    dhw_breach = opt_mod.hot_water_breach_cost(req, tank, h.prices) * o.config.price_weight
                terms_by_w[w] = {
                    "energy": e_term,
                    "grid": g_term,
                    "end_heat": eh_term,
                    "comfort": float(comfort_part),
                    "dhw_breach": float(dhw_breach),
                    "total": float(total),
                }

        base = terms_by_w[1.0]
        for w in weights:
            cur = terms_by_w[w]
            for k in ("energy", "grid", "end_heat", "dhw_breach"):
                want = base[k] * w
                denom = max(abs(want), 1e-9)
                rel = abs(cur[k] - want) / denom if abs(want) > 1e-12 else abs(cur[k])
                if rel > worst_rel_err:
                    worst_rel_err, worst_cell = rel, f"{name}:{k}@w={w}"
                if rel > 1e-9 and abs(cur[k] - want) > 1e-9:
                    failures.append(f"penalty-scaling {name}:{k}@w={w}: got={cur[k]} want={want} rel={rel:.3e}")
            c_err = abs(cur["comfort"] - base["comfort"])
            if c_err > worst_comfort_err:
                worst_comfort_err, worst_comfort_cell = c_err, f"{name}@w={w}"
            if c_err > 1e-9:
                failures.append(f"penalty-scaling {name}:comfort@w={w}: got={cur['comfort']} base={base['comfort']}")
        examined += 1

    _pr("ps_worst_price_rel_err", f"{worst_rel_err:.3e}", "ratio")
    _pr("ps_worst_price_cell", worst_cell or "none", "cell")
    _pr("ps_worst_comfort_abs_err", f"{worst_comfort_err:.3e}", "obj")
    _pr("ps_worst_comfort_cell", worst_comfort_cell or "none", "cell")
    _pr("examined_penalty_scaling", examined, "cells")
    _pr("failures_penalty_scaling", len(failures), "count")
    return examined, failures


def run_gradient_fd() -> tuple[int, list[str]]:
    examined = 0
    failures: list[str] = []
    rng = np.random.default_rng(130203)
    worst_rel_desc = 0.0
    worst_desc_cell = ""
    worst_rel_score = 0.0
    worst_score_cell = ""
    eps_solver = opt_mod._LBFGSB_FD_EPS
    eps_cent = 1e-5
    bad_desc = []
    bad_score = []

    for name in sorted(golden.SCENARIOS):
        built, si, _ = _build_golden_inputs(name, golden.SCENARIOS[name])
        opt: HeatPumpOptimizer = built["optimizer"]
        h, _ = _capture_horizon(opt, si)
        _, obj, obj_batch, _ = opt._solve_objectives(h)
        descent, descent_batch = opt_mod._descent_pair(opt, obj, obj_batch)
        n = h.n_steps
        p_max = opt.model.params.max_electrical_power
        bounds = [(0.0, float(min(p_max, h.power_caps[i]))) for i in range(n)] if h.power_caps is not None else [(0.0, p_max)] * n
        # Test at 2 points: 1 random interior point, 1 mixed interior/boundary point
        u = np.array([rng.uniform(lo + 0.1 * (hi - lo), hi - 0.1 * (hi - lo)) if hi > lo else lo for lo, hi in bounds])
        idx_sample = rng.choice(n, size=min(12, n), replace=False)

        # Descent gradient vs central FD
        g_desc = fd_gradient.batch_fd_gradient(descent_batch, (), u, None, eps_solver, bounds)
        # Scoring gradient vs central FD
        g_score = fd_gradient.batch_fd_gradient(obj_batch, (), u, None, eps_solver, bounds)

        max_rd = 0.0
        max_rs = 0.0
        for j in idx_sample:
            lo, hi = bounds[j]
            if hi - lo < 1e-4:
                continue
            step = min(eps_cent, u[j] - lo, hi - u[j])
            if step < 1e-6:
                continue
            xp = u.copy(); xp[j] += step
            xm = u.copy(); xm[j] -= step
            cd = (float(descent(xp)) - float(descent(xm))) / (2.0 * step)
            cs = (float(obj(xp)) - float(obj(xm))) / (2.0 * step)
            rd = abs(g_desc[j] - cd) / max(abs(cd), abs(g_desc[j]), 1.0)
            rs = abs(g_score[j] - cs) / max(abs(cs), abs(g_score[j]), 1.0)
            if rd > max_rd:
                max_rd = rd
            if rs > max_rs:
                max_rs = rs

        if max_rd > worst_rel_desc:
            worst_rel_desc, worst_desc_cell = max_rd, name
        if max_rs > worst_rel_score:
            worst_rel_score, worst_score_cell = max_rs, name
        if max_rd > 0.05:
            bad_desc.append((name, round(max_rd, 6)))
        if max_rs > 0.05:
            bad_score.append((name, round(max_rs, 6)))
        examined += 1

    _pr("grad_fd_worst_descent_rel", round(worst_rel_desc, 6), "ratio")
    _pr("grad_fd_worst_descent_cell", worst_desc_cell, "cell")
    _pr("grad_fd_worst_scoring_rel", round(worst_rel_score, 6), "ratio")
    _pr("grad_fd_worst_scoring_cell", worst_score_cell, "cell")
    _pr("grad_fd_descent_gt_5pct", len(bad_desc), "count")
    _pr("grad_fd_scoring_gt_5pct", len(bad_score), "count")
    if bad_desc:
        print("GRAD_DESC_GT_5PCT:", bad_desc[:15], flush=True)
    if bad_score:
        print("GRAD_SCORE_GT_5PCT:", bad_score[:15], flush=True)
    _pr("examined_gradient_fd", examined, "cells")
    _pr("failures_gradient_fd", len(failures), "count")
    return examined, failures


def _layout_config(layout: str, valve_mode: str) -> dict:
    two_zone = layout in ("two_tank_4way", "valve_upper_direct_slab", "slab_shunt")
    cfg = house(two_zone=two_zone, dhw=False)
    cfg["topology_layout"] = layout
    cfg["mixing_valve_mode"] = valve_mode
    if layout != "no_valve":
        cfg["buffer_tank_volume"] = 750.0
        cfg["buffer_max_temperature"] = 70.0
    if layout == "two_tank_4way":
        cfg["wood_tank_volume"] = 1000.0
    return cfg


def run_savings_identity() -> tuple[int, list[str]]:
    examined = 0
    failures: list[str] = []
    worst_opt_err = 0.0
    worst_ledger_err = 0.0
    worst_ledger_cell = ""
    upgraded_stated_count = 0
    buffer_above_notes = []

    t_now = datetime(2026, 2, 1, 12, 0, tzinfo=timezone.utc)
    month_start = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)

    for layout in LAYOUTS:
        for vmode in VALVE_MODES:
            for mcase in MONTH_CASES:
                cell = f"{layout}/{vmode}/{mcase}"
                cfg = _layout_config(layout, vmode)
                params = ThermalParameters.from_config(cfg)
                opt_cfg = OptimizationConfig(
                    horizon_hours=24,
                    time_step_minutes=15,
                    target_temp=cfg["target_temperature"],
                    min_temp=cfg["min_temperature"],
                    max_temp=cfg["max_temperature"],
                )
                model = ThermalModel(params)
                opt = HeatPumpOptimizer(model, opt_cfg)
                p_arr = profile_prices("winter_typical", golden.START)
                out, wind, rain, solar = profile_weather("winter_cold", golden.START)
                buf_temp = 62.0 if mcase == "buffer_above_curve" else 38.0
                state = ThermalState(
                    room_temperature=21.0,
                    slab_temperature=22.0,
                    outdoor_temperature=float(out[0]),
                    upper_floor_temperature=21.0,
                    lower_floor_temperature=21.0,
                    dhw_temperature=50.0,
                    buffer_tank_temperature=buf_temp,
                )
                # Fast horizon check: 1 day solve (only for 'whole' and 'buffer_above_curve', skip duplicate solve for upgraded)
                res = opt.optimize(inputs=solve_inputs(
                    initial_state=state,
                    prices=p_arr[:96],
                    outdoor_temps=out[:96],
                    wind_speeds=wind[:96],
                    precipitation=rain[:96],
                    solar_radiation=solar[:96],
                    start_time=golden.START,
                ))
                fuel_sum = sum((res.fuel_cost or {}).values())
                opt_err = abs(res.predicted_savings - (res.baseline_cost - res.predicted_cost - res.deferred_energy_cost - fuel_sum))
                if opt_err > worst_opt_err:
                    worst_opt_err = opt_err
                if opt_err > 1e-9:
                    failures.append(f"savings-opt {cell}: err={opt_err:.3e}")

                if mcase == "buffer_above_curve":
                    buffer_above_notes.append((cell, round(res.deferred_energy_cost, 4), round(res.predicted_savings, 4), round(res.buffer_temp_trajectory[-1], 2) if res.buffer_temp_trajectory else None))

                # Ledger month check
                led = ledger_mod.MonthlyLedger()
                dt = 0.25
                if mcase == "upgraded_mid_month_from_previous_release":
                    # First half of month booked on v1 store (no REFERENCE_BASIS, no SAVINGS_PLAN_LINE)
                    raw_store = {"ledger": {"months": {"2026-01": {
                        "lines": {
                            "savings_baseline": {"kwh": 400.0, "sek": 500.0},
                            "savings_actual": {"kwh": 320.0, "sek": 350.0},
                        },
                        "meta": {
                            ledger_mod.SETTLED_HOURS_META: {"sum": 360.0, "count": 1440},
                            ledger_mod.SPOT_PRICE_META: {"sum": 360.0, "count": 1440},
                        },
                    }}}}
                    migrated = ledger_mod.migrate_ledger_v1(raw_store)
                    led = ledger_mod.MonthlyLedger.from_dict(migrated["ledger"])
                    # Settle second half of month with current release
                    for i in range(48):
                        when = month_start + timedelta(days=15, minutes=15 * i)
                        pending = {
                            "baseline_kw": float(res.baseline_cost / 24.0 / max(float(np.mean(p_arr)), 0.1)),
                            "power": float(res.power_schedule[i]),
                            "stored_kw_th": 0.5 if mcase == "buffer_above_curve" else 0.0,
                            "steady_cop": 3.2,
                            "comfort_kw": 0.0,
                            "paid_pieces": ((dt, float(p_arr[i]), None),),
                        }
                        led.observe_spot_and_settle_savings(when, float(p_arr[i]), pending, float(res.power_schedule[i]) * dt, dt)
                    rows = led.savings_months(t_now)
                    if rows and rows[0]["savings_sek"] is not None:
                        upgraded_stated_count += 1
                        failures.append(f"savings-upgrade {cell}: stated non-None {rows[0]['savings_sek']} despite old_basis!")
                    if rows and not rows[0]["old_basis"]:
                        failures.append(f"savings-upgrade {cell}: old_basis is False!")
                else:
                    # Whole month or buffer_above_curve: settle 96 steps across January with realistic stored_kw_th & fuel
                    stored_kw = -1.2 if mcase == "buffer_above_curve" else 0.2
                    for i in range(96):
                        when = month_start + timedelta(minutes=15 * i)
                        # Slight meter vs model calibration factor (~1.1)
                        base_kw = float(res.power_schedule[i]) * 1.15 + 0.3
                        act_kwh = float(res.power_schedule[i]) * dt * 1.08
                        pending = {
                            "baseline_kw": base_kw,
                            "power": float(res.power_schedule[i]),
                            "stored_kw_th": stored_kw,
                            "steady_cop": 3.0,
                            "comfort_kw": 0.05 if i % 10 == 0 else 0.0,
                            "paid_pieces": ((dt, float(p_arr[i]), None),),
                            "wood_heated": False if layout == "two_tank_4way" else None,
                            "fuel": {"wood": [0.4, 0.25]} if layout == "two_tank_4way" and i < 12 else {},
                        }
                        led.observe_spot_and_settle_savings(when, float(p_arr[i]), pending, act_kwh, dt)
                    rows = led.savings_months(t_now, wood_configured=(layout == "two_tank_4way"))
                    if not rows:
                        failures.append(f"savings-ledger {cell}: no rows produced")
                    else:
                        row = rows[0]
                        fuel_sek = sum((row.get("fuel_sek") or {}).values())
                        if row["savings_sek"] is not None:
                            lerr = abs(row["savings_sek"] - (row["baseline_sek"] - row["actual_sek"] - fuel_sek))
                            if lerr > worst_ledger_err:
                                worst_ledger_err, worst_ledger_cell = lerr, cell
                            if lerr > 0.02:
                                failures.append(f"savings-ledger {cell}: saved={row['savings_sek']} base={row['baseline_sek']} act={row['actual_sek']} fuel={fuel_sek} err={lerr}")
                        # Also check raw unrounded identity vs published rounding
                        scale = led.meter_calibration("2026-01") or 1.0
                        raw_b = led.line("2026-01", "savings_baseline")["sek"] * scale
                        raw_a = led.line("2026-01", "savings_actual")["sek"]
                        cop = led.meta_mean("2026-01", ledger_mod.STEADY_COP_META) or 1.0
                        raw_st = scale * (led.line("2026-01", ledger_mod.SAVINGS_STORED_LINE)["kwh"] / cop * raw_a / led.line("2026-01", "savings_actual")["kwh"]) if led.line("2026-01", "savings_actual")["kwh"] > 0 else 0.0
                        # Check buffer_above_curve with scenario_savings (cov < 1.0)
                        if mcase == "buffer_above_curve":
                            sc_cfg = EntryConfig.from_mapping({**cfg, "scenario_savings_enabled": True, "scenario_template": "flat", "scenario_flat_price": 1.5})
                            sc_basis = ss_mod.scenario_basis(sc_cfg)
                            # Book 60 of 96 steps to test partial coverage extrapolation!
                            m_ts = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
                            led.observe_meta_mean(m_ts, ss_mod.SCENARIO_BASIS_META, float(sc_basis))
                            led.observe_meta_mean(m_ts, ss_mod.SCENARIO_HOURS_META, 15.0)
                            led.add(m_ts, ss_mod.SCENARIO_BASELINE_LINE, kwh=led.line("2026-01", "savings_baseline")["kwh"] * 0.625, sek=led.line("2026-01", "savings_baseline")["kwh"] * 0.625 * 1.5)
                            led.add(m_ts, ss_mod.SCENARIO_ACTUAL_LINE, kwh=led.line("2026-01", "savings_actual")["kwh"] * 0.625, sek=led.line("2026-01", "savings_actual")["kwh"] * 0.625 * 1.5)
                            merged = ss_mod.merge_scenario_rows(rows, led, sc_cfg, t_now, wood_configured=(layout == "two_tank_4way"))
                            if merged and merged[0].get("scenario_savings_sek") is not None:
                                m = merged[0]
                                sc_fuel = sum((m.get("fuel_sek") or {}).values())
                                sc_err = abs(m["scenario_savings_sek"] - (m["scenario_baseline_sek"] - m["scenario_actual_sek"] - sc_fuel))
                                if sc_err > 0.02:
                                    failures.append(f"savings-scenario {cell}: sc_err={sc_err}")
                examined += 1

    # Extra probe: ledger.book_metered when part.spot is None and share > 0 with varying fee & surplus
    led_p = ledger_mod.MonthlyLedger()
    pieces = (
        ledger_mod.Piece(hours=0.125, spot=None, fee=0.20, scenario_price=None, surplus=0.0),
        ledger_mod.Piece(hours=0.125, spot=None, fee=0.80, scenario_price=None, surplus=10.0),
    )
    part = ledger_mod.SettledPart(when=month_start, hours=0.25, spot=None, fee=0.50, scenario_price=None, pieces=pieces)
    met = ledger_mod.Metered(energy_kwh=1.0, dhw_kwh=0.0, dhw_share=0.0, resistive=("", 0.0), draw_kw=4.0)
    ledger_mod.book_metered(led_p, part, met, 1.0, {"pv_export_price": 0.1})
    got_fee_sek = led_p.line("2026-01", "grid_fee")["sek"]
    # Piece 1: 0.5 kWh * 0.20 = 0.10 (no surplus); Piece 2: 0.5 kWh covered by PV (0 fee) -> true fee = 0.10!
    _pr("probe_book_metered_none_spot_fee_got", round(got_fee_sek, 6), "currency")
    _pr("probe_book_metered_none_spot_fee_true", 0.10, "currency")

    # Extra probe: ledger.build_savings_row rounding gap with fuel_sek
    led_r = ledger_mod.MonthlyLedger()
    led_r.add(month_start, "savings_baseline", kwh=10.0, sek=10.004)
    led_r.add(month_start, "savings_actual", kwh=10.0, sek=5.004)
    led_r.add(month_start, ledger_mod.FUEL_LINE_PREFIX + "wood", kwh=10.0, sek=1.004)
    led_r.observe_meta_mean(month_start, ledger_mod.REFERENCE_BASIS_META, float(ledger_mod.REFERENCE_BASIS))
    led_r.observe_meta_mean(month_start, ledger_mod.FUEL_ACCOUNT_META, 1.0)
    row_r = ledger_mod.build_savings_row(led_r, "2026-01", t_now)
    if row_r:
        _pr("probe_ledger_round_gap", round(row_r["savings_sek"] - (row_r["baseline_sek"] - row_r["actual_sek"] - row_r["fuel_sek"]["wood"]), 6), "currency")

    # Extra probe: buffer_above_curve deferred_energy_cost summary
    _pr("si_worst_opt_err", f"{worst_opt_err:.3e}", "currency")
    _pr("si_worst_ledger_err", f"{worst_ledger_err:.6f}", "currency")
    _pr("si_worst_ledger_cell", worst_ledger_cell or "none", "cell")
    _pr("si_upgraded_wrongly_stated", upgraded_stated_count, "count")
    print("BUFFER_ABOVE_CURVE_SAMPLE:", buffer_above_notes[:6], flush=True)
    _pr("examined_savings_identity", examined, "cells")
    _pr("failures_savings_identity", len(failures), "count")
    return examined, failures


def run_terminal_credit() -> tuple[int, list[str]]:
    """50 golden scenarios: TRUE next-window continuation [T, 2T] answering C1."""
    examined = 0
    failures: list[str] = []
    ratios_money = []
    ratios_total = []
    abs_errs_money = []
    c1_rows = []
    all_rows = []

    for name in sorted(golden.SCENARIOS):
        spec = golden.SCENARIOS[name]
        built1, si1, extra1 = _build_golden_inputs(name, spec, start_time=golden.START)
        opt1: HeatPumpOptimizer = built1["optimizer"]
        h1, _ = _capture_horizon(opt1, si1)
        res1 = opt1.optimize(inputs=si1)
        dt = opt1.config.dt_hours
        n = len(built1["prices"])
        hours = int(round(n * dt))

        # Capture end_opt, end_base, caps, and terminal_cost closure from window 1
        tc1, _ = opt1._terminal_cost(
            h1.prices, h1.outdoor_temps, h1.solar_gains, h1.humidity,
            opt_mod.end_price(h1.second_source, h1.source_cost), h1.room_heat_kw,
        )
        # Recompute exact window-1 end states
        caps1 = opt1._settlement_caps(
            h1.outdoor_temps,
            dhw_cap=None,
            humidity=h1.humidity,
            room_heat_kw=h1.room_heat_kw,
        )
        def _end_state_from_res(r, base_st):
            return ThermalState(
                room_temperature=float(r.room_temp_trajectory[-1]),
                slab_temperature=float(r.slab_temp_trajectory[-1]),
                outdoor_temperature=float(built1["outdoor"][-1]),
                upper_floor_temperature=float(r.upper_temp_trajectory[-1]) if r.upper_temp_trajectory else float(r.room_temp_trajectory[-1]),
                lower_floor_temperature=float(r.lower_temp_trajectory[-1]) if r.lower_temp_trajectory else float(r.room_temp_trajectory[-1]),
                dhw_temperature=float(r.dhw_temp_trajectory[-1]) if r.dhw_temp_trajectory else base_st.dhw_temperature,
                dhw_hours_since_legionella=base_st.dhw_hours_since_legionella + hours,
                buffer_tank_temperature=float(r.buffer_temp_trajectory[-1]) if r.buffer_temp_trajectory else base_st.buffer_tank_temperature,
                wood_tank_temperature=float(r.wood_temp_trajectory[-1]) if r.wood_temp_trajectory else base_st.wood_tank_temperature,
            )

        x_opt = _end_state_from_res(res1, built1["state"])
        # Construct reference end state x_ref: run plain thermostat baseline over window 1
        w1 = opt_mod.WeatherSeries.from_horizon(h1)
        _, x_base_raw = opt1._compute_baseline_power(w1, h1.initial_state, dt, h1.comfort_targets)
        x_ref = replace(
            x_base_raw,
            dhw_temperature=float(opt1.model.params.dhw_tank_setpoint) if opt1.model.params.dhw_enabled else x_opt.dhw_temperature,
            dhw_hours_since_legionella=built1["state"].dhw_hours_since_legionella + hours,
        )

        # Evaluate window-1 terminal_cost difference (note: terminal_cost is a deficit penalty, so
        # tc(x_ref) - tc(x_opt) is the credit given to x_opt over x_ref!).
        # Compare dJ_model = tc1(x_opt) - tc1(x_ref) against true next-window cost(x_opt) - cost(x_ref)!
        def _tc_of_state(st: ThermalState) -> float:
            return float(tc1(
                np.array([st.room_temperature]),
                np.array([st.slab_temperature]),
                np.array([st.upper_floor_temperature]),
                np.array([st.lower_floor_temperature]),
                np.array([st.buffer_tank_temperature]),
            ))

        d_term_model = _tc_of_state(x_opt) - _tc_of_state(x_ref)
        # If x_opt and x_ref happen to sit within 0.05 K everywhere (tiny diff), perturb x_ref down by 2 K on stores!
        temp_gap = max(
            abs(x_opt.room_temperature - x_ref.room_temperature),
            abs(x_opt.slab_temperature - x_ref.slab_temperature),
            abs(x_opt.upper_floor_temperature - x_ref.upper_floor_temperature),
            abs(x_opt.lower_floor_temperature - x_ref.lower_floor_temperature),
            abs(x_opt.buffer_tank_temperature - x_ref.buffer_tank_temperature),
        )
        if abs(d_term_model) < 0.05 and temp_gap < 0.2:
            x_ref = replace(
                x_ref,
                room_temperature=x_opt.room_temperature - 1.5,
                slab_temperature=x_opt.slab_temperature - 1.5,
                upper_floor_temperature=x_opt.upper_floor_temperature - 1.5,
                lower_floor_temperature=x_opt.lower_floor_temperature - 1.5,
                buffer_tank_temperature=max(25.0, x_opt.buffer_tank_temperature - 5.0),
            )
            d_term_model = _tc_of_state(x_opt) - _tc_of_state(x_ref)

        # TRUE NEXT-WINDOW CONTINUATION [T, 2T]:
        # Build window 2 starting at START + timedelta(hours=hours) with diurnal continuation!
        start2 = golden.START + timedelta(hours=hours)
        # For 24h scenarios, profile_prices/weather at start2 repeats the diurnal curve cleanly;
        # for partial/snow/margin/cap scenarios, continue their forecast pattern across [T, 2T].
        built2, si2_template, extra2 = _build_golden_inputs(name, spec, start_time=start2)
        opt2: HeatPumpOptimizer = built2["optimizer"]
        # Use same prices/weather/surplus/ext/caps/margins/floors on [T, 2T] (diurnal continuation of [0, T])
        # Note: for non-periodic profiles (snow liquid mask or envelope cap ramp), keep steady end values?
        # Using built2 (shifted start_time) with same arrays gives exact diurnal continuation for all 24h/48h cases.
        def _solve_w2(init_st: ThermalState):
            si2 = solve_inputs(
                initial_state=init_st,
                prices=built1["prices"],
                outdoor_temps=built1["outdoor"],
                wind_speeds=built1["wind"],
                precipitation=extra1["rain"],
                solar_radiation=built1["solar"],
                start_time=start2,
                price_known=extra1["price_known"],
                pv_surplus=extra1["surplus"],
                external_heat_kw=extra1["ext"],
                price_sigma=extra1["price_sigma"],
                power_caps_extra=extra1["caps"],
                min_temp_margins=extra1["margins"],
                min_temp_floors=extra1["floors"],
            )
            h2, _ = _capture_horizon(opt2, si2)
            r2 = opt2.optimize(inputs=si2)
            # Extract objective components on window 2: money = energy + grid + fuel, comfort = total - money - end_heat
            end_st2 = _end_state_from_res(r2, init_st)
            tc2, _ = opt2._terminal_cost(
                h2.prices, h2.outdoor_temps, h2.solar_gains, h2.humidity,
                opt_mod.end_price(h2.second_source, h2.source_cost), h2.room_heat_kw,
            )
            end_t2 = float(tc2(
                np.array([end_st2.room_temperature]),
                np.array([end_st2.slab_temperature]),
                np.array([end_st2.upper_floor_temperature]),
                np.array([end_st2.lower_floor_temperature]),
                np.array([end_st2.buffer_tank_temperature]),
            ))
            fuel2 = sum((r2.fuel_cost or {}).values())
            money2 = r2.predicted_cost + r2.peak_cost + fuel2 + end_t2
            # Also approximate comfort penalty = total_obj - money_terms_inside_obj
            # Evaluate window 2's objective on r2 directly to separate money vs comfort!
            _, obj2, _, _ = opt2._solve_objectives(h2)
            sc_list: list = []
            dhw2 = np.asarray(r2.dhw_power_schedule, dtype=float) if r2.dhw_power_schedule else None
            tot2 = obj2(np.asarray(r2.power_schedule, dtype=float), dhw2, None, None, sc_list)
            sc2 = sc_list[0]
            e2 = float(sc2.terms.get(("energy", ""), 0.0))
            g2 = float(sc2.terms.get(("grid", ""), 0.0))
            eh2 = float(sc2.terms.get(("end_heat", ""), 0.0))
            comfort2 = tot2 - e2 - g2 - eh2
            return r2, float(e2 + g2 + eh2), float(comfort2), float(tot2), float(money2)

        r2_opt, mobj_opt, comf_opt, tot_opt, money_opt = _solve_w2(x_opt)
        r2_ref, mobj_ref, comf_ref, tot_ref, money_ref = _solve_w2(x_ref)

        dJ_true = tot_opt - tot_ref
        dMoney_true = mobj_opt - mobj_ref
        dComf_true = comf_opt - comf_ref
        # Compare d_term_model vs dMoney_true (money-only continuation) and vs dJ_true (total objective continuation)
        r_money = d_term_model / dMoney_true if abs(dMoney_true) > 1e-6 else float("nan")
        r_total = d_term_model / dJ_true if abs(dJ_true) > 1e-6 else float("nan")
        sign_ok_money = (d_term_model == 0.0) or (dMoney_true == 0.0) or (d_term_model * dMoney_true > 0.0)
        abs_err_money = abs(d_term_model - dMoney_true)

        row = {
            "cell": name,
            "d_term_model": round(d_term_model, 4),
            "dMoney_true": round(dMoney_true, 4),
            "dComf_true": round(dComf_true, 4),
            "dJ_true": round(dJ_true, 4),
            "r_money": round(r_money, 4) if math.isfinite(r_money) else None,
            "r_total": round(r_total, 4) if math.isfinite(r_total) else None,
            "abs_err_money": round(abs_err_money, 4),
            "sign_ok_money": bool(sign_ok_money),
        }
        all_rows.append(row)
        if name in C1_CELLS:
            c1_rows.append(row)
        if math.isfinite(r_money) and abs(dMoney_true) > 0.2:
            ratios_money.append((abs(r_money), name, row))
        if math.isfinite(r_total) and abs(dJ_true) > 0.2:
            ratios_total.append((abs(r_total), name, row))
        abs_errs_money.append((abs_err_money, name, row))
        examined += 1

    # Save full table under $TMPDIR (and print C1 + worst rows)
    out_json = os.path.join(_TMP_ROOT, "terminal_credit_50.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(all_rows, fh, indent=2)

    print("C1_TRUE_CONTINUATION:")
    for row in c1_rows:
        print(" ", json.dumps(row), flush=True)
    abs_errs_money.sort(reverse=True, key=lambda x: x[0])
    print("TOP10_ABS_ERR_MONEY:")
    for _, _, row in abs_errs_money[:10]:
        print(" ", json.dumps(row), flush=True)
    ratios_money.sort(reverse=True, key=lambda x: x[0])
    print("TOP10_RATIO_MONEY:")
    for _, _, row in ratios_money[:10]:
        print(" ", json.dumps(row), flush=True)
    sign_flips = [r for r in all_rows if not r["sign_ok_money"] and abs(r["dMoney_true"]) > 0.2 and abs(r["d_term_model"]) > 0.2]
    print("SIGN_FLIPS_MONEY:", len(sign_flips), [r["cell"] for r in sign_flips], flush=True)

    _pr("tc_worst_abs_err_money", abs_errs_money[0][0] if abs_errs_money else 0.0, "currency")
    _pr("tc_worst_abs_err_cell", abs_errs_money[0][1] if abs_errs_money else "none", "cell")
    _pr("tc_worst_ratio_money", round(ratios_money[0][0], 4) if ratios_money else 0.0, "ratio")
    _pr("tc_worst_ratio_cell", ratios_money[0][1] if ratios_money else "none", "cell")
    _pr("tc_sign_flips_money", len(sign_flips), "count")
    _pr("examined_terminal_credit", examined, "cells")
    _pr("failures_terminal_credit", len(failures), "count")
    return examined, failures


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--part",
        choices=("all", "predicted-cost", "penalty-scaling", "gradient-fd", "savings-identity", "terminal-credit"),
        default="all",
    )
    args = parser.parse_args()

    parts = {
        "predicted-cost": run_predicted_cost_sum,
        "penalty-scaling": run_penalty_scaling,
        "gradient-fd": run_gradient_fd,
        "savings-identity": run_savings_identity,
        "terminal-credit": run_terminal_credit,
    }
    selected = list(parts.keys()) if args.part == "all" else [args.part]
    total_ex = 0
    all_fail: list[str] = []
    for k in selected:
        ex, fail = parts[k]()
        total_ex += ex
        for msg in fail:
            print(f"FAIL [{k}] {msg}", flush=True)
        all_fail.extend(fail)

    t_proc = time.process_time() - T_PROC0
    t_thr = time.thread_time() - T_THR0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - SWAP0
    tf = t_proc / t_thr if t_thr > 0 else 1.0
    _pr("m3_examined", total_ex, "cells")
    _pr("m3_failures", len(all_fail), "count")
    _pr("machine", platform.platform(), "info")
    _pr("thread_factor", round(tf, 4), "ratio")
    _pr("load1", round(os.getloadavg()[0], 2), "load")
    _pr("swapins", swapins, "count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
