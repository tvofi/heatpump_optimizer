"""The store behind a mixing valve: the emitter circuits it feeds, what they
draw from the tank, and the charge that holds it.

Moved out of ``thermal_model`` whole (R11-OUTSIDE-HYBRID-SOURCE, #4001,
Markus8510), where the scalar step, its batch twin and the thermostat
reference call it; nothing here reads ``thermal_model`` at run time, so the
kernel imports it and never the reverse.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace
from functools import partial
from typing import TYPE_CHECKING, Any, Callable, NamedTuple, cast

import numpy as np

from . import mixing_valve
from .const import (
    CONF_PUMP_INLET, CONF_TANK_COUPLING, PUMP_INLET_JOINING_PIPE, PUMP_INLETS, TANK_COUPLING_JOINED, TANK_COUPLINGS,
    TOPOLOGY_TWO_TANK_4WAY, WOOD_TANK_MAX_TEMP, WOOD_TANK_MIN_MARGIN,
)
from .emitters import FLOOR_FLOW_MAX_C, emitter_circuits
from .zone_groups import ZoneArrays, sum_groups, with_zone_temperatures, zone_arrays, zone_loss, zone_temperatures

if TYPE_CHECKING:
    from .thermal_model import DhwStore, ThermalModel, ThermalParameters, ThermalState

#: Bisection steps for a held temperature or heat: 2**-40 of the span
#: searched, far below any sensor's resolution.
HELD_BISECTIONS = 40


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


def combi_net_floored_kw(store: DhwStore, temp: Any, net_kw: Any, dt_hours: float) -> Any:
    """A combi store's net hot-water flux ``net_kw`` at ``temp``, the draw in
    it held to what the store has over ``dt_hours`` above ``store_step``'s
    cold-water floor (#4649): its own float where that floor is not reached.
    Elementwise for the batch twin."""
    held = np.maximum(temp - min(store.inlet_c, store.ambient_c), 0.0) * store.capacity_kwh_per_c
    loss = store.ua_kw_per_c * (temp - store.ambient_c)
    return np.maximum(net_kw, np.minimum(loss - held / max(dt_hours, 1e-6), 0.0))


def dhw_coil_debit(
    wood: float, inlet: float, mass: float, coil_kw: float, scale: float, dt_hours: float,
) -> tuple[float, float]:
    """A refill coil's debit of ``coil_kw * scale`` from a wood tank, as
    ``(its new temperature, the coil kW it could not serve)``. The tank gives
    what it holds above ``inlet`` (#4648). The rest stays on the hot-water
    draw, exactly 0 where the tank serves it all."""
    asked = coil_kw * scale * dt_hours
    served = min(asked, max(0.0, wood - inlet) * mass)
    return wood - served / mass, (asked - served) / max(scale * dt_hours, 1e-9)


#: A charging offset below this, kelvin, prices the store itself: an install
#: with no supply probe reads 0, while a probed install below
#: ``FLOW_BIAS_MIN_SAMPLES`` returns its prior (``ChargeOffset.offset_k``).
CHARGE_OFFSET_MIN_K = 0.5


def charging_outlet_c(store_c: Any, offset_k: float, ceiling_c: float | None = None) -> Any:
    """The pump's outlet while it charges a store at ``store_c``, degC.
    Returns ``store_c`` unclipped below ``CHARGE_OFFSET_MIN_K``; otherwise adds
    ``offset_k`` and caps at ``ceiling_c`` when set. Elementwise for the batch
    twin."""
    if not offset_k >= CHARGE_OFFSET_MIN_K:
        return store_c
    outlet = store_c + offset_k
    return outlet if ceiling_c is None else np.minimum(outlet, ceiling_c)


#: The pump's charging spread, kelvin, where no offset is learned: the
#: coupling flux's divisor while the tanks are joined, never 0 (the space
#: offset's documented prior, ``flow_lift.charge_offset_priors``).
COUPLING_SPREAD_PRIOR_K = 5.0


def coupling_spread_k(offset_k: float) -> float:
    """The pump's charging spread the coupling divides by, kelvin: the learned offset, else the prior."""
    return offset_k if offset_k >= CHARGE_OFFSET_MIN_K else COUPLING_SPREAD_PRIOR_K


def coupling_flux_kw(
    pump_heat_kw: Any, buf_c: Any, wood_c: Any, offset_k: float, phi: float,
    capacities_kwh_k: tuple[float, float], dt_hours: float, ceiling_c: float | None = None,
) -> Any:
    """Heat the pump's flow carries from the buffer side into the wood tank
    through the joining pipes, kW (R11-OWNER-TWO-TANK-COUPLING-COP).

    ``phi`` of the pump's flow, ``pump_heat_kw / spread``, crosses at the
    outlet's lead over the wood tank. It is never negative and never above
    the wood tank's ceiling. The outlet drives it and the tanks bound it: one
    step moves at most what evens them out (``C_eq (T_buf - T_wood)``,
    ``C_eq = C_buf C_w / (C_buf + C_w)``). So the buffer never ends below the
    wood tank. Elementwise for the batch twin."""
    c_buf, c_w = capacities_kwh_k
    lead = charging_outlet_c(buf_c, offset_k, ceiling_c) - wood_c
    flux = phi * (pump_heat_kw / coupling_spread_k(offset_k)) * lead
    bound = c_buf * c_w / (c_buf + c_w) * (buf_c - wood_c) / dt_hours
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


def wood_coupled(p: ThermalParameters | None) -> bool:
    """Whether this plant's pump heat reaches the wood tank: the two-tank model with joined tanks."""
    return p is not None and p.two_tank_modelled and tanks_coupled(p)


def wood_coupling_kw(
    p: ThermalParameters | None, pump_heat_kw: float | None, buf_c: float | None, wood_c: float | None,
    dt_hours: float,
) -> float | None:
    """The measured plant's coupling flux, kW, for the wood ledger: None
    unless the two-tank model runs with joined tanks and every reading is known."""
    if p is None or not wood_coupled(p):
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


def tank_charge_rate(
    p: ThermalParameters, dT_buf: Any, pump_kw: Any, T_buf: Any, c_buf: float, dt_hours: float, flow_c: float,
    crossed_kw: Any = None, limits: StepLimits | None = None,
) -> tuple[Any, Any]:
    """The valved tank's rate under its two ceilings, K/h, and the heat they
    refuse, kW: the one clamp of every throttled step, scalar or batch.

    All heat stops at ``buffer_max_temp``. The pump's part, ``pump_kw``, also
    stops at ``pump_heat_stop_c``, ``flow_c`` the water the valve mixes this step, or at the store temperature ``limits`` ask of
    it where that is higher. What warms the tank without it (a wood fire, a combi store's hot-water side) does not. Of the pump's heat,
    ``crossed_kw`` has left ``dT_buf`` for a joined wood tank and is not this
    tank's to refuse. Only the charging direction is
    clamped: a tank read above a ceiling cools at its physical rate, its excess
    never deleted."""
    per_hour = dt_hours if dt_hours > 1e-6 else 1e-6
    dT_cap = np.maximum(0.0, p.buffer_max_temp - T_buf) / per_hour
    stop = p.pump_heat_stop_c(flow_c if limits is None or limits.need_c <= flow_c else limits.need_c) if p.dhw_combi_tank_enabled else p.pump_max_outlet_c
    if stop is not None:
        kept_kw = pump_kw if crossed_kw is None else pump_kw - crossed_kw
        dT_cap = np.minimum(dT_cap, np.maximum(dT_buf - kept_kw / c_buf, (stop - T_buf) / per_hour))
    return np.minimum(dT_buf, dT_cap), np.maximum(0.0, dT_buf - dT_cap) * c_buf


def valve_ua(p: ThermalParameters) -> float:
    """Every emitter's conductance behind a valve, kW/K, backed out of the nameplate output at the
    design flow-to-zone difference until the house's own evidence moves it (:func:`emitter_circuits`)."""
    if p.emitter_evidence > 0.0:
        return emitter_circuits(p).total
    return p.max_electrical_power * p.cop_nominal_floored / p.emitter_design_delta_t_floored


class StepLimits(NamedTuple):
    """What bounds one step's delivery: ``direct_limits``' three, and the temperature a disinfection cycle asks of a combi store
    at the step (``WeatherSeries.store_need_c``), -inf without one. Read by name, so a further bound breaks no reader."""

    ua: float
    ceiling_c: float
    sure: float
    need_c: float


def limits_at(limits: StepLimits | None, need_c: Any, i: int) -> StepLimits | None:
    """A trajectory's ``limits`` at step ``i``, where a combi store's cycle may ask for a temperature of its own."""
    return None if limits is None else limits._replace(need_c=float(need_c[i]))


def direct_limits(p: ThermalParameters, dt_hours: float, held: bool = True) -> StepLimits:
    """What bounds an unvalved plant's delivery, taken once per trajectory:
    the emitters' conductance, kW/K, the ceiling, degC, and the kW per kelvin
    under it that every circuit is sure to pass in ``dt_hours`` or less.

    The ceiling is the hottest flow the pump may send: the configured heating
    flow, or its own maximum outlet where that is lower. The third figure
    certifies a step. Pump heat at or under it, times what the hottest circuit
    is under the ceiling, refuses nothing, so the law is skipped there. The
    1e-9 keeps the certificate on the safe side of the law's own rounding.

    Not ``held``, there is no ceiling: the slope a descent takes over heat the
    law refuses (``optimizer._Descents``)."""
    ceiling = p.flow_heat_c if p.pump_max_outlet_c is None else min(p.flow_heat_c, p.pump_max_outlet_c)
    ceiling = ceiling if held else np.inf
    ua, rad = valve_ua(p), p.radiator_power_fraction if p.two_zone_enabled else 0.0
    sure = min(ua, p.upper_floor_thermal_mass / max(rad * dt_hours, 1e-6),
               p.slab_thermal_mass / max((1.0 - rad) * dt_hours, 1e-6))
    return StepLimits(ua, ceiling, sure * (1.0 - 1e-9), -math.inf)


def direct_excess_kw(
    heat_kw: Any, temp: Any, ua: float, ceiling_c: float, mass: float, dt_hours: float,
) -> Any:
    """The part of ``heat_kw`` an unvalved circuit cannot pass into a store at
    ``temp`` (#4650): the valved branch's ``ua * (flow - store)`` at the
    hottest flow, the conductance held to what one step can take without
    passing the ceiling. Exactly 0 under the bound.

    One spelling for a float and for the batch twin's rows."""
    room = ceiling_c - temp
    over = heat_kw - (ua if ua * dt_hours <= mass else mass / dt_hours) * (room * (room > 0.0))
    return over * (over > 0.0)


def valve_flow_set(
    p: ThermalParameters, valve_target: float | None, outdoor_temp: float,
    heat_loss_coefficient: float, emitter_ua: float,
    lower_heat_loss_coefficient: float = 0.0,
    room_heat_kw: tuple[float, float] | None = None, *, direct: bool | None = None,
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
    solution weighs it in the room the thermostat reads (R11-SEAM-two-zone-slab).

    Where that flow is what gets written, evidence raises it to :data:`FLOOR_FLOW_MAX_C`
    and the pump's maximum outlet at most, or to what the nameplate figure asks."""
    upper_loss = heat_loss_coefficient
    target = (p.mixing_valve_target or p.comfort_ceiling) if valve_target is None else float(valve_target)
    free_heat_kw = 0.0
    if not p.two_zone_enabled:
        k_slab = p.slab_heat_transfer_floored
        emitter_ua = emitter_ua * k_slab / (emitter_ua + k_slab)
        free_heat_kw = p.internal_gains
        if room_heat_kw is not None:
            free_heat_kw += room_heat_kw[0] + room_heat_kw[1]
    elif p.slab_fed_direct if direct is None else direct:
        heat_loss_coefficient += lower_heat_loss_coefficient
        if room_heat_kw is not None:
            free_heat_kw = room_heat_kw[0] + room_heat_kw[1]
    else:
        r, c, k_slab = p.upper_floor_area_ratio, p.inter_zone_transfer, p.slab_heat_transfer_floored
        share = p.radiator_power_fraction if p.emitter_evidence <= 0.0 else emitter_circuits(p).radiator_share
        ua_rad = share * emitter_ua
        ua_floor = (1.0 - share) * emitter_ua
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
    flow = mixing_valve.flow_setpoint(
        target_temp=target,
        outdoor_temp=outdoor_temp,
        heat_loss_coefficient=heat_loss_coefficient,
        emitter_ua=emitter_ua,
        free_heat_kw=free_heat_kw,
    )
    if p.emitter_evidence <= 0.0 or not p.valve_flow_written:
        return flow
    limit, today = min(FLOOR_FLOW_MAX_C, p.pump_max_outlet_c or FLOOR_FLOW_MAX_C), replace(p, emitter_evidence=0.0)
    return min(flow, max(limit, valve_flow_set(
        today, valve_target, outdoor_temp, upper_loss, valve_ua(today), lower_heat_loss_coefficient, room_heat_kw)))


def tank_bounded_draw(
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
        / (dt_hours if dt_hours > 1e-6 else 1e-6)
    )
    return np.minimum(drawn, np.maximum(available, 0.0))


def single_valve_rates(
    p: ThermalParameters, T_buf: Any, T_slab: Any, thermal_power: Any,
    outdoor_temp: float, u_eff: float, valve_target: float | None,
    dt_hours: float, source: SourceStep | None = None, *, emitter_factor: float = 1.0,
    room_heat_kw: tuple[float, float] | None = None, pump_kw: Any = None, limits: StepLimits | None = None,
) -> tuple[Any, Any, Any, Any]:
    """The single-zone tank behind a valve: (slab delivery kW, dT_buf K/h,
    refused kW, second-source kW), floats or batch arrays through one
    expression. ``emitter_factor`` scales the circuit's kW at the curve
    before the store/source split and the tank bound (:func:`metered_step`).

    The two-zone throttled law with every emitter on the slab: the pump
    charges the tank, the valve feeds the slab at the curve (or the tank
    when colder), the draw is bounded by the energy the tank holds above
    the slab, and the ``buffer_max_temp`` clamp books what it refuses.
    ``pump_kw`` is the pump's part of ``thermal_power`` (all of it when not
    given), which its own limit stops too (:func:`tank_charge_rate`).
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
        (q_slab,), (source_kw,) = _step_series_lift(
            [(np.maximum(0.0, ua * (flow_set - T_slab)) * emitter_factor, T_slab)], flow_set, T_buf,
            T_slab, thermal_power, q_buf_loss, c_buf, dt_hours, cast(SourceStep, source), p.emitter_design_delta_t_floored)
    else:
        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab)) * emitter_factor
        q_slab = tank_bounded_draw(drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours)
    dT_buf = (thermal_power - q_slab - q_buf_loss) / c_buf
    dT_buf, refused = tank_charge_rate(
        p, dT_buf, thermal_power if pump_kw is None else pump_kw, T_buf, c_buf, dt_hours, flow_set, limits=limits)
    # Off, the slab gets the store's draw exactly as before the source existed.
    q_emitted = q_slab + source_kw if lifted else q_slab
    return q_emitted, dT_buf, refused, source_kw


def _valve_draw_circuits(
    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
    wind_speed: float, precipitation: float,
) -> list[tuple[float, float, float]]:
    """Each emitter circuit behind the valve as ``(ua kW/K, the highest
    water temperature it sees, the zone it heats)``, at the configured
    curve: the circuits ``single_valve_rates`` and
    ``valve_two_zone_delivery`` draw through (a direct slab sees raw tank
    water, so no curve caps it)."""
    p = model.params
    if p.nzone_active:
        zones = zone_arrays(p.zone_groups)
        ua_k = valve_ua(p) * zones.emitter_share
        flow = nzone_flow_set(
            p, zone_loss(model, [wind_speed], [precipitation]), [outdoor_temp], None)[0]
        return list(zip(
            ua_k.tolist(), np.where(zones.bypasses_valve, math.inf, flow).tolist(),
            zones.node(*zone_temperatures(p, state)).tolist()))
    if not p.two_zone_enabled:
        ua = valve_ua(p)
        u_eff = model.effective_heat_loss_coefficient(
            p.heat_loss_coefficient, wind_speed, precipitation)
        flow_set = valve_flow_set(p, None, outdoor_temp, u_eff, ua)
        return [(ua, flow_set, state.slab_temperature)]
    _, _, ua, share = emitter_circuits(p)
    ua_rad, ua_floor = share * ua, (1.0 - share) * ua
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

    Capped at the curve the valve mixes down to and the hottest the pump charges
    the tank (``buffer_charge_max_c``): heat above the curve reaches no emitter. Where a thermostat keeps its tank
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
        min(t, p.buffer_charge_max_c) for _, top, zone in circuits for t in (top, zone)
    })
    return float(np.interp(need_kw, [_circuit_draw(circuits, k) for k in kinks], kinks))


def valve_top_draw(
    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
    wind_speed: float, precipitation: float,
) -> float:
    """The most the emitters can draw behind the valve, kW: the tank at the
    curve's top (or ``buffer_charge_max_c``), past which a hotter tank adds nothing."""
    circuits = _valve_draw_circuits(
        model, state, outdoor_temp, wind_speed, precipitation)
    return _circuit_draw(circuits, model.params.buffer_charge_max_c)



def valve_top_equilibrium(
    model: "ThermalModel", state: ThermalState, outdoor_temp: float,
    wind_speed: float, precipitation: float, solar_radiation: float,
) -> ThermalState | None:
    """The two-zone house, or the zone groups, where the plant settles with every circuit behind
    the valve drawing at the curve's top (``valve_top_draw``): the floors
    apart, radiators above, slab-fed floor below -- the warmest steady state
    the valve lets through. ``None`` where a circuit's top sits at or below
    what that heats in the solution, which draws nothing there.

    With each zone below its circuit's top the plant's rates
    (``_two_zone_rates``) are affine in the three zone temperatures, so one
    linear solve of them is the equilibrium, exact.
    """
    p = model.params
    circuits = _valve_draw_circuits(model, state, outdoor_temp, wind_speed, precipitation)
    if p.nzone_active:
        return _nzone_top_equilibrium(
            model, state, circuits, outdoor_temp, zone_loss(model, [wind_speed], [precipitation])[0], solar_radiation)
    (ua_rad, top_rad, _), (ua_floor, top_floor, _) = circuits
    t_rad, t_floor = min(top_rad, p.buffer_charge_max_c), min(top_floor, p.buffer_charge_max_c)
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


def settled_floors(
    model: "ThermalModel", state: ThermalState, weather0: tuple[float, float, float, float],
    rated_kw: float, keeps: Callable[[ThermalState, float], bool],
) -> ThermalState:
    """The warmest steady state of a two-zone house, or of zone groups, that ``keeps`` accepts (ADR-R12-052).

    One pump and a fixed split between the emitters hold the floors
    apart, so a steady house is one number: the tank temperature behind a
    valve, the pump's heat without, up to ``rated_kw``. Each is an equilibrium of the plant's own
    rates (``_two_zone_rates``), and ``keeps(held, made_kw)`` says whether the
    thermostat still asks for, and the pump still makes, the heat that holds
    it. Both stop once as the house warms, so a bisection finds the last.
    """
    p = model.params
    outdoor, wind, rain, solar = weather0
    valved = mixing_valve.is_throttling(p.mixing_valve_mode)
    circuits = _valve_draw_circuits(model, state, outdoor, wind, rain)
    loss = model._zone_loss(wind, rain)

    def feeds(level: float, x: np.ndarray) -> tuple[float, float]:
        if not valved:
            return p.radiator_power_fraction * level, (1.0 - p.radiator_power_fraction) * level
        rad, floor = (ua * max(0.0, min(level, top) - zone)
                      for (ua, top, _), zone in zip(circuits, (x[0], x[2])))
        return rad, floor

    def rates(level: float, x: np.ndarray) -> np.ndarray:
        return np.array(model._two_zone_rates(x[0], x[1], x[2], outdoor, *feeds(level, x), loss, solar, None))

    def floors_at(level: float) -> tuple[ThermalState, float]:
        # Newton: the rates are affine but for the circuits that draw nothing,
        # so each pass drops or adds one and the last is exact.
        x = np.array([state.upper_floor_temperature, state.lower_floor_temperature, state.slab_temperature])
        for _ in range(4):
            here = rates(level, x)
            x = x + np.linalg.solve(
                np.column_stack([rates(level, x + e) - here for e in 1e-3 * np.eye(3)]), -1e-3 * here)
        upper, lower, slab = map(float, x)
        held = replace(
            state, upper_floor_temperature=upper, lower_floor_temperature=lower, slab_temperature=slab,
            room_temperature=upper * p.upper_floor_area_ratio + lower * (1.0 - p.upper_floor_area_ratio))
        return held, sum(feeds(level, x))

    steady = partial(_settled_groups, model, state, weather0, circuits if valved else None) if p.nzone_active else floors_at

    def held_at(level: float) -> tuple[ThermalState, float]:
        held, fed_kw = steady(level)
        if not valved:
            return held, level
        held.buffer_tank_temperature = level
        # A steady draw: the tank at its goal, charged over no finite step.
        return held, valve_charge_demand(model, held, fed_kw, outdoor, wind, rain, math.inf)

    if valved:
        low, high = outdoor, max(min(top, p.buffer_charge_max_c) for _, top, _ in circuits)
    else:
        low, high = 0.0, rated_kw
    for _ in range(HELD_BISECTIONS):
        mid = 0.5 * (low + high)
        low, high = (mid, high) if keeps(*held_at(mid)) else (low, mid)
    return held_at(low)[0]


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
        return 0.0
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
    valve, and on several zones with neither a wood tank nor a circuit around it.
    The mode refuses those layouts, and the kernel reads no source there."""
    return throttled and not (
        zone_bypasses_valve(p) or (two_tank and (p.two_zone_enabled or p.nzone_active)))


def zone_bypasses_valve(p: ThermalParameters) -> bool:
    """Whether a circuit drinks raw tank water around the valve: a zone group's, or the lower floor's slab."""
    if p.nzone_active:
        return any(group.bypasses_valve for group in p.zone_groups)
    return p.two_zone_enabled and p.slab_fed_direct


def _circuit_total(terms: list[Any]) -> Any:
    """Left-to-right sum of per-circuit terms: builtin ``sum`` compensates on
    exact floats and not on arrays, which would split the scalar step from its
    batch twin."""
    total = terms[0]
    for term in terms[1:]:
        total = total + term
    return total


def _cap_store(stores: list[Any], bound: Callable[[Any], Any]) -> list[Any]:
    """Scale circuit store draws alike to stay within the caller's tank energy bound."""
    drawn = _circuit_total(stores)
    bounded = bound(drawn)
    scale = np.where(drawn > bounded, bounded / np.where(drawn > 0.0, drawn, 1.0), 1.0)
    return [st * scale for st in stores]


def _step_series_lift(
    circuits: list[tuple[Any, Any]], flow_c: Any, tank_c: Any, floor_c: Any,
    thermal_power: Any, q_buf_loss: Any, c_buf: float, dt_hours: float, source: SourceStep, design_dt_k: float,
) -> tuple[list[Any], list[Any]]:
    """Step-averaged :func:`series_lift` integrating tank dynamics smoothly across ``dt_hours``."""
    spread = source.design_spread_k / design_dt_k
    lift_c = flow_c if source.hold_temp_c is None else np.maximum(flow_c, source.hold_temp_c)
    g_tot = _circuit_total([np.where(pos := (sp := lift_c - (flow_c - np.maximum(0.0, flow_c - z) * spread)) > 0.0, q / np.where(pos, sp, 1.0), 0.0) for q, z in circuits])
    n_sub, dt = 8, dt_hours / 8
    t_cur, st_acc, src_acc = tank_c, [0.0] * len(circuits), [0.0] * len(circuits)
    for _ in range(n_sub):
        st0, src0 = series_lift(circuits, flow_c, t_cur, lambda d: d, source, design_dt_k)
        net0 = thermal_power - _circuit_total(st0) - q_buf_loss
        dT0, above = net0 * dt / c_buf, t_cur > lift_c
        f_hi = np.where(above, np.where(neg := dT0 < 0.0, np.minimum(1.0, (t_cur - lift_c) / np.where(neg, -dT0, 1.0)), 1.0), 0.0)
        f_lo = 1.0 - f_hi
        a = g_tot * (f_lo * dt) / c_buf
        safe_a = np.where(big := a > 1e-6, a, 1.0)
        phi2 = np.where(big, (1.0 + np.expm1(-safe_a) / safe_a) / safe_a, 0.5 - a / 6.0)
        t_bar = np.where(above, lift_c, t_cur) + (net0 * (f_lo * dt) / c_buf) * phi2
        st_lo, src_lo = series_lift(circuits, flow_c, t_bar, lambda d: d, source, design_dt_k)
        sts = _cap_store([f_hi * s0 + f_lo * sl for s0, sl in zip(st0, st_lo)], lambda d: tank_bounded_draw(d, thermal_power, q_buf_loss, c_buf, t_cur, floor_c, dt))
        srcs = [f_hi * r0 + f_lo * rl for r0, rl in zip(src0, src_lo)]
        t_cur = t_cur + (thermal_power - _circuit_total(sts) - q_buf_loss) * dt / c_buf
        st_acc, src_acc = [acc + s for acc, s in zip(st_acc, sts)], [acc + r for acc, r in zip(src_acc, srcs)]
    return [acc / n_sub for acc in st_acc], [acc / n_sub for acc in src_acc]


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
    ``tank_bounded_draw``) caps the store's total draw, scaling each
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
    return _cap_store(stores, bound), sources



def two_zone_uas(p: ThermalParameters) -> tuple[float, float]:
    """The radiator and floor circuits' conductances behind a two-zone valve,
    kW/K, backed out of the nameplate output at the design flow-to-zone
    difference until the evidence moves them, for the scalar step and its batch twin."""
    if p.emitter_evidence > 0.0:
        return emitter_circuits(p)[:2]
    design_power = p.max_electrical_power * p.cop_nominal_floored
    design_dt = p.emitter_design_delta_t_floored
    return (p.radiator_power_fraction * design_power / design_dt, (1.0 - p.radiator_power_fraction) * design_power / design_dt)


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
    (st_rad, st_floor), (src_rad, src_floor) = _step_series_lift(
        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)) * emitter_factor, T_upper),
         (np.maximum(0.0, ua_floor * (flow_set - T_slab)) * emitter_factor, T_slab)],
        flow_set, T_buf, floor_temp, thermal_power, q_buf_loss, buffer_capacity(p), dt_hours, source, p.emitter_design_delta_t_floored)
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
    if not mixing_valve.is_throttling(p.mixing_valve_mode) or zone_bypasses_valve(p):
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


