"""Standalone tests for R13-NZONE-P4 joint (P, u) solver driver & optimizer integration.

Run with:
    PYTHONPATH=tests/hastub python3 tests/r13_nzone_p4.py
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from custom_components.heatpump_optimizer import mixing_valve  # noqa: E402
from custom_components.heatpump_optimizer.optimizer import (  # noqa: E402
    ForecastSeries,
    HeatPumpOptimizer,
    OptimizationConfig,
    OptimizationResult,
    SolveInputs,
)
from custom_components.heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel,
    ThermalParameters,
    ThermalState,
    project_planned_levels,
)
from custom_components.heatpump_optimizer.zone_groups import ZoneGroupSpec  # noqa: E402
from custom_components.heatpump_optimizer.zone_solver import (  # noqa: E402
    CONTROL_MODE_CLIMATE,
    CONTROL_MODE_MONITOR,
    CONTROL_MODE_VALVE,
    JointSolveBudget,
    ZoneControlSpec,
    ZoneStageBInputs,
    budget_from_envelope,
    c3_opening_bounds,
    control_specs_from_groups,
    enforce_min_flow_lift,
    evaluate_stage_b_gate,
    expand_valve_blocks,
    physical_min_flow_ratio,
    reduce_valve_grad,
    solve_joint_nzone,
    trv_ceiling_from_opening,
    trv_opening_from_ceiling,
    valve_block_map,
    zone_trajectories,
)


class _QuadraticCoupledAdjoint:
    """Smooth coupled (P, u) test objective with exact analytic gradient and optional sharp gap."""

    def __init__(
        self,
        p_target: np.ndarray,
        u_target: np.ndarray,
        price: np.ndarray,
        *,
        sharp_offset_when_closed: float = 0.0,
        raise_on_eval: int | None = None,
    ) -> None:
        self.p_target = np.asarray(p_target, dtype=np.float64)
        self.u_target = np.asarray(u_target, dtype=np.float64)
        self.price = np.asarray(price, dtype=np.float64)
        self.sharp_offset_when_closed = sharp_offset_when_closed
        self.raise_on_eval = raise_on_eval
        self.calls = 0

    def value_and_grad(self, power: np.ndarray, u_full: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
        self.calls += 1
        if self.raise_on_eval is not None and self.calls >= self.raise_on_eval:
            raise RuntimeError("injected solver failure")
        dp = power - self.p_target
        du = u_full - self.u_target
        mean_u = np.mean(u_full, axis=1)
        cross = (power - 1.5) * (mean_u - 0.7)
        val = float(
            np.sum(self.price * power)
            + 0.5 * np.sum(dp * dp)
            + 4.0 * np.sum(du * du)
            + 0.3 * np.sum(cross)
        )
        g_p = self.price + dp + 0.3 * (mean_u - 0.7)
        g_u = 8.0 * du + (0.3 / u_full.shape[1]) * (power - 1.5)[:, None]
        return val, g_p, g_u

    def sharp_value(self, power: np.ndarray, u_full: np.ndarray) -> float:
        dp = power - self.p_target
        du = u_full - self.u_target
        mean_u = np.mean(u_full, axis=1)
        cross = (power - 1.5) * (mean_u - 0.7)
        penalty = self.sharp_offset_when_closed if float(np.min(u_full)) < 0.999 else 0.0
        return float(
            np.sum(self.price * power)
            + 0.5 * np.sum(dp * dp)
            + 4.0 * np.sum(du * du)
            + 0.3 * np.sum(cross)
            + penalty
        )


def _check(name: str, cond: bool, detail: str = "") -> None:
    if not cond:
        raise AssertionError(f"FAIL {name}: {detail}")
    print(f"PASS {name}")


def _make_controls(k: int, *, mode: str = CONTROL_MODE_CLIMATE, shares: float = 0.5) -> list[ZoneControlSpec]:
    return [
        ZoneControlSpec(
            group_id=f"z{i}",
            control_mode="climate" if mode == CONTROL_MODE_CLIMATE else ("valve" if mode == CONTROL_MODE_VALVE else "monitor"),
            min_flow_share=shares,
            climate_entity=f"climate.z{i}" if mode == CONTROL_MODE_CLIMATE else None,
            valve_entity=f"number.z{i}" if mode == CONTROL_MODE_VALVE else None,
        )
        for i in range(k)
    ]


def _make_nzone_groups(k: int) -> tuple[ZoneGroupSpec, ...]:
    return tuple(
        ZoneGroupSpec(
            group_id=f"z{i}",
            label=f"Zone {i}",
            rooms=(f"sensor.room_{i}",),
            thermal_mass_kwh_per_k=2.0 + 0.3 * i,
            ua_share=1.0,
            emitter_share=1.0,
            emitter_kind="direct",
            solar_share=1.0,
            area_share=1.0,
        )
        for i in range(k)
    )


def _run_optimizer(
    params: ThermalParameters,
    state: ThermalState,
    n_steps: int = 16,
    *,
    stage_b: ZoneStageBInputs | None = None,
) -> tuple[HeatPumpOptimizer, OptimizationResult]:
    model = ThermalModel(params)
    cfg = OptimizationConfig(
        target_temp=21.0,
        min_temp=19.0,
        max_temp=23.0,
        time_step_minutes=15.0,
        horizon_hours=n_steps * 0.25,
        comfort_weight=10.0,
        price_weight=1.0,
    )
    opt = HeatPumpOptimizer(model, cfg)
    prices = np.linspace(0.5, 2.0, n_steps)
    outdoor = np.full(n_steps, 2.0)
    forecast = ForecastSeries(prices=prices, outdoor_temps=outdoor)
    t0 = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
    res = opt.optimize(inputs=SolveInputs(state=state, forecast=forecast, start_time=t0, zone_stage_b=stage_b))
    return opt, res


def test_blocking_and_transpose() -> None:
    block_of, n_ctrl = valve_block_map(96, 0.25)
    _check("block_map_96_15m", n_ctrl == 48 and len(block_of) == 96 and int(block_of[0]) == 0 and int(block_of[1]) == 0 and int(block_of[2]) == 1)
    _, n_ctrl_30 = valve_block_map(48, 0.5)
    _, n_ctrl_60 = valve_block_map(24, 1.0)
    _check("block_map_30m_60m", n_ctrl_30 == 48 and n_ctrl_60 == 24)
    rng = np.random.default_rng(7)
    du = rng.standard_normal((n_ctrl, 5))
    g_full = rng.standard_normal((96, 5))
    lhs = float(np.sum(expand_valve_blocks(du, block_of) * g_full))
    rhs = float(np.sum(du * reduce_valve_grad(g_full, block_of, n_ctrl)))
    _check("block_transpose_exact", abs(lhs - rhs) < 1e-12, f"lhs={lhs} rhs={rhs}")


def test_trv_mapping_and_c3() -> None:
    u_mid = trv_opening_from_ceiling(21.0, 21.0, band_k=2.0)
    u_open = trv_opening_from_ceiling(22.5, 21.0, band_k=2.0)
    u_shut = trv_opening_from_ceiling(19.0, 21.0, band_k=2.0)
    _check("trv_forward_bounds", abs(u_mid - 0.5) < 1e-12 and u_open == 1.0 and u_shut == 0.0)
    cmd = trv_ceiling_from_opening(0.75, 21.0, 18.0, 25.0, band_k=2.0, step_c=0.5)
    _check("trv_inverse_quantized", abs(cmd - 21.5) < 1e-12, f"cmd={cmd}")
    ctrl = ZoneControlSpec(group_id="z0", control_mode="climate", min_setpoint_c=15.0, max_setpoint_c=25.0, step_c=0.5, trv_proportional_band_k=2.0, trv_temp_c=23.0)
    lo, hi = c3_opening_bounds(ctrl, [21.0, 20.0])
    # t_lo = max(15, 21 + 1) = 22.0; at trv=23.0, opening = (22-23)/2 + 0.5 = 0.0
    _check("c3_warm_room_allows_close", lo == 0.0 and hi == 1.0, f"lo={lo} hi={hi}")
    lo_cold, _ = c3_opening_bounds(ctrl, [21.0], trv_temp_c=21.0)
    _check("c3_at_target_stays_open", lo_cold == 1.0, f"lo_cold={lo_cold}")


def test_physical_min_flow_and_c9_c14() -> None:
    r_lo = physical_min_flow_ratio(0.5, 3.0, 0.5, 55.0, 20.0)
    r_mid = physical_min_flow_ratio(1.0, 4.0, 0.2, 45.0, 20.0)
    r_hi = physical_min_flow_ratio(5.0, 4.0, 0.2, 45.0, 20.0)
    r_dt_clamp = physical_min_flow_ratio(0.5, 4.0, 0.2, 22.0, 21.0)
    r_none_out = physical_min_flow_ratio(1.0, 3.0, 0.2, None, 20.0)
    _check("rho_min_flow_low_clamp", abs(r_lo - 0.25) < 1e-12, f"r_lo={r_lo}")
    _check("rho_min_flow_interior", abs(r_mid - 0.8) < 1e-12, f"r_mid={r_mid}")
    _check("rho_min_flow_high_clamp", abs(r_hi - 1.0) < 1e-12, f"r_hi={r_hi}")
    _check("rho_min_flow_dt_floor", abs(r_dt_clamp - 1.0) < 1e-12 and abs(r_none_out - (3.0 / 7.0)) < 1e-12)

    u_step = np.array([0.1, 0.5, 0.5])
    ua = np.array([0.2, 0.2, 0.2])
    leak = np.array([0.1, 0.1, 0.1])
    shares = np.array([0.5, 0.5, 0.5])
    controlled = np.array([True, True, True])
    silent = np.array([True, False, False])
    bands = np.array([2.0, 2.0, 2.0])
    lifted, d_t = enforce_min_flow_lift(u_step, ua, leak, shares, controlled, silent, 0.4, bands)
    _check("c9_silent_zero_lifts_others", d_t > 0.99 and abs(lifted[1] - 1.0) < 1e-9 and abs(lifted[2] - 1.0) < 1e-9 and lifted[0] == u_step[0], f"lifted={lifted} d_t={d_t}")

    lifted_bp, d_t_bp = enforce_min_flow_lift(u_step, ua, leak, shares, controlled, silent, 0.8, bands, has_bypass_loop=True)
    _check("c9_bypass_skips_lift", d_t_bp == 0.0 and np.array_equal(lifted_bp, u_step))

    # Physical floor check alone (shares=0)
    u_phys, d_t_phys = enforce_min_flow_lift(
        np.array([0.0, 0.0]), np.array([0.2, 0.2]), np.array([0.1, 0.1]), np.array([0.0, 0.0]),
        np.array([True, True]), np.array([False, False]), 0.55, np.array([2.0, 2.0]))
    ua_eff = float(np.sum(np.array([0.2, 0.2]) * (0.1 + 0.9 * u_phys)))
    _check("rho_phys_lift_exact", d_t_phys > 0.9 and abs(ua_eff - 0.55 * 0.4) < 1e-9, f"ua_eff={ua_eff} d_t={d_t_phys}")


def test_d12_and_e8_gates() -> None:
    g_none = evaluate_stage_b_gate(_make_controls(2, mode=CONTROL_MODE_MONITOR, shares=0.0))
    _check("gate_no_active_slots", not g_none.active and g_none.reason == "no_active_slots")
    g_cool = evaluate_stage_b_gate(_make_controls(2), cooling_active=True)
    _check("gate_cooling", not g_cool.active and g_cool.reason == "cooling")
    for mode in mixing_valve.THROTTLING_MODES:
        g_th = evaluate_stage_b_gate(_make_controls(2), mixing_valve_mode=mode, buffer_is_store=False)
        _check(f"gate_e8_{mode}", not g_th.active and g_th.reason == "throttled_valve")
    g_val = evaluate_stage_b_gate(_make_controls(2, mode=CONTROL_MODE_VALVE))
    _check("gate_valve_monitor_only", not g_val.active and g_val.reason == "monitor_only")
    multi_c = _make_controls(2)
    multi_c[0] = ZoneControlSpec(group_id="z0", control_mode="climate", min_flow_share=0.5, multi_room=True)
    _check("gate_multi_room", evaluate_stage_b_gate(multi_c).reason == "multi_room_group")
    sil_c = [ZoneControlSpec(group_id="z0", control_mode="climate", min_flow_share=0.5, silent=True)]
    _check("gate_all_silent", evaluate_stage_b_gate(sil_c).reason == "silent")
    _check("gate_no_flow_share", evaluate_stage_b_gate(_make_controls(2, shares=0.0)).reason == "no_flow_share")
    _check("gate_store_allows_zero_share", evaluate_stage_b_gate(_make_controls(2, shares=0.0), buffer_is_store=True).active)
    _check("gate_unvalved_active", evaluate_stage_b_gate(_make_controls(2, shares=0.5)).active)


def test_monotonicity_fd_and_clamp_polish() -> None:
    n, k = 96, 4
    rng = np.random.default_rng(42)
    p_target = np.linspace(1.0, 3.0, n)
    u_target = np.tile(np.array([0.4, 0.9, 0.3, 1.0]), (n, 1))
    price = np.full(n, 0.2)
    adj = _QuadraticCoupledAdjoint(p_target, u_target, price)

    # Verify analytic gradient against central FD (< 1e-6)
    p_chk = rng.uniform(0.5, 3.5, n)
    u_chk = rng.uniform(0.2, 0.9, (n, k))
    _, gp, gu = adj.value_and_grad(p_chk, u_chk)
    eps = 1e-6
    p_plus, p_minus = p_chk.copy(), p_chk.copy()
    p_plus[3] += eps; p_minus[3] -= eps
    fd_p = (adj.value_and_grad(p_plus, u_chk)[0] - adj.value_and_grad(p_minus, u_chk)[0]) / (2 * eps)
    u_plus, u_minus = u_chk.copy(), u_chk.copy()
    u_plus[5, 2] += eps; u_minus[5, 2] -= eps
    fd_u = (adj.value_and_grad(p_chk, u_plus)[0] - adj.value_and_grad(p_chk, u_minus)[0]) / (2 * eps)
    _check("fixture_fd_parity", max(abs(fd_p - gp[3]) / max(abs(gp[3]), 1.0), abs(fd_u - gu[5, 2]) / max(abs(gu[5, 2]), 1.0)) < 1e-6)

    p0 = np.full(n, 2.0)
    bounds = [(0.0, 5.0)] * n
    res = solve_joint_nzone(adj, p0, bounds, 0.25, _make_controls(k, shares=0.4), np.full(k, 0.2), rho_min_flow=0.5)
    _check(
        "joint_accepts_and_strictly_improves",
        res.accepted and res.objective_value < res.baseline_objective and res.valve_blocks.shape == (48, k) and res.valve_open.shape == (n, k),
        f"accepted={res.accepted} j={res.objective_value} base={res.baseline_objective}",
    )
    # Tight C9 + physical floor forces lift and reports C14 shift delta
    u_tight = np.tile(np.array([0.2, 0.4, 0.2, 0.5]), (n, 1))
    adj_tight = _QuadraticCoupledAdjoint(p_target, u_tight, price)
    res_lift = solve_joint_nzone(adj_tight, p0, bounds, 0.25, _make_controls(k, shares=0.4), np.full(k, 0.2), rho_min_flow=0.7)
    _check(
        "joint_c9_c14_lift_reported",
        res_lift.c9_lifted and res_lift.c14_shift_delta_k > 0.0 and float(np.min(np.sum(0.4 * res_lift.valve_open, axis=1))) >= 1.0 - 1e-9,
        f"lifted={res_lift.c9_lifted} shift={res_lift.c14_shift_delta_k} min_sum={float(np.min(np.sum(0.4 * res_lift.valve_open, axis=1)))}",
    )

    # Sharp-vs-smooth mismatch must reject Stage B (strict monotonicity)
    adj_bad = _QuadraticCoupledAdjoint(p_target, u_target, price, sharp_offset_when_closed=1e5)
    res_bad = solve_joint_nzone(adj_bad, p0, bounds, 0.25, _make_controls(k, shares=0.5), np.full(k, 0.2))
    _check(
        "monotonicity_rejects_worse_sharp",
        not res_bad.accepted and res_bad.fallback_reason == "not_better" and res_bad.objective_value == res_bad.baseline_objective and np.array_equal(res_bad.power_schedule, p0) and np.all(res_bad.valve_open == 1.0),
    )

    # clamp_planned_levels + post-polish
    bounds_cap = [(0.0, 0.0) if i == 0 else ((0.0, 0.5) if i == 1 else (0.0, 5.0)) for i in range(n)]
    p0_clamp = np.array([0.0 if i == 0 else (0.0 if i == 1 else 2.0) for i in range(n)])
    adj_clamp = _QuadraticCoupledAdjoint(np.full(n, 0.4), u_target, price)
    res_clamp = solve_joint_nzone(
        adj_clamp, p0_clamp, bounds_cap, 0.25, _make_controls(k, shares=0.5), np.full(k, 0.2),
        p_min=1.0, p_max=5.0, clamp_planned_levels=True, project_power=project_planned_levels,
    )
    valid_levels = np.all((res_clamp.power_schedule == 0.0) | ((res_clamp.power_schedule >= 1.0 - 1e-12) & (res_clamp.power_schedule <= 5.0 + 1e-12)))
    _check(
        "clamp_planned_levels_and_monotonicity",
        valid_levels and res_clamp.power_schedule[0] == 0.0 and res_clamp.power_schedule[1] == 0.0 and res_clamp.objective_value <= res_clamp.baseline_objective,
        f"p0={res_clamp.power_schedule[:5]} j={res_clamp.objective_value} base={res_clamp.baseline_objective}",
    )

    # Failure resilience
    adj_err = _QuadraticCoupledAdjoint(p_target, u_target, price, raise_on_eval=1)
    res_err = solve_joint_nzone(adj_err, p0, bounds, 0.25, _make_controls(k, shares=0.5), np.full(k, 0.2))
    _check("solver_error_graceful_fallback", not res_err.accepted and res_err.fallback_reason == "solver_error" and res_err.objective_value == res_err.baseline_objective)


def test_slow_device_fallback_and_gil_yields() -> None:
    n, k = 32, 8
    p_target = np.full(n, 1.5)
    u_target = np.tile(np.linspace(0.3, 1.0, k), (n, 1))
    adj = _QuadraticCoupledAdjoint(p_target, u_target, np.full(n, 0.1))
    p0 = np.full(n, 2.5)
    bounds = [(0.0, 5.0)] * n
    controls = _make_controls(k, shares=0.25)
    ua = np.full(k, 0.1)

    # Zero budget from work.py-style object & dict
    b_zero = budget_from_envelope(SimpleNamespace(maxfun=0, wall_budget_s=0.0))
    res_zero = solve_joint_nzone(adj, p0, bounds, 0.25, controls, ua, budget=b_zero)
    _check("slow_device_zero_budget", not res_zero.accepted and res_zero.fallback_reason == "budget_exhausted" and res_zero.evaluations == 0)

    # Expired wall-clock deadline dict
    t_now = [100.0]
    b_dead = budget_from_envelope({"deadline": 99.0, "maxfun": 100}, clock=lambda: t_now[0])
    res_dead = solve_joint_nzone(adj, p0, bounds, 0.25, controls, ua, budget=b_dead, clock=lambda: t_now[0])
    _check("slow_device_expired_deadline", not res_dead.accepted and res_dead.fallback_reason == "budget_exhausted" and res_dead.evaluations == 0)

    # Mid-solve maxfun cap
    res_cap = solve_joint_nzone(adj, p0, bounds, 0.25, controls, ua, budget=JointSolveBudget(maxfun=4, maxiter=50, polish_maxiter=5))
    _check("slow_device_maxfun_respected", res_cap.evaluations <= 4 and res_cap.objective_value <= res_cap.baseline_objective, f"evals={res_cap.evaluations}")

    # Simulated clock advance triggers timeout + monotone result
    ticks = [0.0]

    def adv_clock() -> float:
        ticks[0] += 0.2
        return ticks[0]

    res_tick = solve_joint_nzone(
        adj, p0, bounds, 0.25, controls, ua,
        budget=JointSolveBudget(maxfun=200, maxiter=60, wall_budget_s=1.0), clock=adv_clock,
    )
    _check(
        "slow_device_wall_timeout_monotone",
        res_tick.objective_value <= res_tick.baseline_objective and res_tick.status in ("stage_b_budget_partial", "stage_a (budget_exhausted)"),
        f"status={res_tick.status}",
    )

    # GIL yields: K=8 yields 0.002 s; K=2 yields 0 times
    sleeps_k8: list[float] = []
    solve_joint_nzone(
        adj, p0, bounds, 0.25, controls, ua,
        budget=JointSolveBudget(maxfun=120, maxiter=40, polish_maxiter=10, gil_yield_every=3, gil_yield_s=0.002),
        sleeper=sleeps_k8.append,
    )
    sleeps_k2: list[float] = []
    adj2 = _QuadraticCoupledAdjoint(p_target, u_target[:, :2], np.full(n, 0.1))
    solve_joint_nzone(
        adj2, p0, bounds, 0.25, _make_controls(2, shares=0.5), np.full(2, 0.2),
        budget=JointSolveBudget(maxfun=120, maxiter=40, polish_maxiter=10, gil_yield_every=3, gil_yield_s=0.002),
        sleeper=sleeps_k2.append,
    )
    _check("gil_yield_k8_active_k2_silent", len(sleeps_k8) >= 1 and all(s == 0.002 for s in sleeps_k8) and len(sleeps_k2) == 0, f"k8={len(sleeps_k8)} k2={len(sleeps_k2)}")


def test_zero_ulp_unactuated_parity_and_optimizer_hook() -> None:
    # Single-zone (K=1)
    p1 = ThermalParameters(two_zone_enabled=False, mixing_valve_mode=mixing_valve.MODE_NONE)
    s1 = ThermalState(room_temperature=20.5, slab_temperature=22.0, outdoor_temperature=2.0)
    _, r1_none = _run_optimizer(p1, s1, stage_b=None)
    adj1 = _QuadraticCoupledAdjoint(np.full(16, 1.0), np.ones((16, 1)), np.full(16, 0.1))
    _, r1_sb = _run_optimizer(p1, s1, stage_b=ZoneStageBInputs(adjoint=adj1))
    _check(
        "parity_0ulp_k1",
        r1_none.power_schedule == r1_sb.power_schedule and r1_none.room_temp_trajectory == r1_sb.room_temp_trajectory
        and r1_none.objective_value == r1_sb.objective_value and r1_sb.zone_valve_schedule == {},
    )

    # Legacy two-zone (K=2)
    p2 = ThermalParameters(two_zone_enabled=True, mixing_valve_mode=mixing_valve.MODE_NONE)
    s2 = ThermalState(room_temperature=20.5, upper_floor_temperature=20.0, lower_floor_temperature=21.0, slab_temperature=22.0, outdoor_temperature=2.0)
    _, r2_none = _run_optimizer(p2, s2, stage_b=None)
    adj2 = _QuadraticCoupledAdjoint(np.full(16, 1.0), np.ones((16, 2)), np.full(16, 0.1))
    _, r2_sb = _run_optimizer(p2, s2, stage_b=ZoneStageBInputs(adjoint=adj2))
    _check(
        "parity_0ulp_k2",
        r2_none.power_schedule == r2_sb.power_schedule and r2_none.upper_temp_trajectory == r2_sb.upper_temp_trajectory
        and r2_none.lower_temp_trajectory == r2_sb.lower_temp_trajectory and r2_sb.zone_valve_schedule == {},
    )

    # Passive N-zone (K=3): no actuation_slot -> 0 ULP parity + control_specs_from_groups works
    groups = _make_nzone_groups(3)
    specs = control_specs_from_groups(groups)
    _check("control_specs_from_r12_groups", len(specs) == 3 and all(s.control_mode == CONTROL_MODE_MONITOR for s in specs))
    pn = ThermalParameters(zone_groups=groups, mixing_valve_mode=mixing_valve.MODE_NONE)
    sn = ThermalState(room_temperature=20.5, slab_temperature=22.0, outdoor_temperature=2.0, zone_temperatures=(20.0, 20.5, 21.0), zone_slab_temperatures=(20.0, 20.5, 21.0))
    _, rn_none = _run_optimizer(pn, sn, stage_b=None)
    adj3 = _QuadraticCoupledAdjoint(np.full(16, 1.5), np.tile(np.array([0.4, 0.8, 1.0]), (16, 1)), np.full(16, 0.1))
    _, rn_passive = _run_optimizer(pn, sn, stage_b=ZoneStageBInputs(adjoint=adj3))
    _check(
        "parity_0ulp_nzone_passive",
        rn_none.power_schedule == rn_passive.power_schedule and rn_none.zone_temps == rn_passive.zone_temps
        and rn_none.objective_value == rn_passive.objective_value and rn_passive.zone_valve_schedule == {},
    )
    _check("zone_trajectories_nzone_none", rn_none.zone_trajectories(True) is None and zone_trajectories({}, True, [1.0], [2.0]) == ([1.0], [2.0]))

    # Active N-zone Stage B through HeatPumpOptimizer
    _, rn_active = _run_optimizer(pn, sn, stage_b=ZoneStageBInputs(adjoint=adj3, controls=_make_controls(3, shares=0.5)))
    _check(
        "optimizer_stage_b_active",
        set(rn_active.zone_valve_schedule) == {"z0", "z1", "z2"} and all(len(v) == 16 for v in rn_active.zone_valve_schedule.values()),
        f"keys={list(rn_active.zone_valve_schedule)}",
    )


def main() -> int:
    test_blocking_and_transpose()
    test_trv_mapping_and_c3()
    test_physical_min_flow_and_c9_c14()
    test_d12_and_e8_gates()
    test_monotonicity_fd_and_clamp_polish()
    test_slow_device_fallback_and_gil_yields()
    test_zero_ulp_unactuated_parity_and_optimizer_hook()
    print("ALL R13-NZONE-P4 TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
