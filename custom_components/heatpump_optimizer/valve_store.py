"""The store behind a mixing valve: the emitter circuits it feeds, what they
draw from the tank, and the charge that holds it.

Moved out of ``thermal_model`` whole (R11-OUTSIDE-HYBRID-SOURCE, #4001,
Markus8510), where the scalar step, its batch twin and the thermostat
reference call it; nothing here reads ``thermal_model`` at run time, so the
kernel imports it and never the reverse.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any, Callable, NamedTuple, cast

import numpy as np

from . import mixing_valve
from .const import (
    COMPRESSOR_MODULATION_MODULATING, COMPRESSOR_MODULATION_ON_OFF,
    CONF_CLAMP_PLANNED_LEVELS, CONF_COMPRESSOR_MODULATION,
    CONF_PUMP_INLET, CONF_TANK_COUPLING, DEFAULT_COMPRESSOR_MODULATION,
    PUMP_INLET_JOINING_PIPE, PUMP_INLETS, TANK_COUPLING_JOINED, TANK_COUPLINGS,
    TOPOLOGY_TWO_TANK_4WAY, WOOD_TANK_MAX_TEMP, finite_float,
)

if TYPE_CHECKING:
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState

def buffer_capacity(p: ThermalParameters) -> float:
    """The buffer tank's heat capacity, kWh/K, as every step integrates it:
    a vanishing configured mass falls back to the 35 L tank's 0.04."""
    c_buf = p.buffer_tank_thermal_mass
    return 0.04 if c_buf < 1e-6 else c_buf


def buffer_loss_kw(p: ThermalParameters, tank_temp: Any) -> Any:
    """The buffer tank's standing loss, kW, to the room it stands in, at
    ``tank_temp`` (a float for a step, an array for a batch): the one law
    every step, its batch twin and the valve's hold draw integrate."""
    return p.buffer_tank_heat_loss_coefficient * (tank_temp - p.buffer_room_temp)


def floor_weighted_room(upper: Any, lower: Any, area_ratio: Any) -> Any:
    """The two-zone room temperature: the floors weighted by area, for the
    scalar step, its batch twin and the valve equilibrium."""
    return upper * area_ratio + lower * (1.0 - area_ratio)


def direct_flow_ceiling(p: ThermalParameters) -> float:
    """Effective heating-flow ceiling (°C) on an unvalved direct plant (#4650)."""
    return p.flow_heat_c if p.pump_max_outlet_c is None else min(p.flow_heat_c, p.pump_max_outlet_c)


def direct_cap_heat(
    heat_kw: Any, temp: Any, ceiling: float, design_dt: float,
    mass: float, loss_kw: Any, dt_hours: float,
) -> Any:
    """Cap direct-circuit heat so ``temp`` approaches ``ceiling`` without passing it (#4650)."""
    hot = temp > ceiling - design_dt
    if np.ndim(temp) == 0:
        if not hot:
            return heat_kw
        factor = min(1.0, max(0.0, (ceiling - temp) / design_dt))
        cap = max(0.0, (ceiling - temp) * mass / max(dt_hours, 1e-6) + loss_kw)
        return min(heat_kw * factor, cap)
    if not np.any(hot):
        return heat_kw
    factor = np.clip((ceiling - temp) / design_dt, 0.0, 1.0)
    cap = np.maximum(0.0, (ceiling - temp) * mass / max(dt_hours, 1e-6) + loss_kw)
    return np.where(hot, np.minimum(heat_kw * factor, cap), heat_kw)


def direct_two_zone_cap(
    p: ThermalParameters, heats: tuple[Any, Any, Any],
    temps: tuple[Any, Any, Any], env: tuple[Any, Any],
    free_u_fn: Callable[[], Any], dt_hours: float,
) -> tuple[Any, Any, Any]:
    """Apply the direct heating-flow ceiling to both circuits of an unvalved two-zone step (#4650)."""
    q_rad, q_floor, thermal_power = heats
    T_upper, T_lower, T_slab = temps
    u_upper, outdoor_temp = env
    ceiling = direct_flow_ceiling(p)
    design_dt = p.emitter_design_delta_t_floored
    hot_f = T_slab > ceiling - design_dt
    hot_r = T_upper > ceiling - design_dt
    if np.ndim(T_upper) == 0:
        if not hot_f and not hot_r:
            return q_rad, q_floor, thermal_power
        if hot_f:
            q_floor = direct_cap_heat(
                q_floor, T_slab, ceiling, design_dt, p.slab_thermal_mass,
                p.slab_heat_transfer * (T_slab - T_lower), dt_hours,
            )
        if hot_r:
            loss_u = u_upper * (T_upper - outdoor_temp) - p.inter_zone_transfer * (T_lower - T_upper) - free_u_fn()
            q_rad = direct_cap_heat(q_rad, T_upper, ceiling, design_dt, p.upper_floor_thermal_mass, loss_u, dt_hours)
        return q_rad, q_floor, q_rad + q_floor
    if not np.any(hot_f) and not np.any(hot_r):
        return q_rad, q_floor, thermal_power
    q_floor = direct_cap_heat(
        q_floor, T_slab, ceiling, design_dt, p.slab_thermal_mass,
        p.slab_heat_transfer * (T_slab - T_lower), dt_hours,
    )
    if np.any(hot_r):
        loss_u = u_upper * (T_upper - outdoor_temp) - p.inter_zone_transfer * (T_lower - T_upper) - free_u_fn()
        q_rad = direct_cap_heat(q_rad, T_upper, ceiling, design_dt, p.upper_floor_thermal_mass, loss_u, dt_hours)
    return q_rad, q_floor, q_rad + q_floor


def combi_floor_draw_kw(
    store: Any, temp: float, charge: float, draw: float, dt_hours: float | None,
) -> float:
    """Bound a combi store's draw debit by heat held above ``min(inlet, ambient)`` (#4649)."""
    if dt_hours is not None and dt_hours > 0.0 and store.capacity_kwh_per_c > 0.0:
        floor = min(store.inlet_c, store.ambient_c)
        held = max(0.0, temp - floor) * store.capacity_kwh_per_c / dt_hours
        loss = store.ua_kw_per_c * (temp - store.ambient_c)
        return float(min(draw, max(0.0, charge - loss + held)))
    return draw