def wood_share(
    wood_temp: float,
    hp_temp: float,
    flow_set: float,
    floor_temp: float,
    margin: float = WOOD_TANK_MIN_MARGIN,
) -> float:
    """Fraction of the emitter draw the 4-way valve takes from the wood tank.

    The valve's priority law is **wood-while-usable** (the owner's ESBE
    setting, recorded in issue #40): draw from the wood tank while it can
    meet the needed flow temperature, shifting to the heat-pump tank as the
    wood side depletes — *not* hotter-tank-first. Three regions, continuous
    in ``w * Q_draw`` across every boundary:

    * ``wood_temp >= flow_set`` — all wood, even when the HP tank is hotter.
    * ``hp_temp > flow_set > wood_temp`` — the maximum-wood blend. The valve
      mixes just enough HP water to reach the curve,
      ``f_w = (hp_temp - flow_set) / (hp_temp - wood_temp)``. That is derated by
      how much useful heat the wood side still holds above the coldest zone.
      In this region the modelled outlet is ``flow_set``, so
      ``(t_out - hp_temp) / (wood_temp - hp_temp) == f_w`` — the model
      reproduces exactly the blend fraction the displacement estimator
      *measures* at the valve outlet (external_heat.py), one law for both.
    * both at/below the curve — a smooth switch to the hotter source over
      ``margin`` (the same margin below which the estimator calls the mix
      unidentifiable). The wood side's own usability ramp is scaled by the
      HP tank's share of the two tanks' curve deficiency,
      ``(flow_set - hp_temp) / ((flow_set - wood_temp) +
      (flow_set - hp_temp))``. That is 1 when the wood tank sits at the
      curve and 0 when the HP tank reaches it. So region 3 arrives at 0
      exactly where region 2's all-HP limit meets it (round-4 D2-03, issue #927).

    Pure energy-priority ("drain the wood tank first, whatever its
    temperature") was considered and rejected. The Euler availability term
    lets any real tank cover a whole step. So priority degenerates to
    "wood to the floor" even at 30 °C against a 40 °C curve.

    Module-level and pure: two copies of this law would drift the first time
    one is tuned.
    """
    if wood_temp >= flow_set:
        return 1.0
    if hp_temp > flow_set:
        f_w = (hp_temp - flow_set) / (hp_temp - wood_temp)
        useful = max(0.0, wood_temp - floor_temp)
        span = max(flow_set - floor_temp, 1e-6)
        return min(1.0, max(0.0, f_w * useful / span))
    # Region 3: two margin-wide ramps, and the usability one fades with the
    # HP tank's share of the curve deficiency. Without that fade the ramp
    # stayed up at hp_temp == flow_set and the law jumped by up to ~1 of
    # the draw -- one ulp of step-0 power moved 1.110 kWh (issue #927).
    m = max(margin, 1e-6)
    hotter = min(1.0, max(0.0, (wood_temp - hp_temp) / m))
    usable = min(1.0, max(0.0, (wood_temp - flow_set + margin) / m))
    hp_deficiency = max(0.0, flow_set - hp_temp)
    wood_deficiency = flow_set - wood_temp
    hp_share_of_deficiency = hp_deficiency / max(
        hp_deficiency + wood_deficiency, 1e-6
    )
    return max(hotter, usable * hp_share_of_deficiency)


