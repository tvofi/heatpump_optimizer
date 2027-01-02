"""Deterministic physics metamorphic and dimensional-invariant oracle suite (B3.3).

Run standalone or via ``tests/features_model.py``::

    PYTHONPATH=tests/hastub:tests python3 tests/physics_metamorphic.py
    PYTHONPATH=tests/hastub:tests python3 tests/physics_metamorphic.py --verify-perturbations

Checks seven oracle families over seeded multi-day seasonal and DST-fold
trajectories, exercising real production symbols directly:

1. Dimensional round-trips (flow, power, energy/duration, temperature, price).
2. Flat-price zero-savings null control and savings accounting identity.
3. Monotonic price and outdoor-loss / heat-demand response.
4. Stepwise and cumulative first-law energy conservation across layouts.
5. Booked-vs-metered and scalar-vs-batch parity across layout x emitter cells.
6. Multi-day DST-fold safety across autumn repeated and spring skipped hours.
7. Rooms behind thermostats: far setpoints, batches, swapped rooms, a lower setpoint, heat delivered and refused.

Pre-existing flat-price defects found on ``origin/main`` are marked strict
``xfail`` so they stay visible without weakening any invariant.
"""
from __future__ import annotations

import argparse
import contextlib
import math
import subprocess
import sys
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest import mock
from zoneinfo import ZoneInfo

import numpy as np

if __name__ == "__main__":
    _TESTS_DIR = Path(__file__).resolve().parent
    _ROOT_DIR = _TESTS_DIR.parent
    for _p in (str(_TESTS_DIR / "hastub"), str(_TESTS_DIR), str(_ROOT_DIR / "custom_components")):
        if _p not in sys.path:
            sys.path.insert(0, _p)

import room_plant  # noqa: E402
from harness import Results  # noqa: E402
from profiles import house, solve_inputs, weather  # noqa: E402

from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import drift  # noqa: E402
from heatpump_optimizer import emitters  # noqa: E402
from heatpump_optimizer import external_heat  # noqa: E402
from heatpump_optimizer import flow_meter  # noqa: E402
from heatpump_optimizer import heat_energy  # noqa: E402
from heatpump_optimizer import inputs  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer import room_law  # noqa: E402
from heatpump_optimizer import tariff  # noqa: E402
from heatpump_optimizer import thermal_model as tm_mod  # noqa: E402
from heatpump_optimizer import valve_store  # noqa: E402
from heatpump_optimizer import zone_groups  # noqa: E402

_UTC = timezone.utc
_STHLM = ZoneInfo("Europe/Stockholm")
_NY = ZoneInfo("America/New_York")

PERTURBATIONS = (
    "flow-60x",
    "power-1000x",
    "sign-invert",
    "energy-sign-invert",
    "dst-wall-clock",
    "rooms-share-walks",
)


def _rel_close(a: float, b: float, rtol: float = 1e-11, atol: float = 1e-12) -> bool:
    """True when two finite scalars agree within relative/absolute tolerance."""
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= atol + rtol * max(abs(a), abs(b))


def _single_zone_equilibrium(params: tm_mod.ThermalParameters, target_c: float, outdoor_c: float) -> float:
    """Exact steady-state slab temperature for a single-zone unvalved house."""
    q_need = params.heat_loss_coefficient * (target_c - outdoor_c) - params.internal_gains
    return target_c + q_need / params.slab_heat_transfer


def _two_zone_equilibrium(
    model: tm_mod.ThermalModel, target_upper_c: float, outdoor_c: float
) -> tuple[float, float, float]:
    """Exact steady-state ``(q_thermal_kw, t_lower, t_slab)`` at ``target_upper_c``."""
    p = model.params
    r = p.radiator_power_fraction
    from heatpump_optimizer import zone_groups as zg_mod
    u_u, u_l = zg_mod.zone_loss(model, [0.0], [0.0])[0]
    g_u = p.internal_gains * p.upper_floor_area_ratio
    g_l = p.internal_gains * (1.0 - p.upper_floor_area_ratio)
    c = p.inter_zone_transfer
    mat = np.array([[r, c], [1.0 - r, -(u_l + c)]], dtype=float)
    rhs = np.array([
        u_u * (target_upper_c - outdoor_c) - g_u + c * target_upper_c,
        -g_l - u_l * outdoor_c - c * target_upper_c,
    ], dtype=float)
    q_th, t_lower = np.linalg.solve(mat, rhs)
    t_slab = t_lower + (1.0 - r) * q_th / p.slab_heat_transfer
    return float(q_th), float(t_lower), float(t_slab)



def _exact_step_mean_air(
    zones, u_eff: np.ndarray, air0: np.ndarray, slab0: np.ndarray,
    free_kw: np.ndarray, emit_kw: np.ndarray, outdoor_temp: float, dt_hours: float,
) -> np.ndarray:
    """Mean air temperature over ``[0, dt_hours]`` for the exact constant-input linear step (8-point Gauss-Legendre)."""
    k = len(zones.c_air)
    slabs = np.flatnonzero(zones.is_slab)
    n_tot = k + len(slabs)
    g = np.zeros((n_tot, n_tot))
    g[:k, :k] = -zones.conductance
    idx = np.arange(k)
    g[idx, idx] += u_eff + zones.conductance.sum(axis=1) + zones.k_slab
    s_idx = k + np.arange(len(slabs))
    g[slabs, s_idx] = g[s_idx, slabs] = -zones.k_slab[slabs]
    g[s_idx, s_idx] = zones.k_slab[slabs]
    c = np.concatenate([zones.c_air, zones.c_slab[slabs]])
    q = np.zeros(n_tot)
    q[:k] = free_kw + u_eff * outdoor_temp
    for j in range(k):
        q[zones.heated[j]] += emit_kw[j]
    x0 = np.concatenate([air0, slab0[slabs]])
    root = np.sqrt(c)
    rate, mode = np.linalg.eigh(g / (root[:, None] * root))
    nodes, weights = np.polynomial.legendre.leggauss(8)
    ts = 0.5 * dt_hours * (nodes + 1.0)
    mean_x = np.zeros(n_tot)
    for t, w in zip(ts, weights):
        dec = np.maximum(rate * t, np.finfo(np.float64).tiny)
        phi = (mode * np.exp(-dec)) @ mode.T * (root / root[:, None])
        gain = (mode * (-np.expm1(-dec) / dec * t)) @ mode.T / (root[:, None] * root)
        mean_x += 0.5 * w * (phi @ x0 + gain @ q)
    return mean_x[:k]


def _step_energy_residual(
    model: tm_mod.ThermalModel,
    state: tm_mod.ThermalState,
    nxt: tm_mod.ThermalState,
    *,
    electrical_power: float,
    outdoor_temp: float,
    wind_speed: float,
    precipitation: float,
    solar_radiation: float,
    dt_hours: float,
    external_heat_kw: float = 0.0,
    buffer_exo_kw: float = 0.0,
    hour_of_day: float | None = None,
) -> float:
    """First-law energy residual in kWh for one unsubdivided thermal step.

    Returns stored energy change minus net boundary inflows times ``dt_hours``.
    Internal transfers cancel identically across coupled stores.
    """
    from heatpump_optimizer import zone_groups as zg_mod
    p = model.params
    throttled = p.mixing_valve_mode in tm_mod.mixing_valve.THROTTLING_MODES
    two_tank = p.two_zone_enabled and throttled and valve_store.two_tank_active(p, state)
    cop = (
        model.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature if throttled else None)
        if p.two_zone_enabled or throttled
        else model.compute_cop(outdoor_temp)
    )
    q_pump = cop * tm_mod.heat_per_cop_kw(p, electrical_power)
    q_ext = max(0.0, external_heat_kw)
    q_solar = model.compute_solar_gain(solar_radiation)
    q_int = model.internal_gains_at(hour_of_day) if hour_of_day is not None else p.internal_gains
    q_src = model._step_source_kw
    q_buf_exo = buffer_exo_kw if throttled else 0.0
    q_buf_ref = model._step_buffer_refused
    q_wood_ref = model._step_wood_refused

    if p.two_zone_enabled:
        u_eff = zg_mod.zone_loss(model, [wind_speed], [precipitation])[0]
        zones = zg_mod.zone_arrays(p.zones)
        q_buf_loss_pre = p.buffer_tank_heat_loss_coefficient * (state.buffer_tank_temperature - p.buffer_room_temp)
        if throttled:
            # Infer actual emitter delivery per circuit from tank draw (exact mean requires emitter heat)
            flow_set = valve_store.nzone_flow_set(p, u_eff[None], [outdoor_temp], None)[0]
            circ = valve_store.zone_circuits(p)
            node = np.where(zones.is_slab, *zg_mod.zone_temperatures(p, state)[::-1])[:, None]
            tanks = (np.array([state.buffer_tank_temperature]),
                     np.array([state.wood_tank_temperature]) if two_tank and state.wood_tank_temperature is not None else None)
            charge = q_pump + (0.0 if two_tank else q_ext) + q_buf_exo
            got = valve_store.nzone_valve_delivery(p, circ, node, tanks, flow_set, (np.array([charge]), np.array([q_buf_loss_pre]), q_ext), dt_hours, None)
            emit_kw = got.stores[:, 0] + (0.0 if got.source is None else got.source[:, 0])
        else:
            emit_kw = zones.emitter_share * (q_pump + q_ext - q_buf_ref)
        free_kw = zones.solar_share * q_solar + zones.area_share * q_int
        air_mean = _exact_step_mean_air(zones, u_eff, *zg_mod.zone_temperatures(p, state), free_kw, emit_kw, outdoor_temp, dt_hours)
        q_env_loss = float(np.dot(u_eff, air_mean - outdoor_temp))
        d_e = (
            p.upper_floor_thermal_mass * (nxt.upper_floor_temperature - state.upper_floor_temperature)
            + p.lower_floor_thermal_mass * (nxt.lower_floor_temperature - state.lower_floor_temperature)
            + p.slab_thermal_mass * (nxt.slab_temperature - state.slab_temperature)
        )
        c_buf = valve_store.buffer_capacity(p)
        d_e += c_buf * (nxt.buffer_tank_temperature - state.buffer_tank_temperature)
        q_buf_loss = p.buffer_tank_heat_loss_coefficient * (state.buffer_tank_temperature - p.buffer_room_temp)
        q_wood_loss = 0.0
        if two_tank and state.wood_tank_temperature is not None and nxt.wood_tank_temperature is not None:
            d_e += p.wood_tank_thermal_mass * (nxt.wood_tank_temperature - state.wood_tank_temperature)
            q_wood_loss = p.wood_tank_heat_loss_coefficient * (state.wood_tank_temperature - p.tank_room_temp)
        q_net = q_pump + q_ext + q_solar + q_int + q_src + q_buf_exo - q_env_loss - q_buf_loss - q_wood_loss - q_buf_ref - q_wood_ref
        return float(d_e - q_net * dt_hours)

    u_arr = zg_mod.zone_loss(model, [wind_speed], [precipitation])[0]
    u_eff = float(u_arr[0])
    zones = zg_mod.zone_arrays(p.zones)
    if throttled:
        c_buf = valve_store.buffer_capacity(p)
        q_buf_loss_pre = p.buffer_tank_heat_loss_coefficient * (state.buffer_tank_temperature - p.buffer_room_temp)
        emit_1 = (q_pump + q_ext + q_src + q_buf_exo - q_buf_loss_pre - q_buf_ref
                  - c_buf * (nxt.buffer_tank_temperature - state.buffer_tank_temperature) / dt_hours)
        emit_kw = np.array([emit_1])
    else:
        emit_kw = zones.emitter_share * (q_pump + q_ext - q_buf_ref)
    free_kw = zones.solar_share * q_solar + zones.area_share * q_int
    air_mean = _exact_step_mean_air(zones, u_arr, *zg_mod.zone_temperatures(p, state), free_kw, emit_kw, outdoor_temp, dt_hours)
    q_env_loss = float(u_eff * (air_mean[0] - outdoor_temp))
    d_e = (
        p.room_thermal_mass * (nxt.room_temperature - state.room_temperature)
        + p.slab_thermal_mass * (nxt.slab_temperature - state.slab_temperature)
    )
    q_buf_loss = 0.0
    if throttled:
        c_buf = valve_store.buffer_capacity(p)
        d_e += c_buf * (nxt.buffer_tank_temperature - state.buffer_tank_temperature)
        q_buf_loss = p.buffer_tank_heat_loss_coefficient * (state.buffer_tank_temperature - p.buffer_room_temp)
    q_net = q_pump + q_ext + q_solar + q_int + q_src + q_buf_exo - q_env_loss - q_buf_loss - q_buf_ref
    return float(d_e - q_net * dt_hours)


