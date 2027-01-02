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
from functools import lru_cache, partial
from typing import TYPE_CHECKING, Any, Callable, NamedTuple, cast

import numpy as np

from . import mixing_valve
from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_VALVE_OUTLET_TEMP_ENTITY,
    CONF_PUMP_INLET, CONF_TANK_COUPLING, PUMP_INLET_JOINING_PIPE, PUMP_INLETS, TANK_COUPLING_JOINED, TANK_COUPLINGS,
    TOPOLOGY_TWO_TANK_4WAY, WOOD_TANK_MAX_TEMP, WOOD_TANK_MIN_MARGIN,
)
from .emitters import (
    FLOOR_FLOW_MAX_C, RADIATOR_FLOW_MAX_C, REFERENCE_EXCESS_K, House, bent, buffer_capacity, circuit_total, house_emitters, in_series, loop_stopped, names_floor_heating, steepening, valve_ua, zone_conductances, zone_heat,
)
from .zone_groups import (
    ZoneArrays, sum_circuits, sum_groups, with_zone_temperatures, zone_arrays, zone_loss, zone_temperatures,
)

if TYPE_CHECKING:
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState

#: Bisection steps for a held temperature or heat: 2**-40 of the span
#: searched, far below any sensor's resolution.
HELD_BISECTIONS = 40


#: Zero as an array: a Python number costs every operation on a batch a conversion.
_ZERO_KW = np.zeros(())


def buffer_loss_kw(p: ThermalParameters, tank_temp: Any) -> Any:
    """The buffer tank's standing loss, kW, to the room it stands in, at
    ``tank_temp`` (a float for a step, an array for a batch): the one law
    every step, its batch twin and the valve's hold draw integrate."""
    return buffer_loss_law(p)(tank_temp)