def _wood_share_vec(
    wood_temp: np.ndarray,
    hp_temp: np.ndarray,
    flow_set: float,
    floor_temp: np.ndarray,
    margin: float = WOOD_TANK_MIN_MARGIN,
) -> np.ndarray:
    """``wood_share`` element-wise for the batched trajectory (issue #97).

    The three regions are disjoint, so every element's value comes from
    exactly one region's formula, on guarded denominators, selected with
    ``np.where``. That is the scalar law bit for bit: the guard never touches
    the region an element lands in.
    """
    r1 = wood_temp >= flow_set
    r2 = (~r1) & (hp_temp > flow_set)
    denom2 = np.where(r2, hp_temp - wood_temp, 1.0)
    f_w = np.where(r2, (hp_temp - flow_set) / denom2, 0.0)
    useful = np.maximum(0.0, wood_temp - floor_temp)
    span = np.maximum(flow_set - floor_temp, 1e-6)
    v2 = np.minimum(1.0, np.maximum(0.0, f_w * useful / span))
    m = max(margin, 1e-6)
    hotter = np.minimum(1.0, np.maximum(0.0, (wood_temp - hp_temp) / m))
    usable = np.minimum(
        1.0, np.maximum(0.0, (wood_temp - flow_set + margin) / m)
    )
    hp_deficiency = np.maximum(0.0, flow_set - hp_temp)
    wood_deficiency = flow_set - wood_temp
    hp_share_of_deficiency = hp_deficiency / np.maximum(
        hp_deficiency + wood_deficiency, 1e-6
    )
    v3 = np.maximum(hotter, usable * hp_share_of_deficiency)
    return np.where(r1, 1.0, np.where(r2, v2, v3))