def _check_dimensional_round_trips(rec: Results, rng: np.random.Generator) -> None:
    """Verify unit conversions, enthalpy equivalence, and duration scaling."""
    rec.section("physics oracles: dimensional round-trips")

    flows_m3h = rng.uniform(0.05, 5.0, size=16)
    flow_bad = []
    for q in flows_m3h:
        kg_s = inputs.normalize_flow_kg_s(float(q), "m³/h")
        l_h = inputs.normalize_flow_kg_s(float(q) * 1000.0, "L/h")
        l_min = inputs.normalize_flow_kg_s(float(q) * 1000.0 / 60.0, "L/min")
        l_s = inputs.normalize_flow_kg_s(float(q) * 1000.0 / 3600.0, "L/s")
        m3_s = inputs.normalize_flow_kg_s(float(q) / 3600.0, "m³/s")
        want_kg_s = float(q) * const.WATER_KG_PER_L * 1000.0 / 3600.0
        if any(v is None for v in (kg_s, l_h, l_min, l_s, m3_s)):
            flow_bad.append(("none", q))
            continue
        back_m3h = kg_s / (const.WATER_KG_PER_L * 1000.0 / 3600.0)
        if not (
            _rel_close(kg_s, want_kg_s)
            and _rel_close(back_m3h, float(q))
            and _rel_close(kg_s, l_h)
            and _rel_close(kg_s, l_min)
            and _rel_close(kg_s, l_s)
            and _rel_close(kg_s, m3_s)
        ):
            flow_bad.append((q, kg_s, want_kg_s, l_min, l_s))
    kg_h = inputs.normalize_flow_kg_s(3600.0, "kg/h")
    kg_min = inputs.normalize_flow_kg_s(60.0, "kg/min")
    kg_s_ref = inputs.normalize_flow_kg_s(1.0, "kg/s")
    mass_ok = (
        kg_h is not None and kg_min is not None and kg_s_ref is not None
        and _rel_close(kg_h, 1.0) and _rel_close(kg_min, 1.0) and _rel_close(kg_s_ref, 1.0)
    )
    rec.check(
        "flow units round-trip m³/h <-> kg/s and L/min/s/h consistently",
        not flow_bad and mass_ok and inputs.normalize_flow_kg_s(1.0, "gal/min") is None,
        f"bad={flow_bad[:2]} mass_ok={mass_ok}",
    )

    enthalpy_bad = []
    for _ in range(16):
        vol_l = float(rng.uniform(50.0, 500.0))
        dt_h = float(rng.choice((0.25, 0.5, 1.0, 2.0)))
        delta_t = float(rng.uniform(2.0, 25.0))
        t_ret = float(rng.uniform(18.0, 45.0))
        q_m3h = (vol_l / 1000.0) / dt_h
        flow_kg_s = inputs.normalize_flow_kg_s(q_m3h, "m³/h")
        p_kw = flow_meter.thermal_output_kw(flow_kg_s, t_ret + delta_t, t_ret)
        e_flow_kwh = None if p_kw is None else p_kw * dt_h
        e_tank_kwh = vol_l * const.WATER_SPECIFIC_HEAT * delta_t
        if e_flow_kwh is None or not _rel_close(e_flow_kwh, e_tank_kwh, rtol=1e-10):
            enthalpy_bad.append((vol_l, dt_h, delta_t, e_flow_kwh, e_tank_kwh))
    rec.check(
        "flow enthalpy kW*dt matches tank heat capacity V*c_p*dT",
        not enthalpy_bad,
        f"bad={enthalpy_bad[:2]}",
    )

    pos_kw = flow_meter.thermal_output_kw(0.25, 35.0, 30.0)
    neg_kw = flow_meter.thermal_output_kw(0.25, 30.0, 35.0)
    eq_kw = flow_meter.thermal_output_kw(0.25, 30.0, 30.0)
    stop_kw = flow_meter.thermal_output_kw(0.25, 35.0, 30.0, flow_meter.RUN_STOPPED)
    rec.check(
        "thermal_output_kw enforces positive supply-return sign and stop zero",
        pos_kw is not None and pos_kw > 0.0 and neg_kw is None and eq_kw is None and stop_kw == 0.0,
        f"pos={pos_kw} neg={neg_kw} eq={eq_kw} stop={stop_kw}",
    )

    powers_w = rng.uniform(25.0, 12000.0, size=16)
    pow_bad = []
    for p_w in powers_w:
        kw_from_w = inputs.normalize_power_kw(float(p_w), "W")
        kw_from_kw = inputs.normalize_power_kw(float(p_w) / 1000.0, "kW")
        kw_from_mw = inputs.normalize_power_kw(float(p_w) * 1e-6, "MW")
        kw_from_milli = inputs.normalize_power_kw(float(p_w) * 1000.0, "mW")
        if any(v is None for v in (kw_from_w, kw_from_kw, kw_from_mw, kw_from_milli)):
            pow_bad.append(("none", p_w))
            continue
        if not (
            _rel_close(kw_from_w, float(p_w) / 1000.0)
            and _rel_close(kw_from_w, kw_from_kw)
            and _rel_close(kw_from_w, kw_from_mw)
            and _rel_close(kw_from_w, kw_from_milli)
        ):
            pow_bad.append((p_w, kw_from_w, kw_from_kw))
    ext_ok = (
        external_heat.reading_of(50.0, "W") is False
        and external_heat.reading_of(500.0, "W") is True
        and external_heat.reading_of(0.5, "kW") is True
        and external_heat.reading_of(0.05, "kW") is False
        and inputs.normalize_power_kw(1.0, "BTU/h") is None
    )
    rec.check(
        "power units round-trip mW <-> W <-> kW <-> MW and match reading_of",
        not pow_bad and ext_ok,
        f"bad={pow_bad[:2]} ext_ok={ext_ok}",
    )

    dur_bad = []
    for _ in range(16):
        p_w = float(rng.uniform(100.0, 9000.0))
        dt_h = float(rng.choice((0.25, 0.5, 1.0, 2.0)))
        e_wh = inputs.normalize_energy_kwh(p_w * dt_h, "Wh")
        e_kwh = inputs.normalize_energy_kwh((p_w / 1000.0) * dt_h, "kWh")
        e_mwh = inputs.normalize_energy_kwh((p_w * 1e-6) * dt_h, "MWh")
        p_kw = inputs.normalize_power_kw(p_w, "W")
        if None in (e_wh, e_kwh, e_mwh, p_kw) or not (
            _rel_close(e_wh, p_kw * dt_h)
            and _rel_close(e_wh, e_kwh)
            and _rel_close(e_wh, e_mwh)
        ):
            dur_bad.append((p_w, dt_h, e_wh, p_kw))
    meter = heat_energy.HeatEnergyMeter()
    t0 = datetime(2026, 2, 1, 10, 0, tzinfo=_UTC)
    rate_kw = 3.2
    for step in range(5):
        at = t0 + timedelta(minutes=15 * step)
        meter.observe_counters(
            at, rate_kw * 0.25 * step, 1.0 * 0.25 * step,
            configured=True, cadence_h=0.25, bounds_h=(0.5, 1.25), max_heat_kw=12.0,
        )
        ev = meter.settle({"cop": True}, (rate_kw, 0.0), (None, at))
        if ev is not None:
            got = heat_energy.span_heat(ev, modelled_cop=3.2)
            meter_ok = got.heat_kw is not None and _rel_close(got.heat_kw, rate_kw) and _rel_close(ev.energy.hours, 1.0)
            break
    else:
        meter_ok = False
    fc_a = valve_store.fuel_cost(np.array([0.8, 1.2]), np.array([2.0, 1.0]), 0.25)
    fc_b = valve_store.fuel_cost(np.array([0.8, 1.2]), np.array([2.0, 1.0]), 0.5)
    rec.check(
        "energy/power duration consistency across units, HeatEnergyMeter, and fuel_cost",
        not dur_bad and meter_ok and _rel_close(fc_b, 2.0 * fc_a),
        f"bad={dur_bad[:2]} meter_ok={meter_ok} fc_a={fc_a} fc_b={fc_b}",
    )

    temps_c = rng.uniform(-30.0, 85.0, size=16)
    temp_bad = []
    for tc in temps_c:
        tf = tc * 9.0 / 5.0 + 32.0
        tk = tc + 273.15
        c_f = inputs.normalize_temperature_c(float(tf), "°F")
        c_k = inputs.normalize_temperature_c(float(tk), "K")
        c_c = inputs.normalize_temperature_c(float(tc), "°C")
        if None in (c_f, c_k, c_c) or not (_rel_close(c_f, float(tc)) and _rel_close(c_k, float(tc)) and c_c == float(tc)):
            temp_bad.append((tc, c_f, c_k, c_c))
    pr_bad = []
    for pr in rng.uniform(0.1, 10.0, size=8):
        p_kwh = inputs.normalize_price_per_kwh(float(pr), "SEK/kWh")
        p_mwh = inputs.normalize_price_per_kwh(float(pr) * 1000.0, "SEK/MWh")
        p_wh = inputs.normalize_price_per_kwh(float(pr) / 1000.0, "SEK/Wh")
        p_ore = inputs.normalize_price_per_kwh(float(pr) * 100.0, "öre/kWh")
        if None in (p_kwh, p_mwh, p_wh, p_ore) or not (
            _rel_close(p_kwh, float(pr)) and _rel_close(p_kwh, p_mwh)
            and _rel_close(p_kwh, p_wh) and _rel_close(p_kwh, p_ore)
        ):
            pr_bad.append((pr, p_kwh, p_mwh, p_wh, p_ore))
    rec.check(
        "temperature (°C/°F/K) and price (kWh/MWh/Wh/öre) units round-trip cleanly",
        not temp_bad and not pr_bad,
        f"temp_bad={temp_bad[:2]} pr_bad={pr_bad[:2]}",
    )