def dhw_coil_debit(
    wood: float, inlet: float, mass: float, q_coil: float, scale: float, dt_hours: float,
) -> tuple[float, float]:
    """Debit ``q_coil * scale`` from a wood tank without dropping below ``inlet`` (#4648).

    Returns ``(new_wood_temp, excess_draw_kw)`` so unserved coil heat stays on
    the DHW draw rather than being fabricated.
    """
    if scale <= 0.0:
        return wood, 0.0
    held = max(0.0, wood - inlet) * mass / max(dt_hours, 1e-6)
    debited = q_coil * scale
    if debited > held:
        return inlet, q_coil - held / scale
    return max(inlet, wood - debited * dt_hours / mass), 0.0


def declared_modulation(config: Any) -> bool | None:
    """Whether the user declared the compressor modulating, ``None`` undeclared.

    The one reader of ``compressor_modulation`` and of the legacy
    ``clamp_planned_levels`` (#3289): ``on_off`` -> ``False``,
    ``modulating`` -> ``True``. ``auto`` or absent reads the legacy key,
    ``true`` clamping (on/off) and ``false`` opting out (modulating); any
    other value of either is undeclared, and the probe decides.
    """
    cfg = config or {}
    mode = cfg.get(
        CONF_COMPRESSOR_MODULATION, DEFAULT_COMPRESSOR_MODULATION
    )
    legacy = cfg.get(CONF_CLAMP_PLANNED_LEVELS)
    return (
        False if mode == COMPRESSOR_MODULATION_ON_OFF
        else True if mode == COMPRESSOR_MODULATION_MODULATING
        else False if legacy is True
        else True if legacy is False
        else None
    )


def onto_band(arr: np.ndarray, lo: Any, hi: Any) -> np.ndarray:
    """``arr`` clipped to ``[0, hi]``, a value in ``(0, lo)`` raised to ``lo``.

    ``lo`` and ``hi`` are floats or arrays broadcasting against ``arr``.
    """
    capped = np.where(np.greater(arr, hi), hi, arr)
    nonneg = np.where(np.less(capped, 0.0), 0.0, capped)
    return np.where(
        np.logical_and(np.greater(nonneg, 0.0), np.less(nonneg, lo)),
        lo,
        nonneg,
    )


def project_space_against(
    space: Any, dhw: Any, p_min: float, p_max: float
) -> np.ndarray:
    """Space heating onto what one on/off compressor leaves beside ``dhw``.

    ``dhw`` is the DHW schedule already projected by
    :func:`project_planned_levels`, an ``N`` vector; ``space`` is an ``N``
    vector or a ``B x N`` matrix, broadcast row by row (#3289). One
    compressor serves both channels, so per step space is clipped to
    ``[0, p_max - dhw]`` and a value in ``(0, p_min - dhw)`` is raised to
    that bound: the total lands in ``{0} ∪ [p_min, p_max]`` and DHW keeps
    the level its planner booked. A negative bound needs no floor at 0: a
    cap below 0 clips to 0, and a raise below 0 matches no running level.
    With ``dhw`` zero this is :func:`project_planned_levels`. Design choice:
    a shared scale on the total lost because it writes into the DHW plan the
    space solve treats as fixed.
    """
    other = np.asarray(dhw, dtype=float)
    return onto_band(
        np.asarray(space, dtype=float), float(p_min) - other, float(p_max) - other
    )


def _span_when(left: float | None, right: float | None, ready: bool) -> float:
    """``left - right`` once both ends are floats, else ``0``."""
    span = 0.0
    if (
        left is not None
        and right is not None
        and ready
    ):
        span = left - right
    return (
        span
    )


def flow_setpoint_for_level(
    planned_kw: Any,
    p_min: Any,
    p_max: Any,
    heat_c: float,
    floor_c: float,
) -> float:
    """Heating flow for one planned level, °C.

    Full modulation holds ``heat_c``, so full power still writes the
    configured ceiling. A positive level below it slides toward
    ``floor_c``, the set-point that commands the modulation floor
    (:func:`modulation_floor_flow_c`), so the pump's own water thermostat
    can realize a lower output; a fixed heating flow never cycles. A
    non-positive level is not a partial — a boost over an idle plan still
    holds ``heat_c``. A missing or fixed band keeps ``heat_c``, which is
    the historical constant.
    """
    heat = float(heat_c)
    planned = finite_float(planned_kw)
    lo = finite_float(p_min)
    hi = finite_float(p_max)
    floor = finite_float(floor_c)
    ready = all((
        planned is not None, lo is not None, hi is not None,
        floor is not None, math.isfinite(heat),
    ))
    band = _span_when(hi, lo, ready)
    wide = all((
        ready,
        (planned or 0.0) > (
            0.0
        ),
        band > (
            0.1
        ),
    ))
    raw = (
        _span_when(planned, lo, wide) / band if wide else 0.0
    )
    frac = (
        0.0 if raw < (
            0.0
        ) else 1.0 if raw > (
            1.0
        ) else raw
    )
    low = (
        floor if floor is not None and floor < (
            heat
        ) else heat
    )
    return (
        heat if not wide else low + frac * (heat - low)
    )


def upper_free_heat_kw(
    model: ThermalModel, solar_radiation: float, hour_of_day: float | None,
    area_ratio: float, room_heat_kw: tuple[float, float] | None,
) -> float:
    """Solar, internal, and room-heat gains entering the upper zone, kW."""
    q_solar_u, _ = model.solar_gain_per_zone(solar_radiation)
    q_int = model.internal_gains_at(hour_of_day) if hour_of_day is not None else model.params.internal_gains
    return float(q_solar_u + q_int * area_ratio + (room_heat_kw[0] if room_heat_kw is not None else 0.0))