def buffer_loss_law(p: ThermalParameters) -> Callable[[Any], Any]:
    """:func:`buffer_loss_kw` as a function of the tank: a walk reads the parameters once."""
    coefficient, room = p.buffer_tank_heat_loss_coefficient, p.buffer_room_temp
    return lambda tank_temp: coefficient * (tank_temp - room)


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
    ``C_eq = C_buf C_w / (C_buf + C_w)``). So the flux alone never takes the
    buffer below the wood tank; what the emitters draw and the tanks lose in the
    same step comes on top and may (#5159). More pump heat carries more across,
    so the buffer may end colder for it: the two tanks' sum never does.
    Elementwise for the batch twin."""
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
    p: ThermalParameters, dT_buf: Any, pump_kw: Any, T_buf: Any, c_buf: float, dt_hours: float,
    crossed_kw: Any = None,
) -> tuple[Any, Any]:
    """The valved tank's rate under its two ceilings, K/h, and the heat they
    refuse, kW: the one clamp of every throttled step, scalar or batch.

    All heat stops at ``buffer_max_temp``. The pump's part, ``pump_kw``, also
    stops at its maximum outlet; what warms the tank without it (a wood fire) does
    not. Of the pump's heat,
    ``crossed_kw`` has left ``dT_buf`` for a joined wood tank and is not this
    tank's to refuse. Only the charging direction is
    clamped: a tank read above a ceiling cools at its physical rate, its excess
    never deleted."""
    per_hour = max(dt_hours, 1e-6)
    dT_cap = np.maximum(0.0, p.buffer_max_temp - T_buf) / per_hour
    if p.pump_max_outlet_c is not None:
        kept_kw = pump_kw if crossed_kw is None else pump_kw - crossed_kw
        dT_cap = np.minimum(dT_cap, np.maximum(dT_buf - kept_kw / c_buf, (p.pump_max_outlet_c - T_buf) / per_hour))
    return np.minimum(dT_buf, dT_cap), np.maximum(0.0, dT_buf - dT_cap) * c_buf


def buffer_charged(p: ThermalParameters, buffer_c: Any, below_kw: Any, dt_hours: float) -> tuple[Any, Any]:
    """The buffer tank after ``below_kw`` of a hot-water charge went into it, and what its ceilings refused, kW.

    The store's own heat: no wood tank, no valve and no emitter is on its way, so every walk calls this once
    beside its space step, floats or a batch, whatever the layout. Clamps through :func:`tank_charge_rate` so
    both ``buffer_max_temp`` and ``pump_max_outlet_c`` apply identically and a tank read above a ceiling is
    never dragged down."""
    c_buf = buffer_capacity(p)
    kw = np.maximum(0.0, below_kw)
    rate, refused = tank_charge_rate(p, kw / c_buf, kw, buffer_c, c_buf, dt_hours)
    return buffer_c + rate * dt_hours, refused


class StepLimits(NamedTuple):
    """What bounds one step's delivery: ``direct_limits``' three, read by name."""

    ua: float
    ceiling_c: float
    sure: float
    need_c: float = -math.inf


def direct_limits(p: ThermalParameters, dt_hours: float, held: bool = True, house: House | None = None) -> StepLimits:
    """What bounds an unvalved plant's delivery, taken once per trajectory:
    the emitters' conductance, kW/K, the ceiling, degC, and the kW per kelvin
    under it that every circuit is sure to pass in ``dt_hours`` or less.

    The ceiling is the hottest flow the pump may send: the configured heating
    flow, or its own maximum outlet where that is lower. The third figure
    certifies a step. Pump heat at or under it, times what the hottest circuit
    is under the ceiling, refuses nothing, so the law is skipped there. The
    1e-9 keeps the certificate on the safe side of the law's own rounding.

    Not ``held``, there is no ceiling: the slope a descent takes over heat the
    law refuses (``optimizer._with_continuation``)."""
    ceiling = p.flow_heat_c if p.pump_max_outlet_c is None else min(p.flow_heat_c, p.pump_max_outlet_c)
    ceiling = ceiling if held else np.inf
    ua, own = valve_ua(p), house_emitters(p)  # by circuit: radiators beside a floor heat the air, not the slab
    fed = zip(own.masses, [c.share for c in own.circuits]) if not p.nzone_active else zip(
        (zones := zone_arrays(p.zones)).c_node.tolist(), zones.emitter_share.tolist())
    sure = min(ua, *[mass / max(share * dt_hours, 1e-6) for mass, share in fed])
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


def tank_bounded_draw(
    drawn: Any, thermal_power: Any, q_buf_loss: Any, c_buf: float,
    T_buf: Any, floor_temp: Any, dt_hours: float,
) -> Any:
    """What the emitters receive of ``drawn``: no more than this step's
    input less standing loss plus the heat the tank holds above the coldest
    store it feeds (the energy bound, never a temperature clip)."""
    least, most = (np.minimum, np.maximum) if isinstance(drawn, np.ndarray) else (min, max)
    available = (
        thermal_power
        - q_buf_loss
        + c_buf
        * most(0.0, T_buf - floor_temp)
        / max(dt_hours, 1e-6)
    )
    return least(drawn, most(available, 0.0))


class DrawingCircuit(NamedTuple):
    ua: float
    top_c: float
    node_c: float
    bend: float = 0.0


def _drawing_circuits(p: ThermalParameters, state: ThermalState, flow_c: float) -> tuple[np.ndarray, list[DrawingCircuit]]:
    """The zone of each emitter circuit, and the circuit behind a valve that holds ``flow_c``."""
    circuits, (zone, on_slab), (air, slab) = zone_circuits(p), _circuit_places(p, zone_arrays(p.zones)), zone_temperatures(p, state)
    return zone, [DrawingCircuit(ua, math.inf if around else float(flow_c), node, bend) for ua, around, node, bend in zip(
        circuits.ua[:, 0].tolist(), circuits.bypasses_valve[:, 0].tolist(),
        np.where(on_slab, slab[zone], air[zone]).tolist(), circuits.bend or (0.0,) * len(zone))]


def zone_draws_kw(p: ThermalParameters, state: ThermalState, water_c: float) -> np.ndarray:
    """What each zone's emitters take of water at ``water_c``, kW, whatever the valve holds."""
    zone, circuits = _drawing_circuits(p, state, math.inf)
    drawn: np.ndarray = np.bincount(zone, [_circuit_draw([circuit], water_c) for circuit in circuits], len(p.zones))
    return drawn


def _valve_draw_circuits(
    model: "ThermalModel", state: ThermalState, outdoor_temp: float, wind_speed: float, precipitation: float,
) -> list[DrawingCircuit]:
    """Each emitter circuit behind the valve at the configured curve: the circuits ``nzone_valve_delivery`` draws through."""
    flow = nzone_flow_set(
        model.params, zone_loss(model, [wind_speed], [precipitation]), [outdoor_temp], None)[0]
    return _drawing_circuits(model.params, state, flow)[1]


def _circuit_draw(circuits: list[DrawingCircuit], tank: float) -> float:
    """What the circuits draw from a tank at ``tank`` degC, kW."""
    return float(sum(bent(ua * max(0.0, min(tank, top) - node), min(tank, top) - node, bend) for ua, top, node, bend in circuits))


def valve_hold_temperature(
    model: "ThermalModel", state: ThermalState, need_kw: float,
    outdoor_temp: float, wind_speed: float, precipitation: float,
    circuits: list[DrawingCircuit] | None = None,
) -> float:
    """The lowest tank temperature whose draw behind the valve is ``need_kw``.

    Capped at the curve the valve mixes down to and the hottest the pump charges
    the tank (``buffer_charge_max_c``): heat above the curve reaches no emitter. Where a thermostat keeps its tank
    (R10-BUFFER-STORE), and so where its first step starts from.
    """
    p = model.params
    circuits = circuits or _valve_draw_circuits(model, state, outdoor_temp, wind_speed, precipitation)
    # The draw is piecewise linear in the tank temperature, kinked where a
    # circuit starts drawing (its zone) and where its curve caps it; the
    # highest kink is the curve's top, or the cap behind a direct slab.
    # Its inverse is the same line read the other way, and a need past the
    # highest kink's draw holds that kink. A bent circuit rises between the
    # kinks without a line to read: halving the piece fifty times is past a float's own step.
    kinks = sorted({
        min(t, p.buffer_charge_max_c) for circuit in circuits for t in (circuit.top_c, circuit.node_c)
    })
    draws = [_circuit_draw(circuits, k) for k in kinks]
    piece = int(np.searchsorted(draws, need_kw))
    if not any(circuit.bend for circuit in circuits) or not 0 < piece < len(kinks):
        return float(np.interp(need_kw, draws, kinks))
    low, high = kinks[piece - 1], kinks[piece]
    for _ in range(50):
        middle = 0.5 * (low + high)
        low, high = (middle, high) if _circuit_draw(circuits, middle) < need_kw else (low, middle)
    return high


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
    """The house where the plant settles with every circuit behind the valve
    drawing at the curve's top (``valve_top_draw``): the warmest steady state
    the valve lets through. ``None`` where a circuit's top sits at or below
    what that heats in the solution, which draws nothing there."""
    circuits = _valve_draw_circuits(model, state, outdoor_temp, wind_speed, precipitation)
    return _nzone_top_equilibrium(
        model, state, circuits, outdoor_temp, zone_loss(model, [wind_speed], [precipitation])[0], solar_radiation)


def settled_floors(
    model: "ThermalModel", state: ThermalState, weather0: tuple[float, float, float, float],
    rated_kw: float, keeps: Callable[[ThermalState, float], bool],
) -> ThermalState:
    """The warmest steady state of the house's zones that ``keeps`` accepts (ADR-R12-052).

    One pump and a fixed split between the emitters hold the zones apart, so a
    steady house is one number: the tank temperature behind a valve, the pump's
    heat without, up to ``rated_kw``. Each is an equilibrium of the plant's own
    steady balance, and ``keeps(held, made_kw)`` says whether the thermostat
    still asks for, and the pump still makes, the heat that holds it. Both stop
    once as the house warms, so a bisection finds the last.
    """
    p = model.params
    outdoor, wind, rain, _solar = weather0
    valved = mixing_valve.is_throttling(p.mixing_valve_mode)
    circuits = _valve_draw_circuits(model, state, outdoor, wind, rain)
    steady = partial(_settled_groups, model, state, weather0, circuits if valved else None)

    def held_at(level: float) -> tuple[ThermalState, float]:
        held, fed_kw = steady(level)
        if not valved:
            return held, level
        held.buffer_tank_temperature = level
        # A steady draw: the tank at its goal, charged over no finite step.
        return held, valve_charge_demand(model, held, fed_kw, outdoor, wind, rain, math.inf)

    low, high = (outdoor, max(min(c.top_c, p.buffer_charge_max_c) for c in circuits)) if valved else (0.0, rated_kw)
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
    circuits = _valve_draw_circuits(model, state, outdoor_temp, wind_speed, precipitation)
    tank = state.buffer_tank_temperature
    goal = valve_hold_temperature(
        model, state, need_kw, outdoor_temp, wind_speed, precipitation, circuits=circuits)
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
    ``eased`` is for the search alone: the tank takes the source's heat before the circuits have theirs.
    """

    capacity_kw: float
    hold_temp_c: float | None
    design_spread_k: float
    eased: bool = False


@dataclass(frozen=True, kw_only=True)
class SecondSource:
    """The source over a horizon: a capacity per step, zero where it is not
    available, with the hold temperature and the design spread it keeps."""

    capacity_kw: np.ndarray
    hold_temp_c: float | None = None
    design_spread_k: float
    eased: bool = False

    def at(self, i: int) -> SourceStep | None:
        """Step ``i``'s source, ``None`` where its capacity is zero (off)."""
        cap = float(self.capacity_kw[i])
        if not cap > 0.0:
            return None
        return SourceStep(cap, self.hold_temp_c, self.design_spread_k, self.eased)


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


def source_lifts(p: ThermalParameters, throttled: bool, two_tank: bool) -> bool:
    """Whether the plant can carry a source in series on the flow: behind a
    valve, and with neither a wood tank nor a circuit around it.
    The mode refuses those layouts, and the kernel reads no source there."""
    return throttled and not (zone_bypasses_valve(p) or two_tank)


def zone_bypasses_valve(p: ThermalParameters) -> bool:
    """Whether any zone circuit drinks raw tank water around the valve."""
    return any(group.bypasses_valve for group in p.zones)


def eased_source(series: SecondSource | None, p: ThermalParameters, state: ThermalState) -> SecondSource | None:
    """The source as a search may ease it (``SourceStep.eased``), ``None`` where it has no limit or lifts no valve's flow.

    Under a limit the circuits have the source's heat first, so the pump's heat earns nothing until the tank is
    warmer than the water coming back: a start that leaves the pump off has no slope to follow (#5254)."""
    if series is None or not np.isfinite(series.capacity_kw).any() or not source_lifts(
            p, mixing_valve.is_throttling(p.mixing_valve_mode), two_tank_active(p, state)):
        return None
    return replace(series, eased=True)


def _cap_store(stores: list[Any], bound: Callable[[Any], Any]) -> list[Any]:
    """Scale circuit store draws alike to stay within the caller's tank energy bound."""
    drawn = circuit_total(stores)
    bounded = bound(drawn)
    scale = np.where(drawn > bounded, bounded / np.where(drawn > 0.0, drawn, 1.0), 1.0)
    return [st * scale for st in stores]


def _lift_substeps(dt_hours: float, c_buf: float, capacity_kw: Any) -> int:
    """Substep count for :func:`_step_series_lift` from tank stiffness ``dt / c_buf``."""
    capped = bool(np.any(np.isfinite(capacity_kw)))
    return min(8, max(2 if capped else 1, math.ceil((dt_hours / c_buf) * (4.0 if capped else 2.5))))


def _prep_lift(
    circuits: list[tuple[Any, Any]], flow_c: Any, source: SourceStep, design_dt_k: float,
) -> tuple[Any, list[tuple[Any, Any, Any, Any, Any]], bool, list[bool]]:
    """Precompute circuit lift geometry invariant across substeps."""
    lift_c = flow_c if source.hold_temp_c is None else np.maximum(flow_c, source.hold_temp_c)
    spread = source.design_spread_k / design_dt_k
    prep = [
        (q, ret := flow_c - np.maximum(0.0, flow_c - z) * spread,
         pos := (sp := lift_c - ret) > 0.0, safe_sp := np.where(pos, sp, 1.0),
         np.where(pos, q / safe_sp, 0.0))
        for q, z in circuits
    ]
    return lift_c, prep, math.isfinite(source.capacity_kw), [bool(np.all(pos)) for _, _, pos, _, _ in prep]


def _step_series_lift(
    circuits: list[tuple[Any, Any]], flow_c: Any, tank_c: Any, floor_c: Any,
    thermal_power: Any, q_buf_loss: Any, c_buf: float, dt_hours: float, source: SourceStep, design_dt_k: float,
) -> tuple[list[Any], list[Any]]:
    """Step-averaged series_lift integrating tank dynamics smoothly across dt_hours."""
    lift_c = flow_c if source.hold_temp_c is None else np.maximum(flow_c, source.hold_temp_c)
    q_tot = circuit_total([q for q, _ in circuits])
    t_end = tank_c + (thermal_power - q_tot - q_buf_loss) * dt_hours / c_buf
    n_sub = _lift_substeps(dt_hours, c_buf, source.capacity_kw)
    if bool(np.all((tank_c >= lift_c) & (t_end >= lift_c) & (t_end >= floor_c))):
        zero = 0.0 * (q_tot + tank_c)
        return [circuit_total([q + zero] * n_sub) / n_sub for q, _ in circuits], [zero for _ in circuits]
    prep_pack = _prep_lift(circuits, flow_c, source, design_dt_k)
    g_tot = circuit_total([g for _, _, _, _, g in prep_pack[1]])
    dt, inv_c = dt_hours / n_sub, (dt_hours / n_sub) / c_buf
    t_cur, st_acc, src_acc = tank_c, [0.0] * len(circuits), [0.0] * len(circuits)
    for _ in range(n_sub):
        st0, src0 = series_lift(circuits, flow_c, t_cur, None, source, design_dt_k, _prep=prep_pack)
        net0 = thermal_power - circuit_total(st0) - q_buf_loss
        dT0, above = net0 * inv_c, t_cur > lift_c
        f_hi = np.where(above, np.where(neg := dT0 < 0.0, np.minimum(1.0, (t_cur - lift_c) / np.where(neg, -dT0, 1.0)), 1.0), 0.0)
        f_lo = 1.0 - f_hi
        if bool(np.any(f_lo > 0.0)):
            a = g_tot * (f_lo * inv_c)
            safe_a = np.where(big := a > 1e-6, a, 1.0)
            phi2 = np.where(big, (1.0 + np.expm1(-safe_a) / safe_a) / safe_a, 0.5 - a / 6.0)
            t_bar = np.where(above, lift_c, t_cur) + (net0 * (f_lo * inv_c)) * phi2
            st_lo, src_lo = series_lift(circuits, flow_c, t_bar, None, source, design_dt_k, _prep=prep_pack)
            st_raw = [f_hi * s0 + f_lo * sl for s0, sl in zip(st0, st_lo)]
            srcs = [f_hi * r0 + f_lo * rl for r0, rl in zip(src0, src_lo)]
        else:
            st_raw, srcs = st0, src0
        sts = _cap_store(st_raw, lambda d: tank_bounded_draw(d, thermal_power, q_buf_loss, c_buf, t_cur, floor_c, dt))
        t_cur = t_cur + (thermal_power - circuit_total(sts) - q_buf_loss) * inv_c
        st_acc = [acc + s for acc, s in zip(st_acc, sts)]
        src_acc = [acc + r for acc, r in zip(src_acc, srcs)]
    return [acc / n_sub for acc in st_acc], [acc / n_sub for acc in src_acc]


def series_lift(
    circuits: list[tuple[Any, Any]], flow_c: Any, tank_c: Any,
    bound: Callable[[Any], Any] | None, source: SourceStep, design_dt_k: float,
    *, _prep: tuple[Any, list[tuple[Any, Any, Any, Any, Any]], bool, list[bool]] | None = None,
) -> tuple[list[Any], list[Any]]:
    """Each emitter circuit's heat split between the store and the source:
    ``(store kW per circuit, source kW per circuit)``, floats or batch arrays
    through one expression, so the scalar step and its twin agree bit for bit.

    Where the tank is colder than a circuit's return water, that water warms it, on the
    source's heat. A source whose capacity is less serves the circuits first, and only
    what it has beyond them warms the tank (#5254).
    """
    lift_c, prep, capped, lifts = _prep if _prep is not None else _prep_lift(circuits, flow_c, source, design_dt_k)
    t_cl = np.minimum(tank_c, lift_c)
    stores = [(t_cl - ret) / safe_sp * q if every else np.where(pos, (t_cl - ret) / safe_sp, 1.0) * q for (q, ret, pos, safe_sp, _), every in zip(prep, lifts)]
    sources = [q - st for (q, *_), st in zip(prep, stores)]
    if capped:
        total_kw = circuit_total(sources)
        clip = source.capacity_kw / np.maximum(total_kw, max(source.capacity_kw, 1e-9))  # a source of 0 kW is off
        sources = [src * clip for src in sources]
        stores = [np.maximum(st, -src if source.eased else np.minimum(0.0, q - src)) for (q, *_), st, src in zip(prep, stores, sources)]
    return (_cap_store(stores, bound) if bound is not None else stores), sources


def _at_one_water(
    got: ZoneDelivery, asked: np.ndarray, node: np.ndarray, flow_c: Any, unaided_kw: np.ndarray, behind: np.ndarray,
    held: Callable[[np.ndarray], np.ndarray],
) -> ZoneDelivery:
    """``got`` where the circuits, ``behind`` what they ``asked`` of the curve, share one water the source could not bring up to it.

    The curve's split is not theirs then: it would take heat from a cold room for a warm slab, or book what the slab does not
    need as the tank's. Their sum is the source's and what the tank adds, ``held`` to what it can back: no more than they asked,
    and at least what the tank alone gives (#5254). Each keeps its ``unaided_kw``; what is beyond that goes to those the
    common water still heats, on the straight line between their node and the curve."""
    lifted = cast(np.ndarray, got.source)
    if len(asked) == 1:  # one circuit has all of it
        return got._replace(stores=np.where(behind, np.maximum(got.stores, unaided_kw - lifted), got.stores))
    source = sum_circuits(lifted)
    added = held(sum_circuits(np.maximum(got.stores, 0.0)))
    heat = np.maximum(np.minimum(added + source, sum_circuits(asked)), sum_circuits(unaided_kw))
    line = asked / np.where((excess := flow_c - node) > 0.0, excess, 1.0)  # kW/K; 0 where the curve's own water heats nothing
    given, drawing = unaided_kw, np.ones_like(unaided_kw, dtype=bool)
    for _ in range(len(asked)):  # each round leaves out those the water heats less than the tank alone did
        open_kw_k = sum_circuits(taking := np.where(drawing, line, 0.0))
        water_c = (heat - sum_circuits(np.where(drawing, 0.0, unaided_kw) - taking * node)) / np.where(open_kw_k > 0.0, open_kw_k, 1.0)
        still = drawing & ((at_water := line * (water_c - node)) > unaided_kw)
        given = np.where(still, at_water, unaided_kw)
        if not (still ^ drawing).any():
            break
        drawing = still
    brought = given * (source / np.where(heat > 0.0, heat, 1.0))
    return got._replace(stores=np.where(behind, given - brought, got.stores), source=np.where(behind, brought, lifted))


def two_tank_active(p: ThermalParameters, state: ThermalState) -> bool:
    """Whether a valved step models the wood tank as its own store (issue
    #40): the layout gates it on and the state carries a real wood
    temperature; either missing reduces to the single tank, the stale-probe
    fallback included."""
    return p.two_tank_modelled and state.wood_tank_temperature is not None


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
    wood_temp: np.ndarray,
    hp_temp: np.ndarray,
    flow_set: float,
    floor_temp: np.ndarray,
    margin: float = WOOD_TANK_MIN_MARGIN,
) -> np.ndarray:
    """Fraction of the emitter draw the 4-way valve takes from the wood tank.

    Draws from wood while it meets ``flow_set`` (#40). Blends HP water when
    ``hp_temp > flow_set > wood_temp`` (derated above ``floor_temp``). Switches
    smoothly to the hotter tank over ``margin`` below the curve (#927).
    """
    beside, over = np.subtract(wood_temp, flow_set), np.subtract(hp_temp, flow_set)
    if np.minimum.reduce(beside, axis=None) >= 0.0:
        return np.ones(np.shape(beside))  # every row draws from wood
    m = max(margin, 1e-6)
    hotter = np.minimum(1.0, np.maximum(0.0, (wood_temp - hp_temp) / m))
    warmest, blends = np.maximum.reduce(beside, axis=None), np.maximum.reduce(over, axis=None) > 0.0
    if warmest <= -margin and not blends:
        return cast(np.ndarray, hotter)  # the wood tank is past use on the curve, and no tank water is above it
    r1 = beside >= 0.0
    # Fades with the tank's share of what is missing: a ramp that stayed up at ``hp_temp == flow_set`` made the share jump (#927).
    usable = np.minimum(1.0, np.maximum(0.0, (beside + margin) / m))
    hp_deficiency = np.maximum(0.0, flow_set - hp_temp)
    share = hp_deficiency / np.maximum(hp_deficiency + (flow_set - wood_temp), 1e-6)
    draw = np.maximum(hotter, usable * share)
    if blends:
        r2 = (~r1) & (over > 0.0)
        denom2 = np.where(r2, hp_temp - wood_temp, 1.0)
        f_w = np.where(r2, over / denom2, 0.0)
        useful = np.maximum(0.0, wood_temp - floor_temp)
        span = np.maximum(flow_set - floor_temp, 1e-6)
        draw = np.where(r2, np.minimum(1.0, np.maximum(0.0, f_w * useful / span)), draw)
    return np.where(r1, 1.0, draw)