def _flat_case(two_zone: bool, valve: str, outdoor_c: float, flat_price: float, *, carnot: bool = False):
    """The optimizer and inputs of an 8-hour constant-weather flat-price day from equilibrium."""
    cfg = house(two_zone=two_zone, dhw=False, mixing_valve_mode=valve)
    params = tm_mod.ThermalParameters.from_config(cfg)
    params.dhw_enabled = False
    params.cop_flow_carnot = carnot
    model = tm_mod.ThermalModel(params)
    if two_zone:
        _, t_lower, t_slab = _two_zone_equilibrium(model, 21.0, outdoor_c)
        state = tm_mod.ThermalState(
            room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=t_lower,
            slab_temperature=t_slab, outdoor_temperature=outdoor_c, buffer_tank_temperature=40.0,
        )
    else:
        t_slab = _single_zone_equilibrium(params, 21.0, outdoor_c)
        state = tm_mod.ThermalState(
            room_temperature=21.0, slab_temperature=t_slab,
            outdoor_temperature=outdoor_c, buffer_tank_temperature=40.0,
        )
        if valve != "none":
            q_need = params.heat_loss_coefficient * (21.0 - outdoor_c) - params.internal_gains
            state.buffer_tank_temperature = valve_store.valve_hold_temperature(
                model, state, q_need, outdoor_c, 0.0, 0.0
            )
    opt = opt_mod.HeatPumpOptimizer(
        model,
        opt_mod.OptimizationConfig(
            horizon_hours=8.0, time_step_minutes=30.0,
            target_temp=21.0, comfort_temp_day=21.0, comfort_temp_night=21.0,
            min_temp=21.0, max_temp=21.0, comfort_weight=50.0, cycling_cost=0.0,
        ),
    )
    n = 16
    start = datetime(2026, 1, 15, tzinfo=_STHLM)
    return opt, solve_inputs(
        initial_state=state,
        prices=np.full(n, flat_price),
        outdoor_temps=np.full(n, outdoor_c),
        start_time=start,
    )


def _flat_solve(two_zone: bool, valve: str, outdoor_c: float, flat_price: float, *, carnot: bool = False):
    """Solve :func:`_flat_case`."""
    opt, inputs = _flat_case(two_zone, valve, outdoor_c, flat_price, carnot=carnot)
    return opt.optimize(inputs=inputs)


def _fixed_charge(outdoor_c: float, steps: int) -> tuple[dict[str, float], dict[str, float], str]:
    """What one fixed tank charge saves at a flat price: as production credits it, and control.

    Two fixed plans, no solve: hold the house, and hold it with the last
    ``steps`` steps at full power. The extra electricity is paid at the flat
    price; production credits the extra heat twice, in the savings settlement
    (``_deferred_energy_cost``) and in the objective (``_terminal_cost``). At a
    flat price heat bought early saves nothing, so either net saving above zero
    is an over-credit. The solver may or may not ship such a plan, by its BLAS
    kernel; these figures do not depend on it.

    The control prices each tank kelvin at the COP the simulation charges at
    that temperature (a fine midpoint sum), and the slab and room at the plain
    curve, each up to its cap, the objective's tank share times its survival.
    """
    price = 1.5
    opt, inputs = _flat_case(False, "smart_read", outdoor_c, price, carnot=True)
    model, p, state = opt.model, opt.model.params, inputs.state
    prices, outdoor = inputs.forecast.prices, inputs.forecast.outdoor_temps
    n, dt = len(prices), opt.config.dt_hours
    q_need = p.heat_loss_coefficient * (21.0 - outdoor_c) - p.internal_gains
    hold = np.full(n, q_need / model.compute_cop(outdoor_c))
    charge = hold.copy()
    charge[-steps:] = p.max_electrical_power
    runs = [
        model.simulate_trajectory(state, plan, tm_mod.WeatherSeries(outdoor_temps=outdoor), dt_hours=dt)
        for plan in (hold, charge)
    ]
    ends = [
        tm_mod.ThermalState(
            room_temperature=r[0][-1], slab_temperature=r[1][-1],
            outdoor_temperature=outdoor_c, buffer_tank_temperature=r[4][-1],
        )
        for r in runs
    ]
    paid = price * float(np.sum(charge - hold)) * dt
    caps = opt._settlement_caps(outdoor)
    terminal, _ = opt._terminal_cost(prices, outdoor)
    left = [terminal(r[0], r[1], r[2], r[3], r[4]) for r in runs]
    booked = {
        "settlement": -paid - opt._deferred_energy_cost(ends[0], ends[1], prices, outdoor, caps=caps),
        "objective": -paid - (left[1] - left[0]),
    }
    low, high = (min(e.buffer_tank_temperature, caps["buffer"]) for e in ends)
    kelvin = low + (np.arange(400) + 0.5) * (high - low) / 400
    tank = p.buffer_tank_thermal_mass * (high - low) * float(np.mean(
        [1.0 / model.marginal_cop(outdoor_c, "buffer", store_temp=float(t)) for t in kelvin]))
    mass = (
        p.slab_thermal_mass * (min(ends[1].slab_temperature, caps["slab"]) - min(ends[0].slab_temperature, caps["slab"]))
        + p.room_thermal_mass * (min(ends[1].room_temperature, caps["room"]) - min(ends[0].room_temperature, caps["room"]))
    ) / model.compute_cop(outdoor_c)
    survival = opt._buffer_survival(outdoor, None, caps["buffer"], None)
    control = {
        "settlement": price * (mass + tank) - paid,
        "objective": price * (mass + survival * tank) - paid,
    }
    return booked, control, f"out={outdoor_c:.0f} steps={steps} paid={paid:.3f} buf={low:.2f}->{high:.2f}"


def _held_drift(
    two_zone: bool, valve: str, outdoor_c: float, *, direct: bool = False,
    valve_target_c: float | None = None, sun_w_m2: float = 0.0,
) -> tuple[float, float, float]:
    """How far one hour of the thermostat moves its own held state, the floors' spread, and its need, kW."""
    opt, inputs = _flat_case(two_zone, valve, outdoor_c, 1.0, carnot=valve != "none")
    p = opt.model.params
    if direct:
        p.topology_layout_override = "valve_upper_direct_slab"
    if valve_target_c is not None:
        p.mixing_valve_target = valve_target_c
    calm = tm_mod.WeatherSeries(
        outdoor_temps=np.full(2, outdoor_c), wind_speeds=np.zeros(2), precipitation=np.zeros(2),
        solar_radiation=np.full(2, sun_w_m2))
    held = opt_mod._thermostat_held_state(opt.model, inputs.state, calm, 21.0, 0.5)
    power, end = opt._compute_baseline_power(calm, inputs.state, 0.5, np.full(2, 21.0))
    zones = ("upper_floor_temperature", "lower_floor_temperature", "slab_temperature")
    moved = max(abs(getattr(end, z) - getattr(held, z)) for z in zones)
    return moved, abs(held.upper_floor_temperature - held.lower_floor_temperature), float(power[0])