def combi_space_step(
    model: ThermalModel, store: Any, state: ThermalState,
    powers: tuple[float, float, float, float, float | None],
    weather_step: tuple[float, float, float, float, float | None, float | None],
    controls: tuple[float, float | None, SourceStep | None, tuple[float, float] | None],
    combi_net_fn: Callable[..., float],
) -> tuple[ThermalState, float]:
    """Run one outer step; subdivide net combi draws when ``n_sub > 1`` so emitters cannot double-draw below the floor."""
    sp_kw, dw_kw, draw_kw, ext_kw, comb_kw = powers
    out_c, wind, rain, solar, humidity, hour = weather_step
    dt_hours, valve_target, source, room_kw = controls
    if store is None:
        state = model.simulate_step(
            state=state, electrical_power=sp_kw, outdoor_temp=out_c, wind_speed=wind,
            precipitation=rain, solar_radiation=solar, dt_hours=dt_hours,
            external_heat_kw=ext_kw, valve_target=valve_target, humidity=humidity,
            hour_of_day=hour, buffer_exo_kw=0.0, source=source, room_heat_kw=room_kw,
            partload_power_kw=comb_kw,
        )
        return state, model._step_source_kw
    exo_0 = combi_net_fn(
        model, store, state.buffer_tank_temperature, dw_kw, draw_kw, out_c, humidity,
        dt_hours=dt_hours, partload_power_kw=comb_kw,
    )
    n_sub = model._substeps_and_loss(wind, rain, dt_hours)[0] if exo_0 < 0.0 else 1
    if n_sub == 1:
        state = model.simulate_step(
            state=state, electrical_power=sp_kw, outdoor_temp=out_c, wind_speed=wind,
            precipitation=rain, solar_radiation=solar, dt_hours=dt_hours,
            external_heat_kw=ext_kw, valve_target=valve_target, humidity=humidity,
            hour_of_day=hour, buffer_exo_kw=exo_0, source=source, room_heat_kw=room_kw,
            partload_power_kw=comb_kw,
        )
        return state, model._step_source_kw
    sub_dt = dt_hours / n_sub
    source_sum = 0.0
    for _ in range(n_sub):
        exo_sub = combi_net_fn(
            model, store, state.buffer_tank_temperature, dw_kw, draw_kw, out_c, humidity,
            dt_hours=sub_dt, partload_power_kw=comb_kw,
        )
        state = model.simulate_step(
            state=state, electrical_power=sp_kw, outdoor_temp=out_c, wind_speed=wind,
            precipitation=rain, solar_radiation=solar, dt_hours=sub_dt,
            external_heat_kw=ext_kw, valve_target=valve_target, humidity=humidity,
            hour_of_day=hour, buffer_exo_kw=exo_sub, source=source, room_heat_kw=room_kw,
            partload_power_kw=comb_kw,
        )
        source_sum += model._step_source_kw
    return state, source_sum / n_sub




#: A charging offset below this, kelvin, prices the store itself: a learner
#: with no evidence, or an install with no supply probe, reads 0 and every
#: price is the one before the outlet law existed (R11-OWNER-TWO-TANK-COUPLING-COP).
CHARGE_OFFSET_MIN_K = 0.5


def charging_outlet_c(store_c: Any, offset_k: float, ceiling_c: float | None = None) -> Any:
    """The pump's outlet while it charges a store at ``store_c``, degC:
    the store plus the charging offset, never above the pump's maximum
    outlet where one is configured. Elementwise, so the batch twin's rows
    take the scalar step's own float."""
    if not offset_k >= CHARGE_OFFSET_MIN_K:
        return store_c
    outlet = store_c + offset_k
    return outlet if ceiling_c is None else np.minimum(outlet, ceiling_c)


#: The pump's charging spread, kelvin, where no offset is learned: the
#: coupling flux's divisor while the tanks are joined, never 0 (the space
#: offset's documented prior, ``flow_lift.charge_offset_priors``).
COUPLING_SPREAD_PRIOR_K = 5.0


def coupling_flux_kw(
    pump_heat_kw: Any, buf_c: Any, wood_c: Any, offset_k: float, phi: float,
    capacities_kwh_k: tuple[float, float], dt_hours: float, ceiling_c: float | None = None,
) -> Any:
    """Heat the pump's flow carries from the buffer side into the wood tank
    through the joining pipes, kW (R11-OWNER-TWO-TANK-COUPLING-COP).

    ``phi`` of the pump's flow, ``pump_heat_kw / spread``, crosses at the
    outlet's lead over the wood tank. It is never negative and never above
    the wood tank's ceiling. In one step it never passes the two tanks'
    equilibrium (``C_eq = C_buf C_w / (C_buf + C_w)``). Elementwise for the batch twin."""
    c_buf, c_w = capacities_kwh_k
    spread = offset_k if offset_k >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K
    lead = charging_outlet_c(buf_c, offset_k, ceiling_c) - wood_c
    flux = phi * (pump_heat_kw / spread) * lead
    bound = c_buf * c_w / (c_buf + c_w) * lead / dt_hours
    room = (WOOD_TANK_MAX_TEMP - wood_c) * c_w / dt_hours
    if np.ndim(flux) == 0 and np.ndim(wood_c) == 0:
        return max(min(flux, bound, room), 0.0)
    return np.maximum(np.minimum(np.minimum(flux, bound), room), 0.0)


def coupling_phi(p: ThermalParameters, c_buf: float, c_w: float) -> float:
    """The coupling's share: the learned one, else the wood tank's share of
    the two tanks' capacity."""
    return p.coupling_phi if p.coupling_phi is not None else c_w / (c_buf + c_w)


#: The setup tab's two-tank plumbing answers: each option key apply_topology
#: stores, with the values it accepts, for this one layout only.
PLUMBING_LAYOUT = TOPOLOGY_TWO_TANK_4WAY
PLUMBING_ANSWERS: dict[str, tuple[str, ...]] = {CONF_TANK_COUPLING: TANK_COUPLINGS, CONF_PUMP_INLET: PUMP_INLETS}