def valve_two_zone_delivery(
    p: ThermalParameters, state: ThermalState, thermal_power: float, ext: float,
    q_buf_loss: float, flow_set: float, dt_hours: float, two_tank: bool, *, emitter_factor: float = 1.0,
    c_buf: float | None = None,
) -> tuple[float, float, float, float, float]:
    """What the two-zone emitters get from the store behind a valve:
    ``(q_rad, q_floor, wood_draw, q_wood_loss, C_w)``, the last three for the
    two-tank ledger (zero when that topology is off).

    ``flow_set`` is the curve the valve holds (``two_zone_flow_set``) and
    ``c_buf`` the tank's capacity, read here where the caller has not. The caller
    owns the tank state; nothing here writes back.

    The valve mixes return water into the flow, so the emitters see the curve,
    or the hotter tank where that is colder, never raw tank water. A slab fed
    around the valve is the exception: it sees the tank itself.

    No tank delivers heat it does not have: what it holds above the coldest zone
    it feeds, and its own input. The energy is bounded, never the temperature,
    which would credit the emitters with heat from nowhere. A wood shortfall
    shifts to the heat pump's tank first, and what neither can back starves the
    emitters in proportion.

    The two-tank branch keeps the single tank's operations in their order, so at
    no wood share it gives the same bits; one ulp has moved a solve into another
    basin.
    """
    T_upper = state.upper_floor_temperature
    T_slab = state.slab_temperature
    T_buf = state.buffer_tank_temperature
    wood_temp = state.wood_tank_temperature
    if c_buf is None:
        c_buf = buffer_capacity(p)
    ua_rad, ua_floor = two_zone_uas(p)
    supply_temp = (
        max(wood_temp, T_buf)
        if two_tank and wood_temp is not None
        else T_buf
    )
    t_mix = min(supply_temp, flow_set)
    q_rad_from_buf = mixing_valve.emitter_delivery(
        mix_temp=t_mix, zone_temp=T_upper, ua=ua_rad
    ) * emitter_factor
    q_floor_from_buf = mixing_valve.emitter_delivery(
        mix_temp=(T_buf if p.slab_fed_direct else t_mix),
        zone_temp=T_slab,
        ua=ua_floor,
    ) * emitter_factor

    floor_temp = min(T_upper, T_slab)
    drawn = q_rad_from_buf + q_floor_from_buf
    wood_draw = q_wood_loss = C_w = 0.0
    if two_tank:
        T_w = T_buf if wood_temp is None else wood_temp
        C_w = p.wood_tank_thermal_mass
        q_wood_loss = p.wood_tank_heat_loss_coefficient * (T_w - p.tank_room_temp)
        w = wood_share(T_w, T_buf, flow_set, floor_temp)
        avail_wood = ext - q_wood_loss + C_w * max(
            0.0, T_w - floor_temp
        ) / max(dt_hours, 1e-6)
        avail_hp = thermal_power - q_buf_loss + c_buf * max(
            0.0, T_buf - floor_temp
        ) / max(dt_hours, 1e-6)
        wood_draw = min(w * drawn, max(avail_wood, 0.0))
        hp_draw = min(drawn - wood_draw, max(avail_hp, 0.0))
        delivered = wood_draw + hp_draw
        if drawn > delivered > 0.0:
            scale = delivered / drawn
            q_rad_from_buf *= scale
            q_floor_from_buf *= scale
        elif delivered <= 0.0:
            q_rad_from_buf = 0.0
            q_floor_from_buf = 0.0
    else:
        available = thermal_power - q_buf_loss + c_buf * max(
            0.0, T_buf - floor_temp
        ) / max(dt_hours, 1e-6)
        if drawn > available > 0.0:
            scale = available / drawn
            q_rad_from_buf *= scale
            q_floor_from_buf *= scale
        elif available <= 0.0:
            q_rad_from_buf = 0.0
            q_floor_from_buf = 0.0
    return q_rad_from_buf, q_floor_from_buf, wood_draw, q_wood_loss, C_w


