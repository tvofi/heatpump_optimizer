"""The zone physics: how the air and the slab of any number of zone groups move in a step.

The groups' air is coupled group to group, and each slab to its own air. The
step solves all of them together and exactly, for heat and weather held over
it. So it is monotone at any step length and any mass: no group leaves the
envelope of its neighbours, its slab, the outdoor air and its own heat.
``StepOperators`` holds the solve, built once per horizon step and shared by
every row of a batch and every simulation of the same weather.

The plant stays outside it. ``simulate_nzone`` is handed the pump's heat, and
``valve_store`` splits it over the circuits. Only that split is explicit, so it
alone subdivides a step (``nzone_substeps``).

A house without zone groups runs the older explicit step;
``step_legacy_two_zone`` is that step for two floors, to the last bit.

Pure: no Home Assistant import, and nothing here reads ``thermal_model`` at run
time, which imports this module.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import TYPE_CHECKING, Any, NamedTuple, cast

import numpy as np

from . import mixing_valve
from .const import WOOD_TANK_MAX_TEMP
from .emitters import (
    House, buffer_capacity, circuit_total, heated_by, house_emitters, split_heat, zone_conductances,
)
from .valve_store import (
    StepLimits, buffer_loss_kw, direct_two_zone_excess,
    shifted_flow_set,
    SourceStep, StepLimits, buffer_loss_kw, combi_net_floored_kw, coupling_phi, coupling_spread_k,
    direct_excess_kw, less_heats, lift_delivery, limits_at, nzone_flow_set, nzone_valve_delivery, shared_heat, source_lifts,
    step_two_zone_excess, tank_charge_rate, tanks_coupled, two_tank_active, two_tank_coupling_kw, two_tank_rates, valve_flow_set,
    valve_two_zone_delivery, valve_ua,
)
from .zone_groups import (
    ZoneArrays, house_temperatures, sum_groups, with_zone_temperatures, zone_arrays, zone_loss, zone_temperatures,
)

if TYPE_CHECKING:
    from .thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries

# Explicit Euler on the coupled stores is monotone -- every entry of the step
# matrix non-negative, each row summing to at most 1 -- while every store's
# total conductance (loss plus every coupling) times dt over its mass stays
# at or under this. That is the matrix's Gershgorin bound: it keeps the
# spectral radius at or under 1 and every store inside the envelope of its
# neighbours, which a per-store ratio of 1.5 did not (R9 D2-s1-01: a coupled
# pair at 1.5 each reaches 3 and diverges). Defaults sit near 0.05, so above
# it ``simulate_step`` subdivides only an extreme configuration.
EULER_MONOTONE_MAX_RATIO: float = 1.0

#: The pump's heat, kW per row, at a step and the tank temperatures it charges.
PumpHeat = Callable[[int, np.ndarray], np.ndarray]


@dataclass(frozen=True, slots=True)
class StepOperators:
    """The exact step's coefficients over ``n`` horizon steps of one length.

    The ``N`` nodes are the ``K`` groups' air, then the slabs of the groups
    ``slabs`` names. ``phi``, ``[n, N, N]``, is the part of each node's temperature
    every node keeps or takes over by the end of the step. ``gain``, ``[n, N, N]``
    K/kW, is what heat held into a node raises each. Both are ``[into, from]``, no entry
    negative. ``u_eff`` is ``[n, K]`` kW/K, weather-adjusted.
    """

    phi: np.ndarray
    gain: np.ndarray
    u_eff: np.ndarray
    slabs: np.ndarray


def build_step_operators(zones: ZoneArrays, u_eff: np.ndarray, dt_hours: float) -> StepOperators:
    """The exact step of ``dt_hours`` at each of ``u_eff``'s ``[n, K]`` losses.

    With heat ``q`` held, the masses ``C`` and the conductances ``G``, the nodes
    follow ``C x' = q - G x``. ``G`` is symmetric, so ``C^-1/2 G C^-1/2`` is too, and
    in its eigenvectors each part decays on its own at its rate. No entry off
    ``G``'s diagonal is positive, which is what makes the step monotone; an
    entry under 0 is rounding. A solve asks for one day's weather at every
    simulation, so the last few answers are kept.
    """
    return _operators(zones, u_eff.tobytes(), dt_hours)


@lru_cache(maxsize=4)
def _operators(zones: ZoneArrays, losses: bytes, dt_hours: float) -> StepOperators:
    u_eff = np.frombuffer(losses).reshape(-1, len(zones.c_air))
    k, slabs = len(zones.c_air), np.flatnonzero(zones.is_slab)
    air, node = np.arange(k), k + np.arange(len(slabs))
    g = np.zeros((len(u_eff), k + len(slabs), k + len(slabs)))
    g[:, :k, :k] = -zones.conductance
    g[:, air, air] += u_eff + zones.conductance.sum(axis=1) + zones.k_slab
    g[:, slabs, node] = g[:, node, slabs] = -zones.k_slab[slabs]
    g[:, node, node] = zones.k_slab[slabs]
    root = np.sqrt(np.concatenate([zones.c_air, zones.c_slab[slabs]]))
    rate, mode = np.linalg.eigh(g / (root[:, None] * root))
    decay = np.maximum(rate * dt_hours, np.finfo(np.float64).tiny)  # a house without a loss has a mode at rate 0, whose limit this is
    back = np.swapaxes(mode, 1, 2)
    return StepOperators(
        phi=np.maximum((mode * np.exp(-decay)[:, None, :]) @ back * (root / root[:, None]), 0.0),
        gain=np.maximum((mode * (-np.expm1(-decay) / decay * dt_hours)[:, None, :]) @ back / (root[:, None] * root), 0.0),
        u_eff=u_eff, slabs=slabs,
    )


def step_air_slab(
    ops: StepOperators, i: int, air: np.ndarray, slab: np.ndarray, emitter_kw: np.ndarray, free_kw: np.ndarray,
    outdoor: float,
) -> tuple[np.ndarray, np.ndarray]:
    """The groups' air and slab, ``[B, K]``, after step ``i``.

    ``emitter_kw`` heats each group's slab, or its air without one; ``free_kw``
    (sun, occupancy, a room's own source) its air. ``einsum`` adds the
    nodes in order for every row alike. A matrix product does not: a schedule
    alone would end on another float than as a row of a batch.
    """
    k = air.shape[1]
    to_air = emitter_kw.copy()
    to_air[:, ops.slabs] = 0.0
    nodes = np.concatenate([air, slab[:, ops.slabs]], axis=1)
    heat = np.concatenate([to_air + free_kw + ops.u_eff[i] * outdoor, emitter_kw[:, ops.slabs]], axis=1)
    after = np.einsum("bj,kj->bk", nodes, ops.phi[i]) + np.einsum("bj,kj->bk", heat, ops.gain[i])
    new_slab = slab.copy()
    new_slab[:, ops.slabs] = after[:, k:]
    return after[:, :k], new_slab


def nzone_substeps(p: ThermalParameters, zones: ZoneArrays, dt_hours: float, two_tank: bool) -> int:
    """Sub-steps that keep the explicit draw through a valve monotone, 1 without one.

    Each circuit's conductance over the mass it heats, and all of them over each
    tank they draw from, times the sub-step stay within ``EULER_MONOTONE_MAX_RATIO``. Joined
    tanks add the rate at which the pump's flow evens them out, at its nominal
    heat. The air and the slabs add nothing: their step is exact.
    """
    if not mixing_valve.is_throttling(p.mixing_valve_mode):
        return 1
    ua, c_buf = valve_ua(p), buffer_capacity(p)
    tanks = ua / c_buf
    if two_tank:
        c_w = p.wood_tank_thermal_mass
        tanks = max(tanks, ua / c_w)
        if tanks_coupled(p):
            flow_kw_k = (coupling_phi(p, c_buf, c_w) * p.max_electrical_power * p.cop_nominal_floored
                         / coupling_spread_k(p.charge_offset_space_k))
            tanks += flow_kw_k * (1.0 / c_buf + 1.0 / c_w)
    worst = max(tanks, float((np.array(zone_conductances(p)) / zones.c_node).max()))
    return max(1, math.ceil(worst * dt_hours / EULER_MONOTONE_MAX_RATIO))


class NZoneRun(NamedTuple):
    """One batch's trajectories: the groups' air and slab ``[B, K, n + 1]``, the
    tanks ``[B, n + 1]``, and per step ``[B, n]`` the mean kW of each flow."""

    air: np.ndarray
    slab: np.ndarray
    buffer: np.ndarray
    wood: np.ndarray | None
    refused: np.ndarray
    wood_refused: np.ndarray
    source: np.ndarray
    emitted: np.ndarray
    wood_draw: np.ndarray
    wood_loss: np.ndarray


class _Horizon(NamedTuple):
    """A trajectory's weather as the zone groups take it over ``n`` steps, a
    series not given at its neutral 0. ``ext`` is the free hydronic heat, never
    negative, and ``exo`` a combi store's signed flux, kW. ``free`` is ``[n, K]``
    kW, ``room`` the part of it from rooms' own sources, ``loss`` ``[n, K]`` kW/K."""

    outdoor: list[float]
    ext: list[float]
    exo: list[float]
    free: np.ndarray
    room: np.ndarray | None
    loss: np.ndarray


class WalkTrail:
    """A walk kept so that the next one, of the same day under other plans, goes on from the first step they change instead of from the
    start. The steps before it read nothing that changed, so what they led to is the same to the bit."""

    def __init__(self) -> None:
        self.states: list[ThermalState] = []
        self._plans: np.ndarray | None = None
        self._tracks: list[np.ndarray] = []

    def taken_up(self, space: np.ndarray, dhw: np.ndarray, tracks: list[np.ndarray], start: ThermalState) -> int:
        """The first step ``space`` or ``dhw`` changes, with ``tracks`` filled and ``states`` cut to it; 0, at ``start``, without an earlier walk."""
        if self._plans is None:
            self.states = [start]
            return 0
        changed = np.flatnonzero(np.any(self._plans != np.stack([space, dhw]), axis=0))
        first = int(changed[0]) if changed.size else len(space)
        for track, kept in zip(tracks, self._tracks, strict=True):
            track[:first + 1] = kept[:first + 1]
        del self.states[first + 1:]
        return first

    def keep(self, space: np.ndarray, dhw: np.ndarray, tracks: list[np.ndarray]) -> None:
        """This walk, for the next one."""
        self._plans, self._tracks = np.stack([space, dhw]).astype(float), tracks


def _horizon(
    model: ThermalModel, zones: ZoneArrays, weather: WeatherSeries, n: int, hours: Sequence[float] | np.ndarray | None,
) -> _Horizon:

    def series(values: Any) -> list[float]:
        return [0.0] * n if values is None else np.asarray(values, dtype=np.float64)[:n].tolist()

    free, room = _free_heat(model, zones, series(weather.solar_radiation), hours, weather.room_heat_kw)
    return _Horizon(
        series(weather.outdoor_temps), [max(0.0, kw) for kw in series(weather.external_heat_kw)],
        series(weather.buffer_exo_kw), free, room,
        zone_loss(model, series(weather.wind_speeds), series(weather.precipitation)))


class _Step(NamedTuple):
    """What one horizon step holds for all of its sub-steps: ``_Horizon``'s ``ext`` and
    ``exo``, the valve's curve in degC, and the second source."""

    ext: float
    exo: float
    flow_set: float
    source: SourceStep | None


class _Flows(NamedTuple):
    """One sub-step's plant: each circuit's kW, the tanks after it, and what it books, kW."""

    emitter_kw: np.ndarray
    buffer: np.ndarray
    wood: np.ndarray | None
    refused: Any
    wood_refused: Any = 0.0
    source: Any = 0.0
    emitted: Any = 0.0
    wood_draw: Any = 0.0
    wood_loss: Any = 0.0


def _unvalved_flows(
    p: ThermalParameters, zones: ZoneArrays, limits: StepLimits | None, node: np.ndarray,
    buffer: np.ndarray, wood: np.ndarray | None, pump_kw: np.ndarray, step: _Step, dt: float,
) -> _Flows:
    """The plant without a valve: the pump's heat and the free hydronic heat
    reach the circuits by their shares, less what a circuit cannot pass at the hottest flow, and the tank
    only stands and cools. ``limits`` is ``None`` for a metered step, whose heat did arrive."""
    q = zones.emitter_share * (pump_kw + step.ext)[:, None]
    stood = buffer - buffer_loss_kw(p, buffer) / buffer_capacity(p) * dt
    refused: Any = 0.0
    if limits is None:
        return _Flows(q, stood, wood, refused)
    ua, ceiling = limits.ua, limits.ceiling_c
    # Heat at or under this, per kelvin the hottest circuit is under the ceiling, passes whole.
    sure = min(ua, float((zones.c_node / np.maximum(zones.emitter_share * dt, 1e-6)).min())) * (1.0 - 1e-9)
    if pump_kw.max() > sure * (ceiling - node.max()):
        over = np.stack([
            direct_excess_kw(share * pump_kw, node[:, k], share * ua, ceiling, mass, dt)
            for k, (share, mass) in enumerate(zip(zones.emitter_share.tolist(), zones.c_node.tolist()))
        ], axis=1)
        q, refused = q - over, sum_groups(over)
    return _Flows(q, stood, wood, refused)


def _valved_flows(
    p: ThermalParameters, node: np.ndarray, buffer: np.ndarray, wood: np.ndarray | None, two_tank: bool,
    pump_kw: np.ndarray, step: _Step, dt: float, emitter_factor: float, limits: StepLimits | None,
) -> _Flows:
    """The plant behind a valve: the pump charges the tank, the circuits draw from
    it at the curve, and heat a full tank cannot take is refused. A wood tank that
    is its own store takes the free heat, and the coupling flux where the two are joined."""
    c_buf, c_w = buffer_capacity(p), p.wood_tank_thermal_mass
    modelled = wood if two_tank else None
    exo = step.exo if step.exo >= 0.0 else combi_net_floored_kw(p.dhw_store, buffer, step.exo, dt)
    charge = pump_kw + (0.0 if two_tank else step.ext) + exo
    got = nzone_valve_delivery(
        p, node, (buffer, modelled), step.flow_set, charge, step.ext, dt, step.source, emitter_factor=emitter_factor)
    drawn, loss = sum_groups(got.stores), buffer_loss_kw(p, buffer)
    wood_refused: Any = 0.0
    joined = None
    if modelled is None:
        rate = (charge - drawn - loss) / c_buf
    else:
        joined = two_tank_coupling_kw(p, pump_kw, buffer, modelled, (c_buf, c_w), dt)
        rate, wood_rate = two_tank_rates(
            charge, (drawn, 0.0), loss, got.wood_draw, step.ext, got.wood_loss, c_buf, c_w, joined)
        held = np.minimum(wood_rate, np.maximum(0.0, WOOD_TANK_MAX_TEMP - modelled) / dt)
        wood, wood_refused = modelled + held * dt, (wood_rate - held) * c_w
    rate, refused = tank_charge_rate(p, rate, pump_kw, buffer, c_buf, dt, step.flow_set, joined, limits)
    source: Any = 0.0 if step.source is None else sum_groups(got.source)
    return _Flows(got.stores + got.source, buffer + rate * dt, wood, refused, wood_refused, source, drawn + source,
                  got.wood_draw, got.wood_loss)


def _free_heat(
    model: ThermalModel, zones: ZoneArrays, sun: Sequence[float], hours: Sequence[float] | np.ndarray | None,
    room_heat_kw: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray | None]:
    """The heat each group's air gets without the emitters, kW ``[n, K]``, and the
    part of it from rooms' own sources, ``None`` without one.

    Sun splits by the groups' solar shares and occupancy by area. A room source
    given per group is that group's; one with another number of columns, the two
    floors', is their sum, by area."""
    gains = [model.internal_gains_at(None if hours is None else hours[i]) for i in range(len(sun))]
    free = (np.array([model.compute_solar_gain(s) for s in sun])[:, None] * zones.solar_share
            + np.array(gains)[:, None] * zones.area_share)
    if room_heat_kw is None:
        return free, None
    room = np.asarray(room_heat_kw, dtype=np.float64)[:len(sun)]
    if room.shape[1] != len(zones.area_share):
        room = sum_groups(room)[:, None] * zones.area_share
    return free + room, room


def simulate_nzone(
    model: ThermalModel, start: ThermalState, pump_heat: PumpHeat, weather: WeatherSeries,
    shape: tuple[int, int], dt_hours: float, *,
    valve_targets: Sequence[float | None] | np.ndarray | None = None, hours: Sequence[float] | np.ndarray | None = None,
    limits: StepLimits | None = None, emitter_factor: float = 1.0,
) -> NZoneRun:
    """``shape``'s ``(B, n)`` trajectories of the zone groups from ``start``.

    ``pump_heat`` is the heat the compressor's power makes, which this never
    reads as power. ``valve_targets`` replaces the valve's configured target
    where a step names one. ``limits`` is ``valve_store.direct_limits``, ``None``
    for a metered step. ``emitter_factor`` scales the circuits' draw behind a
    valve (``valve_store.metered_step``)."""
    p = model.params
    zones = zone_arrays(p.zone_groups)
    rows, n = shape
    sky = _horizon(model, zones, weather, n, hours)

    throttled = mixing_valve.is_throttling(p.mixing_valve_mode)
    two_tank = two_tank_active(p, start)
    lift = weather.second_source if source_lifts(p, throttled, two_tank) else None
    curve = nzone_flow_set(p, sky.loss, sky.outdoor, valve_targets, sky.room) if throttled else [math.inf] * n
    n_sub = nzone_substeps(p, zones, dt_hours, two_tank)
    dt = dt_hours / n_sub
    ops = build_step_operators(zones, sky.loss, dt)

    air, slab = (np.tile(temps, (rows, 1)) for temps in zone_temperatures(p, start))
    buffer = np.full(rows, float(start.buffer_tank_temperature))
    wood = None if start.wood_tank_temperature is None else np.full(rows, float(start.wood_tank_temperature))
    airs, slabs, buffers, woods = [air], [slab], [buffer], [wood]
    booked = np.zeros((6, rows, n))
    for i in range(n):
        step = _Step(sky.ext[i], sky.exo[i], curve[i], None if lift is None else lift.at(i))
        held = limits if weather.store_need_c is None else limits_at(limits, weather.store_need_c, i)
        for _ in range(n_sub):
            node, pump_kw = zones.node(air, slab), pump_heat(i, buffer)
            flows = _valved_flows(
                p, node, buffer, wood, two_tank, pump_kw, step, dt, emitter_factor, held,
            ) if throttled else _unvalved_flows(p, zones, held, node, buffer, wood, pump_kw, step, dt)
            air, slab = step_air_slab(ops, i, air, slab, flows.emitter_kw, sky.free[i], sky.outdoor[i])
            buffer, wood = flows.buffer, flows.wood
            for row, kw in enumerate(flows[3:]):
                booked[row, :, i] += kw
        airs.append(air)
        slabs.append(slab)
        buffers.append(buffer)
        woods.append(wood)
    return NZoneRun(
        np.stack(airs, axis=2), np.stack(slabs, axis=2), np.stack(buffers, axis=1),
        None if wood is None else np.stack([w for w in woods if w is not None], axis=1), *(booked / n_sub))


def step_implicit_nzone(
    model: ThermalModel, state: ThermalState, pump_heat: PumpHeat, weather: WeatherSeries, dt_hours: float,
    valve_target: float | None, hour_of_day: float | None, limits: StepLimits | None,
) -> ThermalState:
    """One step of the zone groups: :func:`simulate_nzone`'s own first step, so a
    schedule stepped one step at a time is the batch's row. ``weather`` holds the
    one step. It books the step's refusals and flows on ``model``, as the other steps do."""
    run = simulate_nzone(
        model, state, pump_heat, weather, (1, 1), dt_hours, valve_targets=[valve_target],
        hours=None if hour_of_day is None else [hour_of_day], limits=limits, emitter_factor=model._emitter_factor)
    (model._step_buffer_refused, model._step_wood_refused, model._step_source_kw, emitted_kw,
     model._step_wood_draw_kw, model._step_wood_loss_kw) = (float(kw[0, 0]) for kw in run[4:])
    model._step_emitter_kwh += emitted_kw * dt_hours
    return with_zone_temperatures(
        model.params, state, run.air[0, :, 1], run.slab[0, :, 1],
        outdoor_temperature=float(weather.outdoor_temps[0]), buffer_tank_temperature=float(run.buffer[0, 1]),
        wood_tank_temperature=None if run.wood is None else float(run.wood[0, 1]),
        solar_radiation=float(cast(np.ndarray, weather.solar_radiation)[0]))


def house_tracks(p: ThermalParameters, start: ThermalState, run: NZoneRun, sourced: bool) -> dict[str, Any]:
    """``run`` as ``simulate_trajectory_batch`` returns one: the house's own
    tracks, which open at ``start``'s, beside the groups' ``zone_air`` and
    ``zone_slab``. ``source`` is ``None`` where the plant has no second source."""
    room, upper, lower, slab = house_temperatures(
        zone_arrays(p.zone_groups), np.moveaxis(run.air, 1, 2), np.moveaxis(run.slab, 1, 2))
    tracks = {
        "room": (room, start.room_temperature), "upper": (upper, start.upper_floor_temperature),
        "lower": (lower, start.lower_floor_temperature),
        "slab": (np.full_like(room, start.slab_temperature) if slab is None else slab, start.slab_temperature),
    }
    opened = {name: np.array(track) for name, (track, _) in tracks.items()}
    for name, (_, first) in tracks.items():
        opened[name][:, 0] = first
    return {**opened, "buffer": run.buffer, "wood": run.wood, "refused": run.refused,
            "source": run.source if sourced else None, "upper_slab": None, "zone_air": run.air, "zone_slab": run.slab}


def first_row(tracks: Mapping[str, Any]) -> tuple[Any, ...]:
    """A batch's first schedule, in ``simulate_trajectory``'s order; a track the plant has not is ``None``."""
    names = ("room", "slab", "upper", "lower", "buffer", "refused", "wood", "source", "upper_slab")
    return tuple(None if tracks[name] is None else tracks[name][0] for name in names)


def copy_state_with(state: ThermalState, **changes: object) -> ThermalState:
    """Shallow-copy ``state`` with ``changes`` applied, field-for-field the
    same result as ``dataclasses.replace(state, **changes)``.

    Equivalent here and only here: ``ThermalState`` has no
    ``__post_init__`` and no init-only fields, so ``replace`` is exactly a
    field copy plus overrides. The stability-subdivided step loops call it
    millions of times per solve, and the sysid rollout's candidate fits
    multiply the sub-steps. There ``replace``'s field iteration was measured
    at about half the frontier harness's runtime (R9-F2.3, #1723).
    """
    new = object.__new__(type(state))
    new.__dict__.update(state.__dict__)
    new.__dict__.update(changes)
    return new


def _step_legacy_throttled(
    model: ThermalModel, state: ThermalState, house: House, heated: list[float],
    powers: tuple[float, float, float, float],
    weather: tuple[float, float, float, tuple[float, float] | None],
    opts: tuple[float | None, float, bool, float | None, SourceStep | None, StepLimits | None, float],
) -> tuple[list[float], float, float | None]:
    """Throttled two-zone tank & valve delivery for :func:`step_legacy_two_zone`."""
    p, C_buf, T_buf = model.params, house.c_buf, state.buffer_tank_temperature
    T_upper, T_lower = state.upper_floor_temperature, state.lower_floor_temperature
    pump_heat_kw, thermal_power, ext, q_buf_loss = powers
    outdoor_temp, u_upper, u_lower, room_heat_kw = weather
    valve_target, dt_hours, two_tank, wood_temp, source, limits, space_flow = opts
    flow_set = valve_flow_set(p, valve_target, outdoor_temp, u_upper, house.curve_ua, u_lower, room_heat_kw, house)
    if p.valve_curve_shift_k != 0.0:
        flow_set = shifted_flow_set(flow_set, p, (T_upper, T_lower))
    *heats, wood_draw, q_wood_loss, C_w = valve_two_zone_delivery(
        p, state, thermal_power, ext, q_buf_loss, flow_set, dt_hours, two_tank,
        emitter_factor=model._emitter_factor * space_flow, setup=(house, heated))
    lifted: Sequence[float] = ()
    if source is not None:
        lift = lift_delivery(
            p, state, heats, thermal_power, q_buf_loss,
            flow_set, dt_hours, source, emitter_factor=model._emitter_factor * space_flow, house=house)
        heats, lifted = list(lift[:len(house.circuits)]), lift[len(house.circuits):]
    model._step_emitter_kwh += ((heats[0] + heats[1]) if all((not lifted, len(heats) == 2)) else circuit_total([*heats, *lifted])) * dt_hours
    new_wood, q_x = wood_temp, None
    if two_tank and wood_temp is not None:
        model._step_wood_draw_kw, model._step_wood_loss_kw = wood_draw, q_wood_loss
        q_x = two_tank_coupling_kw(p, pump_heat_kw, T_buf, wood_temp, (C_buf, C_w), dt_hours)
        dT_buf, dT_wood = two_tank_rates(thermal_power, heats, q_buf_loss, wood_draw, ext, q_wood_loss, C_buf, C_w, q_x)
        dT_wood_cap = max(0.0, WOOD_TANK_MAX_TEMP - wood_temp) / max(dt_hours, 1e-6)
        if dT_wood > dT_wood_cap:
            model._step_wood_refused = (dT_wood - dT_wood_cap) * C_w
            dT_wood = dT_wood_cap
        new_wood = wood_temp + dT_wood * dt_hours
    else:
        dT_buf = ((thermal_power - heats[0] - heats[1] if len(heats) == 2 else less_heats(thermal_power, heats)) - q_buf_loss) / C_buf
    dT_buf, model._step_buffer_refused = map(float, tank_charge_rate(
        p, dT_buf, pump_heat_kw, T_buf, C_buf, dt_hours, flow_set, q_x, limits))
    if lifted:
        model._step_source_kw = circuit_total(lifted)
        heats = [store + source_kw for store, source_kw in zip(heats, lifted)]
    return heats, dT_buf, new_wood


def step_legacy_two_zone(
    model: ThermalModel, state: ThermalState, heat_kw: tuple[float, float, float],
    air: tuple[float, float, float | None, tuple[float, float] | None], dt_hours: float, zone_loss_kw_k: tuple[float, float], valve_target: float | None = None,
    source: SourceStep | None = None, limits: StepLimits | None = None, metered: bool = False,
    unvalved: tuple[StepLimits | None, bool] = (None, False), house: House | None = None,
    space_flow: float = 1.0,
) -> ThermalState:
    """One explicit step of the two floors and their tanks, for a house that stores no zone groups.

    ``heat_kw`` is the pump's, the free hydronic and a combi store's net
    hot-water heat; ``air`` the outdoor temperature, the sun in W/m2, the hour of
    the internal gains and each floor's own room heat; ``zone_loss_kw_k`` the floors' weather-adjusted
    losses. Each circuit heats its floor's slab, or its air: ``house`` says which. ``unvalved`` holds
    ``(limits, metered)``, where ``metered`` says a meter read the pump's heat. It books the step's
    refusals and flows on ``model`` as ``simulate_step`` reads them. Every
    expression keeps its order: its floats are the two-zone goldens'.
    """
    pump_heat_kw, ext, buffer_exo_kw = heat_kw
    outdoor_temp, solar_radiation, hour_of_day, room_heat_kw = air
    u_upper, u_lower = zone_loss_kw_k
    limits, metered = unvalved
    p = model.params
    throttled = p.mixing_valve_mode in mixing_valve.THROTTLING_MODES
    # Without a real wood temperature (a stale probe) the step is the single tank's to the bit, free heat and all (#40).
    wood_temp = state.wood_tank_temperature
    two_tank = throttled and two_tank_active(p, state)
    thermal_power = pump_heat_kw + (0.0 if two_tank else ext)
    if throttled and buffer_exo_kw:
        thermal_power += buffer_exo_kw

    house = house or house_emitters(p)
    floors, circuits, C_buf, alone = house.floors, house.circuits, house.c_buf, house.alone
    T_upper, T_lower, T_buf = state.upper_floor_temperature, state.lower_floor_temperature, state.buffer_tank_temperature
    f0_has, f1_has = floors[0] is not None, floors[1] is not None
    n0: float = (T_upper, state.slab_temperature if state.upper_slab_temperature is None else state.upper_slab_temperature)[f0_has]
    n1 = (T_lower, state.slab_temperature)[f1_has]
    nodes = (n0, n1)
    heated = [(T_upper, n0)[f0_has], (T_lower, n1)[f1_has]] if alone else heated_by(house, (T_upper, T_lower), nodes)
    q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - p.buffer_room_temp)
    model._step_wood_refused = model._step_wood_draw_kw = model._step_wood_loss_kw = 0.0
    model._step_source_kw = 0.0
    new_wood = wood_temp
    if throttled:
        heats, dT_buf, new_wood = _step_legacy_throttled(
            model, state, house, heated, (pump_heat_kw, thermal_power, ext, q_buf_loss),
            (outdoor_temp, u_upper, u_lower, room_heat_kw), (valve_target, dt_hours, two_tank, wood_temp, source, limits, space_flow))
    else:
        over = None if any((metered, limits is not None and pump_heat_kw <= limits.sure * (limits.ceiling_c - max(heated)))) else step_two_zone_excess(p, limits, False, pump_heat_kw, heated, dt_hours, house)
        if all((alone, over is None)):
            heats, refused = [circuits[0].share * thermal_power, circuits[1].share * thermal_power], 0.0
        else:
            heats, refused = shared_heat(circuits, thermal_power, over)
            thermal_power -= refused
        dT_buf = ((thermal_power - heats[0] - heats[1] if len(heats) == 2 else less_heats(thermal_power, heats)) - q_buf_loss) / C_buf
        model._step_buffer_refused = refused

    every, beside = (heats, None) if alone else split_heat(house, heats)
    d_upper, d_lower, d_above, d_below = model._two_zone_rates(
        floors, (T_upper, T_lower), nodes, outdoor_temp, every,
        (u_upper, u_lower), solar_radiation, hour_of_day, room_heat_kw, beside,
    )
    new_upper = T_upper + d_upper * dt_hours
    new_lower = T_lower + d_lower * dt_hours
    nn0, nn1 = n0 + d_above * dt_hours, n1 + d_below * dt_hours
    slab = ((state.slab_temperature, nn1)[f1_has], (nn0, nn1)[f1_has])[f0_has]
    upper_slab = (None, nn0)[f0_has]
    r_area = p.upper_floor_area_ratio
    return copy_state_with(
        state,
        room_temperature=r_area * new_upper + (1.0 - r_area) * new_lower,
        slab_temperature=slab,
        upper_slab_temperature=upper_slab,
        outdoor_temperature=outdoor_temp,
        upper_floor_temperature=new_upper,
        lower_floor_temperature=new_lower,
        buffer_tank_temperature=T_buf + dT_buf * dt_hours,
        wood_tank_temperature=new_wood,
        solar_radiation=solar_radiation,
    )