def _uncapped_two_floor(outdoor_c: float) -> tuple[float, float]:
    """A flat-price two-floor saving booked with no heat cap, and what its plan's cooler floors kept in.

    With every stored kWh settled, at both ends, a flat price leaves one way to
    save: lose less heat through the walls than the reference does.
    """
    opt, inputs = _flat_case(True, "none", outdoor_c, 1.5)
    model, real = opt.model, opt._deferred_energy_cost
    with mock.patch.object(opt, "_deferred_energy_cost", lambda *a, caps=None, **k: real(*a, **k)):
        res = opt.optimize(inputs=inputs)
    n, dt = len(res.power_schedule), opt.config.dt_hours
    calm = tm_mod.WeatherSeries(
        outdoor_temps=np.full(n, outdoor_c), wind_speeds=np.zeros(n), precipitation=np.zeros(n), solar_radiation=np.zeros(n))
    held = opt_mod._thermostat_held_state(model, inputs.state, calm, 21.0, dt)
    ref = model.simulate_trajectory(held, np.asarray(res.baseline_power_schedule), calm, dt_hours=dt)
    from heatpump_optimizer import zone_groups as zg_mod
    u_upper, u_lower = zg_mod.zone_loss(model, [0.0], [0.0])[0]
    ref_u, res_u = np.asarray(ref[2]), np.asarray(res.upper_temp_trajectory)
    ref_l, res_l = np.asarray(ref[3]), np.asarray(res.lower_temp_trajectory)
    kept = dt * (
        u_upper * float(np.sum(0.5 * (ref_u[:-1] + ref_u[1:] - res_u[:-1] - res_u[1:])))
        + u_lower * float(np.sum(0.5 * (ref_l[:-1] + ref_l[1:] - res_l[:-1] - res_l[1:]))))
    return res.predicted_savings, 1.5 * kept / model.compute_cop(outdoor_c)


def _check_flat_price_null_control(rec: Results, rng: np.random.Generator) -> None:
    """Verify flat-price zero-savings null control and savings bookkeeping."""
    rec.section("physics oracles: flat-price zero-savings null control")

    for label, outdoor_c in (("winter", float(rng.uniform(-6.0, 2.0))), ("shoulder", float(rng.uniform(4.0, 9.0)))):
        flat_price = float(rng.uniform(0.8, 2.5))
        res = _flat_solve(False, "none", outdoor_c, flat_price)
        acct = res.baseline_cost - res.predicted_cost - res.deferred_energy_cost - sum(res.fuel_cost.values())
        rec.check(
            f"flat-price 1z unvalved ({label}): savings ≈ 0 and accounting closes",
            abs(res.predicted_savings) <= 0.05
            and abs(res.savings_percentage) <= 0.5
            and abs(acct - res.predicted_savings) <= 1e-9,
            f"sav={res.predicted_savings:.5f} sav%={res.savings_percentage:.3f} acct_diff={acct - res.predicted_savings:.2e}",
        )

    res_v = _flat_solve(False, "smart_read", 0.0, 1.5, carnot=True)
    acct_v = res_v.baseline_cost - res_v.predicted_cost - res_v.deferred_energy_cost - sum(res_v.fuel_cost.values())
    rec.check(
        "flat-price 1z valved: savings accounting identity closes",
        abs(acct_v - res_v.predicted_savings) <= 1e-9,
        f"acct_diff={acct_v - res_v.predicted_savings:.2e}",
    )
    # Charging the store late costs a little standing loss and COP; it never pays at a flat price.
    rec.check(
        "flat-price 1z valved (carnot=True): stored heat is credited near the COP it was charged at",
        -0.35 <= res_v.predicted_savings <= 0.05,
        f"sav={res_v.predicted_savings:.4f} def={res_v.deferred_energy_cost:.4f} buf={res_v.buffer_temp_trajectory[0]:.2f}->{res_v.buffer_temp_trajectory[-1]:.2f}",
    )
    cells = [_fixed_charge(out, steps) for out in (-10.0, 0.0, 7.0) for steps in (1, 2, 4)]
    for term in ("settlement", "objective"):
        worst = max(cells, key=lambda c: c[0][term])
        rec.check(
            f"flat-price 1z valved: the {term} credits no fixed tank charge more than it cost (-10, 0, 7 C; 1, 2, 4 steps)",
            worst[0][term] <= 1e-9,
            f"worst sav={worst[0][term]:.4f} {worst[2]}",
        )
        off = max(cells, key=lambda c: abs(c[0][term] - c[1][term]))
        rec.check(
            f"flat-price 1z valved: the {term} prices a tank charge at the COP of each kelvin it spans",
            abs(off[0][term] - off[1][term]) <= 5e-3,
            f"worst booked={off[0][term]:.4f} control={off[1][term]:.4f} {off[2]}",
        )

    for label, valve, direct in (("no valve", "none", False), ("valve", "smart_read", False), ("slab shunt", "manual", True)):
        # A mild day, a winter day, and one past the pump, where the house has sagged to what the rating holds.
        moved, spread, power = (list(v) for v in zip(*(
            _held_drift(True, valve, out, direct=direct) for out in (12.0, 0.0, -32.0))))
        rec.check(
            f"two-floor held state ({label}): the reference's own step leaves it where it starts, floors apart",
            max(moved) <= 2e-3 and min(spread) > 0.02 and 0.1 < power[0] < power[1] < power[2] <= 6.0,
            f"moved={moved} K spread={spread} K power={power} kW",
        )
    one_circuit = {
        "radiators at the curve's top, the slab shunt's tank above it": _held_drift(True, "manual", -10.0, direct=True, valve_target_c=18.0),
        "sun-warmed floors, a circuit that draws nothing": _held_drift(True, "manual", 5.0, sun_w_m2=300.0, valve_target_c=18.0),
    }
    rec.check(
        "two-floor held state: steady where one circuit is capped or idle",
        all(moved <= 1e-6 and power > 0.0 for moved, _, power in one_circuit.values()),
        repr(one_circuit),
    )
    saved, kept = _uncapped_two_floor(0.0)
    rec.check(
        "flat-price 2z unvalved: with every stored kWh settled, the saving is the envelope loss avoided, within 0.05",
        abs(saved - kept) <= 2e-3 and abs(saved) <= 0.05,
        f"sav={saved:.4f} envelope={kept:.4f}",
    )

    res_2 = _flat_solve(True, "none", 0.0, 1.5)
    acct_2 = res_2.baseline_cost - res_2.predicted_cost - res_2.deferred_energy_cost - sum(res_2.fuel_cost.values())
    rec.check(
        "flat-price 2z unvalved: savings accounting identity closes",
        abs(acct_2 - res_2.predicted_savings) <= 1e-9,
        f"acct_diff={acct_2 - res_2.predicted_savings:.2e}",
    )
    rec.check(
        "flat-price 2z unvalved: a warmer start still held at the end is not debited",
        -0.15 <= res_2.predicted_savings <= 0.05,
        f"sav={res_2.predicted_savings:.4f} sav%={res_2.savings_percentage:.2f}% def={res_2.deferred_energy_cost:.4f}",
    )


def _check_monotonic_response(rec: Results, rng: np.random.Generator) -> None:
    """Verify monotonic price allocation and outdoor-loss thermal response."""
    rec.section("physics oracles: monotonic price and heat-demand response")

    cfg = house(two_zone=False, dhw=False, mixing_valve_mode="none")
    params = tm_mod.ThermalParameters.from_config(cfg)
    params.dhw_enabled = False
    model = tm_mod.ThermalModel(params)
    opt = opt_mod.HeatPumpOptimizer(
        model,
        opt_mod.OptimizationConfig(
            horizon_hours=8.0, time_step_minutes=30.0,
            target_temp=21.0, comfort_temp_day=21.0, comfort_temp_night=21.0,
            min_temp=17.0, max_temp=23.0, cycling_cost=0.0,
        ),
    )
    n = 16
    start = datetime(2026, 1, 15, tzinfo=_STHLM)
    ot = np.full(n, -4.0)
    pr0 = rng.uniform(0.6, 2.2, size=n)
    st = tm_mod.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-4.0)
    r0 = opt.optimize(inputs=solve_inputs(initial_state=st, prices=pr0, outdoor_temps=ot, start_time=start))
    pw0 = np.asarray(r0.power_schedule, dtype=float)
    active = np.nonzero(pw0 > 0.5)[0]
    price_bad = []
    for idx in active[:3]:
        pr1 = pr0.copy()
        pr1[idx] += 4.0
        r1 = opt.optimize(inputs=solve_inputs(initial_state=st, prices=pr1, outdoor_temps=ot, start_time=start))
        delta = float(r1.power_schedule[idx] - pw0[idx])
        if delta > 1e-3:
            price_bad.append((int(idx), float(pw0[idx]), float(r1.power_schedule[idx]), delta))
    rec.check(
        "raising electricity price in active slots never increases allocated power",
        len(active) >= 1 and not price_bad,
        f"active={len(active)} bad={price_bad}",
    )

    opt_dem = opt_mod.HeatPumpOptimizer(
        model,
        opt_mod.OptimizationConfig(
            horizon_hours=8.0, time_step_minutes=30.0,
            target_temp=21.0, comfort_temp_day=21.0, comfort_temp_night=21.0,
            min_temp=20.5, max_temp=21.5, comfort_weight=10.0, cycling_cost=0.0,
        ),
    )
    pr_flat = np.full(n, 1.5)
    rw = opt_dem.optimize(inputs=solve_inputs(
        initial_state=tm_mod.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=5.0),
        prices=pr_flat, outdoor_temps=np.full(n, 5.0), start_time=start,
    ))
    rc = opt_dem.optimize(inputs=solve_inputs(
        initial_state=tm_mod.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=-10.0),
        prices=pr_flat, outdoor_temps=np.full(n, -10.0), start_time=start,
    ))
    ew_el = sum(rw.power_schedule) * 0.5
    ec_el = sum(rc.power_schedule) * 0.5
    ew_th = ew_el * model.compute_cop(5.0)
    ec_th = ec_el * model.compute_cop(-10.0)
    rec.check(
        "colder outdoor temperature increases required electrical and thermal input",
        ec_el > ew_el and ec_th > ew_th,
        f"el={ew_el:.3f}->{ec_el:.3f} th={ew_th:.3f}->{ec_th:.3f}",
    )

    loss_bad = []
    steps = 192
    pw = np.full(steps, 1.0)
    for two_zone in (False, True):
        for valve in ("none", "smart_read"):
            p_base = tm_mod.ThermalParameters.from_config(house(two_zone=two_zone, dhw=False, mixing_valve_mode=valve))
            p_base.dhw_enabled = False
            p_high = tm_mod.ThermalParameters.from_config(house(two_zone=two_zone, dhw=False, mixing_valve_mode=valve))
            p_high.dhw_enabled = False
            p_high.heat_loss_coefficient *= 1.5
            p_high.upper_floor_heat_loss *= 1.5
            p_high.lower_floor_heat_loss *= 1.5
            s0 = tm_mod.ThermalState(
                room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0,
                upper_floor_temperature=21.0, lower_floor_temperature=21.0, buffer_tank_temperature=45.0,
            )
            w_calm = tm_mod.WeatherSeries(
                outdoor_temps=np.full(steps, 2.0), wind_speeds=np.zeros(steps), precipitation=np.zeros(steps),
            )
            w_cold = tm_mod.WeatherSeries(
                outdoor_temps=np.full(steps, -10.0), wind_speeds=np.zeros(steps), precipitation=np.zeros(steps),
            )
            w_wind = tm_mod.WeatherSeries(
                outdoor_temps=np.full(steps, 2.0), wind_speeds=np.full(steps, 10.0), precipitation=np.full(steps, 2.0),
            )
            m_b = tm_mod.ThermalModel(p_base)
            m_h = tm_mod.ThermalModel(p_high)
            t_calm = float(m_b.simulate_trajectory(s0, pw, w_calm, dt_hours=0.25)[0][-1])
            t_cold = float(m_b.simulate_trajectory(s0, pw, w_cold, dt_hours=0.25)[0][-1])
            t_wind = float(m_b.simulate_trajectory(s0, pw, w_wind, dt_hours=0.25)[0][-1])
            t_hi = float(m_h.simulate_trajectory(s0, pw, w_calm, dt_hours=0.25)[0][-1])
            if not (t_cold < t_calm and t_wind < t_calm and t_hi < t_calm):
                loss_bad.append((two_zone, valve, t_calm, t_cold, t_wind, t_hi))
    rec.check(
        "higher outdoor loss (cold, wind+rain, UA) lowers equilibrium temperature",
        not loss_bad,
        f"bad={loss_bad}",
    )

    p_c = tm_mod.ThermalParameters.from_config(house(two_zone=False, dhw=True, mixing_valve_mode="smart_read"))
    p_c.cop_flow_carnot = True
    m_c = tm_mod.ThermalModel(p_c)
    cops_out = [m_c.compute_cop(t) for t in (-20.0, -10.0, 0.0, 7.0, 15.0)]
    cops_flow = [m_c.compute_cop_dhw(0.0, ft) for ft in (35.0, 45.0, 55.0, 65.0)]
    wood_means = [external_heat.wood_mean_temperature(top, 40.0) for top in (45.0, 55.0, 70.0)]
    dhw_litres = [tm_mod.dhw_mixed_litres(p_c, tc, const.DHW_MIXED_USE_TEMP) for tc in (35.0, 45.0, 55.0, 65.0)]
    rec.check(
        "COP, wood tank mean, and mixed DHW litres satisfy physical monotonicity",
        all(a <= b for a, b in zip(cops_out, cops_out[1:]))
        and all(a >= b for a, b in zip(cops_flow, cops_flow[1:]))
        and all(a < b for a, b in zip(wood_means, wood_means[1:]))
        and all(a <= b for a, b in zip(dhw_litres, dhw_litres[1:])),
        f"out={cops_out} flow={cops_flow} wood={wood_means} litres={dhw_litres}",
    )