def valve_two_zone_batch(
    p: ThermalParameters, temps: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | None],
    flow_set: float, thermal_power: np.ndarray, q_buf_loss: np.ndarray, ext: Any,
    dt: float, two_tank: bool, plant: tuple[float, float, float, float], *, direct: bool,
) -> tuple[np.ndarray, np.ndarray, Any, Any]:
    """The batch twin of ``valve_two_zone_delivery``'s store law.

    ``temps`` is the upper floor, slab, tank and wood tank. ``plant`` is the
    batch's hoisted radiator and floor conductances and tank and wood
    capacities, and ``direct`` its ``slab_fed_direct``. Returns ``(q_rad, q_floor, wood_draw, q_wood_loss)``, the
    last two ``None`` off the two-tank topology. Lifted
    out of ``simulate_trajectory_batch`` unchanged (R11-OUTSIDE-HYBRID-SOURCE,
    #4001, Markus8510), every expression in the scalar's order."""
    T_upper, T_slab, T_buf, T_wood = temps
    ua_rad, ua_floor, C_buf, C_w = plant
    supply = (
        np.maximum(T_wood, T_buf)
        if two_tank and T_wood is not None
        else T_buf
    )
    t_mix = np.minimum(supply, flow_set)
    q_rad = np.maximum(0.0, ua_rad * (t_mix - T_upper))
    q_floor = np.maximum(
        0.0,
        ua_floor
        * ((T_buf if direct else t_mix) - T_slab),
    )
    floor_temp = np.minimum(T_upper, T_slab)
    drawn = q_rad + q_floor
    scale, zero, wood_draw, q_wood_loss = _stores_backing(
        p, (T_buf, T_wood if two_tank else None, floor_temp), flow_set, drawn, thermal_power,
        q_buf_loss, ext, dt, (C_buf, C_w))
    q_rad = q_rad * scale * zero
    q_floor = q_floor * scale * zero
    return q_rad, q_floor, wood_draw, q_wood_loss