def step_single_direct(
    model: ThermalModel, state: ThermalState, house: House,
    sub: tuple[int, float, float],
    weather: tuple[float, float, float, float],
    gains: tuple[float | None, tuple[float, float] | None],
) -> ThermalState:
    """Tight scalar sub-step loop for stiff unvalved single-zone alone steps (zero per-substep dataclass copies)."""
    n_sub, dt, power = sub
    outdoor_temp, u_first, q_solar, solar_radiation = weather
    hour_of_day, room_heat_kw = gains
    p, slab = model.params, house.floors[0]
    c_r, c_s = p.room_thermal_mass, p.slab_thermal_mass
    q_int = model.internal_gains_at(hour_of_day) if hour_of_day is not None else p.internal_gains
    q_fix = q_int + q_solar + ((room_heat_kw[0] + room_heat_kw[1]) if room_heat_kw is not None else 0.0)
    r, s = state.room_temperature, state.slab_temperature
    if slab is None:
        for _ in range(n_sub):
            r = r + ((power - u_first * (r - outdoor_temp) + q_fix) / c_r) * dt
    else:
        tr = slab.transfer
        for _ in range(n_sub):
            q_to_room = tr * (s - r)
            q_loss = u_first * (r - outdoor_temp)
            r = r + ((q_to_room - q_loss + q_fix) / c_r) * dt
            s = s + ((power - q_to_room) / c_s) * dt
    return copy_state_with(
        state, room_temperature=r, slab_temperature=s, outdoor_temperature=outdoor_temp,
        upper_floor_temperature=r, lower_floor_temperature=r, solar_radiation=solar_radiation,
    )