def _check_energy_conservation(rec: Results, rng: np.random.Generator) -> None:
    """Verify stepwise and cumulative first-law balance across all topologies."""
    rec.section("physics oracles: energy conservation")

    start = datetime(2026, 1, 15, tzinfo=_STHLM)
    steps = 192
    dt_h = 0.25
    cases = [
        ("1z_no_valve", False, "none", None, False, False, False),
        ("1z_single_tank_valve", False, "smart_read", const.TOPOLOGY_SINGLE_TANK_VALVE, False, False, False),
        ("2z_no_valve", True, "none", None, False, False, False),
        ("2z_single_tank_valve", True, "smart_read", const.TOPOLOGY_SINGLE_TANK_VALVE, False, False, False),
        ("2z_valve_upper_direct_slab", True, "smart_read", const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, False, False, False),
        ("2z_two_tank_separate", True, "smart_read", const.TOPOLOGY_TWO_TANK_4WAY, True, False, False),
        ("2z_two_tank_joined", True, "smart_read", const.TOPOLOGY_TWO_TANK_4WAY, True, True, False),
        ("1z_valve_hybrid", False, "smart_read", const.TOPOLOGY_SINGLE_TANK_VALVE, False, False, True),
        ("2z_valve_hybrid", True, "smart_read", const.TOPOLOGY_SINGLE_TANK_VALVE, False, False, True),
    ]

    bad = []
    for label, two_zone, valve, layout, wood, joined, hybrid in cases:
        cfg = house(two_zone=two_zone, dhw=False, mixing_valve_mode=valve)
        if layout is not None:
            cfg[const.CONF_TOPOLOGY_LAYOUT] = layout
        if wood:
            cfg[const.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.wood_top"
            cfg[const.CONF_WOOD_TANK_VOLUME] = 300.0
        if joined:
            cfg[const.CONF_TANK_COUPLING] = const.TANK_COUPLING_JOINED
            cfg[const.CONF_PUMP_INLET] = const.PUMP_INLET_JOINING_PIPE
        params = tm_mod.ThermalParameters.from_config(cfg)
        params.dhw_enabled = False
        params.cop_flow_carnot = valve != "none"
        model = tm_mod.ThermalModel(params)

        wx_name = str(rng.choice(("winter_cold", "winter_mild", "shoulder")))
        ot1, wi1, ra1, so1 = weather(wx_name, start)
        ot = np.tile(ot1, 2)[:steps]
        wi = np.tile(wi1, 2)[:steps]
        ra = np.tile(ra1, 2)[:steps]
        so = np.tile(so1, 2)[:steps]
        pw = rng.uniform(0.0, params.max_electrical_power, size=steps)
        ext = rng.uniform(0.0, 14.0, size=steps) if wood else np.zeros(steps)
        src = (
            valve_store.SecondSource(capacity_kw=np.full(steps, 4.0), hold_temp_c=45.0, design_spread_k=5.0)
            if hybrid
            else None
        )
        state = tm_mod.ThermalState(
            room_temperature=21.0, slab_temperature=23.5, outdoor_temperature=float(ot[0]),
            upper_floor_temperature=21.0, lower_floor_temperature=20.5,
            buffer_tank_temperature=48.0, wood_tank_temperature=75.0 if wood else None,
        )
        max_step_err = 0.0
        cum_err = 0.0
        for i in range(steps):
            from heatpump_optimizer import zone_groups as zg_mod, zone_physics as zp_mod
            n_sub = zp_mod.nzone_substeps(model.params, zg_mod.zone_arrays(model.params.zones), dt_h, valve_store.two_tank_active(model.params, state))
            step_dt = dt_h / n_sub
            nxt = model.simulate_step(
                state, float(pw[i]), float(ot[i]), float(wi[i]), float(ra[i]), float(so[i]),
                dt_hours=step_dt, external_heat_kw=float(ext[i]),
                source=None if src is None else src.at(i),
            )
            err = _step_energy_residual(
                model, state, nxt, electrical_power=float(pw[i]),
                outdoor_temp=float(ot[i]), wind_speed=float(wi[i]),
                precipitation=float(ra[i]), solar_radiation=float(so[i]),
                dt_hours=step_dt, external_heat_kw=float(ext[i]),
            )
            max_step_err = max(max_step_err, abs(err))
            cum_err += err
            state = nxt
        if max_step_err > 1e-9 or abs(cum_err) > 1e-8 or not math.isfinite(state.room_temperature):
            bad.append((label, max_step_err, cum_err))
    rec.check(
        "first-law energy balance closes across 2-day seasonal trajectories on all 9 layouts",
        not bad,
        f"bad={bad[:3]}",
    )

    dhw_params = tm_mod.ThermalParameters.from_config(house(two_zone=False, dhw=True, mixing_valve_mode="none"))
    store = dhw_params.dhw_store
    t_dhw = 50.0
    dhw_max_err = 0.0
    for i in range(steps):
        heat_in = float(rng.uniform(0.0, 12.0))
        draw_nom = float(rng.uniform(0.0, 8.0))
        t_nxt, refused, injected, debited = tm_mod.store_step(store, t_dhw, heat_in, draw_nom, store.ambient_c, dt_h)
        loss = store.ua_kw_per_c * (t_dhw - store.ambient_c)
        err = store.capacity_kwh_per_c * (t_nxt - t_dhw) - (heat_in - debited - loss - refused + injected) * dt_h
        dhw_max_err = max(dhw_max_err, abs(err))
        t_dhw = t_nxt
    rec.check(
        "DHW store_step conserves energy across cap refusals and floor injections",
        dhw_max_err <= 1e-9,
        f"max_err={dhw_max_err:.3e}",
    )

    cfg_stiff = house(two_zone=True, dhw=False, mixing_valve_mode="smart_read", buffer_tank_volume=10.0)
    p_stiff = tm_mod.ThermalParameters.from_config(cfg_stiff)
    m_stiff = tm_mod.ThermalModel(p_stiff)
    from heatpump_optimizer import zone_groups as zg_mod, zone_physics as zp_mod
    n_sub = zp_mod.nzone_substeps(m_stiff.params, zg_mod.zone_arrays(m_stiff.params.zones), dt_h, False)
    st_s = tm_mod.ThermalState(
        room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
        slab_temperature=22.0, outdoor_temperature=-5.0, buffer_tank_temperature=60.0,
    )
    out_s = m_stiff.simulate_step(st_s, 0.0, -5.0, dt_hours=dt_h)
    rec.check(
        "stiff 10 L tank triggers subdivision and stays finite inside physical bounds",
        n_sub > 1 and math.isfinite(out_s.buffer_tank_temperature) and 15.0 <= out_s.buffer_tank_temperature <= 65.0,
        f"n_sub={n_sub} buf={out_s.buffer_tank_temperature:.2f}",
    )

    cfg_combi = house(two_zone=False, dhw=True, mixing_valve_mode="smart_read")
    cfg_combi[const.CONF_COMBI_STORE] = const.COMBI_STORE_LAYERED
    p_combi = tm_mod.ThermalParameters.from_config(cfg_combi)
    m_combi = tm_mod.ThermalModel(p_combi)
    c_store = p_combi.dhw_store
    ot_c, wi_c, ra_c, so_c = weather("winter_cold", start)
    wx_c = tm_mod.WeatherSeries(outdoor_temps=ot_c[:24], wind_speeds=wi_c[:24], precipitation=ra_c[:24], solar_radiation=so_c[:24])
    st_c = tm_mod.ThermalState(
        room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=float(ot_c[0]),
        buffer_tank_temperature=52.0, dhw_temperature=52.0,
    )
    res_c = m_combi.simulate_trajectory_with_dhw(st_c, np.full(24, 1.0), np.full(24, 1.0), wx_c, dt_hours=dt_h)
    rec.check(
        "combi tank trajectory keeps both zones finite and decoupled under layered two-tank model",
        c_store is not None and p_combi.one_store
        and bool(np.all(np.isfinite(res_c[4]))) and bool(np.all(np.isfinite(res_c[5])))
        and not bool(np.allclose(res_c[4], res_c[5])),
        f"one_store={p_combi.one_store} max_diff={float(np.max(np.abs(res_c[4] - res_c[5]))):.2e}",
    )


def _check_booked_vs_metered_parity(rec: Results, rng: np.random.Generator) -> None:
    """Compare booked vs metered and scalar vs batch across layout x emitter cells."""
    rec.section("physics oracles: booked-vs-metered parity (layout x emitter)")

    emitters = (
        ("1z_slab", False, 0.0),
        ("2z_rad_heavy", True, 0.7),
        ("2z_mixed", True, 0.4),
        ("2z_floor_heavy", True, 0.1),
    )
    layouts = (
        (const.TOPOLOGY_NO_VALVE, "none", False, False),
        (const.TOPOLOGY_SINGLE_TANK_VALVE, "smart_read", False, False),
        (const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, "smart_read", False, False),
        (const.TOPOLOGY_TWO_TANK_4WAY, "smart_read", True, False),
        (const.TOPOLOGY_TWO_TANK_4WAY, "smart_read", True, True),
    )

    dt_h = 0.25
    batch_bad = []
    meas_bad = []
    house_bad = []
    cells_tested = 0
    for em_name, two_zone, rad_frac in emitters:
        for layout, valve, wood, joined in layouts:
            throttling = valve != "none"
            if not const.topology_layout_valid(layout, two_zone=two_zone, throttling=throttling, wood_probe=wood):
                continue
            cells_tested += 1
            cell = f"{layout}/{em_name}/joined={joined}"
            cfg = house(two_zone=two_zone, dhw=False, mixing_valve_mode=valve)
            cfg[const.CONF_TOPOLOGY_LAYOUT] = layout
            if two_zone:
                cfg["radiator_power_fraction"] = rad_frac
            if wood:
                cfg[const.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.wood_top"
                cfg[const.CONF_WOOD_TANK_VOLUME] = 300.0
            if joined:
                cfg[const.CONF_TANK_COUPLING] = const.TANK_COUPLING_JOINED
                cfg[const.CONF_PUMP_INLET] = const.PUMP_INLET_JOINING_PIPE
            params = tm_mod.ThermalParameters.from_config(cfg)
            params.dhw_enabled = False
            model = tm_mod.ThermalModel(params)
            st = tm_mod.ThermalState(
                room_temperature=20.5, slab_temperature=22.5, outdoor_temperature=-2.0,
                upper_floor_temperature=20.5, lower_floor_temperature=20.2,
                buffer_tank_temperature=48.0, wood_tank_temperature=62.0 if wood else None,
            )
            sched = rng.uniform(0.5, 4.0, size=16)
            wx = tm_mod.WeatherSeries(
                outdoor_temps=np.full(16, -2.0), wind_speeds=np.full(16, 3.0),
                precipitation=np.zeros(16), solar_radiation=np.full(16, 80.0),
                external_heat_kw=np.full(16, 3.0) if wood else None,
            )
            scalar = model.simulate_trajectory(st, sched, wx, dt_hours=dt_h)
            batch = model.simulate_trajectory_batch(st, np.vstack([sched, sched * 0.5]), wx, dt_hours=dt_h)
            for track_name, s_arr in zip(("room", "slab", "upper", "lower", "buffer", "refused"), scalar[:6]):
                diff = float(np.max(np.abs(s_arr - batch[track_name][0])))
                if diff > 1e-11:
                    batch_bad.append((cell, track_name, diff))
            if wood:
                w_diff = float(np.max(np.abs(scalar[6] - batch["wood"][0])))
                if w_diff > 1e-11:
                    batch_bad.append((cell, "wood", w_diff))

            p_el = float(sched[0])
            from heatpump_optimizer import zone_groups as zg_mod, zone_physics as zp_mod
            n_sub_m = zp_mod.nzone_substeps(model.params, zg_mod.zone_arrays(model.params.zones), dt_h, valve_store.two_tank_active(model.params, st))
            dt_m = dt_h / n_sub_m
            unforced_m = model.simulate_step(st, p_el, -2.0, 3.0, 0.0, 80.0, dt_hours=dt_m)
            cop = (
                model.marginal_cop(-2.0, "buffer", st.buffer_tank_temperature if throttling else None)
                if two_zone or throttling
                else model.compute_cop(-2.0)
            )
            q_meas = cop * tm_mod.heat_per_cop_kw(params, p_el)
            flow_kg_s = q_meas / (const.WATER_CP_KJ_PER_KG_K * 5.0)
            q_meter = flow_meter.thermal_output_kw(flow_kg_s, 35.0, 30.0)
            forced_meas = model.simulate_step(st, p_el, -2.0, 3.0, 0.0, 80.0, dt_hours=dt_m, measured_heat_kw=q_meter)
            if not (
                _rel_close(unforced_m.room_temperature, forced_meas.room_temperature)
                and _rel_close(unforced_m.slab_temperature, forced_meas.slab_temperature)
                and _rel_close(unforced_m.buffer_tank_temperature, forced_meas.buffer_tank_temperature)
            ):
                meas_bad.append((
                    cell,
                    unforced_m.buffer_tank_temperature,
                    forced_meas.buffer_tank_temperature,
                ))

            unforced = model.simulate_step(st, p_el, -2.0, 3.0, 0.0, 80.0, dt_hours=dt_h)
            booked_kw = model._step_emitter_kwh / dt_h
            if throttling and not (two_zone and params.slab_fed_direct) and booked_kw > 0.1:
                re_step = model.simulate_step(st, p_el, -2.0, 3.0, 0.0, 80.0, dt_hours=dt_h, house_heat_kw=booked_kw)
                re_kw = model._step_emitter_kwh / dt_h
                hs = model._step_house
                if hs.unforced or hs.unconverged or abs(hs.shortfall_kw) > 1e-4 * booked_kw or not _rel_close(re_kw, booked_kw, rtol=1e-4):
                    house_bad.append((cell, "identity", booked_kw, re_kw, hs))
                if not _rel_close(re_step.buffer_tank_temperature, unforced.buffer_tank_temperature, rtol=1e-4, atol=1e-4):
                    house_bad.append((cell, "buf_temp", unforced.buffer_tank_temperature, re_step.buffer_tank_temperature))
                scaled_kw = 0.75 * booked_kw
                model.simulate_step(st, p_el, -2.0, 3.0, 0.0, 80.0, dt_hours=dt_h, house_heat_kw=scaled_kw)
                sc_got = model._step_emitter_kwh / dt_h
                if abs(sc_got - scaled_kw) > valve_store.METERED_TOLERANCE * scaled_kw:
                    house_bad.append((cell, "scaled_0.75", scaled_kw, sc_got))
            elif not throttling or (two_zone and params.slab_fed_direct):
                model.simulate_step(st, p_el, -2.0, 3.0, 0.0, 80.0, dt_hours=dt_h, house_heat_kw=2.0)
                if model._step_house != valve_store.MeteredStep():
                    house_bad.append((cell, "unexpected_forcing", model._step_house))

    rec.check(
        f"scalar vs batch parity across {cells_tested} supported layout x emitter cells",
        cells_tested == 17 and not batch_bad,
        f"cells={cells_tested} bad={batch_bad[:3]}",
    )
    rec.check(
        "booked vs flow_meter measured_heat_kw parity across all supported cells",
        not meas_bad,
        f"bad={meas_bad[:3]}",
    )
    rec.check(
        "booked vs house_heat_kw (metered_step) parity across all supported cells",
        not house_bad,
        f"bad={house_bad[:3]}",
    )

    p_j = tm_mod.ThermalParameters.from_config({
        **house(two_zone=True, dhw=False, mixing_valve_mode="smart_read"),
        const.CONF_TOPOLOGY_LAYOUT: const.TOPOLOGY_TWO_TANK_4WAY,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_WOOD_TANK_VOLUME: 300.0,
        const.CONF_TANK_COUPLING: const.TANK_COUPLING_JOINED,
        const.CONF_PUMP_INLET: const.PUMP_INLET_JOINING_PIPE,
    })
    t0 = datetime(2026, 2, 1, 10, 0, tzinfo=_UTC)
    obs = external_heat.ExternalHeatObservation(
        now=t0 + timedelta(minutes=15), buffer_temp=50.0, wood_top=55.0, wood_bottom=45.0,
        plant=p_j, pump_heat_kw=6.0,
    )
    e_kwh = 5.0
    origin, share, _ = external_heat.account_provenance(e_kwh, 1.0, (t0, 4.5), obs)
    rec.check(
        "account_provenance conserves wood energy between pump-origin and fire-origin",
        0.0 <= share <= 1.0 and _rel_close(origin + share * e_kwh, e_kwh),
        f"origin={origin} share={share} e={e_kwh}",
    )


def _check_dst_fold_safety(rec: Results) -> None:
    """Verify multi-day DST-fold/gap schedules, ages, meters, and solves."""
    rec.section("physics oracles: DST-fold safety")

    transitions = (
        ("sthlm_autumn_2025", datetime(2025, 10, 25, 12, 0, tzinfo=_STHLM), _STHLM),
        ("sthlm_spring_2025", datetime(2025, 3, 29, 12, 0, tzinfo=_STHLM), _STHLM),
        ("sthlm_autumn_2026", datetime(2026, 10, 24, 12, 0, tzinfo=_STHLM), _STHLM),
        ("sthlm_spring_2026", datetime(2026, 3, 28, 12, 0, tzinfo=_STHLM), _STHLM),
        ("sthlm_autumn_2027", datetime(2027, 10, 30, 12, 0, tzinfo=_STHLM), _STHLM),
        ("sthlm_spring_2027", datetime(2027, 3, 27, 12, 0, tzinfo=_STHLM), _STHLM),
        ("ny_autumn_2026", datetime(2026, 10, 31, 12, 0, tzinfo=_NY), _NY),
        ("ny_spring_2026", datetime(2026, 3, 7, 12, 0, tzinfo=_NY), _NY),
    )
    grid_bad = []
    for label, start, tz in transitions:
        ts = drift.utc_step_starts(start, 288, timedelta(minutes=15))
        utc_ts = [t.astimezone(_UTC) for t in ts]
        offsets = {t.utcoffset() for t in ts}
        gaps = [(utc_ts[i + 1] - utc_ts[i]).total_seconds() for i in range(len(utc_ts) - 1)]
        phantoms = [
            t for t in ts
            if (b := t.astimezone(_UTC).astimezone(tz)).replace(tzinfo=None) != t.replace(tzinfo=None)
            or b.fold != t.fold
        ]
        if len(offsets) != 2 or len(set(utc_ts)) != len(ts) or any(g != 900.0 for g in gaps) or phantoms:
            grid_bad.append((label, len(offsets), min(gaps), max(gaps), len(phantoms)))
    rec.check(
        "72-hour UTC-walked grids span 8 autumn/spring transitions without gaps or phantoms",
        not grid_bad,
        f"bad={grid_bad}",
    )

    fold_a = datetime(2026, 10, 25, 1, 30, tzinfo=_STHLM)
    fold_b = datetime(2026, 10, 25, 2, 30, tzinfo=_STHLM, fold=1)
    gap_a = datetime(2026, 3, 29, 1, 30, tzinfo=_STHLM)
    gap_b = datetime(2026, 3, 29, 4, 30, tzinfo=_STHLM)
    fold_s = drift.utc_elapsed_seconds(fold_b, fold_a)
    gap_s = drift.utc_elapsed_seconds(gap_b, gap_a)
    rec.check(
        "utc_elapsed_seconds reads true 7200 s across autumn fold and spring gap",
        fold_s == 7200.0 and gap_s == 7200.0,
        f"fold_s={fold_s} gap_s={gap_s}",
    )

    rate_bad = []
    for label, a, b in (("autumn", fold_a, fold_b), ("spring", gap_a, gap_b)):
        det = external_heat.ExternalHeatDetector(external_heat.ExternalHeatConfig(enabled=True, max_sample_hours=3.0))
        det.update(external_heat.ExternalHeatObservation(now=a, buffer_temp=40.0))
        st = det.update(external_heat.ExternalHeatObservation(now=b, buffer_temp=46.0))
        if st.buffer_rise_c_per_h is None or not _rel_close(st.buffer_rise_c_per_h, 3.0):
            rate_bad.append((label, st.buffer_rise_c_per_h))
        meter = heat_energy.HeatEnergyMeter()
        meter.observe_counters(a, 10.0, 4.0, configured=True, cadence_h=1.0, bounds_h=(0.5, 3.0), max_heat_kw=12.0)
        meter.observe_counters(b, 18.0, 6.0, configured=True, cadence_h=1.0, bounds_h=(0.5, 3.0), max_heat_kw=12.0)
        if meter.closed is None or not _rel_close(meter.closed.hours, 2.0):
            rate_bad.append((f"{label}_meter", meter.closed, meter.refusal))
    rec.check(
        "ExternalHeatDetector and HeatEnergyMeter keep true 2 h rates across DST",
        not rate_bad,
        f"bad={rate_bad}",
    )

    cap_t = tariff.CapacityTariff(enabled=True, price_per_kw=60.0, window_minutes=60, peak_hours=((7.0, 20.0),), offpeak_factor=0.0)
    cap_bad = []
    for label, start in (("autumn", datetime(2026, 10, 24, 21, 0, tzinfo=_STHLM)), ("spring", datetime(2026, 3, 28, 21, 0, tzinfo=_STHLM))):
        planned = tariff.window_factors(cap_t, start, 24)
        tracker = tariff.PeakTracker()
        seen = []
        for when in drift.utc_step_starts(start, 24, timedelta(hours=1)):
            tracker.observe(when, 1.0, cap_t)
            seen.append(tracker._window_factor)
        if planned is None or list(planned) != seen:
            cap_bad.append((label, None if planned is None else list(planned), seen))
    rec.check(
        "window_factors matches PeakTracker across autumn fold and spring gap",
        not cap_bad,
        f"bad={cap_bad}",
    )

    params = tm_mod.ThermalParameters.from_config(house(two_zone=False, dhw=False, mixing_valve_mode="none"))
    params.dhw_enabled = False
    model = tm_mod.ThermalModel(params)
    opt = opt_mod.HeatPumpOptimizer(
        model,
        opt_mod.OptimizationConfig(
            horizon_hours=26.0, time_step_minutes=60.0,
            target_temp=21.0, comfort_temp_day=21.0, comfort_temp_night=21.0,
            min_temp=17.0, max_temp=23.0, cycling_cost=0.0,
        ),
    )
    solve_bad = []
    for label, start in (("autumn", datetime(2026, 10, 24, 22, 0, tzinfo=_STHLM)), ("spring", datetime(2026, 3, 28, 22, 0, tzinfo=_STHLM))):
        n = 26
        res = opt.optimize(inputs=solve_inputs(
            initial_state=tm_mod.ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=2.0),
            prices=np.full(n, 1.2) + np.sin(np.arange(n) * 0.4) * 0.4,
            outdoor_temps=np.full(n, 2.0),
            start_time=start,
        ))
        utc_ts = [t.astimezone(_UTC) for t in res.timestamps]
        gaps = [(utc_ts[i + 1] - utc_ts[i]).total_seconds() for i in range(len(utc_ts) - 1)]
        finite = (
            all(math.isfinite(x) for x in res.power_schedule)
            and all(math.isfinite(x) for x in res.room_temp_trajectory)
            and all(math.isfinite(x) for x in res.slab_temp_trajectory)
        )
        if not finite or len(res.timestamps) != n or any(g != 3600.0 for g in gaps):
            solve_bad.append((label, finite, len(res.timestamps), gaps[:3]))
    rec.check(
        "optimizer solves crossing autumn fold and spring gap are finite and gap-free",
        not solve_bad,
        f"bad={solve_bad}",
    )


@contextlib.contextmanager
def _apply_perturbation(name: str | None):
    """Temporarily inject a synthetic physics/unit bug for detection proofs."""
    if name is None:
        yield
        return
    if name == "flow-60x":
        bad_const = {**const.FLOW_UNIT_TO_KG_S, "m³/h": const.FLOW_UNIT_TO_KG_S["m³/h"] * 60.0}
        bad_inputs = {**inputs.FLOW_UNIT_TO_KG_S, "m³/h": inputs.FLOW_UNIT_TO_KG_S["m³/h"] * 60.0}
        with mock.patch.object(const, "FLOW_UNIT_TO_KG_S", bad_const), mock.patch.object(inputs, "FLOW_UNIT_TO_KG_S", bad_inputs):
            yield
        return
    if name == "power-1000x":
        bad_const = {**const.POWER_UNIT_TO_KW, "W": const.POWER_UNIT_TO_KW["W"] * 1000.0}
        bad_inputs = {**inputs.POWER_UNIT_TO_KW, "W": inputs.POWER_UNIT_TO_KW["W"] * 1000.0}
        with mock.patch.object(const, "POWER_UNIT_TO_KW", bad_const), mock.patch.object(inputs, "POWER_UNIT_TO_KW", bad_inputs):
            yield
        return
    if name == "sign-invert":
        orig = flow_meter.thermal_output_kw

        def _inverted(flow_kg_s, supply_c, return_c, run=None):
            if flow_kg_s is None or supply_c is None or return_c is None:
                return orig(flow_kg_s, supply_c, return_c, run)
            return orig(flow_kg_s, return_c, supply_c, run)

        with mock.patch.object(flow_meter, "thermal_output_kw", _inverted):
            yield
        return
    if name == "energy-sign-invert":
        from heatpump_optimizer import zone_groups as zg_mod
        orig = zg_mod.zone_loss

        def _bad_loss(model, wind_speeds, precipitation):
            return -orig(model, wind_speeds, precipitation)

        with mock.patch.object(zg_mod, "zone_loss", _bad_loss), mock.patch.object(tm_mod, "zone_loss", _bad_loss):
            yield
        return
    if name == "rooms-share-walks":  # what sets the schedules apart is read off their powers alone
        with mock.patch.object(room_law.RoomLaw, "apart", None):
            yield
        return
    if name == "dst-wall-clock":
        def _naive_walk(start, n, step, offset=0):
            return [start + step * (offset + i) for i in range(n)]

        with mock.patch.object(drift, "utc_step_starts", _naive_walk):
            yield
        return
    raise ValueError(f"unknown perturbation: {name}")


def _check_room_law(rec: Results, rng: np.random.Generator) -> None:
    """A walk through thermostats (``room_law``), in a house of three rooms, one over a slab."""
    rec.section("physics oracles: rooms behind thermostats")
    model, state = (built := room_plant.chosen((21.0, 20.0, 19.0), slabs=(1,)))[0].model, built[1].state
    uas, n = np.array(emitters.nzone_start_uas(model.params)), 24
    # A slab drinks behind its own thermostat, at the air over it. The pump's heat is known, and the lift costs it nothing: every kWh is countable.
    plain = replace(model.params, cop_flow_reference_temp=200.0)

    def walked(heat, ceilings, p=model.params, start=state, outdoor=-3.0):
        law = None if ceilings is None else room_law.RoomLaw(np.asarray(ceilings, float), uas, np.full(3, 9.0), np.ones(3, bool))
        return tm_mod.ThermalModel(p).simulate_trajectory_batch(
            start, np.atleast_2d(heat), tm_mod.WeatherSeries(outdoor_temps=np.full(n, outdoor), rooms=law), dt_hours=0.5)

    heat, by_row = rng.uniform(0.0, 2.5, (5, n)), np.repeat(rng.uniform(18.0, 23.0, (5, 6, 3)), 4, axis=1)
    by_row[1] = by_row[0]
    by_row[1, 12:] += 1.0
    heat[1] = heat[0]  # the same heat, and the thermostats apart from half-way on: the two rows must part there
    batch = walked(heat, by_row)
    alone = [walked(heat[b], by_row[b]) for b in range(5)]
    names = ("zone_air", "zone_slab", "refused", "buffer")
    rec.check("each row of a batch of thermostats is, to the bit, the row walked alone",
              all(np.array_equal(batch[name][b], one[name][0]) for b, one in enumerate(alone) for name in names))
    apart = np.flatnonzero((batch["zone_air"][0] != batch["zone_air"][1]).any(axis=0))
    rec.check("two rows of one heat plan part after their setpoints do, and not before", apart.size > 0 and apart[0] >= 13, str(apart[:3]))
    far, free = walked(heat, np.full((n, 3), 60.0)), walked(heat, np.full((n, 3), np.inf))
    rec.check("setpoints far over the rooms are as good as none", all(np.allclose(far[name], free[name], rtol=0, atol=1e-9) for name in names))
    lower = by_row[0].copy()
    lower[:, 0] -= 0.7
    cooled = walked(heat[0], lower)["zone_air"][0, 0] - alone[0]["zone_air"][0, 0]
    rec.check("a lower setpoint never warms its room, and cools it somewhere", cooled.max() <= 1e-9 and cooled.min() < -0.05, f"{cooled.max()} {cooled.min()}")

    order = [2, 1, 0]
    swapped_p = replace(model.params, zone_groups=tuple(
        replace(model.params.zone_groups[k], adjacency=tuple((peer, kw) for peer, kw in model.params.zone_groups[k].adjacency)) for k in order))
    air, slab = zone_groups.zone_temperatures(model.params, state)
    swapped = zone_groups.with_zone_temperatures(swapped_p, state, air[order], slab[order])
    uas, kept = uas[order], uas
    turned = walked(heat[0], by_row[0][:, order], swapped_p, swapped)["zone_air"][0]
    uas = kept
    rec.check("rooms told in another order are the same rooms", np.allclose(turned, alone[0]["zone_air"][0][order], rtol=0, atol=1e-9))

    sealed = replace(plain, heat_loss_coefficient=0.0, internal_gains=0.0)
    ran = walked(heat * 2.0, by_row, sealed)
    zones = zone_groups.zone_arrays(sealed.zones)
    kept_kwh = ((ran["zone_air"][:, :, -1] - ran["zone_air"][:, :, 0]) * zones.c_air + (ran["zone_slab"][:, :, -1] - ran["zone_slab"][:, :, 0]) * zones.c_slab).sum(axis=1)
    made = tm_mod._nzone_pump_heat(tm_mod.ThermalModel(sealed), heat * 2.0, heat * 2.0, tm_mod.WeatherSeries(outdoor_temps=np.full(n, -3.0))).known.T
    short = np.abs((made - ran["refused"]).sum(axis=1) * 0.5 - kept_kwh)
    rec.check("in a house that loses nothing, the pump's heat is what the rooms and slabs took and what was refused, to 1e-9 kWh",
              short.max() < 1e-9 and ran["refused"].max() > 0.1, f"{short.max():.1e} refused {ran['refused'].max():.2f}")
    priced = replace(sealed, flow_curve_cop=True, flow_curve_bias=60.0, cop_flow_reference_temp=35.0)
    ran = walked(heat, by_row, priced)
    taken = ((ran["zone_air"][:, :, -1] - ran["zone_air"][:, :, 0]) * zones.c_air + (ran["zone_slab"][:, :, -1] - ran["zone_slab"][:, :, 0]) * zones.c_slab).sum(axis=1)
    made = tm_mod._nzone_pump_heat(tm_mod.ThermalModel(priced), heat, heat, tm_mod.WeatherSeries(outdoor_temps=np.full(n, -3.0))).known.T
    short = np.abs((made - ran["refused"]).sum(axis=1) * 0.5 - taken)
    rec.check("where the plan prices the pump at a curve hotter than the open rooms need, closed rooms cost it nothing more", short.max() < 1e-9, f"{short.max():.1e}")
    rec.check("the curve is read where the plan prices it, and nowhere else",
              [room_law.priced_curve(tm_mod.ThermalModel(p), [-3.0])[0] for p in (priced, sealed)] == [tm_mod.ThermalModel(priced).curve_flow_temp(-3.0), -np.inf])
    shut = walked(np.full(n, 1.0), np.full((n, 3), -np.inf))
    rec.check("with every thermostat off all heat is refused, and the rooms only cool",
              np.isfinite(shut["zone_air"]).all() and (np.diff(shut["zone_air"][0, 0]) < 0).all() and shut["refused"].min() > 0.5, str(shut["refused"][0, :3]))
    hot = zone_groups.with_zone_temperatures(model.params, state, air + 50.0, slab + 50.0)
    over = walked(np.full(n, 0.2), np.full((n, 3), np.inf), start=hot)["refused"][0]
    made = tm_mod._nzone_pump_heat(model, np.full((1, n), 0.2), np.full((1, n), 0.2), tm_mod.WeatherSeries(outdoor_temps=np.full(n, -3.0))).known[:, 0]
    rec.check("rooms hotter than the hottest water take nothing and give nothing back", over[0] <= made[0] + 1e-12 and over[0] > 0.5 * made[0], f"{over[0]} of {made[0]}")
    light = replace(model.params, zone_groups=tuple(replace(g, thermal_mass_kwh_per_k=0.1) for g in model.params.zone_groups))
    settled = walked(np.full(n, 1.5), np.full((n, 3), 21.0), light)["zone_air"][0, :, -8:]
    rec.check("in light rooms a thermostat closes on its setpoint and does not swing about it from step to step", np.abs(np.diff(settled)).max() < 0.02, f"{np.abs(np.diff(settled)).max()}")
    closed = [22.0, 16.0, 16.0]
    lifted, unlifted = (walked(np.full(n, 1.0), np.tile(closed, (n, 1)), p)["zone_air"][0, 0, -1] for p in (model.params, plain))
    rec.check("with rooms closed the water is hotter and the pump's heat costs more: the open room gets less of it", lifted < unlifted - 0.01, f"{lifted} {unlifted}")


def run(rec: Results, *, seed: int = 0, perturb: str | None = None) -> None:
    """Run all physics metamorphic oracle families and record results in ``rec``."""
    rng = np.random.default_rng(seed)
    with _apply_perturbation(perturb):
        _check_dimensional_round_trips(rec, rng)
        _check_flat_price_null_control(rec, rng)
        _check_monotonic_response(rec, rng)
        _check_energy_conservation(rec, rng)
        _check_booked_vs_metered_parity(rec, rng)
        _check_dst_fold_safety(rec)
        _check_room_law(rec, rng)


def _verify_perturbations(seed: int) -> int:
    """Run clean baseline plus every perturbation in subprocesses and assert detection."""
    script = str(Path(__file__).resolve())
    clean = subprocess.run([sys.executable, script, "--seed", str(seed)], capture_output=True, text=True, check=False)
    print(f"clean: rc={clean.returncode}")
    if clean.returncode != 0:
        print(clean.stdout)
        print(clean.stderr, file=sys.stderr)
        return 1
    missed = []
    for name in PERTURBATIONS:
        proc = subprocess.run(
            [sys.executable, script, "--seed", str(seed), "--perturb", name],
            capture_output=True, text=True, check=False,
        )
        fails = [line.strip() for line in proc.stdout.splitlines() if line.strip().startswith("FAIL ")]
        print(f"perturb={name}: rc={proc.returncode} fails={len(fails)} first={fails[0] if fails else 'NONE'}")
        if proc.returncode == 0 or not fails:
            missed.append(name)
    if missed:
        print(f"MISSED PERTURBATIONS: {missed}", file=sys.stderr)
        return 1
    print(f"ALL {len(PERTURBATIONS)} PERTURBATIONS DETECTED")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for standalone execution and perturbation proofs."""
    parser = argparse.ArgumentParser(description="Physics metamorphic and dimensional-invariant oracles.")
    parser.add_argument("--seed", type=int, default=0, help="RNG seed for deterministic trajectories.")
    parser.add_argument("--perturb", choices=PERTURBATIONS, default=None, help="Inject one synthetic defect.")
    parser.add_argument("--verify-perturbations", action="store_true", help="Prove every perturbation fails.")
    args = parser.parse_args(argv)
    if args.verify_perturbations:
        return _verify_perturbations(args.seed)
    t0 = time.monotonic()
    label = "PHYSICS METAMORPHIC ORACLES" + (f" [perturb={args.perturb}]" if args.perturb else "")
    rec = Results(label)
    run(rec, seed=args.seed, perturb=args.perturb)
    elapsed = time.monotonic() - t0
    print(f"runtime: {elapsed:.2f}s")
    return rec.close(label)


if __name__ == "__main__":
    sys.exit(main())