def _stores_backing(
    p: ThermalParameters, temps: tuple[np.ndarray, np.ndarray | None, np.ndarray], flow_set: float,
    drawn: np.ndarray, thermal_power: np.ndarray, q_buf_loss: np.ndarray, ext: Any, dt: float,
    capacities_kwh_k: tuple[float, float],
) -> tuple[np.ndarray, np.ndarray, Any, Any]:
    """What the stores can back of the circuits' draw, for a batch: the two
    factors every circuit takes, ``scale`` where they fall short and ``zero``
    where they hold nothing, then the wood tank's draw and loss, kW.

    ``temps`` is the tank, the wood tank (``None`` where it is not its own
    store) and the coldest zone the circuits feed."""
    T_buf, T_wood, floor_temp = temps
    C_buf, C_w = capacities_kwh_k
    wood_draw = q_wood_loss = None
    if T_wood is not None:
        q_wood_loss = p.wood_tank_heat_loss_coefficient * (T_wood - p.tank_room_temp)
        w = _wood_share_vec(T_wood, T_buf, flow_set, floor_temp)
        avail_wood = ext - q_wood_loss + C_w * np.maximum(
            0.0, T_wood - floor_temp
        ) / max(dt, 1e-6)
        wood_draw = np.minimum(
            w * drawn, np.maximum(avail_wood, 0.0)
        )
        delivered = wood_draw + tank_bounded_draw(
            drawn - wood_draw, thermal_power, q_buf_loss, C_buf, T_buf, floor_temp, dt)
    else:
        delivered = tank_bounded_draw(drawn, thermal_power, q_buf_loss, C_buf, T_buf, floor_temp, dt)
    # The scalar three-way branch, as multiplicative
    # selectors on already-computed values: bit-identical
    # in every arm (q*scale, q*1.0, or 0.0 exactly). The
    # division guards drawn==0 -- np.where evaluates both
    # arms, and an unguarded 0/0 NaN would poison states
    # through the subsequent multiplications.
    cond_scale = (drawn > delivered) & (delivered > 0.0)
    drawn_safe = np.where(drawn > 0.0, drawn, 1.0)
    scale = np.where(cond_scale, delivered / drawn_safe, 1.0)
    zero = np.where(delivered <= 0.0, 0.0, 1.0)
    return scale, zero, wood_draw, q_wood_loss