def _stores_backing(
    p: ThermalParameters, temps: tuple[Any, Any, Any], flow_set: float,
    drawn: Any, thermal_power: Any, q_buf_loss: Any, ext: Any, dt: float,
    capacities_kwh_k: tuple[float, float],
) -> tuple[np.ndarray | None, Any, Any]:
    """What the stores can back of the circuits' draw, for a batch: the part of
    it every circuit gets, ``None`` for the whole of it in every row, then the wood tank's draw and loss, kW.

    ``temps`` is the tank, the wood tank (``None`` where it is not its own
    store) and the coldest zone the circuits feed."""
    T_buf, T_wood, floor_temp = temps
    C_buf, C_w = capacities_kwh_k
    wood_draw: Any = 0.0
    q_wood_loss: Any = 0.0
    rest = drawn
    if T_wood is not None:
        q_wood_loss = p.wood_tank_heat_loss_coefficient * (T_wood - p.tank_room_temp)
        held = np.maximum(ext - q_wood_loss + C_w * np.maximum(T_wood - floor_temp, _ZERO_KW) / max(dt, 1e-6), _ZERO_KW)
        wood_draw = np.minimum(wood_share(T_wood, T_buf, flow_set, floor_temp) * drawn, held)
        rest = drawn - wood_draw
    rest = tank_bounded_draw(rest, thermal_power, q_buf_loss, C_buf, T_buf, floor_temp, dt)
    # Two parts can add up to less than the draw in its last bit with no bound in the way; such a row falls short too.
    delivered = rest if T_wood is None else wood_draw + rest
    short = delivered < drawn
    if not short.any():
        return None, wood_draw, q_wood_loss
    # The scalar branch to the bit: what is delivered of the draw, 0 included, and the whole of it where nothing falls short.
    # Only a row that falls short divides, so a draw of 0 never does.
    return np.divide(delivered, drawn, out=np.ones(np.shape(drawn)), where=short), wood_draw, q_wood_loss


