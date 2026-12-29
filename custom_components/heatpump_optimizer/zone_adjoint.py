"""Exact two-level reverse-mode discrete adjoint for Stage B joint (P, u) solves.

Evaluates a single consistent C^1-smooth objective (J_tilde, grad J_tilde) over
compressor power ``P_space`` and block-constant per-zone valve openings ``u_ctrl``,
sharing ``StepOperators`` and plant constants with ``zone_physics`` and
``valve_store``. Sharp physics stays in ``zone_physics.simulate_nzone`` for
candidate selection outside L-BFGS-B.

Pure: no Home Assistant import and no runtime import of ``thermal_model``.
"""
from __future__ import annotations

import math
import time
from collections.abc import Sequence
from dataclasses import dataclass
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import numpy as np
from scipy.optimize import minimize

from . import cop_law
from .batchmath import rounded_hinge
from .const import WOOD_TANK_MAX_TEMP, WOOD_TANK_MIN_MARGIN
from .emitters import BENT_MIN_K, buffer_capacity, zone_conductances
from .valve_store import (
    CHARGE_OFFSET_MIN_K,
    CLOSED_THERMOSTAT_PART,
    EMITTER_EXPONENT,
    EMITTER_REF_DT_K,
    SecondSource,
    SourceStep,
    StepLimits,
    charging_outlet_c,
    coupling_phi,
    coupling_spread_k,
    direct_limits,
    tanks_coupled,
)
from .zone_groups import ZoneArrays, zone_arrays, zone_temperatures
from .zone_physics import StepOperators, _Horizon, nzone_setup
from .zone_solver import zone_table

if TYPE_CHECKING:
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
    from .zone_solver import ZoneStageBInputs

_SOFTMIN_K: float = 0.05
_LSE_TAU_KW: float = 0.02
_COMFORT_FLOOR_L1: float = 2.0
_COMFORT_PULL: float = 0.025


def _softplus_sig(z: np.ndarray, delta: float) -> tuple[np.ndarray, np.ndarray]:
    """Overflow-safe ``(softplus(z, delta), sigmoid(z / delta))``."""
    val = np.maximum(z, 0.0) + delta * np.log1p(np.exp(-np.abs(z) / delta))
    t = np.clip(z / delta, -500.0, 500.0)
    sig = np.where(t >= 0.0, 1.0 / (1.0 + np.exp(-t)), np.exp(t) / (1.0 + np.exp(t)))
    return val, sig


def _softmin_grad(a: float, b: float, delta: float) -> tuple[float, float, float]:
    """Overflow-safe ``(softmin(a, b), d/da, d/db)``."""
    val = min(a, b) - delta * math.log1p(math.exp(-abs(a - b) / delta))
    t = max(-500.0, min(500.0, (b - a) / delta))
    da = 1.0 / (1.0 + math.exp(-t)) if t >= 0.0 else math.exp(t) / (1.0 + math.exp(t))
    return val, da, 1.0 - da


def _softmax_grad(a: float, b: float, delta: float) -> tuple[float, float, float]:
    """Overflow-safe ``(softmax(a, b), d/da, d/db)`` via ``-softmin(-a, -b)``."""
    neg, da, db = _softmin_grad(-a, -b, delta)
    return -neg, da, db


def _lse_peak(p: np.ndarray, tau: float) -> tuple[float, np.ndarray]:
    """Log-sum-exp smooth peak and its exact gradient (softmax)."""
    m = float(np.max(p))
    shifted = np.exp(np.clip((p - m) / tau, -500.0, 0.0))
    total = float(np.sum(shifted))
    return m + tau * math.log(total), shifted / total