def two_tank_rates(
    thermal_power: Any, q_rad: Any, q_floor: Any, q_buf_loss: Any, wood_draw: Any,
    ext: Any, q_wood_loss: Any, C_buf: float, C_w: float, q_x: Any = None,
) -> tuple[Any, Any]:
    """dT/dt of the buffer and the wood tank with the wood tank modelled, K/h.

    One expression for the scalar step and its batch twin: the wood draw
    joins the buffer's numerator before the division, never as a separate
    add of quotients -- that re-association is a different float. ``q_x``,
    the joined tanks' coupling flux, moves from the buffer to the wood tank;
    absent for separate tanks, so their floats are the ones before it.
    """
    if q_x is not None:
        return (
            (thermal_power - q_rad - q_floor - q_buf_loss + wood_draw - q_x) / C_buf,
            (ext + q_x - wood_draw - q_wood_loss) / C_w,
        )
    return (
        (thermal_power - q_rad - q_floor - q_buf_loss + wood_draw) / C_buf,
        (ext - wood_draw - q_wood_loss) / C_w,
    )


def direct_two_zone_excess(
    p: ThermalParameters, limits: StepLimits, pump_heat_kw: Any, upper_c: Any, slab_c: Any, dt_hours: float,
) -> tuple[Any, Any]:
    """What an unvalved two-zone plant's radiators and floor each cannot pass
    of their share of the pump's heat, kW (``direct_excess_kw`` at ``direct_limits``)."""
    rad, ua, ceiling_c = p.radiator_power_fraction, limits.ua, limits.ceiling_c
    return (
        direct_excess_kw(rad * pump_heat_kw, upper_c, rad * ua, ceiling_c, p.upper_floor_thermal_mass, dt_hours),
        direct_excess_kw((1.0 - rad) * pump_heat_kw, slab_c, (1.0 - rad) * ua, ceiling_c, p.slab_thermal_mass, dt_hours),
    )


def step_two_zone_excess(
    p: ThermalParameters, limits: StepLimits | None, metered: bool,
    pump_heat_kw: float, upper_c: float, slab_c: float, dt_hours: float,
) -> tuple[float, float]:
    """:func:`direct_two_zone_excess` for one scalar step: nothing on a
    metered one or from a pump at rest, nor where ``direct_limits`` certifies
    the whole heat."""
    if metered or not pump_heat_kw:
        return 0.0, 0.0
    limits = limits or direct_limits(p, dt_hours)
    if pump_heat_kw <= limits.sure * (limits.ceiling_c - (upper_c if upper_c > slab_c else slab_c)):
        return 0.0, 0.0
    return direct_two_zone_excess(p, limits, pump_heat_kw, upper_c, slab_c, dt_hours)