def tanks_coupled(p: ThermalParameters) -> bool:
    """The tanks joined top and bottom with the pump's inlet on the bottom
    pipe, so its flow charges the wood tank too; any other answer, or none,
    is separate tanks."""
    return p.tank_coupling == TANK_COUPLING_JOINED and p.pump_inlet == PUMP_INLET_JOINING_PIPE


def two_tank_coupling_kw(
    p: ThermalParameters, pump_heat_kw: Any, buf_c: Any, wood_c: Any,
    capacities_kwh_k: tuple[float, float], dt_hours: float,
) -> Any | None:
    """This step's coupling flux for the configured plumbing, kW; None for
    separate tanks, so their rates keep the floats from before the term."""
    if not tanks_coupled(p):
        return None
    return coupling_flux_kw(
        pump_heat_kw, buf_c, wood_c, p.charge_offset_space_k, coupling_phi(p, *capacities_kwh_k),
        capacities_kwh_k, dt_hours, p.pump_max_outlet_c)


def wood_coupling_kw(
    p: ThermalParameters | None, pump_heat_kw: float | None, buf_c: float | None, wood_c: float | None,
    dt_hours: float,
) -> float | None:
    """The measured plant's coupling flux, kW, for the wood ledger: None
    unless the two-tank model runs with joined tanks and every reading is known."""
    if p is None or not (p.two_tank_modelled and tanks_coupled(p)):
        return None
    if pump_heat_kw is None or buf_c is None or wood_c is None:
        return None
    caps = (buffer_capacity(p), p.wood_tank_thermal_mass)
    return float(coupling_flux_kw(
        max(0.0, pump_heat_kw), buf_c, wood_c, p.charge_offset_space_k, coupling_phi(p, *caps), caps, dt_hours,
        p.pump_max_outlet_c))


def dhw_heat_cap_kw(full_kw: Any, temp_c: Any, offset_k: float, ceiling_c: float | None) -> Any | None:
    """The most heat a hot-water charge puts into a tank at ``temp_c``, kW.

    A heat exchanger of conductance ``full_kw / offset_k`` (the pump's full
    heat across its charging offset) between the tank and an outlet held at
    the ceiling: the charge slows above ``ceiling - offset`` and stops at the
    ceiling. ``full_kw`` may be the heat per unit of COP, which the taper
    scales alike. ``None`` with no ceiling or no offset: nothing tapers."""
    if ceiling_c is None or not offset_k >= CHARGE_OFFSET_MIN_K:
        return None
    return np.maximum(full_kw * (ceiling_c - temp_c) / offset_k, 0.0)


def valve_ua(p: ThermalParameters) -> float:
    """Every emitter's conductance behind a valve, kW/K, backed out of the
    nameplate output at the design flow-to-zone difference."""
    return (
        p.max_electrical_power * p.cop_nominal_floored
        / p.emitter_design_delta_t_floored
    )


def valve_flow_set(
    p: ThermalParameters, valve_target: float | None, outdoor_temp: float,
    heat_loss_coefficient: float, emitter_ua: float,
    lower_heat_loss_coefficient: float = 0.0,
    room_heat_kw: tuple[float, float] | None = None,
) -> float:
    """The flow temperature the valve regulates to this step. A per-step
    ``valve_target`` (how a commanded valve holds its charge) beats the
    configured target; an unconfigured one is the top of the comfort band.

    A single-zone valve feeds every emitter into the slab, which reaches the
    room through ``slab_heat_transfer`` in series, and the room's
    ``internal_gains`` cover part of its loss: the curve holds its target only
    with both in it (R11-VALVE-REFERENCE). Two zones take the upper floor's
    loss and ``lower_heat_loss_coefficient``: a direct slab sums them; behind a
    valve-fed slab each term weighs a zone as the steady ``_two_zone_rates``
    solution weighs it in the room the thermostat reads (R11-SEAM-two-zone-slab)."""
    target = (p.mixing_valve_target or p.comfort_ceiling) if valve_target is None else float(valve_target)
    free_heat_kw = 0.0
    if not p.two_zone_enabled:
        k_slab = p.slab_heat_transfer_floored
        emitter_ua = emitter_ua * k_slab / (emitter_ua + k_slab)
        free_heat_kw = p.internal_gains
        if room_heat_kw is not None:
            free_heat_kw += room_heat_kw[0] + room_heat_kw[1]
    elif p.slab_fed_direct:
        heat_loss_coefficient += lower_heat_loss_coefficient
        if room_heat_kw is not None:
            free_heat_kw = room_heat_kw[0] + room_heat_kw[1]
    else:
        r, c, k_slab = p.upper_floor_area_ratio, p.inter_zone_transfer, p.slab_heat_transfer_floored
        ua_rad = p.radiator_power_fraction * emitter_ua
        ua_floor = (1.0 - p.radiator_power_fraction) * emitter_ua
        ua_slab = ua_floor * k_slab / (ua_floor + k_slab)  # the slab in series
        w_upper = r * (ua_slab + lower_heat_loss_coefficient + c) + (1.0 - r) * c
        w_lower = r * c + (1.0 - r) * (ua_rad + heat_loss_coefficient + c)
        w_sum = w_upper + w_lower
        free_heat_kw = (w_upper * r + w_lower * (1.0 - r)) * p.internal_gains / w_sum
        if room_heat_kw is not None:
            free_heat_kw += (w_upper * room_heat_kw[0] + w_lower * room_heat_kw[1]) / w_sum
        emitter_ua = (w_upper * ua_rad + w_lower * ua_slab) / w_sum
        heat_loss_coefficient = (
            w_upper * heat_loss_coefficient + w_lower * lower_heat_loss_coefficient) / w_sum
    return mixing_valve.flow_setpoint(
        target_temp=target,
        outdoor_temp=outdoor_temp,
        heat_loss_coefficient=heat_loss_coefficient,
        emitter_ua=emitter_ua,
        free_heat_kw=free_heat_kw,
    )


