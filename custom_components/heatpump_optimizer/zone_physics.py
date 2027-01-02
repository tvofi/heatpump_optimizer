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

Pure: no Home Assistant import, and nothing here reads ``thermal_model`` at run
time, which imports this module.
"""
from __future__ import annotations

import copy
import math
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from contextlib import suppress
from dataclasses import dataclass, fields, replace
from functools import lru_cache
from itertools import islice
from operator import attrgetter
from typing import TYPE_CHECKING, Any, NamedTuple, cast

import numpy as np

from . import mixing_valve
from .const import WOOD_TANK_MAX_TEMP
from .emitters import floor_slabs, buffer_capacity, house_emitters, valve_ua, zone_conductances
from .valve_store import (
    SourceStep, StepLimits, ZoneCircuits, buffer_charged, buffer_loss_kw, buffer_loss_law, coupling_phi, coupling_spread_k,
    direct_excess_kw, direct_limits, nzone_flow_set, shifted_flow_set, nzone_valve_delivery, source_lifts,
    tank_bounded_draw, tank_charge_rate, tanks_coupled, two_tank_active, two_tank_coupling_kw, two_tank_rates, zone_circuits,
)
from .zone_groups import (
    ZoneArrays, house_temperatures, sum_circuits, sum_groups, with_zone_temperatures, zone_arrays, zone_loss, zone_temperatures,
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

#: The pump's heat, kW, at a step, the tank temperatures it charges, and the rows of the batch they are.
class PumpHeat(NamedTuple):
    """The heat the compressor's power makes, kW: ``at(step, rows)`` is the step's as a function of the tank, and ``known``,
    ``[n, B]``, the whole horizon's where no tank is read."""

    at: Callable[[int, Any], Callable[[np.ndarray], np.ndarray]]
    known: np.ndarray | None = None

#: Steps between two looks at which schedules of a batch have parted (``_zone_spans``); until the next look a row that parts is walked
#: from the span's start. 4, 8 and 16 take the same time within the noise. With no look at all a gradient of 32 groups takes half as long again.
_SPAN_STEPS = 8


@dataclass(frozen=True, slots=True)
class StepOperators:
    """The exact step's coefficients over ``n`` horizon steps of one length.

    The ``N`` nodes are the ``K`` groups' air, then the slabs of the groups
    ``slabs`` names. ``phi``, ``[n, N, N]``, is the part of each node's temperature
    every node keeps or takes over by the end of the step. ``gain``, ``[n, N, N]``
    K/kW, is what heat held into a node raises each. Both are ``[into, from]``, no entry
    negative. ``u_eff`` is ``[n, K]`` kW/K, weather-adjusted. ``laws`` is each step's
    ``phi`` beside the ``K`` columns of ``gain`` the emitters heat, ``[N, N + K]``.
    """

    phi: np.ndarray
    gain: np.ndarray
    u_eff: np.ndarray
    slabs: np.ndarray
    laws: tuple[np.ndarray, ...]

    @classmethod
    def of(cls, phi: np.ndarray, gain: np.ndarray, u_eff: np.ndarray, zones: ZoneArrays) -> StepOperators:
        """The operators of ``zones`` from their two parts. A law lies column by column in memory, so that ``step_nodes``
        adds the nodes in their order however many schedules it is given."""
        laws = np.concatenate([phi, gain[:, :, zones.heated]], axis=2)
        return cls(phi, gain, u_eff, np.flatnonzero(zones.is_slab), tuple(np.asfortranarray(law) for law in laws))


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


@lru_cache(maxsize=64)
def _eigh_modes(zones: ZoneArrays, losses: bytes) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The ``dt``-independent eigendecomposition of ``C^-1/2 G C^-1/2`` for ``losses``."""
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
    return u_eff, rate, mode, np.swapaxes(mode, 1, 2), root


@lru_cache(maxsize=16)
def _operators(zones: ZoneArrays, losses: bytes, dt_hours: float) -> StepOperators:
    u_eff, rate, mode, back, root = _eigh_modes(zones, losses)
    decay = np.maximum(rate * dt_hours, np.finfo(np.float64).tiny)  # a house without a loss has a mode at rate 0, whose limit this is
    phi = np.maximum((mode * np.exp(-decay)[:, None, :]) @ back * (root / root[:, None]), 0.0)
    gain = np.maximum((mode * (-np.expm1(-decay) / decay * dt_hours)[:, None, :]) @ back / (root[:, None] * root), 0.0)
    return StepOperators.of(phi, gain, u_eff, zones)


def held_rise(ops: StepOperators, free_kw: np.ndarray, outdoor: Sequence[float]) -> np.ndarray:
    """What the heat no plan moves raises each node by over each step, K ``[n, N, 1]``:
    ``free_kw`` into the air, ``[n, K]`` (sun, occupancy, a room's own source), and the outdoor air."""
    held = free_kw + ops.u_eff * np.asarray(outdoor)[:, None]
    return np.asarray(np.einsum("nkj,nj->nk", ops.gain[:, :, :held.shape[1]], held)[:, :, None])


def step_nodes(law: np.ndarray, driven: np.ndarray, rise: np.ndarray, out: np.ndarray | None = None) -> np.ndarray:
    """The house's nodes, ``[N, B]``, after a step of ``StepOperators.laws``.

    ``driven`` is the nodes before it over the emitters' kW, ``[N + K, B]``, and
    ``rise`` the step of ``held_rise``. ``einsum`` over a law stored column by
    column adds the terms in order for every schedule alike. A matrix product does not: a schedule
    alone would end on another float than as one of a batch.
    """
    after = np.einsum("kj,jb->kb", law, driven, out=out)
    after += rise
    return cast(np.ndarray, after)


def _worst_substep_rate(p: ThermalParameters, zones: ZoneArrays, two_tank: bool) -> float:
    """Maximum explicit-Euler decay rate across tanks and emitter circuits, 1/h."""
    ua, c_buf = valve_ua(p), buffer_capacity(p)
    tanks = ua / c_buf
    if two_tank:
        c_w = p.wood_tank_thermal_mass
        tanks = max(tanks, ua / c_w)
        if tanks_coupled(p):
            flow_kw_k = (coupling_phi(p, c_buf, c_w) * p.max_electrical_power * p.cop_nominal_floored
                         / coupling_spread_k(p.charge_offset_space_k))
            tanks += flow_kw_k * (1.0 / c_buf + 1.0 / c_w)
    # A node the water heats also loses heat by its own exact step, so the draw may take less of it.
    drawn, beside = np.array(zone_conductances(p)), np.array(p.zone_heat_losses) + zones.conductance.sum(axis=1)
    own = np.where(zones.is_slab, zones.k_slab, beside)
    worst = max(tanks, float(np.where(drawn > 0.0, (drawn + own) / zones.c_node, 0.0).max()))
    if p.nzone_active:
        return worst
    house = house_emitters(p)
    rows = [(ua + out) / mass for (ua, mass), out, slab in zip(house.air, beside, zones.k_slab) if ua > slab]
    return float(max(worst, house.stiffness, *rows))


def nzone_substeps(p: ThermalParameters, zones: ZoneArrays, dt_hours: float, two_tank: bool) -> int:
    """Sub-steps that keep the explicit draw through a valve monotone, 1 without one.

    Each circuit's conductance plus what its node loses to its neighbours, over the mass
    it heats, and all circuits over each tank they draw from, times the sub-step stay within
    ``EULER_MONOTONE_MAX_RATIO``. Joined tanks add the rate at which the pump's flow evens
    them out, at its nominal heat. An air or a slab no water heats adds nothing: its step is exact.
    """
    if not mixing_valve.is_throttling(p.mixing_valve_mode):
        return 1
    return max(1, math.ceil(_worst_substep_rate(p, zones, two_tank) * dt_hours / EULER_MONOTONE_MAX_RATIO))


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
    store_below_refused: np.ndarray | None = None


class _Horizon(NamedTuple):
    """A trajectory's weather as the zone groups take it over ``n`` steps, a
    series not given at its neutral 0. ``ext`` is the free hydronic heat, never
    negative, kW. ``free`` is ``[n, K]``
    kW, ``room`` the part of it from rooms' own sources, ``loss`` ``[n, K]`` kW/K."""

    outdoor: list[float]
    ext: list[float]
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
        free, room,
        zone_loss(model, series(weather.wind_speeds), series(weather.precipitation)))