def _batch_single_direct(
    model: ThermalModel, house: House,
    arrs: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray],
    heat: np.ndarray, peak: list[float],
    weather_vecs: tuple[Any, Any, Any, Any, Any, Any, Any], limits: StepLimits, dt_hours: float,
) -> None:
    """Unvalved single-circuit batch fast path: zero per-step helper calls."""
    room, slab, upper, lower, buf, refused = arrs
    outdoor_temps, wind, rain, solar, ext_kw, room_kw, gains_clock = weather_vecs
    below, T_room, T_slab, T_buf = house.floors[0], room[:, 0].copy(), slab[:, 0].copy(), buf[:, 0].copy()
    sub_cache: dict[tuple[float, float], tuple[int, float, float]] = {}
    has_slab, ceil_c, sure = below is not None, limits.ceiling_c, limits.sure
    for i in range(heat.shape[1]):
        out_i, w_i, r_i = outdoor_temps[i], wind[i], rain[i]
        key = (w_i, r_i)
        sub_info = sub_cache.get(key)
        if sub_info is None:
            sub_info = sub_cache[key] = model._substeps_and_loss(w_i, r_i, dt_hours, house)
        n_sub, u_first, _ = sub_info
        ext = ext_kw[i] if ext_kw[i] > 0.0 else 0.0
        room_i = None if room_kw is None else (float(room_kw[i, 0]), float(room_kw[i, 1]))
        hour_i = float(gains_clock[i]) % 24.0 if gains_clock is not None else None
        q_solar, pump_heat_i, peak_i, dt = model.compute_solar_gain(solar[i]), heat[:, i], peak[i], dt_hours / n_sub
        refused_acc: Any = 0.0
        for _sub in range(n_sub):
            h_node = (T_room, T_slab)[has_slab]
            ex = direct_two_zone_excess(limits, pump_heat_i, [h_node], dt, house) if peak_i > sure * (ceil_c - h_node.max()) else None
            power = pump_heat_i if ex is None else pump_heat_i - ex[0]
            if ex is not None:
                refused_acc = refused_acc + ex[0]
            if ext:
                power = power + ext
            q_to_room = power if below is None else below.transfer * (T_slab - T_room)
            d_r, d_s = model._single_zone_rates(q_to_room, u_first * (T_room - out_i), hour_i, q_solar, power, room_i, None)
            T_room, T_slab = T_room + d_r * dt, T_slab + d_s * dt
        slab[:, i + 1], upper[:, i + 1], lower[:, i + 1] = T_slab, T_room, T_room
        buf[:, i + 1], refused[:, i] = T_buf, refused_acc / n_sub
    room[:, 1:] = upper[:, 1:]