def _tank_bounded_draw(
    drawn: Any, thermal_power: Any, q_buf_loss: Any, c_buf: float,
    T_buf: Any, floor_temp: Any, dt_hours: float,
) -> Any:
    """What the emitters receive of ``drawn``: no more than this step's
    input less standing loss plus the heat the tank holds above the coldest
    store it feeds (the energy bound, never a temperature clip)."""
    available = (
        thermal_power
        - q_buf_loss
        + c_buf
        * np.maximum(0.0, T_buf - floor_temp)
        / max(dt_hours, 1e-6)
    )
    return np.minimum(drawn, np.maximum(available, 0.0))


def single_valve_rates(
    p: ThermalParameters, T_buf: Any, T_slab: Any, thermal_power: Any,
    outdoor_temp: float, u_eff: float, valve_target: float | None,
    dt_hours: float, source: SourceStep | None = None, *, emitter_factor: float = 1.0,
    room_heat_kw: tuple[float, float] | None = None,
) -> tuple[Any, Any, Any, Any]:
    """The single-zone tank behind a valve: (slab delivery kW, dT_buf K/h,
    refused kW, second-source kW), floats or batch arrays through one
    expression. ``emitter_factor`` scales the circuit's kW at the curve
    before the store/source split and the tank bound (:func:`metered_step`).

    The two-zone throttled law with every emitter on the slab: the pump
    charges the tank, the valve feeds the slab at the curve (or the tank
    when colder), the draw is bounded by the energy the tank holds above
    the slab, and the ``buffer_max_temp`` clamp books what it refuses.
    """
    ua = valve_ua(p)
    c_buf = buffer_capacity(p)
    flow_set = valve_flow_set(p, valve_target, outdoor_temp, u_eff, ua, room_heat_kw=room_heat_kw)
    q_buf_loss = buffer_loss_kw(p, T_buf)
    source_kw: Any = 0.0
    lifted = source_active(source)
    if lifted:
        # A priced source in series on the flow (R11-OUTSIDE-HYBRID-SOURCE):
        # the tank gives its share, the source the rest, the slab both.
        (q_slab,), (source_kw,) = series_lift(
            [(np.maximum(0.0, ua * (flow_set - T_slab)) * emitter_factor, T_slab)], flow_set, T_buf,
            lambda drawn: _tank_bounded_draw(
                drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours),
            cast(SourceStep, source), p.emitter_design_delta_t_floored,
        )
    else:
        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab)) * emitter_factor
        q_slab = _tank_bounded_draw(
            drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours
        )
    dT_buf = (thermal_power - q_slab - q_buf_loss) / c_buf
    headroom_k = np.maximum(0.0, p.buffer_max_temp - T_buf)
    dT_cap = headroom_k / max(dt_hours, 1e-6)
    refused = np.maximum(0.0, dT_buf - dT_cap) * c_buf
    # Off, the slab gets the store's draw exactly as before the source existed.
    q_emitted = q_slab + source_kw if lifted else q_slab
    return q_emitted, np.minimum(dT_buf, dT_cap), refused, source_kw


def _valve_draw_circuits(
    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
    wind_speed: float, precipitation: float,
) -> list[tuple[float, float, float]]:
    """Each emitter circuit behind the valve as ``(ua kW/K, the highest
    water temperature it sees, the zone it heats)``, at the configured
    curve: the circuits ``single_valve_rates`` and
    ``_valve_two_zone_delivery`` draw through (a direct slab sees raw tank
    water, so no curve caps it)."""
    p = model.params
    if not p.two_zone_enabled:
        ua = valve_ua(p)
        u_eff = model.effective_heat_loss_coefficient(
            p.heat_loss_coefficient, wind_speed, precipitation)
        flow_set = valve_flow_set(p, None, outdoor_temp, u_eff, ua)
        return [(ua, flow_set, state.slab_temperature)]
    ua_rad = p.radiator_power_fraction * valve_ua(p)
    ua_floor = (1.0 - p.radiator_power_fraction) * valve_ua(p)
    u_upper, u_lower = model._zone_loss(wind_speed, precipitation)
    flow_set = valve_flow_set(
        p, None, outdoor_temp, u_upper, ua_rad + ua_floor, u_lower)
    return [
        (ua_rad, flow_set, state.upper_floor_temperature),
        (ua_floor, math.inf if p.slab_fed_direct else flow_set,
         state.slab_temperature),
    ]


def _circuit_draw(circuits: list[tuple[float, float, float]], tank: float) -> float:
    """What the circuits draw from a tank at ``tank`` degC, kW."""
    return sum(ua * max(0.0, min(tank, top) - zone) for ua, top, zone in circuits)


def valve_hold_temperature(
    model: "ThermalModel", state: ThermalState, need_kw: float,
    outdoor_temp: float, wind_speed: float, precipitation: float,
) -> float:
    """The lowest tank temperature whose draw behind the valve is ``need_kw``.

    Capped at the curve the valve mixes down to and ``buffer_max_temp``: heat
    above it reaches no emitter. Where a thermostat keeps its tank
    (R10-BUFFER-STORE), and so where its first step starts from.
    """
    p = model.params
    circuits = _valve_draw_circuits(
        model, state, outdoor_temp, wind_speed, precipitation)
    # The draw is piecewise linear in the tank temperature, kinked where a
    # circuit starts drawing (its zone) and where its curve caps it; the
    # highest kink is the curve's top, or the cap behind a direct slab.
    # Its inverse is the same line read the other way, and a need past the
    # highest kink's draw holds that kink.
    kinks = sorted({
        min(t, p.buffer_max_temp) for _, top, zone in circuits for t in (top, zone)
    })
    return float(np.interp(need_kw, [_circuit_draw(circuits, k) for k in kinks], kinks))


def valve_top_draw(
    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
    wind_speed: float, precipitation: float,
) -> float:
    """The most the emitters can draw behind the valve, kW: the tank at the
    curve's top (or ``buffer_max_temp``), past which a hotter tank adds nothing."""
    circuits = _valve_draw_circuits(
        model, state, outdoor_temp, wind_speed, precipitation)
    return _circuit_draw(circuits, model.params.buffer_max_temp)