class _Step(NamedTuple):
    """What one horizon step holds for all of its sub-steps: ``_Horizon``'s ``ext``,
    the valve's curve in degC, and the second source."""

    ext: float
    flow_set: float
    source: SourceStep | None
    bounded: bool = True


class _Flows(NamedTuple):
    """One sub-step's plant: each circuit's kW, ``[K, B]``, the tanks after it, and what it books, kW,
    0.0 for a flow the plant has not. ``short``: one tank could not back the draw. ``asks``: what its bounds are asked with, where they were not."""

    emitter_kw: np.ndarray
    buffer: np.ndarray
    wood: np.ndarray | None
    refused: Any
    wood_refused: Any = 0.0
    source: Any = 0.0
    emitted: Any = 0.0
    wood_draw: Any = 0.0
    wood_loss: Any = 0.0
    short: bool = False
    asks: _Asks | None = None


class _Asks(NamedTuple):
    """What the tanks' bounds are asked with, ``[B]`` kW and K/h: what charges the tank, the pump's part, its loss and its rate, and the joining flux."""

    charge: Any
    pump: Any
    loss: Any
    rate: Any
    joined: Any


def _standing(p: ThermalParameters, dt: float) -> Callable[[Any], Any]:
    """The tank of a house without a valve ``dt`` hours on, as a function of the tank: nothing charges it or draws from it, so it only cools."""
    loss, capacity = buffer_loss_law(p), buffer_capacity(p)
    return lambda tank: tank - loss(tank) / capacity * dt


def _unvalved_flows(
    p: ThermalParameters, shares: np.ndarray, masses: np.ndarray, limits: StepLimits | None, node: np.ndarray,
    buffer: np.ndarray, wood: np.ndarray | None, pump_kw: np.ndarray, step: _Step, dt: float,
) -> _Flows:
    """The plant without a valve: the pump's heat and the free hydronic heat
    reach the circuits by their shares, less what a circuit cannot pass at the hottest flow, and the tank
    only stands and cools. ``limits`` is ``None`` for a metered step, whose heat did arrive."""
    total_heat = pump_kw + step.ext
    q, stood, parts = shares[:, None] * total_heat, _standing(p, dt)(buffer), shares.tolist()
    if not sum(parts):
        return _Flows(q, stood, wood, total_heat)
    if limits is None:
        return _Flows(q, stood, wood, 0.0)
    ua, ceiling = limits.ua, limits.ceiling_c
    if np.maximum.reduce(pump_kw) > limits.sure * (ceiling - np.maximum.reduce(node, axis=None)):
        over = np.stack([
            direct_excess_kw(share * pump_kw, node[k], share * ua, ceiling, mass, dt)
            for k, (share, mass) in enumerate(zip(parts, masses.tolist()))
        ])
        return _Flows(q - over, stood, wood, sum_circuits(over))
    return _Flows(q, stood, wood, 0.0)


def _valved_flows(
    p: ThermalParameters, circuits: ZoneCircuits, rooms: np.ndarray | None, node: np.ndarray,
    buffer: np.ndarray, wood: np.ndarray | None, two_tank: bool, pump_kw: np.ndarray, step: _Step, dt: float,
) -> _Flows:
    """The plant behind a valve: the pump charges the tank, the circuits draw from
    it at the curve, and heat a full tank cannot take is refused. A wood tank that
    is its own store takes the free heat, and the coupling flux where the two are joined.
    With ``step.bounded`` false the tanks' bounds are left out, and :func:`_bound_at` asks them of many sub-steps at once."""
    c_buf, c_w = circuits.c_buf, circuits.c_wood
    modelled = wood if two_tank else None
    charge, loss = pump_kw if two_tank or not step.ext else pump_kw + step.ext, buffer_loss_kw(p, buffer)
    flow_set = shifted_flow_set(step.flow_set, p, list(node if rooms is None else rooms)) if p.valve_curve_shift_k != 0.0 else step.flow_set
    got = nzone_valve_delivery(
        p, circuits, node, (buffer, modelled), flow_set, (charge, loss, step.ext), dt, step.source, step.bounded)
    drawn = sum_circuits(got.stores) if got.drawn is None else got.drawn
    wood_refused: Any = 0.0
    joined = None
    if modelled is None:
        rate = (charge - drawn - loss) / c_buf
    else:
        joined = two_tank_coupling_kw(p, pump_kw, buffer, modelled, (c_buf, c_w), dt)
        rate, wood_rate = two_tank_rates(
            charge, (drawn, 0.0), loss, got.wood_draw, step.ext, got.wood_loss, c_buf, c_w, joined)
        held = np.minimum(wood_rate, np.maximum(0.0, WOOD_TANK_MAX_TEMP - modelled) / max(dt, 1e-6)) if step.bounded else wood_rate
        wood = modelled + held * dt
        if step.bounded:
            wood_refused = (wood_rate - held) * c_w
    if not step.bounded:
        return _Flows(got.stores, buffer + rate * dt, wood, 0.0, 0.0, 0.0, drawn, got.wood_draw, got.wood_loss,
                      asks=_Asks(charge, pump_kw, loss, rate, joined))
    rate, refused = tank_charge_rate(p, rate, pump_kw, buffer, c_buf, dt, joined)
    if got.source is None:
        return _Flows(got.stores, buffer + rate * dt, wood, refused, wood_refused, 0.0, drawn, got.wood_draw, got.wood_loss, got.short and not two_tank)
    source = sum_circuits(got.source)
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


class _Span(NamedTuple):
    """Steps ``first`` to ``last`` of a batch, walked once per distinct start of a schedule: ``rows`` are the schedules walked,
    ``came`` the place of each among the span before's, and ``of`` each schedule's place among ``rows``."""

    first: int
    last: int
    rows: np.ndarray
    came: np.ndarray
    of: np.ndarray


def parted(plans: np.ndarray) -> np.ndarray:
    """The first step at which each schedule of ``plans``, ``[B, n]``, differs from the one before it, ``n`` where none does; 0 for the first."""
    if plans.shape[0] == 0:
        return np.empty(0, dtype=np.intp)
    if plans.shape[1] == 0:
        return np.zeros(plans.shape[0], dtype=np.intp)
    differs = plans[1:] != plans[:-1]
    return np.concatenate([[0], np.where(differs.any(axis=1), differs.argmax(axis=1), differs.shape[1])])