def _bent_emitter_fwd(
    ua_open: np.ndarray,
    leakage: np.ndarray,
    u_i: np.ndarray,
    dT: np.ndarray,
    beta: float,
    delta_e: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Smooth bent radiator delivery and exact ``(dq/ddT, dq/du)``."""
    ua_act = ua_open * (leakage + (1.0 - leakage) * u_i)
    e, sig = _softplus_sig(dT, delta_e)
    pow_b = np.ones_like(e) if beta == 0.0 else np.power(e / EMITTER_REF_DT_K, beta)
    base = e * pow_b
    return ua_act * base, (1.0 + beta) * ua_act * pow_b * sig, ua_open * (1.0 - leakage) * base


def _tank_charge_fwd(
    p: ThermalParameters, rate_raw: float, pump_kw: float, t_buf: float,
    c_buf: float, dt: float, crossed: float | None,
) -> tuple[float, float, tuple[float, float, float, float], tuple[float, float, float, float]]:
    """``tank_charge_rate`` with exact piecewise partials w.r.t. ``(rate_raw, pump_kw, t_buf, crossed)``."""
    per_h = dt if dt > 1e-6 else 1e-6
    cap = max(0.0, p.buffer_max_temp - t_buf) / per_h
    dcap = (0.0, 0.0, -1.0 / per_h if p.buffer_max_temp > t_buf else 0.0, 0.0)
    if p.pump_max_outlet_c is not None:
        kept = pump_kw if crossed is None else pump_kw - crossed
        opt_a = rate_raw - kept / c_buf
        opt_b = (p.pump_max_outlet_c - t_buf) / per_h
        cap2 = opt_a if opt_a >= opt_b else opt_b
        dcap2 = (
            (1.0, -1.0 / c_buf, 0.0, 1.0 / c_buf if crossed is not None else 0.0)
            if opt_a >= opt_b else (0.0, 0.0, -1.0 / per_h, 0.0)
        )
        if cap2 < cap:
            cap, dcap = cap2, dcap2
    if rate_raw <= cap:
        return rate_raw, 0.0, (1.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0)
    dref = (c_buf * (1.0 - dcap[0]), -c_buf * dcap[1], -c_buf * dcap[2], -c_buf * dcap[3])
    return cap, (rate_raw - cap) * c_buf, dcap, dref


def _buf_draw_fwd(
    c_buf: float, dt: float, charge: float, loss: float, t_buf: float, floor_temp: float, drawn: float,
) -> tuple[float, bool, float, float, float]:
    """Buffer energy bound for ``drawn``: ``(scale, scaled, avail_raw, r_buf, drawn_eff)``."""
    r_buf = t_buf - floor_temp
    avail_raw = charge - loss + c_buf * max(0.0, r_buf) / dt
    avail = max(0.0, avail_raw)
    scaled = drawn > avail and drawn > 0.0
    return (avail / drawn if scaled else 1.0), scaled, avail_raw, r_buf, (avail if scaled else drawn)


def _tank_rev_head(
    ctx: AdjointContext, lam_buf: float, lam_ref: float,
    dr: tuple[float, float, float, float], dref: tuple[float, float, float, float],
) -> tuple[float, float, float, float]:
    """Common reverse head of ``_tank_charge_fwd``."""
    lam_r = lam_buf * ctx.dt
    return (
        lam_r * dr[0] + lam_ref * dref[0],
        lam_r * dr[1] + lam_ref * dref[1],
        lam_buf + lam_r * dr[2] + lam_ref * dref[2],
        lam_r * dr[3] + lam_ref * dref[3],
    )


def _buf_scale_rev(
    ctx: AdjointContext, lam_qem: np.ndarray, q_in: np.ndarray, q_scaled: np.ndarray,
    drawn: float, scaled: bool, scale: float, fi: int, r_buf: float, avail_raw: float,
    lam_deff: float, lam_ch: float, lam_loss: float, lam_bp: float, lam_node: np.ndarray,
) -> tuple[np.ndarray, float, float, float]:
    """Common reverse step for ``tank_bounded_draw`` proportional scaling."""
    if not scaled:
        return lam_qem + lam_deff, lam_ch, lam_loss, lam_bp
    lam_av = lam_deff + float(np.dot(lam_qem, q_in)) / drawn
    lam_out = lam_qem * scale - float(np.dot(lam_qem, q_scaled)) / drawn
    if avail_raw > 0.0:
        lam_ch += lam_av
        lam_loss -= lam_av
        if r_buf > 0.0:
            inv = lam_av * (ctx.c_buf / ctx.dt)
            lam_bp += inv
            lam_node[fi] -= inv
    return lam_out, lam_ch, lam_loss, lam_bp


def _map_cop_and_grad(
    p: ThermalParameters, out_i: float, supply_c: float, lift_needed: bool,
) -> tuple[float, float]:
    """Bilinear ``cop_map`` value and derivative w.r.t. ``supply_c``."""
    assert p.cop_map is not None
    xo, ys, z = p.cop_map.grid
    o = float(np.clip(out_i, xo[0], xo[-1]))
    sc = float(np.clip(supply_c, ys[0], ys[-1]))
    i = int(np.clip(np.searchsorted(xo, o, side="right") - 1, 0, len(xo) - 2))
    j = int(np.clip(np.searchsorted(ys, sc, side="right") - 1, 0, len(ys) - 2))
    wo = (o - float(xo[i])) / float(xo[i + 1] - xo[i])
    low = float(z[j, i]) * (1.0 - wo) + float(z[j, i + 1]) * wo
    high = float(z[j + 1, i]) * (1.0 - wo) + float(z[j + 1, i + 1]) * wo
    span = float(ys[j + 1] - ys[j])
    ws = (sc - float(ys[j])) / span
    val = low * (1.0 - ws) + high * ws
    if not lift_needed:
        return val, 0.0
    if supply_c > float(ys[-1]):
        ratio, dratio = _carnot_and_grad(p.cop_reference_temp, p.cop_reference_temp, supply_c, float(ys[-1]))
        return val * ratio, val * dratio
    if float(ys[0]) < supply_c < float(ys[-1]):
        return val, (high - low) / span
    return val, 0.0


def _carnot_and_grad(rating_c: float, t_out_c: float, flow_c: float, ref_c: float) -> tuple[float, float]:
    """``cop_law.carnot_ratio`` value and derivative w.r.t. ``flow_c``."""
    low = rating_c - (1.0 - 0.3) / 0.025
    t_out = max(low, min(rating_c, t_out_c)) + 273.15
    lift = flow_c + 273.15 - t_out
    denom = max(lift, 1.0)
    carnot_ref = (ref_c + 273.15) / max(ref_c + 273.15 - t_out, 1.0)
    raw = ((flow_c + 273.15) / denom) / carnot_ref
    if raw <= cop_law.CARNOT_RATIO_FLOOR:
        return cop_law.CARNOT_RATIO_FLOOR, 0.0
    dr = (-t_out / (denom * denom)) / carnot_ref if lift > 1.0 else 0.0
    return raw, dr


def _cop_and_grad(
    p: ThermalParameters, base_cop: float, out_i: float, curve_i: float | None,
    t_buf: float, throttled: bool,
) -> tuple[float, float]:
    """COP and ``dCOP/dT_buf`` matching ``ThermalModel._batch_cop`` exactly."""
    tank_carnot = throttled and p.cop_flow_carnot
    t_out = float(charging_outlet_c(t_buf, p.charge_offset_space_k, p.pump_max_outlet_c)) if tank_carnot else t_buf
    dt_out = 0.0 if (
        tank_carnot and p.charge_offset_space_k >= CHARGE_OFFSET_MIN_K
        and p.pump_max_outlet_c is not None and t_buf + p.charge_offset_space_k >= p.pump_max_outlet_c
    ) else 1.0
    if p.cop_map is not None:
        if tank_carnot or curve_i is not None:
            raw_map, dmap = _map_cop_and_grad(p, out_i, t_out if tank_carnot else float(curve_i or 0.0), tank_carnot)
            raw, draw = raw_map * base_cop, dmap * base_cop * dt_out
        else:
            raw, draw = p.cop_nominal * base_cop, 0.0
    elif tank_carnot and t_out > p.cop_flow_reference_temp:
        ratio, dratio = _carnot_and_grad(p.cop_reference_temp, out_i, t_out, p.cop_flow_reference_temp)
        raw, draw = base_cop * ratio, base_cop * dratio * dt_out
    else:
        raw, draw = base_cop, 0.0
    return (raw, draw) if raw > 1.0 else (1.0, 0.0)


def _pump_heat_fwd(
    p: ThermalParameters, base_cop: float, out_i: float, curve_i: float | None,
    p_i: float, dhw_i: float, t_buf: float, throttled: bool,
) -> tuple[float, float, float]:
    """``(Q_pump, dQ/dP_i, dQ/dT_buf)`` matching ``delivered_heat_kw``."""
    cop, dcop_tb = _cop_and_grad(p, base_cop, out_i, curve_i, t_buf, throttled)
    if not p.cop_partload_derate:
        return cop * p_i, cop, dcop_tb * p_i
    band = p.max_electrical_power - p.min_electrical_power
    if band > 0.0:
        x_raw = (p_i + dhw_i - p.min_electrical_power) / band
        x = min(max(x_raw, 0.0), 1.0)
        factor = 1.0 - p.cop_partload_derate * x
        df_dp = -p.cop_partload_derate / band if 0.0 < x_raw < 1.0 else 0.0
    else:
        factor, df_dp = 1.0, 0.0
    prod = cop * factor
    if cop >= 1.0 and prod < 1.0:
        return p_i, 1.0, 0.0
    return prod * p_i, prod + p_i * cop * df_dp, p_i * dcop_tb * factor


def _coupling_fwd(
    p: ThermalParameters, q_pump: float, t_buf: float, t_wood: float, c_buf: float, c_w: float, dt: float,
) -> tuple[float, tuple[float, float, float]]:
    """``coupling_flux_kw`` and exact partials w.r.t. ``(q_pump, t_buf, t_wood)``."""
    if not tanks_coupled(p):
        return 0.0, (0.0, 0.0, 0.0)
    offset, ceil = p.charge_offset_space_k, p.pump_max_outlet_c
    phi, spread = coupling_phi(p, c_buf, c_w), coupling_spread_k(offset)
    out = float(charging_outlet_c(t_buf, offset, ceil))
    dout = 0.0 if (offset >= CHARGE_OFFSET_MIN_K and ceil is not None and t_buf + offset >= ceil) else 1.0
    k_f = phi / spread
    flux = k_f * q_pump * (out - t_wood)
    c_eq = c_buf * c_w / (c_buf + c_w)
    bound = c_eq * (t_buf - t_wood) / dt
    room = (WOOD_TANK_MAX_TEMP - t_wood) * c_w / dt
    val, grad = flux, (k_f * (out - t_wood), k_f * q_pump * dout, -k_f * q_pump)
    if bound < val:
        val, grad = bound, (0.0, c_eq / dt, -c_eq / dt)
    if room < val:
        val, grad = room, (0.0, 0.0, -c_w / dt)
    return (val, grad) if val > 0.0 else (0.0, (0.0, 0.0, 0.0))


def _wood_share_fwd(
    t_wood: float, t_buf: float, flow_set: float, floor_temp: float, margin: float = WOOD_TANK_MIN_MARGIN,
) -> tuple[float, float, float, float]:
    """``_wood_share_vec`` scalar value and partials w.r.t. ``(t_wood, t_buf, floor_temp)``."""
    if t_wood >= flow_set:
        return 1.0, 0.0, 0.0, 0.0
    if t_buf > flow_set:
        d = t_buf - t_wood
        f_w = (t_buf - flow_set) / d
        useful = max(0.0, t_wood - floor_temp)
        span_raw = flow_set - floor_temp
        span = max(span_raw, 1e-6)
        raw = f_w * useful / span
        if not 0.0 < raw < 1.0:
            return min(1.0, max(0.0, raw)), 0.0, 0.0, 0.0
        du_tw = 1.0 if t_wood > floor_temp else 0.0
        du_tf = -1.0 if t_wood > floor_temp else 0.0
        ds_tf = -1.0 if span_raw > 1e-6 else 0.0
        return (
            raw,
            ((t_buf - flow_set) / (d * d) * useful + f_w * du_tw) / span,
            ((flow_set - t_wood) / (d * d) * useful) / span,
            (f_w * du_tf * span - f_w * useful * ds_tf) / (span * span),
        )
    m = max(margin, 1e-6)
    h_raw, u_raw = (t_wood - t_buf) / m, (t_wood - flow_set + margin) / m
    hotter, usable = min(1.0, max(0.0, h_raw)), min(1.0, max(0.0, u_raw))
    hd_raw, wd = flow_set - t_buf, flow_set - t_wood
    hd = max(0.0, hd_raw)
    den_raw = hd + wd
    den = max(den_raw, 1e-6)
    hs = hd / den
    prod = usable * hs
    if hotter >= prod:
        return (hotter, 1.0 / m, -1.0 / m, 0.0) if 0.0 < h_raw < 1.0 else (hotter, 0.0, 0.0, 0.0)
    du_tw = 1.0 / m if 0.0 < u_raw < 1.0 else 0.0
    dhd_tb = -1.0 if hd_raw > 0.0 else 0.0
    dden_tb = dhd_tb if den_raw > 1e-6 else 0.0
    dden_tw = -1.0 if den_raw > 1e-6 else 0.0
    dhs_tb = (dhd_tb * den - hd * dden_tb) / (den * den)
    dhs_tw = (-hd * dden_tw) / (den * den)
    return prod, du_tw * hs + usable * dhs_tw, usable * dhs_tb, 0.0


@dataclass(frozen=True)
class AdjointObjective:
    """Objective weights, bounds, and terminal prices for the smooth adjoint."""

    energy_prices: np.ndarray
    target_c: np.ndarray
    min_c: np.ndarray
    max_c: np.ndarray
    comfort_band_c: np.ndarray
    comfort_weight: float = 10.0
    price_weight: float = 1.0
    comfort_width_k: float = 0.05
    breach_price: float = _COMFORT_FLOOR_L1
    pull_weight: float = _COMFORT_PULL
    refused_penalty: float = 0.0
    valve_smooth_weight: float = 0.0
    u_prev: np.ndarray | None = None
    capacity_price: float = 0.0
    terminal_price_per_kwh_th: float = 0.0
    terminal_caps_c: np.ndarray | None = None
    terminal_buf_cap_c: float | None = None
    terminal_buf_survival: float = 1.0
    source_cost: np.ndarray | None = None
    min_flow_weight: float = 0.0
    min_flow_shares: np.ndarray | None = None
    rho_min_flow: float = 0.0
    beta: float = EMITTER_EXPONENT
    delta_e: float = BENT_MIN_K
    delta_s: float = _SOFTMIN_K
    dhw_power_kw: np.ndarray | None = None


@dataclass(frozen=True)
class AdjointContext:
    """Precomputed LTI operators and horizon metadata (built once per solve)."""

    params: ThermalParameters
    zones: ZoneArrays
    ops: StepOperators
    rise: np.ndarray
    sky: _Horizon
    curve: list[float]
    curve_cop: list[float | None]
    base_cop: list[float]
    limits: StepLimits | None
    lift: SecondSource | None
    throttled: bool
    two_tank: bool
    n_steps: int
    n_sub: int
    dt_outer: float
    dt: float
    block_of: np.ndarray
    n_ctrl: int
    ua_open: np.ndarray
    ua_total: float
    leakage: np.ndarray
    c_buf: float
    c_wood: float
    c_nodes: np.ndarray
    cost_weights: np.ndarray
    x0: np.ndarray
    t_buf0: float
    t_wood0: float | None
    store_below_kw: np.ndarray | None
    phi_t: tuple[np.ndarray, ...]
    gain_em: tuple[np.ndarray, ...]
    gain_em_t: tuple[np.ndarray, ...]


def build_adjoint_context(
    model: ThermalModel,
    start: ThermalState,
    weather: WeatherSeries,
    n_steps: int,
    dt_hours: float,
    *,
    valve_targets: Sequence[float | None] | np.ndarray | None = None,
    hours: Sequence[float] | np.ndarray | None = None,
    dt_valve_hours: float = 0.5,
    zone_leakage: np.ndarray | float = CLOSED_THERMOSTAT_PART,
    held: bool = True,
) -> AdjointContext:
    """Precompute ``StepOperators`` and weather/COP constants once per solve."""
    p = model.params
    zones = zone_arrays(p.zones)
    k = len(zones.c_air)
    sky, throttled, two_tank, lift, curve, n_sub, dt, ops, rise3 = nzone_setup(
        model, start, weather, n_steps, dt_hours, valve_targets, hours)
    hum = [None] * n_steps if weather.humidity is None else np.asarray(weather.humidity, dtype=float)[:n_steps].tolist()
    base_cop, curve_cop = _step_cop_constants(model, sky.outdoor, hum, throttled)
    steps_per_block = max(1, round(max(dt_hours, dt_valve_hours) / dt_hours))
    block_of = np.arange(n_steps, dtype=np.intp) // steps_per_block
    n_ctrl = int(block_of[-1]) + 1 if n_steps else 0
    ua_open = np.asarray(zone_conductances(p), dtype=np.float64)
    leak = np.full(k, float(zone_leakage)) if np.ndim(zone_leakage) == 0 else np.asarray(zone_leakage, dtype=np.float64)
    air, slab = zone_temperatures(p, start)
    x0 = np.concatenate([air, slab[ops.slabs]]).astype(np.float64)
    c_nodes = np.concatenate([zones.c_air, zones.c_slab[ops.slabs]]).astype(np.float64)
    heated = zones.heated
    phi_t = tuple(np.ascontiguousarray(ops.phi[i].T) for i in range(n_steps))
    gain_em = tuple(np.ascontiguousarray(ops.gain[i][:, heated]) for i in range(n_steps))
    gain_em_t = tuple(np.ascontiguousarray(g.T) for g in gain_em)
    below = None if weather.store_below_kw is None else np.asarray(weather.store_below_kw, dtype=np.float64)
    return AdjointContext(
        p, zones, ops, rise3[:, :, 0], sky, curve, curve_cop, base_cop,
        direct_limits(p, dt, held) if not throttled else None, lift, throttled, two_tank,
        n_steps, n_sub, dt_hours, dt, block_of, n_ctrl, ua_open, float(np.sum(ua_open)), leak,
        buffer_capacity(p), p.wood_tank_thermal_mass, c_nodes,
        np.array([z.cost_weight for z in zone_table(p)], dtype=np.float64),
        x0, float(start.buffer_tank_temperature),
        None if start.wood_tank_temperature is None else float(start.wood_tank_temperature),
        below, phi_t, gain_em, gain_em_t,
    )


def _step_cop_constants(
    model: ThermalModel, outdoor: Sequence[float], humidity: Sequence[float | None], throttled: bool,
) -> tuple[list[float], list[float | None]]:
    p = model.params
    bases: list[float] = []
    curves: list[float | None] = []
    for out_i, hum_i in zip(outdoor, humidity):
        der = model._derate_factor(out_i, hum_i) if p.defrost_derate is not None else 1.0
        curve_i = model.curve_flow_temp(out_i) if p.flow_curve_cop and not p.cop_flow_carnot else None
        if p.cop_map is not None:
            base = p.cop_scale * (1.0 if p.cop_map.includes_defrost else der)
        else:
            fac = min(1.5, max(0.3, 1.0 + 0.025 * (out_i - p.cop_reference_temp)))
            base = p.cop_nominal * fac * p.cop_scale * der
            if not (throttled and p.cop_flow_carnot) and curve_i is not None:
                base *= model.flow_lift_factor(out_i, curve_i)
        bases.append(float(base))
        curves.append(curve_i)
    return bases, curves


def _unvalved_sub_fwd(
    ctx: AdjointContext, i: int, x: np.ndarray, t_buf: float, p_i: float, dhw_i: float, u_i: np.ndarray,
) -> tuple[np.ndarray, float, float, tuple[Any, ...]]:
    q_pump, dq_dp, dq_dtb = _pump_heat_fwd(ctx.params, ctx.base_cop[i], ctx.sky.outdoor[i], ctx.curve_cop[i], p_i, dhw_i, t_buf, False)
    dua_du = ctx.ua_open * (1.0 - ctx.leakage)
    ua_act = ctx.ua_open * (ctx.leakage + (1.0 - ctx.leakage) * u_i)
    ua_sum = float(np.sum(ua_act))
    w = ua_act / ua_sum if ua_sum > 0.0 else ctx.zones.emitter_share
    q_in = q_pump + ctx.sky.ext[i]
    q_raw = w * q_in
    loss = ctx.params.buffer_tank_heat_loss_coefficient * (t_buf - ctx.params.buffer_room_temp)
    t_buf_n = t_buf - loss / ctx.c_buf * ctx.dt
    lim = ctx.limits
    if lim is None or q_pump <= 0.0:
        return q_raw, t_buf_n, 0.0, ("u", w, ua_sum, dua_du, q_in, q_pump, dq_dp, dq_dtb, None)
    room = lim.ceiling_c - x[ctx.zones.heated]
    pos_room = np.maximum(room, 0.0)
    g_k = np.minimum(ua_act, ctx.zones.c_node / ctx.dt)
    exc = w * q_pump - g_k * pos_room
    mask = exc > 0.0
    if not np.any(mask):
        return q_raw, t_buf_n, 0.0, ("u", w, ua_sum, dua_du, q_in, q_pump, dq_dp, dq_dtb, None)
    over = np.where(mask, exc, 0.0)
    dpos_dn = np.where(room > 0.0, -1.0, 0.0)
    dg_dua = np.where(ua_act * ctx.dt <= ctx.zones.c_node, 1.0, 0.0)
    return q_raw - over, t_buf_n, float(np.sum(over)), ("u", w, ua_sum, dua_du, q_in, q_pump, dq_dp, dq_dtb, mask, pos_room, g_k, dg_dua, dpos_dn)


def _unvalved_sub_rev(
    ctx: AdjointContext, tape: tuple[Any, ...], lam_qem: np.ndarray, lam_buf: float, lam_ref: float,
) -> tuple[np.ndarray, float, float, np.ndarray]:
    if tape[8] is None:
        _, w, ua_sum, dua_du, q_in, _, dq_dp, dq_dtb, _ = tape
        lam_w = lam_qem * q_in
        lam_qp = float(np.dot(lam_qem, w))
        lam_ua: Any = (lam_w - float(np.dot(lam_w, w))) / ua_sum if ua_sum > 0.0 else 0.0
        lam_buf_p = lam_buf * (1.0 - ctx.params.buffer_tank_heat_loss_coefficient / ctx.c_buf * ctx.dt) + lam_qp * dq_dtb
        return np.zeros_like(dua_du), lam_buf_p, lam_qp * dq_dp, np.asarray(lam_ua * dua_du, dtype=np.float64)
    _, w, ua_sum, dua_du, q_in, q_pump, dq_dp, dq_dtb, mask, pos_room, g_k, dg_dua, dpos_dn = tape
    lam_exc = np.where(mask, lam_ref - lam_qem, 0.0)
    lam_w = lam_qem * q_in + lam_exc * q_pump
    lam_qp = float(np.dot(lam_qem, w) + np.dot(lam_exc, w))
    lam_ua = -lam_exc * dg_dua * pos_room + ((lam_w - float(np.dot(lam_w, w))) / ua_sum if ua_sum > 0.0 else 0.0)
    lam_node = -lam_exc * g_k * dpos_dn
    lam_buf_p = lam_buf * (1.0 - ctx.params.buffer_tank_heat_loss_coefficient / ctx.c_buf * ctx.dt) + lam_qp * dq_dtb
    return lam_node, lam_buf_p, lam_qp * dq_dp, np.asarray(lam_ua * dua_du, dtype=np.float64)


def _buf_step_fwd(
    ctx: AdjointContext, i: int, node: np.ndarray, q_pump: float, t_buf: float, q_store_req: np.ndarray,
) -> tuple[np.ndarray, float, float, tuple[Any, ...]]:
    p = ctx.params
    drawn, charge = float(np.sum(q_store_req)), q_pump + ctx.sky.ext[i]
    loss = p.buffer_tank_heat_loss_coefficient * (t_buf - p.buffer_room_temp)
    fi = int(np.argmin(node))
    scale, scaled, av_raw, r_buf, d_eff = _buf_draw_fwd(ctx.c_buf, ctx.dt, charge, loss, t_buf, float(node[fi]), drawn)
    stores = q_store_req * scale
    rate, ref, dr, dref = _tank_charge_fwd(p, (charge - d_eff - loss) / ctx.c_buf, q_pump, t_buf, ctx.c_buf, ctx.dt, None)
    return stores, t_buf + rate * ctx.dt, ref, (q_store_req, stores, drawn, scaled, scale, fi, r_buf, av_raw, dr, dref)


def _buf_step_rev(
    ctx: AdjointContext, lam_qem: np.ndarray, lam_buf: float, lam_ref: float, buf_tape: tuple[Any, ...],
) -> tuple[np.ndarray, np.ndarray, float, float]:
    q_in, stores, drawn, scaled, scale, fi, r_buf, av_raw, dr, dref = buf_tape
    lam_rr, lam_qp, lam_bp, _ = _tank_rev_head(ctx, lam_buf, lam_ref, dr, dref)
    inv_c = lam_rr / ctx.c_buf
    lam_node = np.zeros_like(q_in)
    lam_req, lam_ch, lam_loss, lam_bp = _buf_scale_rev(
        ctx, lam_qem, q_in, stores, drawn, scaled, scale, fi, r_buf, av_raw, -inv_c, inv_c, -inv_c, lam_bp, lam_node)
    lam_bp += lam_loss * ctx.params.buffer_tank_heat_loss_coefficient
    return lam_req, lam_node, lam_bp, lam_qp + lam_ch


def _valved_single_fwd(
    ctx: AdjointContext, obj: AdjointObjective, i: int, x: np.ndarray, t_buf: float, p_i: float, dhw_i: float, u_i: np.ndarray,
) -> tuple[np.ndarray, float, float, tuple[Any, ...]]:
    q_pump, dq_dp, dq_dtb = _pump_heat_fwd(ctx.params, ctx.base_cop[i], ctx.sky.outdoor[i], ctx.curve_cop[i], p_i, dhw_i, t_buf, True)
    mixed, dmix_tb, _ = _softmin_grad(t_buf, ctx.curve[i], obj.delta_s)
    inlet = np.where(ctx.zones.bypasses_valve, t_buf, mixed)
    din_tb = np.where(ctx.zones.bypasses_valve, 1.0, dmix_tb)
    node = x[ctx.zones.heated]
    q_raw, dq_dt, dq_du = _bent_emitter_fwd(ctx.ua_open, ctx.leakage, u_i, inlet - node, obj.beta, obj.delta_e)
    q_em, tb_n, ref, buf_tape = _buf_step_fwd(ctx, i, node, q_pump, t_buf, q_raw)
    return q_em, tb_n, ref, ("v1", dq_dp, dq_dtb, din_tb, dq_dt, dq_du, buf_tape)


def _valved_single_rev(
    ctx: AdjointContext, tape: tuple[Any, ...], lam_qem: np.ndarray, lam_buf: float, lam_ref: float,
) -> tuple[np.ndarray, float, float, np.ndarray]:
    _, dq_dp, dq_dtb, din_tb, dq_dt, dq_du, buf_tape = tape
    lam_qr, lam_node, lam_bp, lam_qp = _buf_step_rev(ctx, lam_qem, lam_buf, lam_ref, buf_tape)
    lam_in = lam_qr * dq_dt
    return lam_node - lam_in, lam_bp + float(np.dot(lam_in, din_tb)) + lam_qp * dq_dtb, lam_qp * dq_dp, lam_qr * dq_du


def _lift_split(
    flow_c: float, node: np.ndarray, t_buf: float, src: SourceStep, design_dt: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    lift_c = flow_c if src.hold_temp_c is None else max(flow_c, src.hold_temp_c)
    sr = src.design_spread_k / design_dt
    span = lift_c - (flow_c - np.maximum(0.0, flow_c - node) * sr)
    pos_span = span > 0.0
    safe_span = np.where(pos_span, span, 1.0)
    share = np.where(pos_span, (min(t_buf, lift_c) - (lift_c - span)) / safe_span, 1.0)
    return (
        share,
        np.where(pos_span & (t_buf < lift_c), 1.0 / safe_span, 0.0),
        np.where(pos_span, (share - 1.0) * np.where(flow_c > node, sr, 0.0) / safe_span, 0.0),
    )


def _valved_source_fwd(
    ctx: AdjointContext, obj: AdjointObjective, i: int, src: SourceStep,
    x: np.ndarray, t_buf: float, p_i: float, dhw_i: float, u_i: np.ndarray,
) -> tuple[np.ndarray, float, float, float, tuple[Any, ...]]:
    p, flow_c, node = ctx.params, ctx.curve[i], x[ctx.zones.heated]
    q_pump, dq_dp, dq_dtb = _pump_heat_fwd(p, ctx.base_cop[i], ctx.sky.outdoor[i], ctx.curve_cop[i], p_i, dhw_i, t_buf, True)
    q_raw, dq_dt, dq_du = _bent_emitter_fwd(ctx.ua_open, ctx.leakage, u_i, flow_c - node, obj.beta, obj.delta_e)
    share, dsh_tb, dsh_dn = _lift_split(flow_c, node, t_buf, src, p.emitter_design_delta_t_floored)
    st0 = share * q_raw
    src0 = q_raw - st0
    tot_src = float(np.sum(src0))
    clipped = tot_src > src.capacity_kw and tot_src > 0.0
    clip_f = src.capacity_kw / tot_src if clipped else 1.0
    src1 = src0 * clip_f
    pos_sum = (st0 + src1) > 0.0
    stores, tb_n, ref, buf_tape = _buf_step_fwd(ctx, i, node, q_pump, t_buf, np.where(pos_sum, st0, -src1))
    tape = ("vs", dq_dp, dq_dtb, dq_dt, dq_du, q_raw, share, dsh_tb, dsh_dn, tot_src, clipped, clip_f, src1, pos_sum, buf_tape)
    return stores + src1, tb_n, ref, float(np.sum(src1)), tape


def _valved_source_rev(
    ctx: AdjointContext, tape: tuple[Any, ...], lam_qem: np.ndarray, lam_buf: float, lam_ref: float, lam_src_cost: float,
) -> tuple[np.ndarray, float, float, np.ndarray]:
    _, dq_dp, dq_dtb, dq_dt, dq_du, q_raw, share, dsh_tb, dsh_dn, tot_src, clipped, clip_f, src1, pos_sum, buf_tape = tape
    lam_st1, lam_node, lam_bp, lam_qp = _buf_step_rev(ctx, lam_qem, lam_buf, lam_ref, buf_tape)
    lam_st0 = np.where(pos_sum, lam_st1, 0.0)
    lam_src1 = lam_qem + lam_src_cost + np.where(pos_sum, 0.0, -lam_st1)
    lam_src0 = lam_src1 * clip_f - float(np.dot(lam_src1, src1)) / tot_src if clipped else lam_src1
    lam_sh = (lam_st0 - lam_src0) * q_raw
    lam_qr = lam_st0 * share + lam_src0 * (1.0 - share)
    return lam_node - lam_qr * dq_dt + lam_sh * dsh_dn, lam_bp + float(np.dot(lam_sh, dsh_tb)) + lam_qp * dq_dtb, lam_qp * dq_dp, lam_qr * dq_du


def _valved_two_tank_fwd(
    ctx: AdjointContext, obj: AdjointObjective, i: int, x: np.ndarray,
    t_buf: float, t_wood: float, p_i: float, dhw_i: float, u_i: np.ndarray,
) -> tuple[np.ndarray, float, float, float, float, tuple[Any, ...]]:
    p, node = ctx.params, x[ctx.zones.heated]
    q_pump, dq_dp, dq_dtb = _pump_heat_fwd(p, ctx.base_cop[i], ctx.sky.outdoor[i], ctx.curve_cop[i], p_i, dhw_i, t_buf, True)
    sup, dsup_tw, dsup_tb = _softmax_grad(t_wood, t_buf, obj.delta_s)
    mixed, dmix_sup, _ = _softmin_grad(sup, ctx.curve[i], obj.delta_s)
    q_raw, dq_dt, dq_du = _bent_emitter_fwd(ctx.ua_open, ctx.leakage, u_i, mixed - node, obj.beta, obj.delta_e)
    drawn = float(np.sum(q_raw))
    fi = int(np.argmin(node))
    ft = float(node[fi])
    per_h = ctx.dt if ctx.dt > 1e-6 else 1e-6
    q_loss = p.buffer_tank_heat_loss_coefficient * (t_buf - p.buffer_room_temp)
    q_wloss = p.wood_tank_heat_loss_coefficient * (t_wood - p.tank_room_temp)
    w, dw_tw, dw_tb, dw_tf = _wood_share_fwd(t_wood, t_buf, ctx.curve[i], ft)
    av_w_raw = ctx.sky.ext[i] - q_wloss + ctx.c_wood * max(0.0, t_wood - ft) / per_h
    w_ask, av_w = w * drawn, max(0.0, av_w_raw)
    w_draw, w_cap = min(w_ask, av_w), av_w < w_ask
    rem = drawn - w_draw
    _, _, av_b_raw, rb_f, _ = _buf_draw_fwd(ctx.c_buf, per_h, q_pump, q_loss, t_buf, ft, rem)
    av_b = max(0.0, av_b_raw)
    b_draw, b_cap = min(rem, av_b), av_b < rem
    delivered = w_draw + b_draw
    scaled = delivered < drawn and drawn > 0.0
    scale = delivered / drawn if scaled else 1.0
    q_em = q_raw * scale
    joined, djoin = _coupling_fwd(p, q_pump, t_buf, t_wood, ctx.c_buf, ctx.c_wood, ctx.dt)
    rate_b = (q_pump - delivered - q_loss + w_draw - joined) / ctx.c_buf
    rate_w = (ctx.sky.ext[i] + joined - w_draw - q_wloss) / ctx.c_wood
    w_max = max(0.0, WOOD_TANK_MAX_TEMP - t_wood) / per_h
    held_w, w_clamped = min(rate_w, w_max), rate_w > w_max
    rate_b_c, b_ref, dr, dref = _tank_charge_fwd(p, rate_b, q_pump, t_buf, ctx.c_buf, ctx.dt, joined)
    tape = (
        "v2", dq_dp, dq_dtb, dmix_sup * dsup_tw, dmix_sup * dsup_tb, dq_dt, dq_du,
        q_raw, q_em, drawn, scaled, scale, fi, t_wood - ft, rb_f,
        w, dw_tw, dw_tb, dw_tf, av_w_raw, w_cap, av_b_raw, b_cap, djoin, w_clamped, t_wood, per_h, dr, dref,
    )
    return q_em, t_buf + rate_b_c * ctx.dt, t_wood + held_w * ctx.dt, b_ref, (rate_w - held_w) * ctx.c_wood, tape


def _valved_two_tank_rev(
    ctx: AdjointContext, tape: tuple[Any, ...],
    lam_qem: np.ndarray, lam_buf: float, lam_wood: float, lam_ref: float, lam_wref: float,
) -> tuple[np.ndarray, float, float, float, np.ndarray]:
    (
        _, dq_dp, dq_dtb, dmix_tw, dmix_tb, dq_dt, dq_du,
        q_raw, q_em, drawn, scaled, scale, fi, rw_f, rb_f,
        w, dw_tw, dw_tb, dw_tf, av_w_raw, w_cap, av_b_raw, b_cap, djoin, w_clamped, t_wood, per_h, dr, dref,
    ) = tape
    p = ctx.params
    lam_brr, lam_qp, lam_bp, lam_jn = _tank_rev_head(ctx, lam_buf, lam_ref, dr, dref)
    lam_rw = lam_wood * ctx.dt
    lam_wr = lam_wref * ctx.c_wood if w_clamped else lam_rw
    lam_wp = lam_wood + ((lam_wref * ctx.c_wood - lam_rw) / per_h if w_clamped and WOOD_TANK_MAX_TEMP > t_wood else 0.0)
    lam_qp += lam_brr / ctx.c_buf
    lam_qloss = -lam_brr / ctx.c_buf
    lam_deliv = -lam_brr / ctx.c_buf + (float(np.dot(lam_qem, q_raw)) / drawn if scaled else 0.0)
    lam_wdraw = lam_brr / ctx.c_buf - lam_wr / ctx.c_wood
    lam_qwloss = -lam_wr / ctx.c_wood
    lam_jn += lam_wr / ctx.c_wood - lam_brr / ctx.c_buf
    lam_qr = lam_qem * scale - (float(np.dot(lam_qem, q_em)) / drawn if scaled else 0.0)
    lam_node = np.zeros_like(q_raw)
    lam_rem, lam_avb = (0.0, lam_deliv) if b_cap else (lam_deliv, 0.0)
    lam_wdraw += lam_deliv - lam_rem
    if av_b_raw > 0.0:
        lam_qp += lam_avb
        lam_qloss -= lam_avb
        if rb_f > 0.0:
            lam_bp += lam_avb * ctx.c_buf / per_h
            lam_node[fi] -= lam_avb * ctx.c_buf / per_h
    lam_wask, lam_avw = (0.0, lam_wdraw) if w_cap else (lam_wdraw, 0.0)
    lam_w, lam_drawn = lam_wask * drawn, lam_rem + lam_wask * w
    if av_w_raw > 0.0:
        lam_qwloss -= lam_avw
        if rw_f > 0.0:
            lam_wp += lam_avw * ctx.c_wood / per_h
            lam_node[fi] -= lam_avw * ctx.c_wood / per_h
    lam_qr += lam_drawn
    lam_qp += lam_jn * djoin[0]
    lam_bp += lam_jn * djoin[1] + lam_qloss * p.buffer_tank_heat_loss_coefficient
    lam_wp += lam_jn * djoin[2] + lam_qwloss * p.wood_tank_heat_loss_coefficient
    lam_in = lam_qr * dq_dt
    lam_node -= lam_in
    lam_in_sum = float(np.sum(lam_in))
    lam_bp += lam_in_sum * dmix_tb + lam_w * dw_tb + lam_qp * dq_dtb
    lam_wp += lam_in_sum * dmix_tw + lam_w * dw_tw
    lam_node[fi] += lam_w * dw_tf
    return lam_node, lam_bp, lam_wp, lam_qp * dq_dp, lam_qr * dq_du


def _hinge_scalar(over: float, width: float) -> tuple[float, float]:
    """Scalar ``(rounded_hinge(over, width), derivative)`` with zero array allocation."""
    if width <= 0.0:
        return (over, 1.0) if over > 0.0 else (0.0, 0.0)
    half = 0.5 * width
    if over <= -half:
        return 0.0, 0.0
    if over >= half:
        return over, 1.0
    t = over + half
    return (t * t) / (2.0 * width), t / width


def _hinge_and_grad(z: np.ndarray, width: float) -> tuple[np.ndarray, np.ndarray]:
    half = 0.5 * max(width, 0.0)
    return rounded_hinge(z, width), (np.clip((z + half) / width, 0.0, 1.0) if width > 0.0 else (z > 0.0).astype(float))


def _comfort_cost_grad(
    ctx: AdjointContext, obj: AdjointObjective, airs: np.ndarray,
) -> tuple[float, np.ndarray]:
    """Vectorized comfort cost and gradient over ``[n, K]`` end-of-step air temps."""
    w, cw = obj.comfort_weight, ctx.cost_weights
    h_u, dh_u = _hinge_and_grad(obj.min_c - airs, obj.comfort_width_k)
    h_o, dh_o = _hinge_and_grad(airs - obj.max_c, obj.comfort_width_k)
    diff = (airs - obj.target_c) / obj.comfort_band_c
    val = float(
        w * (obj.breach_price * np.sum(h_u) + 10.0 * np.sum(cw * h_u * h_u) + 5.0 * np.sum(cw * h_o * h_o))
        + obj.pull_weight * w * np.sum(cw * diff * diff)
    )
    grad = (
        -w * (obj.breach_price * dh_u + 20.0 * cw * h_u * dh_u)
        + w * 10.0 * cw * h_o * dh_o
        + 2.0 * obj.pull_weight * w * cw * diff / obj.comfort_band_c
    )
    return val, grad


def _min_flow_step(ctx: AdjointContext, obj: AdjointObjective, u_i: np.ndarray) -> tuple[float, np.ndarray]:
    if obj.min_flow_weight <= 0.0:
        return 0.0, np.zeros_like(u_i)
    val = 0.0
    grad: np.ndarray | None = None
    if obj.min_flow_shares is not None:
        h, dh = _hinge_scalar(1.0 - float(np.dot(obj.min_flow_shares, u_i)), 0.05)
        if h > 0.0:
            val += obj.min_flow_weight * h * h
            grad = -2.0 * obj.min_flow_weight * h * dh * obj.min_flow_shares
    if obj.rho_min_flow > 0.0 and ctx.ua_total > 0.0:
        ua_act = ctx.ua_open * (ctx.leakage + (1.0 - ctx.leakage) * u_i)
        h2, dh2 = _hinge_scalar(obj.rho_min_flow - float(np.sum(ua_act)) / ctx.ua_total, 0.02)
        if h2 > 0.0:
            val += obj.min_flow_weight * h2 * h2
            term = -2.0 * obj.min_flow_weight * h2 * dh2 * (ctx.ua_open * (1.0 - ctx.leakage) / ctx.ua_total)
            grad = term if grad is None else grad + term
    return val, np.zeros_like(u_i) if grad is None else grad


def _terminal_cost_grad(
    ctx: AdjointContext, obj: AdjointObjective, x_n: np.ndarray, t_buf_n: float,
) -> tuple[float, np.ndarray, float]:
    val, lam_x, lam_b = 0.0, np.zeros_like(x_n), 0.0
    price = obj.terminal_price_per_kwh_th
    if price > 0.0 and obj.terminal_caps_c is not None:
        mask = x_n < obj.terminal_caps_c
        val += price * float(np.sum(ctx.c_nodes * np.where(mask, obj.terminal_caps_c - x_n, 0.0)))
        lam_x = np.where(mask, -price * ctx.c_nodes, 0.0)
    if price > 0.0 and ctx.params.buffer_is_store and obj.terminal_buf_cap_c is not None and t_buf_n < obj.terminal_buf_cap_c:
        coef = price * obj.terminal_buf_survival * ctx.params.buffer_tank_thermal_mass
        val += coef * (obj.terminal_buf_cap_c - t_buf_n)
        lam_b = -coef
    return val, lam_x, lam_b


def _init_ctrl_grads(
    ctx: AdjointContext, obj: AdjointObjective, p_arr: np.ndarray, u_arr: np.ndarray,
) -> tuple[float, np.ndarray, np.ndarray]:
    g_p = obj.price_weight * obj.energy_prices * ctx.dt_outer
    cost = float(np.sum(g_p * p_arr))
    if obj.capacity_price > 0.0 and ctx.n_steps > 0:
        peak, dpeak = _lse_peak(p_arr, _LSE_TAU_KW)
        cost += obj.capacity_price * obj.price_weight * peak
        g_p = g_p + obj.capacity_price * obj.price_weight * dpeak
    g_u_ctrl = np.zeros_like(u_arr)
    if obj.valve_smooth_weight > 0.0 and ctx.n_ctrl > 1:
        diff = u_arr[1:] - u_arr[:-1]
        cost += obj.valve_smooth_weight * float(np.sum(diff * diff))
        g_u_ctrl[1:] += 2.0 * obj.valve_smooth_weight * diff
        g_u_ctrl[:-1] -= 2.0 * obj.valve_smooth_weight * diff
    if obj.valve_smooth_weight > 0.0 and obj.u_prev is not None and ctx.n_ctrl > 0:
        d0 = u_arr[0] - obj.u_prev
        cost += obj.valve_smooth_weight * float(np.sum(d0 * d0))
        g_u_ctrl[0] += 2.0 * obj.valve_smooth_weight * d0
    return cost, g_p, g_u_ctrl


def _outer_below_fwd(
    ctx: AdjointContext, obj: AdjointObjective, i: int, t_buf: float,
) -> tuple[float, float, tuple[float, float, float] | None]:
    if ctx.store_below_kw is None:
        return t_buf, 0.0, None
    below_i = float(ctx.store_below_kw[0, i] if ctx.store_below_kw.ndim == 2 else ctx.store_below_kw[i])
    bkw = max(0.0, below_i)
    rb, bref, drb, drefb = _tank_charge_fwd(ctx.params, bkw / ctx.c_buf, bkw, t_buf, ctx.c_buf, ctx.dt_outer, None)
    pen = obj.refused_penalty * ctx.dt_outer
    return t_buf + rb * ctx.dt_outer, obj.refused_penalty * bref * ctx.dt_outer, (drb[2], drefb[2], pen)


def evaluate_smooth_and_grad(
    ctx: AdjointContext,
    obj: AdjointObjective,
    p_space: np.ndarray,
    u_ctrl: np.ndarray,
) -> tuple[float, np.ndarray, np.ndarray]:
    """Evaluate consistent ``(J_tilde, grad_P, grad_u_ctrl)`` via two-level reverse tape."""
    n, k = ctx.n_steps, len(ctx.ua_open)
    p_arr = np.asarray(p_space, dtype=np.float64)
    u_arr = np.asarray(u_ctrl, dtype=np.float64)
    dhw = np.zeros(n) if obj.dhw_power_kw is None else obj.dhw_power_kw
    cost, g_p, g_u_ctrl = _init_ctrl_grads(ctx, obj, p_arr, u_arr)
    x, t_buf, t_wood = ctx.x0.copy(), ctx.t_buf0, ctx.t_wood0
    tape: list[list[tuple[Any, ...]]] = []
    below_tape: list[tuple[float, float, float] | None] = []
    g_u_step = np.zeros((n, k), dtype=np.float64)
    end_airs = np.empty((n, k), dtype=np.float64)
    for i in range(n):
        u_i = u_arr[ctx.block_of[i]]
        src_i = None if ctx.lift is None else ctx.lift.at(i)
        sub_tape: list[tuple[Any, ...]] = []
        for _ in range(ctx.n_sub):
            q_em, t_buf, t_wood, ref, wref, src_kw, rec = _substep_fwd(ctx, obj, i, src_i, x, t_buf, t_wood, float(p_arr[i]), float(dhw[i]), u_i)
            x = ctx.ops.phi[i] @ x + ctx.gain_em[i] @ q_em + ctx.rise[i]
            cost += obj.refused_penalty * (ref + wref) * ctx.dt + (
                obj.price_weight * float(obj.source_cost[i]) * src_kw * ctx.dt if src_kw > 0.0 and obj.source_cost is not None else 0.0
            )
            sub_tape.append(rec)
        t_buf, b_cost, b_rec = _outer_below_fwd(ctx, obj, i, t_buf)
        cost += b_cost
        below_tape.append(b_rec)
        if obj.min_flow_weight > 0.0:
            mf_c, mf_g = _min_flow_step(ctx, obj, u_i)
            cost += mf_c
            g_u_step[i] += mf_g
        end_airs[i] = x[:k]
        tape.append(sub_tape)
    c_val, c_grads = _comfort_cost_grad(ctx, obj, end_airs)
    term_c, lam_x, lam_buf = _terminal_cost_grad(ctx, obj, x, t_buf)
    cost += c_val + term_c
    lam_wood = 0.0
    lam_ref = obj.refused_penalty * ctx.dt
    for i in range(n - 1, -1, -1):
        lam_x[:k] += c_grads[i]
        bt = below_tape[i]
        if bt is not None:
            lam_buf = lam_buf + lam_buf * ctx.dt_outer * bt[0] + bt[2] * bt[1]
        lam_src = obj.price_weight * float(obj.source_cost[i]) * ctx.dt if obj.source_cost is not None else 0.0
        for rec in reversed(tape[i]):
            lam_qem = ctx.gain_em_t[i] @ lam_x
            lam_x = ctx.phi_t[i] @ lam_x
            lam_node, lam_buf, lam_wood, dp_s, du_s = _substep_rev(ctx, rec, lam_qem, lam_buf, lam_wood, lam_ref, lam_src)
            lam_x[ctx.zones.heated] += lam_node
            g_p[i] += dp_s
            g_u_step[i] += du_s
    np.add.at(g_u_ctrl, ctx.block_of, g_u_step)
    return cost, g_p, g_u_ctrl


def _substep_fwd(
    ctx: AdjointContext, obj: AdjointObjective, i: int, src: SourceStep | None,
    x: np.ndarray, t_buf: float, t_wood: float | None, p_i: float, dhw_i: float, u_i: np.ndarray,
) -> tuple[np.ndarray, float, float | None, float, float, float, tuple[Any, ...]]:
    if not ctx.throttled:
        q_em, tb, ref, rec = _unvalved_sub_fwd(ctx, i, x, t_buf, p_i, dhw_i, u_i)
        return q_em, tb, t_wood, ref, 0.0, 0.0, rec
    if ctx.two_tank and t_wood is not None:
        q_em, tb, tw, ref, wref, rec = _valved_two_tank_fwd(ctx, obj, i, x, t_buf, t_wood, p_i, dhw_i, u_i)
        return q_em, tb, tw, ref, wref, 0.0, rec
    if src is not None:
        q_em, tb, ref, src_kw, rec = _valved_source_fwd(ctx, obj, i, src, x, t_buf, p_i, dhw_i, u_i)
        return q_em, tb, t_wood, ref, 0.0, src_kw, rec
    q_em, tb, ref, rec = _valved_single_fwd(ctx, obj, i, x, t_buf, p_i, dhw_i, u_i)
    return q_em, tb, t_wood, ref, 0.0, 0.0, rec


def _substep_rev(
    ctx: AdjointContext, rec: tuple[Any, ...], lam_qem: np.ndarray, lam_buf: float, lam_wood: float,
    lam_ref: float, lam_src: float,
) -> tuple[np.ndarray, float, float, float, np.ndarray]:
    kind = rec[0]
    if kind == "u":
        lam_node, lam_bp, dp, du = _unvalved_sub_rev(ctx, rec, lam_qem, lam_buf, lam_ref)
        return lam_node, lam_bp, lam_wood, dp, du
    if kind == "v1":
        lam_node, lam_bp, dp, du = _valved_single_rev(ctx, rec, lam_qem, lam_buf, lam_ref)
        return lam_node, lam_bp, lam_wood, dp, du
    if kind == "vs":
        lam_node, lam_bp, dp, du = _valved_source_rev(ctx, rec, lam_qem, lam_buf, lam_ref, lam_src)
        return lam_node, lam_bp, lam_wood, dp, du
    return _valved_two_tank_rev(ctx, rec, lam_qem, lam_buf, lam_wood, lam_ref, lam_ref)


class _DeadlineReached(Exception):
    pass


class _AdjointRunner:
    """Callable objective wrapper tracking best iterate, deadline, and GIL yields."""

    def __init__(
        self, ctx: AdjointContext, obj: AdjointObjective, x0: np.ndarray,
        deadline_s: float | None, yield_every: int,
    ) -> None:
        self.ctx = ctx
        self.obj = obj
        self.n = ctx.n_steps
        self.n_ctrl = ctx.n_ctrl
        self.k = len(ctx.ua_open)
        self.best_val = float("inf")
        self.best_x = x0.copy()
        self.evals = 0
        self.deadline_s = deadline_s
        self.yield_every = yield_every
        self.t0 = time.monotonic()

    def __call__(self, x: np.ndarray[tuple[int], np.dtype[np.float64]]) -> tuple[float, np.ndarray]:
        self.evals += 1
        if self.k >= 8 and self.yield_every > 0 and self.evals % self.yield_every == 0:
            time.sleep(0.002)
        if self.deadline_s is not None and time.monotonic() - self.t0 > self.deadline_s:
            raise _DeadlineReached
        val, gp, gu = evaluate_smooth_and_grad(self.ctx, self.obj, x[:self.n], x[self.n:].reshape(self.n_ctrl, self.k))
        if val < self.best_val:
            self.best_val, self.best_x = val, x.copy()
        return val, np.concatenate([gp, gu.ravel()])


def solve_joint_adjoint(
    ctx: AdjointContext,
    obj: AdjointObjective,
    p_init: np.ndarray,
    u_init: np.ndarray,
    p_bounds: Sequence[tuple[float, float]],
    u_bounds: Sequence[tuple[float, float]],
    *,
    maxiter: int = 60,
    maxfun: int | None = None,
    deadline_s: float | None = None,
    yield_every: int = 25,
) -> tuple[np.ndarray, np.ndarray, float, int]:
    """Minimize ``J_tilde(P, u)`` via L-BFGS-B with exact reverse-mode adjoint gradient."""
    n, n_ctrl, k = ctx.n_steps, ctx.n_ctrl, len(ctx.ua_open)
    x0: np.ndarray[tuple[int], np.dtype[np.float64]] = np.concatenate(
        [np.asarray(p_init, dtype=np.float64), np.asarray(u_init, dtype=np.float64).ravel()]
    )
    bounds = list(p_bounds) + list(u_bounds)
    runner = _AdjointRunner(ctx, obj, x0, deadline_s, yield_every)
    try:
        res = (
            minimize(runner, x0, method="L-BFGS-B", jac=True, bounds=bounds, options={"maxiter": maxiter})
            if maxfun is None
            else minimize(runner, x0, method="L-BFGS-B", jac=True, bounds=bounds, options={"maxiter": maxiter, "maxfun": maxfun})
        )
        sol = res.x if float(res.fun) <= runner.best_val else runner.best_x
        fval = min(float(res.fun), runner.best_val)
    except _DeadlineReached:
        sol, fval = runner.best_x, runner.best_val
    return sol[:n].copy(), sol[n:].reshape(n_ctrl, k).copy(), fval, runner.evals


def _sharp_objective(
    model: ThermalModel,
    start: ThermalState,
    weather: WeatherSeries,
    ctx: AdjointContext,
    obj: AdjointObjective,
    valve_targets: Sequence[float | None] | np.ndarray | None,
    step_hours: Sequence[float] | np.ndarray | None,
    power: np.ndarray,
    u_full: np.ndarray,
) -> float:
    from .zone_physics import simulate_nzone

    p_vec = np.asarray(power, dtype=np.float64)
    q_hp = (p_vec * np.asarray(ctx.base_cop, dtype=np.float64))[None, :]

    def _pump_heat(step: int, _buf: np.ndarray, _lim: Any) -> np.ndarray:
        return np.asarray(q_hp[:, step], dtype=np.float64)

    run = simulate_nzone(
        model, start, _pump_heat, weather, (1, ctx.n_steps), ctx.dt_outer,
        valve_targets=valve_targets, hours=step_hours, limits=ctx.limits,
        zone_open=np.asarray(u_full, dtype=np.float64),
    )
    air = run.air[0, :, 1:].T
    cost = float(np.sum(p_vec * obj.energy_prices * ctx.dt_outer)) * obj.price_weight
    lo_b, hi_b = np.maximum(0.0, obj.min_c - air), np.maximum(0.0, air - obj.max_c)
    pull = np.maximum(0.0, obj.target_c - air) / np.maximum(obj.comfort_band_c, 1.0)
    cw = ctx.cost_weights[None, :]
    comfort = float(np.sum(cw * (
        obj.breach_price * (lo_b + hi_b) + lo_b * lo_b + hi_b * hi_b + obj.pull_weight * pull * pull
    ))) * obj.comfort_weight
    return cost + comfort


def _as_nk(arr: np.ndarray, n: int, k: int) -> np.ndarray:
    a = np.asarray(arr, dtype=np.float64)
    if a.shape == (n, k):
        return a.copy()
    if a.shape == (k, n):
        return a.T.copy()
    return np.broadcast_to(a.reshape(n, 1), (n, k)).copy()


def _zone_comfort_arrays(
    p: ThermalParameters,
    n: int,
    targets: np.ndarray,
    min_bounds: np.ndarray,
    max_bounds: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    k = len(p.zone_groups)
    tgt, lo, hi = _as_nk(targets, n, k), _as_nk(min_bounds, n, k), _as_nk(max_bounds, n, k)
    for idx, grp in enumerate(p.zone_groups):
        lo[:, idx] = lo[:, idx] if grp.comfort_min_c is None else grp.comfort_min_c
        hi[:, idx] = hi[:, idx] if grp.comfort_max_c is None else grp.comfort_max_c
        tgt[:, idx] = tgt[:, idx] if grp.comfort_day_c is None else grp.comfort_day_c
    return tgt, lo, hi


def default_stage_b_inputs(
    model: ThermalModel,
    start: ThermalState,
    weather: WeatherSeries,
    prices: np.ndarray,
    targets: np.ndarray,
    min_bounds: np.ndarray,
    max_bounds: np.ndarray,
    dt_hours: float,
    *,
    comfort_weight: float = 10.0,
    price_weight: float = 1.0,
    valve_targets: Sequence[float | None] | np.ndarray | None = None,
    step_hours: Sequence[float] | np.ndarray | None = None,
    p_init: np.ndarray | None = None,
    p_bounds: Sequence[tuple[float, float]] | None = None,
) -> ZoneStageBInputs | None:
    """Build ``ZoneStageBInputs`` backed by ``zone_adjoint`` iff any zone has an active ``climate`` slot."""
    from .zone_solver import AdjointObjective as SolverAdjointObjective
    from .zone_solver import ZoneStageBInputs, control_specs_from_groups

    p = model.params
    if not p.nzone_active or not any(
        g.actuation_slot is not None and g.actuation_slot.control_mode == "climate" for g in p.zone_groups
    ):
        return None
    n, k = len(prices), len(p.zone_groups)
    ctx = build_adjoint_context(
        model, start, weather, n, dt_hours, valve_targets=valve_targets, hours=step_hours, dt_valve_hours=dt_hours,
    )
    tgt, lo, hi = _zone_comfort_arrays(p, n, targets, min_bounds, max_bounds)
    obj = AdjointObjective(
        energy_prices=np.asarray(prices, dtype=np.float64),
        target_c=tgt, min_c=lo, max_c=hi, comfort_band_c=np.maximum(tgt - lo, 1.0),
        comfort_weight=comfort_weight, price_weight=price_weight,
    )
    u_alt: np.ndarray | None = None
    if p_init is not None and p_bounds is not None and n > 0:
        _, u_alt, _, _ = solve_joint_adjoint(
            ctx, obj, p_init, np.full((n, k), 0.75, dtype=np.float64), p_bounds, [(0.0, 1.0)] * (n * k), maxiter=2,
        )
    adapter = cast(
        SolverAdjointObjective,
        SimpleNamespace(
            value_and_grad=lambda power, u_full: evaluate_smooth_and_grad(ctx, obj, power, u_full),
            sharp_value=lambda power, u_full: _sharp_objective(
                model, start, weather, ctx, obj, valve_targets, step_hours, power, u_full
            ),
        ),
    )
    return ZoneStageBInputs(
        adjoint=adapter,
        controls=control_specs_from_groups(p.zone_groups),
        u_init_alt=u_alt,
    )