def two_tank_rates(
    thermal_power: Any, heats: Sequence[Any], q_buf_loss: Any, wood_draw: Any,
    ext: Any, q_wood_loss: Any, C_buf: float, C_w: float, q_x: Any = None,
) -> tuple[Any, Any]:
    """dT/dt of the buffer and the wood tank with the wood tank modelled, K/h.

    One expression for the scalar step and its batch twin: the wood draw
    joins the buffer's numerator before the division, never as a separate
    add of quotients -- that re-association is a different float. ``q_x``,
    the joined tanks' coupling flux, moves from the buffer to the wood tank;
    absent for separate tanks, so their floats are the ones before it.
    """
    left = (thermal_power - heats[0] - heats[1]) if len(heats) == 2 else (thermal_power - sum(heats))
    if q_x is not None:
        return (
            (left - q_buf_loss + wood_draw - q_x) / C_buf,
            (ext + q_x - wood_draw - q_wood_loss) / C_w,
        )
    return (
        (left - q_buf_loss + wood_draw) / C_buf,
        (ext - wood_draw - q_wood_loss) / C_w,
    )


def through_slab(fed: np.ndarray, ua: np.ndarray, k_slab: np.ndarray, on_slab: np.ndarray) -> np.ndarray:
    """What of ``fed`` a steady slab, held by circuits of ``ua`` and its transfer ``k_slab`` (kW/K), passes on to its
    zone's air; 0 where ``on_slab`` says there is none. By zone, or by circuit with its slab's whole ``ua``.
    Of ``ua`` itself that is the conductance from the water to the air; of ``ua`` times the water, kW."""
    passed: np.ndarray = np.divide(fed * k_slab, ua + k_slab, out=np.zeros_like(fed), where=on_slab & (k_slab > 0.0))
    return passed