def _zone_spans(apart: np.ndarray, n: int) -> list[_Span]:
    """The horizon in spans. A gradient's schedules each move one step of the same plan, so half of what they do is a walk
    another row has made. Rows that have not parted are at the same floats, whatever their order in the batch."""
    ends = np.append(np.arange(_SPAN_STEPS, n, _SPAN_STEPS), n)
    walked = np.count_nonzero(apart < ends[:, None], axis=1)
    spans, first, before = [], 0, np.zeros(len(apart), dtype=np.intp)
    for last in ends[np.append(walked[1:] != walked[:-1], True)].tolist():
        new = apart < last
        rows, of = np.flatnonzero(new), np.cumsum(new) - 1
        spans.append(_Span(first, last, rows, before[rows], of))
        first, before = last, of
    return spans


def _horizon_spans(apart: np.ndarray | None, rows: int, n: int) -> list[_Span]:
    """The horizon's spans; empty when there are no schedules or no steps."""
    if rows == 0 or n == 0:
        return []
    if apart is not None:
        return _zone_spans(apart, n)
    together = np.arange(rows)
    return [_Span(0, n, together, np.zeros(rows, dtype=np.intp), together)]


_SpanState = tuple[np.ndarray, np.ndarray, np.ndarray | None]  # the nodes, [N, b], the tank and the wood tank
_SpanTracks = tuple[np.ndarray, np.ndarray | None, np.ndarray | None]  # the same after each step
_SpanRecord = tuple[slice, np.ndarray, np.ndarray | None, np.ndarray | None, dict[int, np.ndarray], np.ndarray]


class _SpanPlan(NamedTuple):
    """Horizon-invariant rollout context passed into :func:`_run_span`."""

    p: ThermalParameters
    circuits: ZoneCircuits
    throttled: bool
    sky: _Horizon
    ext_arr: np.ndarray | None
    laws: tuple[np.ndarray, ...]
    rise: np.ndarray
    curve: Sequence[float]
    lift: Any
    limits: StepLimits | None
    store_below_kw: np.ndarray | None
    two_tank: bool
    n_sub: int
    dt: float
    pump_heat: PumpHeat
    n_air: int
    n_nodes: int
    places: np.ndarray
    fed: Any
    track_flows: Sequence[int]
    reach: _Reach


def _direct_span(
    span: _Span, now: np.ndarray, stores: tuple[np.ndarray, np.ndarray | None], plan: _SpanPlan, books: dict[int, np.ndarray],
) -> np.ndarray:
    """Nodes ``[steps, N, b]`` without a valve; ``books[0]`` takes refused heat."""
    shares, masses = cast(np.ndarray, plan.circuits.share), cast(np.ndarray, plan.circuits.masses)
    n_nodes, steps, limits = len(now), range(span.first, span.last), plan.limits
    known = plan.pump_heat.known
    pump_kw = (
        known[span.first:span.last, span.rows] if known is not None
        else np.array([plan.pump_heat.at(i, span.rows)(stores[0]) for i in steps]))
    total = pump_kw if plan.ext_arr is None else pump_kw + plan.ext_arr[span.first:span.last, None]
    walk = np.empty((len(steps) + 1, n_nodes + len(plan.places), len(span.rows)))
    walk[0, :n_nodes] = now
    walk[:-1, n_nodes:] = shares[:, None] * total[:, None, :]
    if not sum(shares.tolist()):
        limits, books[0] = None, total
    peaks = None if limits is None else np.maximum.reduce(pump_kw, axis=1).tolist()
    if peaks is not None and max(peaks) <= 0.0:
        peaks = None
    laws, rise = plan.laws, plan.rise
    for at, (i, driven) in enumerate(zip(steps, walk)):
        if limits is not None and peaks is not None and peaks[at] > 0.0 and peaks[at] > limits.sure * (limits.ceiling_c - np.maximum.reduce(driven[:n_nodes], axis=None)):
            flows = _unvalved_flows(plan.p, shares, masses, limits, driven[plan.places], *stores, pump_kw[at], _Step(plan.sky.ext[i], math.inf, None), plan.dt)
            driven[n_nodes:], books[0][at] = flows.emitter_kw, flows.refused
        dst = walk[at + 1, :n_nodes]
        np.einsum("kj,jb->kb", laws[i], driven, out=dst)
        dst += rise[i]
    return walk[1:, :n_nodes]


#: Sub-steps a free walk keeps before it asks: what it holds grows with them, and 72 is a 35 l tank's span.
_KEPT_SUB_STEPS = 72
#: The most steps that ask at once before the next free walk.
_LONGEST_WAIT = 64