def _zone_balance(zones: ZoneArrays, zone_loss_kw_k: np.ndarray, ua: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The groups' steady heat balance with every circuit at one flow temperature:
    ``(matrix, series)``, kW/K. ``matrix`` times the groups' air temperatures is
    ``zone_loss_kw_k`` times the outdoor one, plus ``series`` times the flow, plus
    the free heat. ``series`` is each circuit's conductance from flow to air,
    through its slab where it has one. ``zone_loss_kw_k`` is ``[..., K]``."""
    k_slab = np.where(zones.is_slab, zones.k_slab, 1.0)
    series = np.where(zones.is_slab, ua * k_slab / (ua + k_slab), ua)
    own = zone_loss_kw_k + series + zones.conductance.sum(axis=1)
    return own[..., None] * np.eye(own.shape[-1]) - zones.conductance, series


def nzone_flow_set(
    p: ThermalParameters, zone_loss_kw_k: np.ndarray, outdoor: Sequence[float], valve_targets: Sequence[float | None] | np.ndarray | None,
    room_heat_kw: np.ndarray | None = None,
) -> list[float]:
    """The curve the valve holds over the zone groups at each of ``n`` steps, degC.

    :func:`valve_flow_set` for any number of groups: the flow whose steady state
    holds the groups' area-weighted mean at the target. Each group's loss,
    conductance and free heat weigh as they do in that mean, through
    :func:`_zone_balance`. A circuit around the valve is taken at the curve too.
    ``zone_loss_kw_k`` and ``room_heat_kw`` are ``[n, K]``."""
    zones = zone_arrays(p.zone_groups)
    matrix, series = _zone_balance(zones, zone_loss_kw_k, valve_ua(p) * zones.emitter_share)
    weights = np.linalg.solve(matrix, np.broadcast_to(zones.area_share, zone_loss_kw_k.shape)[..., None])[..., 0]
    weights = weights / sum_groups(weights)[:, None]
    free_kw = zones.area_share * p.internal_gains
    if room_heat_kw is not None:
        free_kw = free_kw + room_heat_kw
    default = p.mixing_valve_target or p.comfort_ceiling
    return [
        mixing_valve.flow_setpoint(
            target_temp=default if target is None else float(target), outdoor_temp=out,
            heat_loss_coefficient=loss, emitter_ua=ua, free_heat_kw=free)
        for target, out, loss, ua, free in zip(
            [None] * len(outdoor) if valve_targets is None else valve_targets, outdoor, sum_groups(weights * zone_loss_kw_k).tolist(),
            sum_groups(weights * series).tolist(), sum_groups(weights * free_kw).tolist())
    ]


def _nzone_steady(
    model: "ThermalModel", state: ThermalState, zone_loss_kw_k: np.ndarray, outdoor_temp: float, solar_radiation: float,
    ua: np.ndarray, water: np.ndarray, fed_kw: Any = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """The groups' air and slab where they settle with a circuit of ``ua`` to
    ``water`` each and ``fed_kw`` straight into its emitter."""
    p = model.params
    zones = zone_arrays(p.zone_groups)
    matrix, series = _zone_balance(zones, zone_loss_kw_k, ua)
    air = np.linalg.solve(matrix, zone_loss_kw_k * outdoor_temp + series * water
                          + zones.solar_share * model.compute_solar_gain(solar_radiation)
                          + zones.area_share * p.internal_gains + fed_kw)
    slab = np.where(zones.is_slab, (ua * water + zones.k_slab * air + fed_kw) / np.where(zones.is_slab, ua + zones.k_slab, 1.0),
                    zone_temperatures(p, state)[1])
    return air, slab


def _settled_groups(
    model: "ThermalModel", state: ThermalState, weather0: tuple[float, float, float, float],
    circuits: list[tuple[float, float, float]] | None, level: float,
) -> tuple[ThermalState, float]:
    """``settled_floors``' steady state of the zone groups at ``level``, and the
    heat their emitters get: a tank there behind ``circuits``, or that many kW shared out.
    A circuit its group is warmer than draws nothing; each pass shuts or opens at least one."""
    outdoor, wind, rain, solar = weather0
    zones = zone_arrays(model.params.zone_groups)
    steady = partial(_nzone_steady, model, state, zone_loss(model, [wind], [rain])[0], outdoor, solar)
    if circuits is None:
        return with_zone_temperatures(model.params, state, *steady(
            np.zeros(len(zones.c_air)), np.zeros(len(zones.c_air)), zones.emitter_share * level)), level
    ua, water = np.array([ua for ua, _, _ in circuits]), np.array([min(level, top) for _, top, _ in circuits])
    open_ua = ua
    for _ in circuits:
        air, slab = steady(open_ua, water)
        open_ua = np.where(water > zones.node(air, slab), ua, 0.0)
    air, slab = steady(open_ua, water)
    return with_zone_temperatures(model.params, state, air, slab), float(np.sum(open_ua * (water - zones.node(air, slab))))


def _nzone_top_equilibrium(
    model: "ThermalModel", state: ThermalState, circuits: list[tuple[float, float, float]],
    outdoor_temp: float, zone_loss_kw_k: np.ndarray, solar_radiation: float,
) -> ThermalState | None:
    """:func:`valve_top_equilibrium` for the zone groups: one linear solve of
    their steady balance with each circuit at its own top."""
    p = model.params
    zones = zone_arrays(p.zone_groups)
    ua = np.array([ua_k for ua_k, _, _ in circuits])
    top = np.minimum([top_k for _, top_k, _ in circuits], p.buffer_charge_max_c)
    air, slab = _nzone_steady(model, state, zone_loss_kw_k, outdoor_temp, solar_radiation, ua, top)
    if np.any((ua > 0.0) & (zones.node(air, slab) >= top)):
        return None
    return with_zone_temperatures(p, state, air, slab)


class ZoneDelivery(NamedTuple):
    """What the zone groups' circuits get in one step behind the valve, kW: from
    the stores and from a second source, ``[B, K]``, and the wood tank's draw and
    standing loss, ``[B]``, 0 where it is not its own store."""

    stores: np.ndarray
    source: Any = 0.0
    wood_draw: Any = 0.0
    wood_loss: Any = 0.0


def nzone_valve_delivery(
    p: ThermalParameters, node: np.ndarray, tanks: tuple[np.ndarray, np.ndarray | None], flow_set: float,
    thermal_power: np.ndarray, ext: float, dt_hours: float, source: SourceStep | None, *, emitter_factor: float = 1.0,
) -> ZoneDelivery:
    """:func:`valve_two_zone_delivery` for any number of circuits, over a batch.

    ``node`` is what each circuit heats, ``[B, K]``. ``tanks`` is the tank and
    the wood tank, ``None`` where it is not its own store. The stores back the
    circuits' sum down to the coldest of them, and a shortfall is shared in
    proportion. ``source`` is a step's second source where the plant lifts one."""
    zones = zone_arrays(p.zone_groups)
    ua = valve_ua(p) * zones.emitter_share
    T_buf, T_wood = tanks
    q_buf_loss, floor_temp = buffer_loss_kw(p, T_buf), node.min(axis=1)
    if source is not None:
        stores, sources = _step_series_lift(
            [(np.maximum(0.0, ua[k] * (flow_set - node[:, k])) * emitter_factor, node[:, k]) for k in range(len(ua))],
            flow_set, T_buf, floor_temp, thermal_power, q_buf_loss, buffer_capacity(p), dt_hours, source, p.emitter_design_delta_t_floored)
        return ZoneDelivery(np.stack(stores, axis=1), np.stack(sources, axis=1))
    supply = T_buf if T_wood is None else np.maximum(T_wood, T_buf)
    inlet = np.where(zones.bypasses_valve, T_buf[:, None], np.minimum(supply, flow_set)[:, None])
    q = np.maximum(0.0, ua * (inlet - node)) * emitter_factor
    scale, zero, wood_draw, wood_loss = _stores_backing(
        p, (T_buf, T_wood, floor_temp), flow_set, sum_groups(q), thermal_power, q_buf_loss, ext, dt_hours,
        (buffer_capacity(p), p.wood_tank_thermal_mass))
    q = q * scale[:, None] * zero[:, None]
    return ZoneDelivery(q) if T_wood is None else ZoneDelivery(q, 0.0, wood_draw, wood_loss)