def _batch_two_zone_direct(
    model: ThermalModel, house: House,
    arrs: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray | None, tuple[float, float]],
    heat: np.ndarray, peak: list[float],
    weather_vecs: tuple[Any, Any, Any, Any, Any, Any, Any], limits: StepLimits, dt_hours: float,
) -> None:
    """Unvalved two-zone alone batch fast path: zero per-step helper calls, bitwise-identical IEEE order."""
    p, floors, (c0, c1), C_buf = model.params, house.floors, house.circuits, house.c_buf
    room, slab, upper, lower, buf, refused, upper_slab, (o0, o1) = arrs
    outdoor_temps, wind, rain, solar, ext_kw, room_kw, gains_clock = weather_vecs
    T_upper, T_lower, T_slab, T_buf = upper[:, 0].copy(), lower[:, 0].copy(), slab[:, 0].copy(), buf[:, 0].copy()
    N_upper, N_lower = np.full_like(T_slab, o0), np.full_like(T_slab, o1)
    f0_has, f1_has, s0, s1 = floors[0] is not None, floors[1] is not None, c0.share, c1.share
    slab_idx = (0 if not f1_has else 2) if not f0_has else (1 if not f1_has else 2)
    buf_u, buf_room, ceil_c, sure = p.buffer_tank_heat_loss_coefficient, p.buffer_room_temp, limits.ceiling_c, limits.sure
    sub_cache: dict[tuple[float, float], tuple[int, float, float]] = {}
    for i in range(heat.shape[1]):
        out_i, sol_i, wr_i = outdoor_temps[i], solar[i], (wind[i], rain[i])
        n_sub, u_first, u_second = sub_cache[wr_i] if wr_i in sub_cache else sub_cache.setdefault(wr_i, model._substeps_and_loss(wr_i[0], wr_i[1], dt_hours, house))
        ext, room_i, hour_i = (
            max(0.0, ext_kw[i]),
            None if room_kw is None else (float(room_kw[i, 0]), float(room_kw[i, 1])),
            float(gains_clock[i]) % 24.0 if gains_clock is not None else None,
        )
        pump_heat_i, peak_i, dt = heat[:, i], peak[i], dt_hours / n_sub
        refused_acc: Any = 0.0
        for _sub in range(n_sub):
            q_buf_loss = buf_u * (T_buf - buf_room)
            h0, h1 = (T_upper, N_upper)[f0_has], (T_lower, N_lower)[f1_has]
            thermal_power = pump_heat_i + ext if ext else pump_heat_i
            ex = direct_two_zone_excess(limits, pump_heat_i, [h0, h1], dt, house) if peak_i > sure * (ceil_c - max(h0.max(), h1.max())) else None
            q0, q1 = s0 * thermal_power, s1 * thermal_power
            if ex is not None:
                e0, e1 = ex[0], ex[1]
                q0, q1, over = q0 - e0, q1 - e1, e0 + e1
                thermal_power, refused_acc = thermal_power - over, refused_acc + over
            dT_buf = (thermal_power - q0 - q1 - q_buf_loss) / C_buf
            dT_upper, dT_lower, dN_upper, dN_lower = model._two_zone_rates(floors, (T_upper, T_lower), (N_upper, N_lower), out_i, [q0, q1], (u_first, u_second), sol_i, hour_i, room_i, None)
            T_upper, T_lower = T_upper + dT_upper * dt, T_lower + dT_lower * dt
            N_upper, N_lower = (T_upper, N_upper + dN_upper * dt)[f0_has], (T_lower, N_lower + dN_lower * dt)[f1_has]
            T_slab = (T_slab, N_upper, N_lower)[slab_idx]
            T_buf = T_buf + dT_buf * dt
        if upper_slab is not None:
            upper_slab[:, i + 1] = N_upper
        slab[:, i + 1], upper[:, i + 1], lower[:, i + 1] = T_slab, T_upper, T_lower
        buf[:, i + 1], refused[:, i] = T_buf, refused_acc / n_sub
    room[:, 1:] = p.upper_floor_area_ratio * upper[:, 1:] + (1.0 - p.upper_floor_area_ratio) * lower[:, 1:]


def batch_direct(
    model: ThermalModel, house: House,
    arrs: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray | None, tuple[float, float]],
    heat: np.ndarray, peak: list[float],
    weather_vecs: tuple[Any, Any, Any, Any, Any, Any, Any], limits: StepLimits, dt_hours: float,
) -> None:
    """Dispatch unvalved alone batch to single-zone or two-zone direct fast path."""
    if model.params.two_zone_enabled:
        _batch_two_zone_direct(model, house, arrs, heat, peak, weather_vecs, limits, dt_hours)
    else:
        _batch_single_direct(model, house, arrs[:6], heat, peak, weather_vecs, limits, dt_hours)