def valve_top_equilibrium(
    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
    wind_speed: float, precipitation: float, solar_radiation: float,
) -> ThermalState | None:
    """The two-zone house where the plant settles with every circuit behind
    the valve drawing at the curve's top (``valve_top_draw``): the floors
    apart, radiators above, slab-fed floor below -- the warmest steady state
    the valve lets through. ``None`` where a circuit's top sits at or below
    the zone it heats, which draws nothing there.

    With each zone below its circuit's top the plant's rates
    (``_two_zone_rates``) are affine in the three zone temperatures, so one
    linear solve of them is the equilibrium, exact.
    """
    p = model.params
    (ua_rad, top_rad, _), (ua_floor, top_floor, _) = _valve_draw_circuits(
        model, state, outdoor_temp, wind_speed, precipitation)
    t_rad, t_floor = min(top_rad, p.buffer_max_temp), min(top_floor, p.buffer_max_temp)
    u_upper, u_lower = model._zone_loss(wind_speed, precipitation)

    def rates(x: np.ndarray) -> np.ndarray:
        return np.array(model._two_zone_rates(
            x[0], x[1], x[2], outdoor_temp, ua_rad * (t_rad - x[0]),
            ua_floor * (t_floor - x[2]), (u_upper, u_lower), solar_radiation, None))

    x0 = np.array([state.upper_floor_temperature, state.lower_floor_temperature, state.slab_temperature])
    at_x0 = rates(x0)
    upper, lower, slab = x0 + np.linalg.solve(
        np.column_stack([rates(x0 + e) - at_x0 for e in np.eye(3)]), -at_x0)
    if upper >= t_rad or slab >= t_floor:
        return None
    return replace(
        state,
        room_temperature=float(floor_weighted_room(upper, lower, p.upper_floor_area_ratio)),
        upper_floor_temperature=float(upper), lower_floor_temperature=float(lower),
        slab_temperature=float(slab),
    )


def valve_charge_demand(
    model: "ThermalModel", state: ThermalState, need_kw: float,
    outdoor_temp: float, wind_speed: float, precipitation: float,
    dt_hours: float,
) -> float:
    """Thermal kW a pump behind a valve makes this step so its emitters
    receive ``need_kw`` the next: what they draw at the tank's present
    temperature, its standing loss, and the charge that moves the tank to
    the lowest temperature whose draw is ``need_kw`` -- never past the
    curve the valve mixes down to, nor ``buffer_max_temp``.

    The thermostat reference's tank law (R10-BUFFER-STORE): sizing the
    pump to the emitters' need alone charged the tank toward its cap
    whenever the need exceeded what the curve delivers, and the refused
    heat was paid for and reported as savings. Heat above the curve
    reaches no emitter, so a thermostat never buys it.
    """
    if need_kw <= 0.0:
        return 0.0  # no demand: the pump idles and the tank coasts
    p = model.params
    circuits = _valve_draw_circuits(
        model, state, outdoor_temp, wind_speed, precipitation)
    tank = state.buffer_tank_temperature
    goal = valve_hold_temperature(
        model, state, need_kw, outdoor_temp, wind_speed, precipitation)
    loss = buffer_loss_kw(p, tank)
    return float(
        _circuit_draw(circuits, tank) + loss
        + buffer_capacity(p) * (goal - tank) / dt_hours
    )


@dataclass(frozen=True, slots=True)
class SourceStep:
    """A priced second heat source at one step (R11-OUTSIDE-HYBRID-SOURCE, #4001,
    Markus8510): a boiler, pellet stove or district-heat exchanger in series on
    the emitters' flow, after the pump's store.

    ``capacity_kw`` is the most it delivers, ``math.inf`` uncapped; zero or
    less is off, which the kernel reads as no source at all.
    ``hold_temp_c`` is the temperature it holds its section at, ``None`` for
    one that only tops the flow up to the curve. ``design_spread_k`` is the
    emitters' flow-to-return spread at the design point, kelvin.
    """

    capacity_kw: float
    hold_temp_c: float | None
    design_spread_k: float


@dataclass(frozen=True, kw_only=True)
class SecondSource:
    """The source over a horizon: a capacity per step, zero where it is not
    available, with the hold temperature and the design spread it keeps."""

    capacity_kw: np.ndarray
    hold_temp_c: float | None = None
    design_spread_k: float

    def at(self, i: int) -> SourceStep | None:
        """Step ``i``'s source, ``None`` where its capacity is zero (off)."""
        cap = float(self.capacity_kw[i])
        if not cap > 0.0:
            return None
        return SourceStep(cap, self.hold_temp_c, self.design_spread_k)


def source_steps(
    series: SecondSource | None, n_steps: int,
) -> tuple[list[SourceStep | None], np.ndarray]:
    """A trajectory's source per step, ``None`` throughout without one, and
    the zeroed track its steps book their kW on."""
    steps: list[SourceStep | None] = (
        [None] * n_steps if series is None else [series.at(i) for i in range(n_steps)])
    return steps, np.zeros(n_steps)


def source_track(series: SecondSource | None, track: np.ndarray) -> np.ndarray | None:
    """The track a trajectory returns: ``None`` without a source."""
    return None if series is None else track


def priced_source(
    series: SecondSource | None, cost: Any, n_steps: int,
) -> tuple[SecondSource | None, np.ndarray | None]:
    """The source a solve plans and its cost per kWh of heat, ``n_steps``
    long (R11-OUTSIDE-HYBRID-SOURCE-P2, #4001, Markus8510).

    A step with no finite, non-negative cost carries no capacity: a source
    the plan cannot price is not planned. No capacity on any step is
    ``(None, None)``, the solve without a source bit for bit.
    """
    if series is None or cost is None:
        return None, None
    head = np.asarray(cost, dtype=float)[:n_steps]
    cost = np.pad(head, (0, n_steps - head.size), constant_values=np.nan)
    priced = np.isfinite(cost) & (cost >= 0.0)
    cap = np.clip(np.asarray(series.capacity_kw, dtype=float), 0.0, None)[:n_steps]
    capacity = np.where(priced, np.pad(cap, (0, n_steps - cap.size)), 0.0)
    if not np.any(capacity > 0.0):
        return None, None
    return replace(series, capacity_kw=capacity), np.where(priced, cost, 0.0)