class _Reach:
    """How far the walk goes before it asks. A bound that binds makes the steps after it ask at once, twice as many each time
    a free walk met one again. A free walk that met none goes on to the span's end."""

    def __init__(self) -> None:
        self.asked, self.wait, self.free = 0, 1, _SPAN_STEPS

    def steps(self, n_sub: int) -> int:
        """Steps to walk free, of ``n_sub`` sub-steps each."""
        return max(1, min(self.free, _KEPT_SUB_STEPS // n_sub))

    def went_free(self, met: bool) -> None:
        """A free walk ended: it ``met`` a bound, or none."""
        if met:
            self.asked, self.wait, self.free = self.wait, min(2 * self.wait, _LONGEST_WAIT), 2
        else:
            self.wait, self.free = 1, 2 * self.free

    def asked_one(self, bound: bool) -> None:
        """A step asked at once is over; while its bounds bind, the next one asks too."""
        self.asked = max(self.asked - 1, int(bound))


def _bound_at(plan: _SpanPlan, begun: list[_SpanState], flows: list[_Flows]) -> int | None:
    """The first sub-step walked free in which a bound of a tank binds: the laws of :func:`_valved_flows`, asked of all at once.
    ``begun`` is the nodes and tanks at each sub-step's start, and after the last."""
    p, c, dt = plan.p, plan.circuits, plan.dt
    asks = [cast(_Asks, f.asks) for f in flows]
    charge, pump, loss, rate, drawn = np.array([(*a[:4], f.emitted) for a, f in zip(asks, flows)]).transpose(1, 0, 2)
    tanks = np.array([s[1] for s in begun[:-1]])
    joined = None if asks[0].joined is None else np.array([a.joined for a in asks])
    bound = tank_charge_rate(p, rate, pump, tanks, c.c_buf, dt, joined)[1] > 0.0
    if plan.two_tank:  # what the tanks can give was asked on the way, with the wood tank's share
        bound |= np.array([s[2] for s in begun[1:]]) >= WOOD_TANK_MAX_TEMP
    else:
        coldest = np.minimum.reduce(np.array([s[0] for s in begun[:-1]])[:, plan.fed], axis=1)
        bound |= tank_bounded_draw(drawn, charge, loss, c.c_buf, tanks, coldest, dt) < drawn
    hit = bound.any(axis=1)
    return int(hit.argmax()) if hit.any() else None


def _stored(plan: _SpanPlan, span: _Span, at: int, tank: np.ndarray, books: dict[int, np.ndarray]) -> np.ndarray:
    """The tank after the span's step ``at``, with the heat the hot water's charge leaves in it."""
    if plan.store_below_kw is None:
        return tank
    i = span.first + at
    below = plan.store_below_kw[span.rows, i] if plan.store_below_kw.ndim == 2 else float(plan.store_below_kw[i])
    tank, books[6][at] = buffer_charged(plan.p, tank, below, plan.dt * plan.n_sub)
    return tank


def _standing_span(span: _Span, state: _SpanState, plan: _SpanPlan, books: dict[int, np.ndarray]) -> tuple[_SpanState, _SpanTracks]:
    """A span without a valve: the nodes walk at once, and the tank only stands, cools and takes the hot water's heat."""
    now, buffer, wood = state
    after = _direct_span(span, now, (buffer, wood), plan, books if 0 in plan.track_flows else books.copy())
    if plan.store_below_kw is None:
        return (after[-1], buffer, wood), (after, None, None)
    stood, cooled = np.empty((len(after), len(buffer))), _standing(plan.p, plan.dt)
    for at in range(len(after)):
        stood[at] = buffer = _stored(plan, span, at, cooled(buffer), books)
    return (after[-1], buffer, wood), (after, stood, None if wood is None else np.broadcast_to(wood, stood.shape))


def _walked(
    span: _Span, steps: range, state: _SpanState, plan: _SpanPlan, bounded: bool, books: dict[int, np.ndarray],
) -> tuple[list[_SpanState], list[_Flows]]:
    """The span's ``steps`` behind a valve: the nodes and tanks at each sub-step's start and after the last, and each one's flows."""
    now, buffer, wood = state
    n_sub, begun, flows = plan.n_sub, [state], []
    driven = np.empty((len(steps) * n_sub + 1, plan.n_nodes + len(plan.places), len(buffer)))
    driven[0, :plan.n_nodes] = now
    views = zip(driven, driven[:, :plan.n_air], driven[:, plan.n_nodes:], driven[1:, :plan.n_nodes])
    for at in steps:
        i = span.first + at
        step = _Step(plan.sky.ext[i], plan.curve[i], None if plan.lift is None else plan.lift.at(i), bounded)
        heat, law, rise = plan.pump_heat.at(i, span.rows), plan.laws[i], plan.rise[i]
        for driving, airs, emitted, now in islice(views, n_sub):
            got = _valved_flows(plan.p, plan.circuits, airs, driving[plan.fed], buffer, wood, plan.two_tank, heat(buffer), step, plan.dt)
            emitted[...] = got.emitter_kw
            step_nodes(law, driving, rise, out=now)
            buffer, wood = got.buffer, got.wood
            flows.append(got)
            begun.append((now, buffer, wood))
        buffer = _stored(plan, span, at, buffer, books)
        begun[-1] = (now, buffer, wood)
    return begun, flows


def _standing_steps(plan: _SpanPlan, begun: list[_SpanState], flows: list[_Flows], bounded: bool) -> int:
    """How many of the steps walked stand: all of them, or those before the first in which a bound binds that was not asked on the
    way. ``plan.reach`` learns from it how far to go next."""
    reach, all_of = plan.reach, len(flows) // plan.n_sub
    if plan.lift is not None:  # a second source is asked in every sub-step: nothing to learn from one
        return all_of
    if bounded:
        reach.asked_one(any(f.short or (f.refused + f.wood_refused).max() > 0.0 for f in flows))
        return all_of
    met = _bound_at(plan, begun, flows)
    reach.went_free(met is not None)
    return all_of if met is None else met // plan.n_sub


def _valved_span(span: _Span, state: _SpanState, plan: _SpanPlan, books: dict[int, np.ndarray]) -> tuple[_SpanState, _SpanTracks]:
    """A span behind a valve, walked in runs of steps that ask the tanks' bounds in each sub-step or of the whole run at its end."""
    count, n_sub, at = span.last - span.first, plan.n_sub, 0
    after = np.empty((count, *state[0].shape))
    stood = np.empty((count, len(state[1])))
    burnt = None if state[2] is None else np.empty_like(stood)
    while at < count:
        bounded = plan.lift is not None or plan.reach.asked > 0
        begun, flows = _walked(span, range(at, at + 1 if bounded else min(count, at + plan.reach.steps(n_sub))), state, plan, bounded, books)
        kept = _standing_steps(plan, begun, flows, bounded)
        for k in range(kept):
            last = (k + 1) * n_sub
            after[at + k], stood[at + k], wood = begun[last]
            if burnt is not None:
                burnt[at + k] = wood
            for flow in plan.track_flows:
                for got in flows[last - n_sub:last]:
                    if not isinstance(kw := got[3 + flow], float):
                        books[flow][at + k] += kw
        state, at = begun[kept * n_sub], at + kept
    return state, (after, stood, burnt)


def _run_span(span: _Span, state: _SpanState, plan: _SpanPlan) -> tuple[_SpanState, _SpanRecord]:
    """Walk one span of shared-start schedules and return updated state plus the recorded arrays."""
    now, buffer, wood = state[0][:, span.came], state[1][span.came], None if state[2] is None else state[2][span.came]
    books: dict[int, np.ndarray] = defaultdict(lambda: np.zeros((span.last - span.first, len(buffer))))
    ended, tracks = (_valved_span if plan.throttled else _standing_span)(span, (now, buffer, wood), plan, books)
    return ended, (slice(span.first + 1, span.last + 1), *tracks, books, span.of)


def _run_of(places: np.ndarray) -> Any:
    """``places`` as a slice where they stand in a row: a view in place of a copy."""
    lo, hi = int(places[0]), int(places[-1]) + 1
    return slice(lo, hi) if np.array_equal(places, np.arange(lo, hi)) else places


def _scatter_values(src: np.ndarray, of: np.ndarray, dest: np.ndarray, rows: int) -> None:
    transposed = src.T
    if src.shape[1] == rows:
        np.copyto(dest, transposed)
    else:
        np.take(transposed, of, axis=0, out=dest)


def _scatter_span(
    entry: _SpanRecord, airs: np.ndarray, slabs: np.ndarray, buffers: np.ndarray,
    woods: np.ndarray | None, booked: dict[int, np.ndarray],
    slab_indices: list[int], rows: int, n: int, full_tracks: bool,
) -> None:
    t_slice, after, stood, burnt_span, books, of = entry
    n_air = airs.shape[1]
    for k in range(n_air):
        _scatter_values(after[:, k, :], of, airs[:, k, t_slice], rows)
    if full_tracks:
        for j, k in enumerate(slab_indices):
            _scatter_values(after[:, n_air + j, :], of, slabs[:, k, t_slice], rows)
    if stood is not None:
        _scatter_values(stood, of, buffers[:, t_slice], rows)
    if woods is not None and burnt_span is not None:
        _scatter_values(burnt_span, of, woods[:, t_slice], rows)
    step_slice = slice(t_slice.start - 1, t_slice.stop - 1)
    for flow, book in books.items():
        if flow not in booked:
            booked[flow] = np.zeros((rows, n))
        _scatter_values(book, of, booked[flow][:, step_slice], rows)


def _scatter_end_slabs(
    last: _SpanRecord | None, slabs: np.ndarray, n_air: int, slab_indices: list[int], rows: int,
) -> None:
    if last is None:
        return
    _, last_after, _, _, _, last_of = last
    for j, k in enumerate(slab_indices):
        end_slab = last_after[-1, n_air + j]
        if len(end_slab) == rows:
            slabs[:, k, 0] = end_slab
        else:
            np.take(end_slab, last_of, axis=0, out=slabs[:, k, 0])


def _assemble_nzone_run(
    walked: Iterable[_SpanRecord], air: np.ndarray, slab: np.ndarray, start: ThermalState,
    shape: tuple[int, int], slab_indices: list[int], n_sub: int, full_tracks: bool,
    stood_1d: np.ndarray | None = None,
) -> NZoneRun:
    """The run of the spans ``walked``. Each is written out before the next is walked, so that a batch holds one span beside its tracks."""
    rows, n = shape
    airs = np.empty((rows, len(air), n + 1))
    airs[:, :, 0] = air
    slabs = np.empty((rows, len(slab), n + 1 if full_tracks else 1))
    slabs[:] = slab[:, None]
    if stood_1d is not None:
        buffers = np.broadcast_to(stood_1d, (rows, n + 1))
    else:
        buffers = np.empty((rows, n + 1))
        buffers[:, 0] = start.buffer_tank_temperature
    woods: np.ndarray | None = None
    if start.wood_tank_temperature is not None:
        woods = np.empty((rows, n + 1))
        woods[:] = float(start.wood_tank_temperature)
    booked: dict[int, np.ndarray] = {}
    last = None
    for last in walked:
        _scatter_span(last, airs, slabs, buffers, woods, booked, slab_indices, rows, n, full_tracks)
    if not full_tracks:
        _scatter_end_slabs(last, slabs, len(air), slab_indices, rows)
    below_refused = booked.pop(6, None)
    if n_sub != 1:
        for book in booked.values():
            book /= n_sub
    zero = np.broadcast_to(0.0, (rows, n))  # a flow the plant has not
    return NZoneRun(
        airs, slabs, buffers, woods,
        booked.get(0, zero), booked.get(1, zero), booked.get(2, zero),
        booked.get(3, zero), booked.get(4, zero), booked.get(5, zero), below_refused)


def simulate_nzone(
    model: ThermalModel, start: ThermalState, pump_heat: PumpHeat, weather: WeatherSeries,
    shape: tuple[int, int], dt_hours: float, *,
    valve_targets: Sequence[float | None] | np.ndarray | None = None,
    limits: StepLimits | None = None, apart: np.ndarray | None = None,
    full_tracks: bool = True,
) -> NZoneRun:
    """``shape``'s ``(B, n)`` trajectories of the zone groups from ``start``.

    ``pump_heat`` is the heat the compressor's power makes, which this never
    reads as power. ``valve_targets`` replaces the valve's configured target
    where a step names one. ``limits`` is ``valve_store.direct_limits``, ``None``
    for a metered step. ``emitter_factor`` scales the circuits' draw behind a
    valve (``valve_store.metered_step``). ``apart`` is :func:`parted` of what ``pump_heat`` reads, for a batch whose
    schedules share their starts. ``full_tracks=False`` keeps only the final step of
    ``slab`` (``[B, K, 1]``) and skips unused flow books."""
    p = model.params
    plant = _prepared_plant(model, model._emitter_factor)
    zones = plant.zones
    rows, n = shape
    throttled = plant.throttled
    two_tank = two_tank_active(p, start)
    n_sub = nzone_substeps(p, zones, dt_hours, two_tank)
    dt = dt_hours / n_sub
    sky, ext_arr, ops, laws, rise = plant.horizon_ops(model, weather, n, dt)

    lift = weather.second_source if source_lifts(p, throttled, two_tank) else None
    curve = nzone_flow_set(p, sky.loss, sky.outdoor, valve_targets, sky.room) if throttled else [math.inf] * n
    circuits = plant.circuits
    places = plant.places
    track_flows: Sequence[int] = range(6) if full_tracks else ((2,) if lift is not None else ())

    stood_1d: np.ndarray | None = None
    if not throttled and weather.store_below_kw is None:
        b_cur = float(start.buffer_tank_temperature)
        if p.buffer_tank_heat_loss_coefficient == 0.0:
            stood_1d = np.full(n + 1, b_cur)
        else:
            stood_1d, cooled = np.empty(n + 1), _standing(p, dt)
            stood_1d[0] = b_cur
            for i in range(n):
                stood_1d[i + 1] = b_cur = cooled(b_cur)

    air, slab = zone_temperatures(p, start)
    opened = np.concatenate([air, slab[ops.slabs]])
    state: _SpanState = (
        opened[:, None], np.array([float(start.buffer_tank_temperature)]),
        None if start.wood_tank_temperature is None else np.array([float(start.wood_tank_temperature)]))
    span_plan = _SpanPlan(
        p, circuits, throttled, sky, ext_arr, laws, rise, curve, lift, limits,
        weather.store_below_kw, two_tank, n_sub, dt, pump_heat, len(air), len(opened), places, _run_of(places), track_flows, _Reach())

    def walked(state: _SpanState) -> Iterator[_SpanRecord]:
        for span in _horizon_spans(apart, rows, n):
            state, record = _run_span(span, state, span_plan)
            yield record

    return _assemble_nzone_run(walked(state), air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks, stood_1d)


def dhw_clock_hours(n_steps: int, dt_hours: float, step_hours: np.ndarray | None) -> np.ndarray:
    """Per-step clock hour in ``[0, 24)``, derived from ``step_hours`` when supplied."""
    clock = np.arange(n_steps) * dt_hours if step_hours is None else step_hours
    return np.asarray(clock, dtype=float) % 24.0


def end_state(start: ThermalState, run: Mapping[str, Any], weather: WeatherSeries) -> ThermalState:
    """The house at the end of a batch's first schedule (``simulate_trajectory_batch``) that opened at ``start``."""
    last = {name: float(run[name][0, -1]) for name in ("room", "slab", "upper", "lower", "buffer")}
    sun, at = weather.solar_radiation, run["room"].shape[1] - 2
    has_zones = "zone_air" in run
    upper_slab = run.get("upper_slab")
    return replace(
        start, room_temperature=last["room"], slab_temperature=last["slab"], upper_floor_temperature=last["upper"],
        lower_floor_temperature=last["lower"], buffer_tank_temperature=last["buffer"],
        upper_slab_temperature=start.upper_slab_temperature if upper_slab is None else float(upper_slab[0, -1]),
        outdoor_temperature=float(weather.outdoor_temps[at]), solar_radiation=0.0 if sun is None else float(sun[at]),
        wood_tank_temperature=start.wood_tank_temperature if run["wood"] is None else float(run["wood"][0, -1]),
        zone_temperatures=tuple(run["zone_air"][0, :, -1].tolist()) if has_zones else start.zone_temperatures,
        zone_slab_temperatures=tuple(run["zone_slab"][0, :, -1].tolist()) if has_zones else start.zone_slab_temperatures)


class DhwWalk(NamedTuple):
    """Timing, draws, valve targets and trail for :func:`uncoupled_dhw_tracks`."""

    hours: np.ndarray
    dt_hours: float
    draw_rates: np.ndarray
    valve_targets: np.ndarray | None
    trail: WalkTrail | None


def uncoupled_dhw_tracks(
    model: ThermalModel, start: ThermalState, plans: tuple[np.ndarray, np.ndarray], weather: WeatherSeries,
    walk: DhwWalk, coupling: tuple[Any, bool], charge_kw: Callable[..., float],
) -> tuple[Any, ...] | None:
    """Tracks of a house whose DHW tank neither feeds the rooms nor draws on the wood tank, or ``None`` if coupled.

    Its two sides share the compressor's level alone, which the plans state, so the rooms' side runs as one batch row
    and the hot-water tank walks beside it. ``walk.trail`` keeps only the end state.
    """
    store, coil = coupling
    if store is not None or coil:
        return None
    space, dhw = (np.asarray(plan, dtype=float) for plan in plans)
    run = model.simulate_trajectory_batch(
        start, space[None], replace(weather, dhw_power_kw=dhw), dt_hours=walk.dt_hours,
        valve_targets=walk.valve_targets, step_hours=walk.hours)
    temps = np.zeros(len(space) + 1)
    temps[0] = temp = start.dhw_temperature
    humidity = weather.humidity
    for i, (dw_i, level) in enumerate(zip(dhw.tolist(), (dhw if weather.dhw_alone else space + dhw).tolist())):
        hum_i = None if humidity is None else float(humidity[i])
        temps[i + 1] = temp = model.simulate_dhw_step(
            dhw_temp=temp, hour_of_day=float(walk.hours[i]), dt_hours=walk.dt_hours, draw_power=float(walk.draw_rates[i]),
            dhw_power_thermal=charge_kw(model, temp, dw_i, weather.outdoor_temps[i], hum_i, level))
    if walk.trail is not None:
        walk.trail.states = [replace(end_state(start, run, weather), dhw_temperature=temp)]
    room, slab, upper, lower, buffer, _, wood, source, upper_slab = first_row(run)
    return room, slab, upper, lower, temps, buffer, wood, source, upper_slab


class StepInput(NamedTuple):
    """Scalar inputs for one prepared single step."""

    electrical_power: float
    outdoor: float
    wind: float
    rain: float
    sun: float
    humidity: float | None
    ext_kw: float
    source: SourceStep | None
    room_heat_kw: tuple[float, ...] | None
    level_kw: float | None
    measured_kw: float | None
    valve_target: float | None
    hour_of_day: float | None


_SCALARS = frozenset((float, int, bool, str, type(None)))  # most fields: known to be fixed without asking for a hash


def _editable(value: Any) -> bool:
    """Whether ``value`` can change without being replaced."""
    with suppress(TypeError):
        hash(value)
        return False
    return True


def _own_copy(p: ThermalParameters) -> tuple[ThermalParameters, attrgetter[Any]]:
    """A copy of ``p`` that no edit of ``p`` reaches, and what reads the fields to compare at each step.

    Judged by value, so that a field added later is covered: what can be edited in place is copied, the rest is shared. A cache, ``_...``, is never read."""
    held = p.__dict__.copy()  # in one go: another thread's write cannot resize it under the scan
    inside = {n: copy.deepcopy(v) for n, v in held.items() if type(v) not in _SCALARS and _editable(v)}
    own = object.__new__(type(p))
    own.__dict__.update(held, **inside)
    return own, attrgetter(*(f.name for f in fields(own) if f.compare))


class _PreparedPlant:
    """Per-model prepared zone geometry, circuits, and ``dt``-independent eigendecomposition."""

    __slots__ = (
        "params", "emitter_factor", "zones", "circuits", "places", "places_t", "slabs", "slabs_t",
        "throttled", "k", "n_nodes", "u0", "u0_t", "u0_bytes", "eigh0",
        "ratio_ratio", "root_prod", "area_share_t", "solar_share_t", "share_t", "share_sum",
        "masses_t", "two_floors_slabs", "worst_1t", "worst_2t", "ops_cache",
        "limits_cache", "horizon_cache", "nzone_active", "two_floors", "watch", "seen",
    )

    def __init__(self, model: ThermalModel, emitter_factor: float) -> None:
        p = model.params
        (self.params, self.watch), self.emitter_factor = _own_copy(p), emitter_factor
        self.seen = self.watch(self.params)
        zones = zone_arrays(p.zones)
        self.zones, self.circuits = zones, zone_circuits(p, emitter_factor)
        self.places = zones.heated if self.circuits.places is None else self.circuits.places
        self.places_t = tuple(int(i) for i in self.places.tolist())
        self.slabs = np.flatnonzero(zones.is_slab)
        self.slabs_t = tuple(int(i) for i in self.slabs.tolist())
        self.throttled = mixing_valve.is_throttling(p.mixing_valve_mode)
        self.k, self.n_nodes = len(zones.c_air), len(zones.c_air) + len(self.slabs)
        self.u0 = zone_loss(model, [0.0], [0.0])
        self.u0_t, self.u0_bytes = tuple(float(v) for v in self.u0[0].tolist()), self.u0.tobytes()
        _, rate0, mode0, back0, root0 = _eigh_modes(zones, self.u0_bytes)
        self.eigh0 = (rate0[0], mode0[0], back0[0])
        self.ratio_ratio = root0 / root0[:, None]
        self.root_prod = root0[:, None] * root0
        self.area_share_t = tuple(float(v) for v in zones.area_share.tolist())
        self.solar_share_t = tuple(float(v) for v in zones.solar_share.tolist())
        self.share_t = () if self.circuits.share is None else tuple(float(v) for v in self.circuits.share.tolist())
        self.share_sum = sum(self.share_t)
        self.masses_t = () if self.circuits.masses is None else tuple(float(v) for v in self.circuits.masses.tolist())
        self.two_floors_slabs = floor_slabs(p) if p.two_floors else (None, None)
        self.nzone_active, self.two_floors = p.nzone_active, p.two_floors
        self.worst_1t: float | None = None
        self.worst_2t: float | None = None
        self.ops_cache: dict[tuple[bytes, float], tuple[np.ndarray, np.ndarray]] = {}
        self.limits_cache: dict[float, StepLimits] = {}
        self.horizon_cache: dict[tuple[Any, ...], tuple[_Horizon, np.ndarray | None, StepOperators, tuple[np.ndarray, ...], np.ndarray]] = {}

    def horizon_ops(
        self, model: ThermalModel, weather: WeatherSeries, n: int, dt: float,
    ) -> tuple[_Horizon, np.ndarray | None, StepOperators, tuple[np.ndarray, ...], np.ndarray]:
        def sig(v: Any) -> Any:
            return None if v is None else ((v.shape, v.tobytes()) if isinstance(v, np.ndarray) else tuple(v) if isinstance(v, (list, tuple)) else np.asarray(v, dtype=np.float64).tobytes())
        key = (n, dt, *map(sig, (
            weather.outdoor_temps, weather.solar_radiation, weather.wind_speeds, weather.precipitation,
            weather.external_heat_kw, weather.room_heat_kw, weather.step_hours)))
        if (hit := self.horizon_cache.get(key)) is not None:
            return hit
        sky = _horizon(model, self.zones, weather, n, weather.step_hours)
        ext_arr = np.asarray(sky.ext, dtype=float)
        ops = build_step_operators(self.zones, sky.loss, dt)
        laws = ops.laws if np.array_equal(self.places, self.zones.heated) else tuple(
            np.asfortranarray(law) for law in np.concatenate([ops.phi, ops.gain[:, :, self.places]], axis=2))
        res = (sky, ext_arr if ext_arr.any() else None, ops, laws, held_rise(ops, sky.free, sky.outdoor))
        if len(self.horizon_cache) >= 16:
            self.horizon_cache.clear()
        self.horizon_cache[key] = res
        return res

    def n_substeps(self, dt_hours: float, two_tank: bool) -> int:
        if not self.throttled:
            return 1
        worst = self.worst_2t if two_tank else self.worst_1t
        if worst is None:
            worst = _worst_substep_rate(self.params, self.zones, two_tank)
            if two_tank:
                self.worst_2t = worst
            else:
                self.worst_1t = worst
        return max(1, math.ceil(worst * dt_hours / EULER_MONOTONE_MAX_RATIO))

    def step_mats(self, u_bytes: bytes, dt: float) -> tuple[np.ndarray, np.ndarray]:
        key = (u_bytes, dt)
        hit = self.ops_cache.get(key)
        if hit is not None:
            return hit
        if u_bytes == self.u0_bytes:
            rate, mode, back = self.eigh0
        else:
            _, rate_a, mode_a, back_a, _ = _eigh_modes(self.zones, u_bytes)
            rate, mode, back = rate_a[0], mode_a[0], back_a[0]
        decay = np.maximum(rate * dt, np.finfo(np.float64).tiny)
        phi = np.maximum((mode * np.exp(-decay)) @ back * self.ratio_ratio, 0.0)
        gain = np.maximum((mode * (-np.expm1(-decay) / decay * dt)) @ back / self.root_prod, 0.0)
        res = (np.asfortranarray(np.concatenate([phi, gain[:, self.places]], axis=1)), gain[:, :self.k])
        if len(self.ops_cache) >= 32:
            self.ops_cache.clear()
        self.ops_cache[key] = res
        return res

    def direct_limits(self, dt_hours: float) -> StepLimits:
        hit = self.limits_cache.get(dt_hours)
        if hit is None:
            hit = direct_limits(self.params, dt_hours)
            if len(self.limits_cache) >= 16:
                self.limits_cache.clear()
            self.limits_cache[dt_hours] = hit
        return hit


def _prepared_plant(model: ThermalModel, emitter_factor: float) -> _PreparedPlant:
    p = model.params
    cached: _PreparedPlant | None = model._prepared_plant
    if cached is not None and cached.emitter_factor == emitter_factor and cached.watch(p) == cached.seen:
        return cached
    plant = _PreparedPlant(model, emitter_factor)
    model._prepared_plant = plant
    return plant


def _state_tuples(plant: _PreparedPlant, state: ThermalState) -> tuple[tuple[float, ...], tuple[float, ...]]:
    k = plant.k
    if not plant.nzone_active:
        if k <= 1:
            return (float(state.room_temperature),), (float(state.slab_temperature),)
        fl0 = plant.two_floors_slabs[0]
        s0 = float(state.slab_temperature if fl0 is None else (
            state.room_temperature + 1.0 if state.upper_slab_temperature is None else state.upper_slab_temperature))
        return (float(state.upper_floor_temperature), float(state.lower_floor_temperature)), (s0, float(state.slab_temperature))
    zt, zs = state.zone_temperatures, state.zone_slab_temperatures
    air_t = zt if (zt is not None and len(zt) == k) else (float(state.room_temperature),) * k
    slab_t = zs if (zs is not None and len(zs) == k) else (float(state.slab_temperature),) * k
    return air_t, slab_t


def _held_list(plant: _PreparedPlant, step: StepInput, u_t: tuple[float, ...], sun_kw: float, ig: float) -> list[float]:
    k, rm = plant.k, step.room_heat_kw
    if rm is None:
        return [sun_kw * plant.solar_share_t[j] + ig * plant.area_share_t[j] + u_t[j] * step.outdoor for j in range(k)]
    if len(rm) == k:
        return [sun_kw * plant.solar_share_t[j] + ig * plant.area_share_t[j] + float(rm[j]) + u_t[j] * step.outdoor for j in range(k)]
    rm_sum = float(sum(rm))
    return [sun_kw * plant.solar_share_t[j] + (ig + rm_sum) * plant.area_share_t[j] + u_t[j] * step.outdoor for j in range(k)]


def _direct_q_list(
    plant: _PreparedPlant, x_list: list[float], pump_kw: float, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> tuple[list[float], float]:
    """Each circuit's heat, kW, and what the pump's ceiling refused of it. A metered heat was delivered: no ceiling bounds it."""
    total_heat = pump_kw + step.ext_kw
    held_limits = (limits or plant.direct_limits(dt_hours)) if step.measured_kw is None else None
    if not plant.share_sum:
        return [0.0] * len(plant.share_t), total_heat
    q_list = [sh * total_heat for sh in plant.share_t]
    refused = 0.0
    if held_limits is not None and pump_kw > held_limits.sure * (held_limits.ceiling_c - max(x_list[pl] for pl in plant.places_t)):
        for idx_c, (sh, ms, pl) in enumerate(zip(plant.share_t, plant.masses_t, plant.places_t)):
            ov = float(direct_excess_kw(np.array([sh * pump_kw]), np.array([x_list[pl]]), sh * held_limits.ua, held_limits.ceiling_c, ms, dt_hours)[0])
            q_list[idx_c] -= ov
            refused += ov
    return q_list, refused


class _UnvalvedDrive(NamedTuple):
    """What drives one unthrottled step, whatever the number of zones: losses, step law, sun and pump heat."""

    u_t: tuple[float, ...]
    law: np.ndarray
    gain_air: np.ndarray
    sun_kw: float
    pump_kw: float


def _unvalved_drive(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float,
) -> _UnvalvedDrive:
    if step.wind == 0.0 and step.rain == 0.0:
        u_t, u_bytes = plant.u0_t, plant.u0_bytes
    else:
        u_arr = zone_loss(model, [step.wind], [step.rain])
        u_t, u_bytes = tuple(float(v) for v in u_arr[0].tolist()), u_arr.tobytes()
    sun_kw = model.compute_solar_gain(step.sun) if step.sun != 0.0 else 0.0
    pump_kw = model._step_pump_heat(step, float(state.buffer_tank_temperature), False)
    law, gain_air = plant.step_mats(u_bytes, dt_hours)
    return _UnvalvedDrive(u_t, law, gain_air, sun_kw, pump_kw)


def _step_unvalved_1z(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
    drive: _UnvalvedDrive,
) -> ThermalState:
    h0 = drive.sun_kw * plant.solar_share_t[0] + model.internal_gains_at(step.hour_of_day) * plant.area_share_t[0] + drive.u_t[0] * step.outdoor
    if step.room_heat_kw is not None:
        h0 += float(step.room_heat_kw[0]) if len(step.room_heat_kw) == 1 else float(sum(step.room_heat_kw)) * plant.area_share_t[0]
    x0, x1 = float(state.room_temperature), float(state.slab_temperature)
    q_list, refused = _direct_q_list(plant, [x0, x1] if plant.slabs_t else [x0], drive.pump_kw, step, dt_hours, limits)
    driven = [x0, x1, *q_list] if plant.slabs_t else [x0, *q_list]  # every circuit of the zone: radiators may stand beside its floor
    new_x = step_nodes(drive.law, np.array(driven)[:, None], drive.gain_air[:, :1] * h0)[:, 0].tolist()
    a0, s0 = new_x[0], new_x[1] if plant.slabs_t else x1
    model._step_buffer_refused = refused
    out = object.__new__(type(state))  # ``copy.copy`` without its reduce protocol, which costs as much as the step
    out.__dict__.update(state.__dict__)
    out.room_temperature = out.upper_floor_temperature = out.lower_floor_temperature = a0
    out.slab_temperature, out.upper_slab_temperature = s0, None
    out.zone_temperatures = out.zone_slab_temperatures = None
    out.outdoor_temperature, out.solar_radiation = step.outdoor, step.sun
    return out


def _state_after(
    plant: _PreparedPlant, state: ThermalState, slab_t: tuple[float, ...], x: np.ndarray, step: StepInput, **tanks: float | None,
) -> ThermalState:
    """``state`` with the zones at the nodes ``x`` (each air, then each slab there is) and the step's weather."""
    slab = np.array(slab_t, dtype=np.float64)
    slab[plant.slabs] = x[plant.k:]
    return with_zone_temperatures(
        plant.params, state, x[:plant.k], slab, zones=plant.zones,
        outdoor_temperature=step.outdoor, solar_radiation=step.sun, **tanks)


def _step_unvalved_fast(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> ThermalState:
    """One unthrottled step of any number of zones, by the sums of a batch (``step_nodes``): a schedule stepped
    ends on the floats of the same schedule run whole."""
    drive = _unvalved_drive(model, plant, state, step, dt_hours)
    if not plant.nzone_active and plant.k == 1:
        return _step_unvalved_1z(model, plant, state, step, dt_hours, limits, drive)
    held = _held_list(plant, step, drive.u_t, drive.sun_kw, model.internal_gains_at(step.hour_of_day))
    air_t, slab_t = _state_tuples(plant, state)
    x_list = [*air_t, *(slab_t[s] for s in plant.slabs_t)]
    q_list, refused = _direct_q_list(plant, x_list, drive.pump_kw, step, dt_hours, limits)
    rise = np.einsum("kj,j->k", drive.gain_air, np.array(held))
    new_x = step_nodes(drive.law, np.array(x_list + q_list)[:, None], rise[:, None])[:, 0]
    model._step_buffer_refused = refused
    return _state_after(plant, state, slab_t, new_x, step)


def _step_valved_prep(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float,
) -> tuple[np.ndarray, np.ndarray, _Step, int, float, bool]:
    p, zones = model.params, plant.zones
    u_eff = plant.u0 if (step.wind == 0.0 and step.rain == 0.0) else zone_loss(model, [step.wind], [step.rain])
    u_bytes = plant.u0_bytes if u_eff is plant.u0 else u_eff.tobytes()
    two_tank = two_tank_active(p, state)
    n_sub = plant.n_substeps(dt_hours, two_tank)
    dt = dt_hours / n_sub
    law, gain_air = plant.step_mats(u_bytes, dt)
    sun_kw = model.compute_solar_gain(step.sun) if step.sun != 0.0 else 0.0
    free = sun_kw * zones.solar_share + model.internal_gains_at(step.hour_of_day) * zones.area_share
    room_arg: np.ndarray | None = None
    if step.room_heat_kw is not None:
        rm = np.asarray(step.room_heat_kw, dtype=np.float64)
        rm = rm if rm.shape[0] == plant.k else float(rm.sum()) * zones.area_share
        free, room_arg = free + rm, rm[None, :]
    rise = np.einsum("kj,j->k", gain_air, free + u_eff[0] * step.outdoor)
    flow_set = nzone_flow_set(p, u_eff, [step.outdoor], [step.valve_target], room_arg)[0]
    vstep = _Step(step.ext_kw, flow_set, step.source if source_lifts(p, True, two_tank) else None)
    return law, rise, vstep, n_sub, dt, two_tank


def _step_valved_fast(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float,
) -> ThermalState:
    p = model.params
    law, rise, vstep, n_sub, dt, two_tank = _step_valved_prep(model, plant, state, step, dt_hours)
    air_t, slab_t = _state_tuples(plant, state)
    x = np.array([*air_t, *(slab_t[s] for s in plant.slabs_t)], dtype=np.float64)
    driven = np.empty(plant.n_nodes + len(plant.places), dtype=np.float64)
    buffer = np.array([float(state.buffer_tank_temperature)], dtype=np.float64)
    wood = None if state.wood_tank_temperature is None else np.array([float(state.wood_tank_temperature)], dtype=np.float64)
    acc = np.zeros(6, dtype=np.float64)
    for _ in range(n_sub):
        driven[:plant.n_nodes] = x
        pump_arr = np.array([model._step_pump_heat(step, float(buffer[0]), True)], dtype=np.float64)
        flows = _valved_flows(p, plant.circuits, driven[:plant.k][:, None], driven[plant.places][:, None], buffer, wood, two_tank, pump_arr, vstep, dt)
        driven[plant.n_nodes:] = flows.emitter_kw[:, 0]
        x = np.einsum("kj,j->k", law, driven) + rise
        buffer, wood = flows.buffer, flows.wood
        for idx, val in enumerate(flows[3:9]):
            acc[idx] += float(val[0]) if isinstance(val, np.ndarray) else float(val)
    acc /= n_sub
    (model._step_buffer_refused, model._step_wood_refused, model._step_source_kw, emitted_kw,
     model._step_wood_draw_kw, model._step_wood_loss_kw) = (float(v) for v in acc)
    model._step_emitter_kwh += emitted_kw * dt_hours
    return _state_after(plant, state, slab_t, x, step, buffer_tank_temperature=float(buffer[0]),
                        wood_tank_temperature=None if wood is None else float(wood[0]))


def step_implicit_nzone(
    model: ThermalModel, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> ThermalState:
    """One step of the zone groups using a prepared plant, matching :func:`simulate_nzone`'s first step."""
    plant = _prepared_plant(model, model._emitter_factor)
    if not plant.throttled:
        out = _step_unvalved_fast(model, plant, state, step, dt_hours, limits)
        out.buffer_tank_temperature = float(_standing(plant.params, dt_hours)(float(state.buffer_tank_temperature)))
        return out
    return _step_valved_fast(model, plant, state, step, dt_hours)

def house_tracks(p: ThermalParameters, start: ThermalState, run: NZoneRun, sourced: bool) -> dict[str, Any]:
    """``run`` as ``simulate_trajectory_batch`` returns one: the house's own
    tracks, which open at ``start``'s, beside the groups' ``zone_air`` and
    ``zone_slab``. ``source`` is ``None`` where the plant has no second source.
    When ``run.slab`` holds only the final step, the house summaries do too."""
    end_only = run.slab.shape[2] == 1 and run.air.shape[2] > 1
    air_view = run.air[:, :, -1:] if end_only else run.air
    room, upper, lower, slab = house_temperatures(
        zone_arrays(p.zones), np.moveaxis(air_view, 1, 2), np.moveaxis(run.slab, 1, 2))
    upper_slab_track: np.ndarray | None = None
    slab_start = start.slab_temperature
    if p.two_floors:
        fl = floor_slabs(p)
        if fl[0] is not None:
            upper_slab_track = np.array(run.slab[:, 0, :])
            slab_track = run.slab[:, 1, :] if fl[1] is not None else run.slab[:, 0, :]
            slab_start = start.slab_temperature if fl[1] is not None else run.slab[0, 0, 0]  # the only slab is the upper one
        else:
            slab_track = run.slab[:, 1, :] if fl[1] is not None else np.full_like(room, start.slab_temperature)
    else:
        slab_track = np.full_like(room, start.slab_temperature) if slab is None else slab
    if end_only:
        opened = {"room": room, "upper": upper, "lower": lower, "slab": slab_track}
    else:
        tracks = {
            "room": (room, start.room_temperature), "upper": (upper, start.upper_floor_temperature),
            "lower": (lower, start.lower_floor_temperature), "slab": (slab_track, slab_start),
        }
        opened = {name: np.array(track) for name, (track, _) in tracks.items()}
        for name, (_, first) in tracks.items():
            opened[name][:, 0] = first
    return {**opened, "buffer": run.buffer, "wood": run.wood, "refused": run.refused,
            "source": run.source if sourced else None, "upper_slab": upper_slab_track, "zone_air": run.air, "zone_slab": run.slab}


def first_row(tracks: Mapping[str, Any]) -> tuple[Any, ...]:
    """A batch's first schedule, in ``simulate_trajectory``'s order; a track the plant has not is ``None``."""
    names = ("room", "slab", "upper", "lower", "buffer", "refused", "wood", "source", "upper_slab")
    return tuple(None if tracks[name] is None else tracks[name][0] for name in names)