def slab_at_rest(
    zones: ZoneArrays, ua: np.ndarray, fed_kw: np.ndarray, air: np.ndarray, unfed: np.ndarray, pump_kw: Any = 0.0,
) -> np.ndarray:
    """The slabs' steady temperature between circuits of ``ua`` that bring ``fed_kw`` (``ua`` times the water), the
    air and ``pump_kw`` straight into them; ``unfed`` where nothing holds one."""
    rest: np.ndarray = np.divide(fed_kw + zones.k_slab * air + pump_kw, ua + zones.k_slab,
                                 out=unfed.copy(), where=zones.is_slab & (ua + zones.k_slab > 0.0))
    return rest


def node_draw(
    places: Sequence[tuple[int, bool]], circuits: Sequence[Any], water: Sequence[float], air: np.ndarray, slab: np.ndarray,
    free_kw: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The circuits' conductance at ``water``, summed over what each heats, then the same times its water:
    ``(ua_air, ua_slab, kw_air, kw_slab)``, ``[K]``, the air's onto ``free_kw``. ``places`` is each circuit's zone and whether it heats the slab."""
    ua_air, ua_slab, kw_slab = np.zeros((3, len(air)))
    kw_air = free_kw.copy()
    for (zone, on_slab), circuit, t_c in zip(places, circuits, water):
        u_eff = bent(circuit.ua, max(t_c - float((slab if on_slab else air)[zone]), 0.1), circuit.bend)
        ua, kw = (ua_slab, kw_slab) if on_slab else (ua_air, kw_air)
        ua[zone] += u_eff
        kw[zone] += u_eff * t_c
    return ua_air, ua_slab, kw_air, kw_slab


def _circuit_places(p: ThermalParameters, zones: ZoneArrays) -> tuple[np.ndarray, np.ndarray]:
    """``(zone, on_slab)``, ``[C]``: the zone each circuit heats, and whether it heats the slab there or the air.
    A zone group has one circuit, a floor one for each emitter it lists."""
    if p.nzone_active:
        return np.arange(len(zones.c_air)), zones.is_slab
    circuits = house_emitters(p).circuits
    return np.array([c.zone for c in circuits]), np.array([c.slab is not None for c in circuits])


def _zone_balance(
    zones: ZoneArrays, zone_loss_kw_k: np.ndarray, ua: np.ndarray, places: tuple[np.ndarray, np.ndarray],
) -> tuple[np.ndarray, np.ndarray]:
    """The zones' steady heat balance: ``(matrix, series)``, kW/K. ``matrix`` times the
    air temperatures is ``zone_loss_kw_k`` (``[..., K]``) times the outdoor one, plus each
    circuit's ``series`` times its flow, summed by zone, plus the free heat. ``series`` ``[C]`` is a
    circuit's conductance from flow to air, through the slab it shares where it heats one."""
    (zone, on_slab), count = places, len(zones.c_air)
    k_slab, into_slab = zones.k_slab[zone], np.bincount(zone, np.where(on_slab, ua, 0.0), count)[zone]
    series = np.where(on_slab, through_slab(ua, into_slab, k_slab, on_slab), ua)
    own = zone_loss_kw_k + np.bincount(zone, series, count) + zones.conductance.sum(axis=1)
    return own[..., None] * np.eye(own.shape[-1]) - zones.conductance, series


def _curve_circuits(p: ThermalParameters) -> tuple[tuple[int, float, float], ...]:
    """Each circuit's ``(zone, bend, air_ua)`` at the valve curve, kW/K to zone air."""
    if p.nzone_active:
        z = zone_arrays(p.zones)
        return tuple((k, 0.0, in_series(u, ks) if s and ks > 0.0 else u)
                     for k, (u, s, ks) in enumerate(zip(zone_conductances(p), z.is_slab.tolist(), z.k_slab.tolist())))
    return tuple((c.zone, c.bend, c.ua if c.slab is None else in_series(c.ua, c.slab.transfer))
                 for c in house_emitters(p).circuits)


@lru_cache(maxsize=4)
def _flow_balance(zones: ZoneArrays, losses: bytes, series: tuple[float, ...]) -> tuple[np.ndarray, tuple[float, ...], tuple[float, ...]]:
    """Cached ``weights`` and their weighted loss/emitter sums for :func:`nzone_flow_set`."""
    zone_loss_kw_k = np.frombuffer(losses, dtype=np.float64).reshape(-1, len(zones.c_air))
    ser = np.array(series, dtype=np.float64)
    own = zone_loss_kw_k + ser + zones.conductance.sum(axis=1)
    matrix = own[..., None] * np.eye(own.shape[-1]) - zones.conductance
    weights = np.linalg.solve(matrix, np.broadcast_to(zones.area_share, zone_loss_kw_k.shape)[..., None])[..., 0]
    weights = weights / sum_groups(weights)[:, None]
    weights.setflags(write=False)
    return weights, tuple(sum_groups(weights * zone_loss_kw_k).tolist()), tuple(sum_groups(weights * ser).tolist())



def _bent_curve(
    bend: float, circuits: list[tuple[int, float, float]], target: float, outdoor_temp: float, loss: tuple[float, float],
    free_kw: tuple[float, float], part: float = 1.0, exchange: float = 0.0,
) -> float:
    """The flow that holds the floors' mean at ``target`` with a bent circuit: Newton's method on their steady balances."""
    (u_upper, u_lower), (free_upper, free_lower) = loss, free_kw
    asked = ((u_upper + u_lower) * (target - outdoor_temp) - free_upper - free_lower) / max(
        sum(ua for _, _, ua in circuits), 1e-6) / REFERENCE_EXCESS_K
    flow, apart = target + REFERENCE_EXCESS_K * max(asked, 0.0) ** (1.0 / (1.0 + bend)), 0.0
    for _ in range(10):
        upper, lower = target + (1.0 - part) * apart, target - part * apart
        over_upper = free_upper - u_upper * (upper - outdoor_temp) - exchange * apart
        over_lower = free_lower - u_lower * (lower - outdoor_temp) + exchange * apart
        slope_upper = slope_lower = 0.0
        for zone, own_bend, ua in circuits:
            excess = flow - (lower if zone else upper)
            slope = ua
            if own_bend:
                ua *= float(steepening(max(excess, 0.1), own_bend))
                slope = ua * (1.0 + own_bend)
            if zone:
                over_lower, slope_lower = over_lower + ua * excess, slope_lower + slope
            else:
                over_upper, slope_upper = over_upper + ua * excess, slope_upper + slope
        rise_upper = (1.0 - part) * (slope_upper + u_upper) + exchange
        rise_lower = part * (slope_lower + u_lower) + exchange
        scale = max(slope_upper * rise_lower + slope_lower * rise_upper, 1e-9)
        step, turn = (rise_lower * over_upper + rise_upper * over_lower) / scale, (slope_upper * over_lower - slope_lower * over_upper) / scale
        flow, apart = flow - step, apart - turn
    return float(max(flow, target))


def _bent_flows(
    p: ThermalParameters, circs: tuple[tuple[int, float, float], ...], zone_loss_kw_k: np.ndarray, outdoor: Sequence[float],
    targets: Sequence[float | None] | np.ndarray, default: float, room_heat_kw: np.ndarray | None,
) -> list[float]:
    """Per-step valve flow curve for a house with a bent emitter circuit."""
    loss_arr = np.asarray(zone_loss_kw_k, dtype=np.float64)
    room_arr = None if room_heat_kw is None else np.asarray(room_heat_kw, dtype=np.float64)
    max_bend, circ_list = max(b for _, b, _ in circs), list(circs)
    if p.two_zone_enabled:
        r, ex = p.upper_floor_area_ratio, p.inter_zone_transfer
        return [
            _bent_curve(
                max_bend, circ_list, default if tgt is None else float(tgt), out,
                (float(loss_arr[i, 0]), float(loss_arr[i, 1])),
                (r * p.internal_gains + (0.0 if room_arr is None else float(room_arr[i, 0])),
                 (1.0 - r) * p.internal_gains + (0.0 if room_arr is None else float(room_arr[i, 1]))),
                r, ex)
            for i, (tgt, out) in enumerate(zip(targets, outdoor))
        ]
    return [
        _bent_curve(
            max_bend, circ_list, default if tgt is None else float(tgt), out,
            (float(loss_arr[i, 0]), 1.0),
            (p.internal_gains + (0.0 if room_arr is None else float(room_arr[i, 0])),
             (default if tgt is None else float(tgt)) - out))
        for i, (tgt, out) in enumerate(zip(targets, outdoor))
    ]


def _written_flow_cap(p: ThermalParameters) -> float:
    """Maximum written flow cap: 45 C when any floor circuit sits behind the valve, 55 C otherwise.
    Floor heating the house was told of and no zone group names may stand behind it too."""
    around = [zone.bypasses_valve for zone in p.zones if zone.emitter_kind == "slab"]
    has_floor = not all(around) if around else p.nzone_active and names_floor_heating(p)
    cap = FLOOR_FLOW_MAX_C if has_floor else RADIATOR_FLOW_MAX_C
    return min(cap, p.pump_max_outlet_c or cap)


def _straight_flows(
    p: ThermalParameters, circs: tuple[tuple[int, float, float], ...], zone_loss_kw_k: np.ndarray, outdoor: Sequence[float],
    targets: Sequence[float | None] | np.ndarray, default: float, room_heat_kw: np.ndarray | None,
) -> list[float]:
    """Per-step valve flow curve for a house whose circuits follow straight-line conductances."""
    zones = zone_arrays(p.zones)
    per_zone = [0.0] * len(zones.c_air)
    for z, _, air_ua in circs:
        per_zone[z] += air_ua
    weights, loss_sums, series_sums = _flow_balance(
        zones, np.asarray(zone_loss_kw_k, dtype=np.float64).tobytes(), tuple(per_zone))
    free_kw = zones.area_share * p.internal_gains + (0.0 if room_heat_kw is None else room_heat_kw)
    free_sums = sum_groups(weights * free_kw).tolist()
    return [
        mixing_valve.flow_setpoint(
            target_temp=default if target is None else float(target), outdoor_temp=out,
            heat_loss_coefficient=loss, emitter_ua=ua, free_heat_kw=free)
        for target, out, loss, ua, free in zip(targets, outdoor, loss_sums, series_sums, free_sums)
    ]


def nzone_flow_set(
    p: ThermalParameters, zone_loss_kw_k: np.ndarray, outdoor: Sequence[float], valve_targets: Sequence[float | None] | np.ndarray | None,
    room_heat_kw: np.ndarray | None = None,
) -> list[float]:
    """The curve the valve holds over the zone groups at each of ``n`` steps, degC.

    For any number of zones and any number of circuits per zone: each circuit's
    conductance to air enters directly or in series with its own slab, straight
    or bent, whether or not a slab bypasses the valve. ``zone_loss_kw_k`` and
    ``room_heat_kw`` are ``[n, K]``."""
    default = p.mixing_valve_target or p.comfort_ceiling
    targets = [None] * len(outdoor) if valve_targets is None else valve_targets
    circs = _curve_circuits(p)
    if not p.nzone_active and any(b for _, b, _ in circs):
        flows = _bent_flows(p, circs, zone_loss_kw_k, outdoor, targets, default, room_heat_kw)
    else:
        flows = _straight_flows(p, circs, zone_loss_kw_k, outdoor, targets, default, room_heat_kw)
    if (p.emitter_evidence <= 0.0 and not p.emitter_output) or not p.valve_flow_written:
        return flows
    limit, today = _written_flow_cap(p), replace(p, emitter_evidence=0.0, emitter_output=())
    base = nzone_flow_set(today, zone_loss_kw_k, outdoor, valve_targets, room_heat_kw)
    return [min(f, max(limit, b)) for f, b in zip(flows, base)]


def _nzone_steady(
    model: "ThermalModel", state: ThermalState, zone_loss_kw_k: np.ndarray, outdoor_temp: float, solar_radiation: float,
    ua: np.ndarray, water: np.ndarray, fed_kw: Any = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """The zones' air and slab where they settle with circuits of ``ua`` to
    ``water`` (``[C]``) and ``fed_kw`` straight into each zone's emitters."""
    p = model.params
    zones = zone_arrays(p.zones)
    zone, on_slab = places = _circuit_places(p, zones)
    matrix, series = _zone_balance(zones, zone_loss_kw_k, ua, places)
    air = np.linalg.solve(matrix, zone_loss_kw_k * outdoor_temp + np.bincount(zone, series * water, len(zones.c_air))
                          + zones.solar_share * model.compute_solar_gain(solar_radiation)
                          + zones.area_share * p.internal_gains + fed_kw)
    fed_slab = fed_kw
    if not p.nzone_active and not (h := house_emitters(p)).alone:
        fed_slab = fed_kw * np.array([1.0 - a / kw if kw else 1.0 for kw, a in zip(*zone_heat(h, [c.share for c in h.circuits]))])
    slab_ua, slab_kw = (np.bincount(zone, np.where(on_slab, each, 0.0), len(zones.c_air)) for each in (ua, ua * water))
    return air, slab_at_rest(zones, slab_ua, slab_kw, air, zone_temperatures(p, state)[1], fed_slab)


def _settled_groups(
    model: "ThermalModel", state: ThermalState, weather0: tuple[float, float, float, float],
    circuits: list[DrawingCircuit] | None, level: float,
) -> tuple[ThermalState, float]:
    """``settled_floors``' steady state of the zones at ``level``, and the
    heat their emitters get: a tank there behind ``circuits``, or that many kW shared out.
    A circuit its room or slab is warmer than draws nothing; each pass shuts or opens at least one."""
    outdoor, wind, rain, solar = weather0
    zones = zone_arrays(model.params.zones)
    zone, on_slab = _circuit_places(model.params, zones)
    steady = partial(_nzone_steady, model, state, zone_loss(model, [wind], [rain])[0], outdoor, solar)
    if circuits is None:
        none = np.zeros(len(zone))
        return with_zone_temperatures(model.params, state, *steady(none, none, zones.emitter_share * level)), level
    ua, water = np.array([c.ua for c in circuits]), np.array([min(level, c.top_c) for c in circuits])
    open_ua, air, slab = ua, *steady(ua, water)
    for _ in range(len(circuits) + (40 if any(c.bend for c in circuits) else 0)):
        node = np.where(on_slab, slab[zone], air[zone])
        open_ua = np.where(water > node, [bent(u, max(w - n, 0.1), c.bend) for u, w, n, c in zip(ua, water, node, circuits)], 0.0)
        air, slab = steady(open_ua, water)
    return with_zone_temperatures(model.params, state, air, slab), float(np.sum(open_ua * (water - np.where(on_slab, slab[zone], air[zone]))))


def _nzone_top_equilibrium(
    model: "ThermalModel", state: ThermalState, circuits: list[DrawingCircuit],
    outdoor_temp: float, zone_loss_kw_k: np.ndarray, solar_radiation: float,
) -> ThermalState | None:
    """:func:`valve_top_equilibrium` for the zone groups: one linear solve of
    their steady balance with each circuit at its own top."""
    p = model.params
    zones = zone_arrays(p.zones)
    top = np.minimum([circuit.top_c for circuit in circuits], p.buffer_charge_max_c)
    specs = list(zip(*(place.tolist() for place in _circuit_places(p, zones))))
    air, slab = zone_temperatures(p, state)
    solar_vec = zones.solar_share * model.compute_solar_gain(solar_radiation) + zones.area_share * p.internal_gains
    for _ in range(12 if any(dc.bend for dc in circuits) else 1):
        ua_air, ua_slab, kw_air, kw_slab = node_draw(specs, circuits, top.tolist(), air, slab, zone_loss_kw_k * outdoor_temp + solar_vec)
        mat = np.diag(zone_loss_kw_k + ua_air + through_slab(ua_slab, ua_slab, zones.k_slab, zones.is_slab) + zones.conductance.sum(axis=1)) - zones.conductance
        air = np.linalg.solve(mat, kw_air + through_slab(kw_slab, ua_slab, zones.k_slab, zones.is_slab))
        slab = slab_at_rest(zones, ua_slab, kw_slab, air, slab)
    if any((slab[z_idx] if is_sl else air[z_idx]) >= t_c for (z_idx, is_sl), dc, t_c in zip(specs, circuits, top.tolist()) if dc.ua > 0.0):
        return None
    return with_zone_temperatures(p, state, air, slab)


class ZoneDelivery(NamedTuple):
    """Emitter heat behind the valve, kW: ``stores`` and optional ``source`` ``[K, B]``.
    ``wood_draw`` and ``wood_loss`` are ``[B]``, or 0 without a separate wood store. ``drawn`` is the sum of ``stores`` where
    it is known, and ``short`` that the stores could not back the draw."""

    stores: np.ndarray
    source: np.ndarray | None = None
    wood_draw: Any = 0.0
    wood_loss: Any = 0.0
    drawn: Any = None
    short: bool = False


class ZoneCircuits(NamedTuple):
    """Per-trajectory circuit and tank constants: ``ua`` and ``bypasses_valve`` ``[C, 1]``,
    ``c_buf`` and ``c_wood`` (kWh/K), output ``bend``, ``share``, ``places``, and ``masses``."""

    ua: np.ndarray
    bypasses_valve: np.ndarray
    any_bypass: bool
    c_buf: float
    c_wood: float
    bend: tuple[float, ...] = ()
    has_bend: bool = False
    share: np.ndarray | None = None
    places: np.ndarray | None = None
    masses: np.ndarray | None = None


def zone_circuits(p: ThermalParameters, emitter_factor: float = 1.0) -> ZoneCircuits:
    """:class:`ZoneCircuits` of ``p``. ``emitter_factor`` scales every circuit's draw (:func:`metered_step`)."""
    zones = zone_arrays(p.zones)
    if p.nzone_active:
        return ZoneCircuits(
            (np.array(zone_conductances(p), dtype=np.float64) * emitter_factor)[:, None], zones.bypasses_valve[:, None],
            bool(np.any(zones.bypasses_valve)), buffer_capacity(p), p.wood_tank_thermal_mass,
            (), False, zones.emitter_share, zones.heated, zones.c_node)
    house = house_emitters(p)
    ecs = house.circuits
    ua = (np.array([c.ua for c in ecs], dtype=np.float64) * emitter_factor)[:, None]
    bypass = np.array(house.direct, dtype=bool)[:, None]
    bends = tuple(c.bend for c in ecs)
    slab_pos = {k: len(zones.c_air) + j for j, k in enumerate(np.flatnonzero(zones.is_slab).tolist())}
    places = np.array([c.zone if c.slab is None else slab_pos[c.zone] for c in ecs], dtype=np.intp)
    masses = np.array([zones.c_air[c.zone] if c.slab is None else zones.c_slab[c.zone] for c in ecs], dtype=np.float64)
    shares = np.array([c.share for c in ecs], dtype=np.float64)
    return ZoneCircuits(ua, bypass, bool(np.any(bypass)), buffer_capacity(p), p.wood_tank_thermal_mass,
                        bends, any(bends), shares, places, masses)


def _lifted_delivery(
    p: ThermalParameters, circuits: ZoneCircuits, node: np.ndarray, tanks: tuple[np.ndarray, np.ndarray | None], flow_set: float,
    supply_kw: tuple[np.ndarray, np.ndarray, float], dt_hours: float, source: SourceStep,
) -> ZoneDelivery:
    """:func:`nzone_valve_delivery` where a second source lifts the tank's water up to the curve."""
    (charge, loss, _), floor_temp = supply_kw, np.minimum.reduce(node)
    bends = circuits.bend if circuits.has_bend else (0.0,) * len(circuits.ua)
    asked = [bent(ua * np.maximum(0.0, flow_set - zone), np.maximum(0.0, flow_set - zone), b) for ua, b, zone in zip(circuits.ua, bends, node)]
    stores, sources = _step_series_lift(
        list(zip(asked, node)), flow_set, tanks[0], floor_temp, charge, loss, circuits.c_buf, dt_hours,
        source, p.emitter_design_delta_t_floored,
    )
    got = ZoneDelivery(np.array(stores), np.array(sources))
    behind = circuit_total(stores) + circuit_total(sources) < circuit_total(asked) * (1.0 - 1e-9)
    if source.eased or not math.isfinite(source.capacity_kw) or not behind.any():  # the curve is the most any source or tank gives
        return got
    unaided = nzone_valve_delivery(p, circuits, node, tanks, flow_set, supply_kw, dt_hours, None).stores
    return _at_one_water(got, np.array(asked), node, flow_set, unaided, behind,
                         lambda kw: tank_bounded_draw(kw, charge, loss, circuits.c_buf, tanks[0], floor_temp, dt_hours))


def nzone_valve_delivery(
    p: ThermalParameters, circuits: ZoneCircuits, node: np.ndarray, tanks: tuple[np.ndarray, np.ndarray | None], flow_set: float,
    supply_kw: tuple[np.ndarray, np.ndarray, float], dt_hours: float, source: SourceStep | None, bounded: bool = True,
) -> ZoneDelivery:
    """What any number of circuits get from the stores behind a valve, over a batch.

    ``node`` is what each circuit heats, ``[K, B]``. ``tanks`` is the tank and
    the wood tank, ``None`` where it is not its own store. ``supply_kw`` is what charges the tank, what it loses, and
    the free heat of the wood tank. The stores back the
    circuits' sum down to the coldest of them, and a shortfall is shared in
    proportion. ``source`` is a step's second source where the plant lifts one. Without ``bounded`` one tank gives the whole
    draw, and the caller asks later what it could back."""
    T_buf, T_wood = tanks
    charge, loss, ext = supply_kw
    if source is not None:
        return _lifted_delivery(p, circuits, node, tanks, flow_set, supply_kw, dt_hours, source)
    supply = T_buf if T_wood is None else np.maximum(T_wood, T_buf)
    mixed = np.minimum(supply, flow_set)
    inlet = np.where(circuits.bypasses_valve, T_buf, mixed) if circuits.any_bypass else mixed
    excess = np.maximum(inlet - node, _ZERO_KW)
    if bounded and T_wood is None and not excess.any():  # a valve that passes nothing asks nothing of the tank
        return ZoneDelivery(excess)
    q = circuits.ua * excess
    if circuits.has_bend:
        q = np.stack([bent(qi, ei, b) for qi, ei, b in zip(q, excess, circuits.bend)])
    drawn = sum_circuits(q)
    if not bounded and T_wood is None:
        return ZoneDelivery(q, drawn=drawn)
    backed, wood_draw, wood_loss = _stores_backing(
        p, (T_buf, T_wood, np.minimum.reduce(node)), flow_set, drawn, charge, loss, ext, dt_hours,
        (circuits.c_buf, circuits.c_wood))
    if backed is None:
        return ZoneDelivery(q, None, wood_draw, wood_loss, drawn)
    return ZoneDelivery(q * backed, None, wood_draw, wood_loss, None, True)


#: Part 4: bounds (K), regulating margin below the tank (K), maximum age (h),
#: and outlet-probe warming hold after a stopped loop restarts (h).
VALVE_SHIFT_MIN_K, VALVE_SHIFT_MAX_K = -15.0, 25.0
VALVE_REGULATING_MARGIN_K = 2.0
VALVE_SHIFT_MAX_AGE_H = 1.0
VALVE_PROBE_WARMUP_H = 0.25


def valve_sample_owner(
    outlet: float | None, tank: float | None, rooms: Sequence[float | None], target: float,
) -> str | None:
    """Which learner owns this outlet sample: ``"drop"``, ``"shift"``, or ``None``.

    Shared dividing line with circulation planning: one sample moves at most one
    learner. All rooms strictly above ``target`` belong to ``"drop"``; all strictly
    below belong to ``"shift"``; mixed, equal, empty, or unread rooms belong to nobody.
    """
    if outlet is None or tank is None or not rooms or any(r is None for r in rooms):
        return None
    if all(r > target for r in rooms if r is not None):
        return "drop"
    if all(r < target for r in rooms if r is not None):
        return "shift"
    return None


@dataclass
class ValveCurveShift:
    """In-memory outlet-measured curve shift for ``manual`` and ``smart_read`` valves."""

    shift_k: float = 0.0
    updated_at_h: float | None = None
    stopped_at_h: float | None = None
    warm_until_h: float | None = None
    least_gap_k: float | None = None  # the least the outlet has read under the tank: the most the probe can be off by

    def loop_ready(self, stopped: bool, now_h: float) -> bool:
        """Drop standing-loop samples and hold through post-start probe warming; True when flowing."""
        if stopped:
            self.updated_at_h = None
            self.stopped_at_h = now_h
            self.warm_until_h = None
            return False
        if self.stopped_at_h is not None:
            self.warm_until_h = now_h + VALVE_PROBE_WARMUP_H
            self.stopped_at_h = None
        if self.warm_until_h is None:
            return True  # no warm-up is pending: the probe reads flowing water
        if now_h < self.warm_until_h:
            return False
        self.warm_until_h = None
        return True

    def observe(
        self, outlet: float | None, tank: float | None, rooms: Sequence[float | None],
        target: float, curve: float, *, mode: str, max_flow_c: float | None, now_h: float,
    ) -> str | None:
        """Fold one cycle's outlet sample; returns its owner without touching shift unless ``"shift"``."""
        if mode not in (mixing_valve.MODE_MANUAL, mixing_valve.MODE_SMART_READ):
            return None
        owner = valve_sample_owner(outlet, tank, rooms, target)
        if owner != "shift" or outlet is None or tank is None:
            return owner
        lb = outlet - curve
        # An open valve passes the tank's own water, and a probe that reads low shows it as mixed by the same gap at any tank
        # temperature. So the gap proves mixing where the planned curve would itself mix, or where it has outgrown the least one seen.
        gap = max(0.0, tank - outlet)
        self.least_gap_k = gap if self.least_gap_k is None else min(self.least_gap_k, gap)
        unproven = 0.0 if curve <= tank - VALVE_REGULATING_MARGIN_K else self.least_gap_k
        regulating = outlet <= tank - VALVE_REGULATING_MARGIN_K - unproven
        active = self.current(now_h)
        if not regulating and lb <= 0.0:
            if active < lb:
                self.shift_k = float(max(VALVE_SHIFT_MIN_K, lb))
            return "shift"
        raw = lb if regulating else max(active, lb)
        if max_flow_c is not None and curve + raw > max_flow_c:
            raw = max_flow_c - curve
        self.shift_k = float(min(VALVE_SHIFT_MAX_K, max(VALVE_SHIFT_MIN_K, raw)))
        if regulating or lb >= active:
            self.updated_at_h = now_h
        return "shift"

    def current(self, now_h: float, *, outlet_fresh: bool = True) -> float:
        """Active shift (K), or 0.0 when unread or older than :data:`VALVE_SHIFT_MAX_AGE_H`."""
        if not outlet_fresh or self.updated_at_h is None or now_h - self.updated_at_h > VALVE_SHIFT_MAX_AGE_H:
            return 0.0
        return self.shift_k


def shifted_flow_set(flow: Any, p: ThermalParameters, rooms: Sequence[Any], target: float | None = None) -> Any:
    """Apply ``p.valve_curve_shift_k`` only on steps where every room is below ``target``."""
    shift = p.valve_curve_shift_k
    if shift == 0.0 or p.mixing_valve_mode not in (mixing_valve.MODE_MANUAL, mixing_valve.MODE_SMART_READ):
        return flow
    goal = (p.mixing_valve_target or p.comfort_ceiling) if target is None else target
    cap = p.buffer_max_temp
    if any(isinstance(r, np.ndarray) for r in rooms):
        under = np.logical_and.reduce([np.asarray(r) < goal for r in rooms])
        return np.where(under, np.minimum(cap, flow + shift), flow)
    if rooms and all(r < goal for r in rooms):
        return min(cap, flow + shift)
    return flow


def observe_valve_shift(
    shift: ValveCurveShift, reader: Any, model: ThermalModel, state: ThermalState, now_h: float,
    *, loop_still: bool = False,
) -> float:
    """Read the cycle's outlet/tank/rooms into ``shift`` and return the active shift, K."""
    p = model.params
    if p.nzone_active or p.mixing_valve_mode not in (mixing_valve.MODE_MANUAL, mixing_valve.MODE_SMART_READ):
        return 0.0
    if not shift.loop_ready(loop_still or loop_stopped(reader), now_h):
        return 0.0
    target = p.mixing_valve_target or p.comfort_ceiling
    outlet = reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY)
    if outlet.problem == "not_configured":
        outlet = reader.read(CONF_HOUSE_SUPPLY_TEMP_ENTITY)
    tank_c = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY).ok_value
    rooms: tuple[float | None, ...] = (
        (
            state.upper_floor_temperature if reader.read(CONF_INDOOR_TEMP_ENTITY).ok else None,
            state.lower_floor_temperature if reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY).ok else None,
        )
        if p.two_zone_enabled
        else (state.room_temperature if reader.read(CONF_INDOOR_TEMP_ENTITY).ok else None,)
    )
    curve = model.flow_target_for_indoor(target, state.outdoor_temperature)
    shift.observe(
        outlet.ok_value, tank_c, rooms, target, curve,
        mode=p.mixing_valve_mode, max_flow_c=p.buffer_max_temp, now_h=now_h,
    )
    return shift.current(now_h, outlet_fresh=outlet.ok_value is not None)