def fuel_cost(cost: np.ndarray, source_kw: np.ndarray, dt: float) -> float:
    """The source's fuel over one trajectory, money: per step its cost times
    its delivered kW times ``dt``. ``math.fsum`` over the elementwise
    products, so a batch twin running it per row agrees bit for bit whatever
    the row's memory layout (``fixer.md`` step 15)."""
    return math.fsum((cost * source_kw).tolist()) * dt


def fuel_report(
    cost: np.ndarray | None, source_kw: np.ndarray | None, dt: float,
) -> tuple[list[float] | None, float | None]:
    """A plan's source kW per step and its fuel, money; ``(None, None)``
    without a source."""
    if cost is None or source_kw is None:
        return None, None
    return source_kw.tolist(), fuel_cost(cost, source_kw, dt)


def end_price(series: SecondSource | None, cost: np.ndarray | None) -> float | None:
    """The source's cost per kWh of heat at the horizon's last step, ``None``
    where it is off there: the price a terminal refill is capped at."""
    if series is None or cost is None or not series.capacity_kw[-1] > 0.0:
        return None
    return float(cost[-1])


def source_active(source: SourceStep | None) -> bool:
    """Whether a step's source delivers at all: off is ``None`` or no capacity."""
    return source is not None and source.capacity_kw > 0.0


def source_lifts(p: ThermalParameters, throttled: bool, two_tank: bool) -> bool:
    """Whether the plant can carry a source in series on the flow: behind a
    valve, and on two zones neither with a wood tank nor a direct slab (the
    layouts the mode refuses, which the kernel reads as no source)."""
    return throttled and not (p.two_zone_enabled and (two_tank or p.slab_fed_direct))


def _circuit_total(terms: list[Any]) -> Any:
    """Left-to-right sum of per-circuit terms: builtin ``sum`` compensates on
    exact floats and not on arrays, which would split the scalar step from its
    batch twin."""
    total = terms[0]
    for term in terms[1:]:
        total = total + term
    return total


def series_lift(
    circuits: list[tuple[Any, Any]], flow_c: Any, tank_c: Any,
    bound: Callable[[Any], Any], source: SourceStep, design_dt_k: float,
) -> tuple[list[Any], list[Any]]:
    """Each emitter circuit's heat split between the store and the source:
    ``(store kW per circuit, source kW per circuit)``, floats or batch arrays
    through one expression, so the scalar step and its twin agree bit for bit.

    ``circuits`` is ``(emitter kW at the curve, zone degC)`` per circuit. The
    water-side capacity rate is the emitter conductance times the design
    flow-to-zone difference over the design spread, so the return is the
    flow less the flow-to-zone difference scaled by spread over design
    difference. Water leaves the store's section at the tank, no hotter than
    the lift-to temperature: the larger of the curve and the source's hold.
    So the store's share is (min(tank, lift) - return) / (lift - return). It
    is one at or above the lift, today's law. Below the return it is
    negative: the source warms the store, and its fuel is booked. The source covers the
    rest, clipped to its capacity; a clip lowers what the emitters receive
    (never below zero), and ``bound`` (the caller's tank energy bound,
    ``_tank_bounded_draw``) caps the store's total draw, scaling each
    circuit's store share alike.
    """
    lift_c = flow_c if source.hold_temp_c is None else np.maximum(flow_c, source.hold_temp_c)
    spread_ratio = source.design_spread_k / design_dt_k
    stores, sources = [], []
    for q_kw, zone_c in circuits:
        return_c = flow_c - np.maximum(0.0, flow_c - zone_c) * spread_ratio
        span_k = lift_c - return_c
        share = np.where(
            span_k > 0.0,
            (np.minimum(tank_c, lift_c) - return_c) / np.where(span_k > 0.0, span_k, 1.0),
            1.0,
        )
        stores.append(share * q_kw)
        sources.append(q_kw - share * q_kw)
    total_kw = _circuit_total(sources)
    clip = np.where(
        total_kw > source.capacity_kw,
        source.capacity_kw / np.where(total_kw > 0.0, total_kw, 1.0),
        1.0,
    )
    sources = [src * clip for src in sources]
    stores = [np.maximum(0.0, st + src) - src for st, src in zip(stores, sources)]
    drawn = _circuit_total(stores)
    bounded = bound(drawn)
    scale = np.where(drawn > bounded, bounded / np.where(drawn > 0.0, drawn, 1.0), 1.0)
    return [st * scale for st in stores], sources



def two_zone_uas(p: ThermalParameters) -> tuple[float, float]:
    """The radiator and floor circuits' conductances behind a two-zone valve,
    kW/K, backed out of the nameplate output at the design flow-to-zone
    difference: the expressions ``_valve_two_zone_delivery`` and the batch
    twin write out."""
    design_power = p.max_electrical_power * p.cop_nominal_floored
    design_dt = p.emitter_design_delta_t_floored
    return (
        p.radiator_power_fraction * design_power / design_dt,
        (1.0 - p.radiator_power_fraction) * design_power / design_dt,
    )


def two_zone_lift(
    p: ThermalParameters, temps: tuple[Any, Any, Any], flow_set: Any,
    thermal_power: Any, q_buf_loss: Any, dt_hours: float, source: SourceStep,
    *, emitter_factor: float = 1.0,
) -> tuple[Any, Any, Any, Any]:
    """The two-zone valve's circuits under a priced second source, kW.

    ``temps`` is the upper floor, slab and tank. Returns the radiators and the
    floor from the store, then the radiators and the floor from the source.
    One expression serves the scalar step and its batch twin. The store's
    draw is bounded above the coldest zone it feeds, as without the source."""
    T_upper, T_slab, T_buf = temps
    ua_rad, ua_floor = two_zone_uas(p)
    floor_temp = np.minimum(T_upper, T_slab)
    (st_rad, st_floor), (src_rad, src_floor) = series_lift(
        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)) * emitter_factor, T_upper),
         (np.maximum(0.0, ua_floor * (flow_set - T_slab)) * emitter_factor, T_slab)],
        flow_set, T_buf,
        lambda drawn: _tank_bounded_draw(
            drawn, thermal_power, q_buf_loss, buffer_capacity(p), T_buf,
            floor_temp, dt_hours),
        source, p.emitter_design_delta_t_floored,
    )
    return st_rad, st_floor, src_rad, src_floor


