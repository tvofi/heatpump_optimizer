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
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from typing import TYPE_CHECKING, Any, NamedTuple, cast

import numpy as np

from . import mixing_valve
from .const import WOOD_TANK_MAX_TEMP
from .emitters import floor_slabs, buffer_capacity, house_emitters, valve_ua, zone_conductances
from .valve_store import (
    SourceStep, StepLimits, ZoneCircuits, buffer_charged, buffer_loss_kw, coupling_phi, coupling_spread_k,
    direct_excess_kw, direct_limits, nzone_flow_set, shifted_flow_set, nzone_valve_delivery, source_lifts,
    tank_charge_rate, tanks_coupled, two_tank_active, two_tank_coupling_kw, two_tank_rates, zone_circuits,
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
PumpHeat = Callable[[int, np.ndarray, Any], np.ndarray]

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


def step_nodes(law: np.ndarray, driven: np.ndarray, rise: np.ndarray) -> np.ndarray:
    """The house's nodes, ``[N, B]``, after a step of ``StepOperators.laws``.

    ``driven`` is the nodes before it over the emitters' kW, ``[N + K, B]``, and
    ``rise`` the step of ``held_rise``. ``einsum`` over a law stored column by
    column adds the terms in order for every schedule alike. A matrix product does not: a schedule
    alone would end on another float than as one of a batch.
    """
    return np.asarray(np.einsum("kj,jb->kb", law, driven) + rise)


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
    worst = max(tanks, float((np.array(zone_conductances(p)) / zones.c_node).max()))
    return worst if p.nzone_active else max(worst, house_emitters(p).stiffness)


def nzone_substeps(p: ThermalParameters, zones: ZoneArrays, dt_hours: float, two_tank: bool) -> int:
    """Sub-steps that keep the explicit draw through a valve monotone, 1 without one.

    Each circuit's conductance over the mass it heats, and all of them over each
    tank they draw from, times the sub-step stay within ``EULER_MONOTONE_MAX_RATIO``. Joined
    tanks add the rate at which the pump's flow evens them out, at its nominal
    heat. The air and the slabs add nothing: their step is exact.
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


class _Flows(NamedTuple):
    """One sub-step's plant: each circuit's kW, ``[K, B]``, the tanks after it, and what it books, kW,
    0.0 for a flow the plant has not."""

    emitter_kw: np.ndarray
    buffer: np.ndarray
    wood: np.ndarray | None
    refused: Any
    wood_refused: Any = 0.0
    source: Any = 0.0
    emitted: Any = 0.0
    wood_draw: Any = 0.0
    wood_loss: Any = 0.0


def _stood(p: ThermalParameters, tank: Any, dt: float) -> Any:
    """The tank of a house without a valve after ``dt`` hours: nothing charges it or draws from it, so it only cools."""
    return tank - buffer_loss_kw(p, tank) / buffer_capacity(p) * dt


def _unvalved_flows(
    p: ThermalParameters, shares: np.ndarray, masses: np.ndarray, limits: StepLimits | None, node: np.ndarray,
    buffer: np.ndarray, wood: np.ndarray | None, pump_kw: np.ndarray, step: _Step, dt: float,
) -> _Flows:
    """The plant without a valve: the pump's heat and the free hydronic heat
    reach the circuits by their shares, less what a circuit cannot pass at the hottest flow, and the tank
    only stands and cools. ``limits`` is ``None`` for a metered step, whose heat did arrive."""
    total_heat = pump_kw + step.ext
    q = shares[:, None] * total_heat
    stood = _stood(p, buffer, dt)
    refused: Any = 0.0
    if not float(shares.sum()):
        return _Flows(q, stood, wood, total_heat)
    if limits is None:
        return _Flows(q, stood, wood, refused)
    ua, ceiling = limits.ua, limits.ceiling_c
    if pump_kw.max() > limits.sure * (ceiling - node.max()):
        over = np.stack([
            direct_excess_kw(share * pump_kw, node[k], share * ua, ceiling, mass, dt)
            for k, (share, mass) in enumerate(zip(shares.tolist(), masses.tolist()))
        ])
        q, refused = q - over, sum_circuits(over)
    return _Flows(q, stood, wood, refused)


def _valved_flows(
    p: ThermalParameters, circuits: ZoneCircuits, limits: StepLimits | None, node: np.ndarray,
    buffer: np.ndarray, wood: np.ndarray | None, two_tank: bool, pump_kw: np.ndarray, step: _Step, dt: float,
) -> _Flows:
    """The plant behind a valve: the pump charges the tank, the circuits draw from
    it at the curve, and heat a full tank cannot take is refused. A wood tank that
    is its own store takes the free heat, and the coupling flux where the two are joined."""
    c_buf, c_w = circuits.c_buf, circuits.c_wood
    modelled = wood if two_tank else None
    charge, loss = pump_kw + (0.0 if two_tank else step.ext), buffer_loss_kw(p, buffer)
    flow_set = shifted_flow_set(step.flow_set, p, list(node)) if p.valve_curve_shift_k != 0.0 else step.flow_set
    got = nzone_valve_delivery(
        p, circuits, node, (buffer, modelled), flow_set, (charge, loss, step.ext), dt, step.source)
    drawn = sum_circuits(got.stores)
    wood_refused: Any = 0.0
    joined = None
    if modelled is None:
        rate = (charge - drawn - loss) / c_buf
    else:
        joined = two_tank_coupling_kw(p, pump_kw, buffer, modelled, (c_buf, c_w), dt)
        rate, wood_rate = two_tank_rates(
            charge, (drawn, 0.0), loss, got.wood_draw, step.ext, got.wood_loss, c_buf, c_w, joined)
        held = np.minimum(wood_rate, np.maximum(0.0, WOOD_TANK_MAX_TEMP - modelled) / max(dt, 1e-6))
        wood, wood_refused = modelled + held * dt, (wood_rate - held) * c_w
    rate, refused = tank_charge_rate(p, rate, pump_kw, buffer, c_buf, dt, joined)
    if got.source is None:
        return _Flows(got.stores, buffer + rate * dt, wood, refused, wood_refused, 0.0, drawn, got.wood_draw, got.wood_loss)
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


_SpanRecord = tuple[slice, np.ndarray, np.ndarray, np.ndarray | None, dict[int, np.ndarray], np.ndarray]


class _SpanPlan(NamedTuple):
    """Horizon-invariant rollout context passed into :func:`_run_span`."""

    p: ThermalParameters
    circuits: ZoneCircuits
    throttled: bool
    sky: _Horizon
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
    n_nodes: int
    places: np.ndarray
    track_flows: Sequence[int]


def _run_span(
    span: _Span, state: tuple[np.ndarray, np.ndarray, np.ndarray | None], plan: _SpanPlan,
) -> tuple[tuple[np.ndarray, np.ndarray, np.ndarray | None], _SpanRecord]:
    """Walk one span of shared-start schedules and return updated state plus the recorded arrays."""
    now, buffer, wood = state
    now, buffer, wood = now[:, span.came], buffer[span.came], None if wood is None else wood[span.came]
    steps, driven = span.last - span.first, np.empty((plan.n_nodes + len(plan.places), len(span.rows)))
    after, stood, burnt = np.empty((steps, *now.shape)), np.empty((steps, len(buffer))), np.empty((steps, len(buffer)))
    books: dict[int, np.ndarray] = {}
    shares: Any = plan.circuits.share
    masses: Any = plan.circuits.masses
    for at, i in enumerate(range(span.first, span.last)):
        step = _Step(plan.sky.ext[i], plan.curve[i], None if plan.lift is None else plan.lift.at(i))
        held = plan.limits
        for _ in range(plan.n_sub):
            driven[:plan.n_nodes] = now
            node, pump_kw = driven[plan.places], plan.pump_heat(i, buffer, span.rows)
            flows = _valved_flows(
                plan.p, plan.circuits, held, node, buffer, wood, plan.two_tank, pump_kw, step, plan.dt,
            ) if plan.throttled else _unvalved_flows(plan.p, shares, masses, held, node, buffer, wood, pump_kw, step, plan.dt)
            driven[plan.n_nodes:] = flows.emitter_kw
            now, buffer, wood = step_nodes(plan.laws[i], driven, plan.rise[i]), flows.buffer, flows.wood
            for flow in plan.track_flows:
                kw = flows[3 + flow]
                if not isinstance(kw, float):
                    if flow not in books:
                        books[flow] = np.zeros_like(stood)
                    books[flow][at] += kw
        if plan.store_below_kw is not None:
            below_i = plan.store_below_kw[span.rows, i] if plan.store_below_kw.ndim == 2 else float(plan.store_below_kw[i])
            buffer, below_over = buffer_charged(plan.p, buffer, below_i, plan.dt * plan.n_sub)
            if 6 not in books:
                books[6] = np.zeros_like(stood)
            books[6][at] = below_over
        after[at], stood[at] = now, buffer
        if wood is not None:
            burnt[at] = wood
    return (now, buffer, wood), (slice(span.first + 1, span.last + 1), after, stood, burnt if wood is not None else None, books, span.of)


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
    _scatter_values(stood, of, buffers[:, t_slice], rows)
    if woods is not None and burnt_span is not None:
        _scatter_values(burnt_span, of, woods[:, t_slice], rows)
    step_slice = slice(t_slice.start - 1, t_slice.stop - 1)
    for flow, book in books.items():
        if flow not in booked:
            booked[flow] = np.zeros((rows, n))
        _scatter_values(book, of, booked[flow][:, step_slice], rows)


def _scatter_end_slabs(
    recorded: list[_SpanRecord], slabs: np.ndarray, n_air: int, slab_indices: list[int], rows: int,
) -> None:
    if not recorded:
        return
    _, last_after, _, _, _, last_of = recorded[-1]
    for j, k in enumerate(slab_indices):
        end_slab = last_after[-1, n_air + j]
        if len(end_slab) == rows:
            slabs[:, k, 0] = end_slab
        else:
            np.take(end_slab, last_of, axis=0, out=slabs[:, k, 0])


def _assemble_nzone_run(
    recorded: list[_SpanRecord], air: np.ndarray, slab: np.ndarray, start: ThermalState,
    shape: tuple[int, int], slab_indices: list[int], n_sub: int, full_tracks: bool,
) -> NZoneRun:
    rows, n = shape
    airs = np.empty((rows, len(air), n + 1))
    airs[:, :, 0] = air
    slabs = np.empty((rows, len(slab), n + 1 if full_tracks else 1))
    slabs[:] = slab[:, None]
    buffers = np.empty((rows, n + 1))
    buffers[:, 0] = start.buffer_tank_temperature
    woods: np.ndarray | None = None
    if start.wood_tank_temperature is not None:
        woods = np.empty((rows, n + 1))
        woods[:, 0] = float(start.wood_tank_temperature)
    booked: dict[int, np.ndarray] = {}
    for entry in recorded:
        _scatter_span(entry, airs, slabs, buffers, woods, booked, slab_indices, rows, n, full_tracks)
    if not full_tracks:
        _scatter_end_slabs(recorded, slabs, len(air), slab_indices, rows)
    below_refused = booked.pop(6, None)
    if n_sub != 1:
        for book in booked.values():
            book /= n_sub
    zero = np.zeros((rows, n))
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
    sky = _horizon(model, zones, weather, n, weather.step_hours)

    throttled = plant.throttled
    two_tank = two_tank_active(p, start)
    lift = weather.second_source if source_lifts(p, throttled, two_tank) else None
    curve = nzone_flow_set(p, sky.loss, sky.outdoor, valve_targets, sky.room) if throttled else [math.inf] * n
    circuits = plant.circuits
    places = plant.places
    n_sub = nzone_substeps(p, zones, dt_hours, two_tank)
    dt = dt_hours / n_sub
    ops = build_step_operators(zones, sky.loss, dt)
    laws = ops.laws if np.array_equal(places, zones.heated) else tuple(
        np.asfortranarray(law) for law in np.concatenate([ops.phi, ops.gain[:, :, places]], axis=2))
    rise = held_rise(ops, sky.free, sky.outdoor)
    track_flows: Sequence[int] = range(6) if full_tracks else ((2,) if lift is not None else ())

    air, slab = zone_temperatures(p, start)
    opened = np.concatenate([air, slab[ops.slabs]])
    state: tuple[np.ndarray, np.ndarray, np.ndarray | None] = (
        opened[:, None], np.array([float(start.buffer_tank_temperature)]),
        None if start.wood_tank_temperature is None else np.array([float(start.wood_tank_temperature)]))
    span_plan = _SpanPlan(
        p, circuits, throttled, sky, laws, rise, curve, lift, limits,
        weather.store_below_kw, two_tank, n_sub, dt, pump_heat, len(opened), places, track_flows)
    recorded: list[_SpanRecord] = []
    for span in _horizon_spans(apart, rows, n):
        state, entry = _run_span(span, state, span_plan)
        recorded.append(entry)
    return _assemble_nzone_run(recorded, air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks)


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


def _eigh0_factors(r0: np.ndarray, m0: np.ndarray, b0: np.ndarray, rr: np.ndarray, irp: np.ndarray, n: int) -> Any:
    """Rank-1 mode factors for scalar evaluation on uneven ``dt`` when ``n <= 2``."""
    if n > 2:
        return None
    p_fac = tuple(tuple(tuple(float(m0[i, m] * b0[m, j] * rr[i, j]) for m in range(n)) for j in range(n)) for i in range(n))
    g_fac = tuple(tuple(tuple(float(m0[i, m] * b0[m, j] * irp[i, j]) for m in range(n)) for j in range(n)) for i in range(n))
    return tuple(float(v) for v in r0.tolist()), p_fac, g_fac


def _eval_small_tuples(plant: _PreparedPlant, dt: float) -> tuple[tuple[tuple[float, ...], ...], tuple[tuple[float, ...], ...]]:
    """Evaluate 1x1 or 2x2 step law tuples from precomputed eigenmodes without numpy dispatch."""
    rates, p_fac, g_fac = plant.eigh0_2x2
    tiny = 2.2250738585072014e-308
    exps = tuple(math.exp(-max(r * dt, tiny)) for r in rates)
    gains_m = tuple(-math.expm1(-d) / d * dt for d in (max(r * dt, tiny) for r in rates))
    if plant.n_nodes == 2:
        e0, e1 = exps
        gm0, gm1 = gains_m
        law_t = tuple(
            (
                max(p_fac[i][0][0] * e0 + p_fac[i][0][1] * e1, 0.0),
                max(p_fac[i][1][0] * e0 + p_fac[i][1][1] * e1, 0.0),
                *(max(g_fac[i][pl][0] * gm0 + g_fac[i][pl][1] * gm1, 0.0) for pl in plant.places_t),
            )
            for i in range(2)
        )
        gair_t = tuple(tuple(max(g_fac[i][j][0] * gm0 + g_fac[i][j][1] * gm1, 0.0) for j in range(plant.k)) for i in range(2))
        return law_t, gair_t
    e0, gm0 = exps[0], gains_m[0]
    law_t = ((max(p_fac[0][0][0] * e0, 0.0), *(max(g_fac[0][pl][0] * gm0, 0.0) for pl in plant.places_t)),)
    return law_t, ((max(g_fac[0][0][0] * gm0, 0.0),),)


class _PreparedPlant:
    """Per-model prepared zone geometry, circuits, and ``dt``-independent eigendecomposition."""

    __slots__ = (
        "params", "emitter_factor", "zones", "circuits", "places", "places_t", "slabs", "slabs_t",
        "throttled", "k", "n_nodes", "u0", "u0_t", "u0_bytes", "eigh0", "eigh0_2x2",
        "ratio_ratio", "inv_root_prod", "area_share_t", "solar_share_t", "share_t", "share_sum",
        "masses_t", "two_floors_slabs", "worst_1t", "worst_2t", "ops_cache", "tuple_ops_cache",
        "limits_cache", "nzone_active", "two_floors",
    )

    def __init__(self, model: ThermalModel, emitter_factor: float) -> None:
        p = model.params
        self.params, self.emitter_factor = copy.copy(p), emitter_factor  # its own copy, so that an edit of the model's is seen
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
        self.inv_root_prod = 1.0 / (root0[:, None] * root0)
        self.eigh0_2x2 = _eigh0_factors(rate0[0], mode0[0], back0[0], self.ratio_ratio, self.inv_root_prod, self.n_nodes)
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
        self.tuple_ops_cache: dict[tuple[bytes, float], tuple[tuple[tuple[float, ...], ...], tuple[tuple[float, ...], ...]]] = {}
        self.limits_cache: dict[float, StepLimits] = {}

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
        gain = np.maximum((mode * (-np.expm1(-decay) / decay * dt)) @ back * self.inv_root_prod, 0.0)
        res = (np.asfortranarray(np.concatenate([phi, gain[:, self.places]], axis=1)), gain[:, :self.k])
        if len(self.ops_cache) >= 32:
            self.ops_cache.clear()
        self.ops_cache[key] = res
        return res

    def step_tuples(self, u_bytes: bytes, dt: float) -> tuple[tuple[tuple[float, ...], ...], tuple[tuple[float, ...], ...]]:
        key = (u_bytes, dt)
        hit = self.tuple_ops_cache.get(key)
        if hit is not None:
            return hit
        if u_bytes == self.u0_bytes and self.eigh0_2x2 is not None:
            res_t = _eval_small_tuples(self, dt)
        else:
            law, gain_air = self.step_mats(u_bytes, dt)
            res_t = (
                tuple(tuple(float(v) for v in row) for row in law.tolist()),
                tuple(tuple(float(v) for v in row) for row in gain_air.tolist()),
            )
        if len(self.tuple_ops_cache) >= 32:
            self.tuple_ops_cache.clear()
        self.tuple_ops_cache[key] = res_t
        return res_t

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
    if cached is not None and cached.params == p and cached.emitter_factor == emitter_factor:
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
    plant: _PreparedPlant, x_list: list[float], pump_kw: float, total_heat: float, dt_hours: float, held_limits: StepLimits | None,
) -> tuple[list[float], float]:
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


def _pack_unvalved_state(
    plant: _PreparedPlant, state: ThermalState, step: StepInput, new_air: tuple[float, ...], new_slab: list[float],
) -> ThermalState:
    room = sum(a * w for a, w in zip(new_air, plant.area_share_t))
    upper = new_air[0]
    lower = new_air[1] if plant.k > 1 else upper
    if plant.two_floors:
        fl0, fl1 = plant.two_floors_slabs
        upper_slab_c = new_slab[0] if fl0 is not None else None
        slab_c = new_slab[1] if fl1 is not None else (new_slab[0] if fl0 is not None else state.slab_temperature)
    else:
        upper_slab_c = None
        if plant.slabs_t:
            mass = plant.zones.c_slab  # by mass, as ``house_temperatures`` has the batch's
            slab_c = float(np.dot(new_slab, mass) / mass.sum())
        else:
            slab_c = state.slab_temperature
    out = copy.copy(state)
    out.zone_temperatures = new_air if plant.nzone_active else None
    out.zone_slab_temperatures = tuple(new_slab) if plant.nzone_active else None
    out.room_temperature, out.upper_floor_temperature, out.lower_floor_temperature = room, upper, lower
    out.slab_temperature, out.upper_slab_temperature = slab_c, upper_slab_c
    out.outdoor_temperature, out.solar_radiation = step.outdoor, step.sun
    return out


def _step_unvalved_prep(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float,
) -> tuple[tuple[float, ...], tuple[tuple[float, ...], ...], tuple[tuple[float, ...], ...], float, float]:
    if step.wind == 0.0 and step.rain == 0.0:
        u_t, u_bytes = plant.u0_t, plant.u0_bytes
    else:
        u_arr = zone_loss(model, [step.wind], [step.rain])
        u_t, u_bytes = tuple(float(v) for v in u_arr[0].tolist()), u_arr.tobytes()
    law_t, gair_t = plant.step_tuples(u_bytes, dt_hours)
    sun_kw = model.compute_solar_gain(step.sun) if step.sun != 0.0 else 0.0
    pump_kw = model._step_pump_heat(step, float(state.buffer_tank_temperature), False)
    return u_t, law_t, gair_t, sun_kw, pump_kw


def _step_unvalved_1z(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> ThermalState:
    u_t, law_t, gair_t, sun_kw, pump_kw = _step_unvalved_prep(model, plant, state, step, dt_hours)
    h0 = sun_kw * plant.solar_share_t[0] + model.internal_gains_at(step.hour_of_day) * plant.area_share_t[0] + u_t[0] * step.outdoor
    if step.room_heat_kw is not None:
        h0 += float(step.room_heat_kw[0]) if len(step.room_heat_kw) == 1 else float(sum(step.room_heat_kw)) * plant.area_share_t[0]
    x0, x1 = float(state.room_temperature), float(state.slab_temperature)
    held_limits = (limits or plant.direct_limits(dt_hours)) if step.measured_kw is None else None
    q_list, refused = _direct_q_list(plant, [x0, x1] if plant.slabs_t else [x0], pump_kw, pump_kw + step.ext_kw, dt_hours, held_limits)
    driven = [x0, x1, *q_list] if plant.slabs_t else [x0, *q_list]  # every circuit of the zone: radiators may stand beside its floor
    new_x = [sum(c * v for c, v in zip(row, driven)) + grow[0] * h0 for row, grow in zip(law_t, gair_t)]
    a0, s0 = new_x[0], new_x[1] if plant.slabs_t else x1
    model._step_buffer_refused = refused
    out = copy.copy(state)
    out.room_temperature = out.upper_floor_temperature = out.lower_floor_temperature = a0
    out.slab_temperature, out.upper_slab_temperature = s0, None
    out.zone_temperatures = out.zone_slab_temperatures = None
    out.outdoor_temperature, out.solar_radiation = step.outdoor, step.sun
    return out


def _step_unvalved_fast(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> ThermalState:
    """Zero-allocation single unthrottled step for any number of zones using prepared tuple operators."""
    if not plant.nzone_active and plant.k == 1:
        return _step_unvalved_1z(model, plant, state, step, dt_hours, limits)
    u_t, law_t, gair_t, sun_kw, pump_kw = _step_unvalved_prep(model, plant, state, step, dt_hours)
    held = _held_list(plant, step, u_t, sun_kw, model.internal_gains_at(step.hour_of_day))
    air_t, slab_t = _state_tuples(plant, state)
    x_list = [*air_t, *(slab_t[s] for s in plant.slabs_t)]
    held_limits = (limits or plant.direct_limits(dt_hours)) if step.measured_kw is None else None
    q_list, refused = _direct_q_list(plant, x_list, pump_kw, pump_kw + step.ext_kw, dt_hours, held_limits)
    driven = x_list + q_list
    new_x = [sum(c * v for c, v in zip(row, driven)) + sum(g * h for g, h in zip(grow, held)) for row, grow in zip(law_t, gair_t)]
    model._step_buffer_refused = refused
    new_slab = list(slab_t)
    for pos, s_idx in enumerate(plant.slabs_t):
        new_slab[s_idx] = new_x[plant.k + pos]
    return _pack_unvalved_state(plant, state, step, tuple(new_x[:plant.k]), new_slab)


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
    rise = gain_air @ (free + u_eff[0] * step.outdoor)
    flow_set = nzone_flow_set(p, u_eff, [step.outdoor], [step.valve_target], room_arg)[0]
    vstep = _Step(step.ext_kw, flow_set, step.source if source_lifts(p, True, two_tank) else None)
    return law, rise, vstep, n_sub, dt, two_tank


def _step_valved_fast(
    model: ThermalModel, plant: _PreparedPlant, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> ThermalState:
    p = model.params
    law, rise, vstep, n_sub, dt, two_tank = _step_valved_prep(model, plant, state, step, dt_hours)
    air_t, slab_t = _state_tuples(plant, state)
    air, slab = np.array(air_t, dtype=np.float64), np.array(slab_t, dtype=np.float64)
    x = np.concatenate([air, slab[plant.slabs]])
    driven = np.empty(plant.n_nodes + len(plant.places), dtype=np.float64)
    held_limits = (limits or plant.direct_limits(dt_hours)) if step.measured_kw is None else None
    buffer = np.array([float(state.buffer_tank_temperature)], dtype=np.float64)
    wood = None if state.wood_tank_temperature is None else np.array([float(state.wood_tank_temperature)], dtype=np.float64)
    acc = np.zeros(6, dtype=np.float64)
    for _ in range(n_sub):
        driven[:plant.n_nodes] = x
        pump_arr = np.array([model._step_pump_heat(step, float(buffer[0]), True)], dtype=np.float64)
        flows = _valved_flows(p, plant.circuits, held_limits, driven[plant.places][:, None], buffer, wood, two_tank, pump_arr, vstep, dt)
        driven[plant.n_nodes:] = flows.emitter_kw[:, 0]
        x = np.einsum("kj,j->k", law, driven) + rise
        buffer, wood = flows.buffer, flows.wood
        for idx, val in enumerate(flows[3:9]):
            acc[idx] += float(val[0]) if isinstance(val, np.ndarray) else float(val)
    acc /= n_sub
    (model._step_buffer_refused, model._step_wood_refused, model._step_source_kw, emitted_kw,
     model._step_wood_draw_kw, model._step_wood_loss_kw) = (float(v) for v in acc)
    model._step_emitter_kwh += emitted_kw * dt_hours
    new_slab = slab.copy()
    new_slab[plant.slabs] = x[plant.k:]
    return with_zone_temperatures(
        p, state, x[:plant.k], new_slab, zones=plant.zones,
        outdoor_temperature=step.outdoor, buffer_tank_temperature=float(buffer[0]),
        wood_tank_temperature=None if wood is None else float(wood[0]), solar_radiation=step.sun)


def step_implicit_nzone(
    model: ThermalModel, state: ThermalState, step: StepInput, dt_hours: float, limits: StepLimits | None,
) -> ThermalState:
    """One step of the zone groups using a prepared plant, matching :func:`simulate_nzone`'s first step."""
    plant = _prepared_plant(model, model._emitter_factor)
    if not plant.throttled:
        out = _step_unvalved_fast(model, plant, state, step, dt_hours, limits)
        out.buffer_tank_temperature = float(_stood(plant.params, float(state.buffer_tank_temperature), dt_hours))
        return out
    return _step_valved_fast(model, plant, state, step, dt_hours, limits)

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