def two_tank_active(p: ThermalParameters, state: ThermalState) -> bool:
    """Whether a valved step models the wood tank as its own store (issue
    #40): the layout gates it on and the state carries a real wood
    temperature; either missing reduces to the single tank, the stale-probe
    fallback included."""
    return p.two_tank_modelled and state.wood_tank_temperature is not None


def two_zone_flow_set(
    p: ThermalParameters, valve_target: float | None, outdoor_temp: float, zone_loss: tuple[float, float],
    room_heat_kw: tuple[float, float] | None = None,
) -> Any:
    """The curve the two-zone valve holds this step, which the store law and
    the source's lift both read. The plan lowers it between charging and the
    price peak so the tank keeps its heat for when it is worth most, which a
    fixed target physically cannot do."""
    ua_rad, ua_floor = two_zone_uas(p)
    return valve_flow_set(p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1], room_heat_kw)


def lift_delivery(
    p: ThermalParameters, state: ThermalState, delivery: tuple[float, float],
    thermal_power: float, q_buf_loss: float, flow_set: float, dt_hours: float,
    source: SourceStep | None, *, emitter_factor: float = 1.0,
) -> tuple[float, float, float, float]:
    """The scalar two-zone valve step's ``(q_rad, q_floor)`` from the store
    and the source's kW on each circuit. Where no source lifts this step:
    ``delivery`` (the store law's, already scaled) and no source heat. Else
    ``two_zone_lift`` at the curve ``flow_set``, ``emitter_factor`` applied
    there once."""
    if not (source_active(source) and source_lifts(p, True, two_tank_active(p, state))):
        return delivery[0], delivery[1], 0.0, 0.0
    lift = two_zone_lift(
        p, (state.upper_floor_temperature, state.slab_temperature,
            state.buffer_tank_temperature),
        flow_set, thermal_power, q_buf_loss, dt_hours, cast(SourceStep, source),
        emitter_factor=emitter_factor)
    return float(lift[0]), float(lift[1]), float(lift[2]), float(lift[3])


#: The metered step's fixed point (R11-OWNER-FLOW-METER-HEAT-P2, note dr-nsub):
#: corrective passes after the first forced one, and the relative error of the
#: delivered mean against the metered kW that stops them. Three corrections
#: bring every row the tank bound leaves free within 0.0019 on the 10/35/100 L
#: grid (``dev/audit/harnesses/r11_flow_meter_house_nsub.py``); a fourth moves
#: no row the probe measured.
METERED_CORRECTIONS = 3
METERED_TOLERANCE = 1e-4


class MeteredStep(NamedTuple):
    """The last metered step (:func:`metered_step`): the metered kW less the
    published pass's emitter mean, a modelled zero left unforced, the last
    pass outside tolerance, and the passes run."""

    shortfall_kw: float = 0.0
    unforced: bool = False
    unconverged: bool = False
    passes: int = 1


def metered_step(
    model: ThermalModel, house_kw: float, dt_hours: float, step: Callable[[], ThermalState],
) -> ThermalState:
    """One valved step whose emitters deliver the metered ``house_kw``.

    ``step`` runs the model's step from the same opening state each call. The
    first run, unforced, books the emitters' modelled mean m; the next runs
    the valve laws with the factor k = ``house_kw`` / m, constant over its
    sub-steps. A subdivided step's tank feeds its own later sub-steps back.
    So k is corrected by metered over delivered (k <- k x metered / d), at
    most ``METERED_CORRECTIONS`` times. It stops once the delivered mean is
    within ``METERED_TOLERANCE`` of the metered, or is not positive. The last pass is published: its state, and ``_step_house``
    (:class:`MeteredStep`), whose shortfall is the tank bound's refusal. A
    modelled mean of zero or less is left unforced: nothing is fabricated.
    An unvalved or direct-slab layout is the step itself: there the pump's
    heat is the emitters'.
    """
    p = model.params
    model._step_house = MeteredStep()
    if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled and p.slab_fed_direct):
        return step()
    result, passes = step(), 1
    delivered_kw = model._step_emitter_kwh / dt_hours
    if delivered_kw <= 0.0:
        model._step_house = MeteredStep(house_kw, house_kw > 0.0)
        return result
    factor = 1.0
    try:
        for _ in range(METERED_CORRECTIONS + 1):
            factor *= house_kw / delivered_kw
            model._emitter_factor = factor
            result, passes = step(), passes + 1
            delivered_kw = model._step_emitter_kwh / dt_hours
            if abs(delivered_kw - house_kw) <= METERED_TOLERANCE * house_kw or delivered_kw <= 0.0:
                break
    finally:
        model._emitter_factor = 1.0
    shortfall = house_kw - delivered_kw
    model._step_house = MeteredStep(shortfall, False, abs(shortfall) > METERED_TOLERANCE * house_kw, passes)
    return result


def source_planned_sek(cost: np.ndarray | float, heat: np.ndarray, dt: float) -> float:
    """One supplier's planned fuel over the horizon: vector or scalar price times heat."""
    if isinstance(cost, np.ndarray):
        return fuel_cost(cost, heat, dt)
    return float(cost) * float(np.sum(heat)) * dt


def cap_deferred_cost(cost: float, stored_gap: float, source_price: float | None) -> float:
    """Cap terminal refill/credit at the refill-face supplier's heat price (#4001)."""
    if source_price is None:
        return cost
    if stored_gap > 0.0:
        return min(cost, stored_gap * source_price)
    if stored_gap < 0.0:
        return max(cost, stored_gap * source_price)
    return cost
