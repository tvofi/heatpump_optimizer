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
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from . import mixing_valve
from .const import WOOD_TANK_MAX_TEMP
from .valve_store import (
    SourceStep, StepLimits, ZoneCircuits, buffer_capacity, buffer_loss_kw, combi_net_floored_kw, coupling_phi, coupling_spread_k,
    direct_excess_kw, floor_weighted_room, lift_delivery, limits_at, nzone_flow_set, nzone_valve_delivery, source_lifts,
    step_two_zone_excess, tank_charge_rate, tanks_coupled, two_tank_active, two_tank_coupling_kw, two_tank_rates, two_zone_flow_set,
    valve_two_zone_delivery, valve_ua, zone_circuits,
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

#: Steps between two looks at which schedules of a batch have parted (``_spans``); until the next look a row that parts is walked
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
    phi = np.maximum((mode * np.exp(-decay)[:, None, :]) @ back * (root / root[:, None]), 0.0)
    gain = np.maximum((mode * (-np.expm1(-decay) / decay * dt_hours)[:, None, :]) @ back / (root[:, None] * root), 0.0)
    return StepOperators.of(phi, gain, u_eff, zones)


def held_rise(ops: StepOperators, free_kw: np.ndarray, outdoor: Sequence[float]) -> np.ndarray:
    """What the heat no plan moves raises each node by over each step, K ``[n, N, 1]``:
    ``free_kw`` into the air, ``[n, K]`` (sun, occupancy, a room's own source), and the outdoor air."""
    held = free_kw + ops.u_eff * np.asarray(outdoor)[:, None]
    return np.einsum("nkj,nj->nk", ops.gain[:, :, :held.shape[1]], held)[:, :, None]


def step_nodes(law: np.ndarray, driven: np.ndarray, rise: np.ndarray) -> np.ndarray:
    """The house's nodes, ``[N, B]``, after a step of ``StepOperators.laws``.

    ``driven`` is the nodes before it over the emitters' kW, ``[N + K, B]``, and
    ``rise`` the step of ``held_rise``. ``einsum`` over a law stored column by
    column adds the terms in order for every schedule alike. A matrix product does not: a schedule
    alone would end on another float than as one of a batch.
    """
    return np.asarray(np.einsum("kj,jb->kb", law, driven) + rise)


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
    worst = max(tanks, float((ua * zones.emitter_share / zones.c_node).max()))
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


def _unvalved_flows(
    p: ThermalParameters, zones: ZoneArrays, limits: StepLimits | None, node: np.ndarray,
    buffer: np.ndarray, wood: np.ndarray | None, pump_kw: np.ndarray, step: _Step, dt: float,
) -> _Flows:
    """The plant without a valve: the pump's heat and the free hydronic heat
    reach the circuits by their shares, less what a circuit cannot pass at the hottest flow, and the tank
    only stands and cools. ``limits`` is ``None`` for a metered step, whose heat did arrive."""
    q = zones.emitter_share[:, None] * (pump_kw + step.ext)
    stood = buffer - buffer_loss_kw(p, buffer) / buffer_capacity(p) * dt
    refused: Any = 0.0
    if limits is None:
        return _Flows(q, stood, wood, refused)
    ua, ceiling = limits.ua, limits.ceiling_c
    if pump_kw.max() > limits.sure * (ceiling - node.max()):
        over = np.stack([
            direct_excess_kw(share * pump_kw, node[k], share * ua, ceiling, mass, dt)
            for k, (share, mass) in enumerate(zip(zones.emitter_share.tolist(), zones.c_node.tolist()))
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
    exo = step.exo if step.exo >= 0.0 else combi_net_floored_kw(p.dhw_store, buffer, step.exo, dt)
    charge, loss = pump_kw + ((0.0 if two_tank else step.ext) + exo), buffer_loss_kw(p, buffer)
    got = nzone_valve_delivery(
        p, circuits, node, (buffer, modelled), step.flow_set, (charge, loss, step.ext), dt, step.source)
    drawn = sum_circuits(got.stores)
    wood_refused: Any = 0.0
    joined = None
    if modelled is None:
        rate = (charge - drawn - loss) / c_buf
    else:
        joined = two_tank_coupling_kw(p, pump_kw, buffer, modelled, (c_buf, c_w), dt)
        rate, wood_rate = two_tank_rates(
            charge, drawn, 0.0, loss, got.wood_draw, step.ext, got.wood_loss, c_buf, c_w, joined)
        held = np.minimum(wood_rate, np.maximum(0.0, WOOD_TANK_MAX_TEMP - modelled) / dt)
        wood, wood_refused = modelled + held * dt, (wood_rate - held) * c_w
    rate, refused = tank_charge_rate(p, rate, pump_kw, buffer, c_buf, dt, step.flow_set, joined, limits)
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


def _spans(apart: np.ndarray, n: int) -> list[_Span]:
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
        return _spans(apart, n)
    together = np.arange(rows)
    return [_Span(0, n, together, np.zeros(rows, dtype=np.intp), together)]


_SpanRecord = tuple[slice, np.ndarray, np.ndarray, np.ndarray | None, dict[int, np.ndarray], np.ndarray]


def _run_span(
    span: _Span, state: tuple[np.ndarray, np.ndarray, np.ndarray | None],
    p: ThermalParameters, zones: ZoneArrays, circuits: ZoneCircuits | None,
    sky: _Horizon, ops: StepOperators, rise: np.ndarray, curve: Sequence[float],
    lift: Any, limits: StepLimits | None, store_need_c: np.ndarray | None,
    two_tank: bool, n_sub: int, dt: float, pump_heat: PumpHeat,
    n_nodes: int, n_air: int, track_flows: Sequence[int],
) -> tuple[tuple[np.ndarray, np.ndarray, np.ndarray | None], _SpanRecord]:
    """Walk one span of shared-start schedules and return updated state plus the recorded arrays."""
    now, buffer, wood = state
    now, buffer, wood = now[:, span.came], buffer[span.came], None if wood is None else wood[span.came]
    steps, driven = span.last - span.first, np.empty((n_nodes + n_air, len(span.rows)))
    after, stood, burnt = np.empty((steps, *now.shape)), np.empty((steps, len(buffer))), np.empty((steps, len(buffer)))
    books: dict[int, np.ndarray] = {}
    for at, i in enumerate(range(span.first, span.last)):
        step = _Step(sky.ext[i], sky.exo[i], curve[i], None if lift is None else lift.at(i))
        held = limits if store_need_c is None else limits_at(limits, store_need_c, i)
        for _ in range(n_sub):
            driven[:n_nodes] = now
            node, pump_kw = driven[zones.heated], pump_heat(i, buffer, span.rows)
            flows = _valved_flows(
                p, circuits, held, node, buffer, wood, two_tank, pump_kw, step, dt,
            ) if circuits is not None else _unvalved_flows(p, zones, held, node, buffer, wood, pump_kw, step, dt)
            driven[n_nodes:] = flows.emitter_kw
            now, buffer, wood = step_nodes(ops.laws[i], driven, rise[i]), flows.buffer, flows.wood
            for flow in track_flows:
                kw = flows[3 + flow]
                if not isinstance(kw, float):
                    if flow not in books:
                        books[flow] = np.zeros_like(stood)
                    books[flow][at] += kw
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
    woods = None if start.wood_tank_temperature is None else np.empty((rows, n + 1))
    if woods is not None:
        woods[:, 0] = float(start.wood_tank_temperature)
    booked: dict[int, np.ndarray] = {}
    for entry in recorded:
        _scatter_span(entry, airs, slabs, buffers, woods, booked, slab_indices, rows, n, full_tracks)
    if not full_tracks:
        _scatter_end_slabs(recorded, slabs, len(air), slab_indices, rows)
    if n_sub != 1:
        for book in booked.values():
            book /= n_sub
    return NZoneRun(airs, slabs, buffers, woods, *(booked[flow] if flow in booked else np.zeros((rows, n)) for flow in range(6)))


def simulate_nzone(
    model: ThermalModel, start: ThermalState, pump_heat: PumpHeat, weather: WeatherSeries,
    shape: tuple[int, int], dt_hours: float, *,
    valve_targets: Sequence[float | None] | np.ndarray | None = None, hours: Sequence[float] | np.ndarray | None = None,
    limits: StepLimits | None = None, emitter_factor: float = 1.0, apart: np.ndarray | None = None,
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
    zones = zone_arrays(p.zone_groups)
    rows, n = shape
    sky = _horizon(model, zones, weather, n, hours)

    throttled = mixing_valve.is_throttling(p.mixing_valve_mode)
    two_tank = two_tank_active(p, start)
    lift = weather.second_source if source_lifts(p, throttled, two_tank) else None
    curve = nzone_flow_set(p, sky.loss, sky.outdoor, valve_targets, sky.room) if throttled else [math.inf] * n
    circuits = zone_circuits(p, emitter_factor) if throttled else None
    n_sub = nzone_substeps(p, zones, dt_hours, two_tank)
    dt = dt_hours / n_sub
    ops = build_step_operators(zones, sky.loss, dt)
    rise = held_rise(ops, sky.free, sky.outdoor)
    track_flows: Sequence[int] = range(6) if full_tracks else ((2,) if lift is not None else ())

    air, slab = zone_temperatures(p, start)
    opened = np.concatenate([air, slab[ops.slabs]])
    state: tuple[np.ndarray, np.ndarray, np.ndarray | None] = (
        opened[:, None], np.array([float(start.buffer_tank_temperature)]),
        None if start.wood_tank_temperature is None else np.array([float(start.wood_tank_temperature)]))
    recorded: list[_SpanRecord] = []
    for span in _horizon_spans(apart, rows, n):
        state, entry = _run_span(
            span, state, p, zones, circuits, sky, ops, rise, curve, lift, limits,
            weather.store_need_c, two_tank, n_sub, dt, pump_heat, len(opened), len(air), track_flows)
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
    zones = {} if "zone_air" not in run else {
        "zone_temperatures": tuple(run["zone_air"][0, :, -1].tolist()),
        "zone_slab_temperatures": tuple(run["zone_slab"][0, :, -1].tolist())}
    return replace(
        start, room_temperature=last["room"], slab_temperature=last["slab"], upper_floor_temperature=last["upper"],
        lower_floor_temperature=last["lower"], buffer_tank_temperature=last["buffer"],
        outdoor_temperature=float(weather.outdoor_temps[at]), solar_radiation=0.0 if sun is None else float(sun[at]),
        wood_tank_temperature=start.wood_tank_temperature if run["wood"] is None else float(run["wood"][0, -1]), **zones)


def uncoupled_dhw_tracks(
    model: ThermalModel, start: ThermalState, plans: tuple[np.ndarray, np.ndarray], weather: WeatherSeries,
    hours: np.ndarray, dt_hours: float, draw_rates: np.ndarray, valve_targets: np.ndarray | None,
    trail: WalkTrail | None, coupling: tuple[Any, bool], charge_kw: Callable[..., float],
) -> tuple[Any, ...] | None:
    """Tracks of a house whose DHW tank neither feeds the rooms nor draws on the wood tank, or ``None`` if coupled.

    Its two sides share the compressor's level alone, which the plans state, so the rooms' side runs as one batch row
    and the hot-water tank walks beside it. ``trail`` keeps only the end state.
    """
    store, coil = coupling
    if store is not None or coil:
        return None
    space, dhw = (np.asarray(plan, dtype=float) for plan in plans)
    run = model.simulate_trajectory_batch(
        start, space[None], replace(weather, dhw_power_kw=dhw), dt_hours=dt_hours,
        valve_targets=valve_targets, step_hours=hours)
    temps = np.zeros(len(space) + 1)
    temps[0] = temp = start.dhw_temperature
    humidity = weather.humidity
    for i, (dw_i, level) in enumerate(zip(dhw.tolist(), (dhw if weather.dhw_alone else space + dhw).tolist())):
        hum_i = None if humidity is None else float(humidity[i])
        temps[i + 1] = temp = model.simulate_dhw_step(
            dhw_temp=temp, hour_of_day=float(hours[i]), dt_hours=dt_hours, draw_power=float(draw_rates[i]),
            dhw_power_thermal=charge_kw(model, temp, dw_i, weather.outdoor_temps[i], hum_i, level))
    if trail is not None:
        trail.states = [replace(end_state(start, run, weather), dhw_temperature=temp)]
    room, slab, upper, lower, buffer, _, wood, source = first_row(run)
    return room, slab, upper, lower, temps, buffer, wood, source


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
        solar_radiation=0.0 if weather.solar_radiation is None else float(weather.solar_radiation[0]))


def house_tracks(p: ThermalParameters, start: ThermalState, run: NZoneRun, sourced: bool) -> dict[str, Any]:
    """``run`` as ``simulate_trajectory_batch`` returns one: the house's own
    tracks, which open at ``start``'s, beside the groups' ``zone_air`` and
    ``zone_slab``. ``source`` is ``None`` where the plant has no second source.
    When ``run.slab`` holds only the final step, the house summaries do too."""
    end_only = run.slab.shape[2] == 1 and run.air.shape[2] > 1
    air_view = run.air[:, :, -1:] if end_only else run.air
    room, upper, lower, slab = house_temperatures(
        zone_arrays(p.zone_groups), np.moveaxis(air_view, 1, 2), np.moveaxis(run.slab, 1, 2))
    slab_track = np.full_like(room, start.slab_temperature) if slab is None else slab
    if end_only:
        opened = {"room": room, "upper": upper, "lower": lower, "slab": slab_track}
    else:
        tracks = {
            "room": (room, start.room_temperature), "upper": (upper, start.upper_floor_temperature),
            "lower": (lower, start.lower_floor_temperature), "slab": (slab_track, start.slab_temperature),
        }
        opened = {name: np.array(track) for name, (track, _) in tracks.items()}
        for name, (_, first) in tracks.items():
            opened[name][:, 0] = first
    return {**opened, "buffer": run.buffer, "wood": run.wood, "refused": run.refused,
            "source": run.source if sourced else None, "zone_air": run.air, "zone_slab": run.slab}


def first_row(tracks: Mapping[str, Any]) -> tuple[Any, ...]:
    """A batch's first schedule, in ``simulate_trajectory``'s order; a track the plant has not is ``None``."""
    names = ("room", "slab", "upper", "lower", "buffer", "refused", "wood", "source")
    return tuple(None if tracks[name] is None else tracks[name][0] for name in names)


def step_legacy_two_zone(
    model: ThermalModel, state: ThermalState, heat_kw: tuple[float, float, float],
    air: tuple[float, float, float | None, tuple[float, float] | None], dt_hours: float, zone_loss_kw_k: tuple[float, float], valve_target: float | None = None,
    source: SourceStep | None = None, limits: StepLimits | None = None, metered: bool = False,
) -> ThermalState:
    """One explicit step of the two floors and their tanks, for a house that stores no zone groups.

    ``heat_kw`` is the pump's, the free hydronic and a combi store's net
    hot-water heat; ``air`` the outdoor temperature, the sun in W/m2, the hour of
    the internal gains and each floor's own room heat; ``zone_loss_kw_k`` the floors' weather-adjusted
    losses. ``metered`` says a meter read the pump's heat. It books the step's
    refusals and flows on ``model`` as ``simulate_step`` reads them. Every
    expression keeps its order: its floats are the two-zone goldens'.
    """
    pump_heat_kw, ext, buffer_exo_kw = heat_kw
    outdoor_temp, solar_radiation, hour_of_day, room_heat_kw = air
    u_upper, u_lower = zone_loss_kw_k
    p = model.params
    throttled = p.mixing_valve_mode in mixing_valve.THROTTLING_MODES
    # Without a real wood temperature (a stale probe) the step is the single tank's to the bit, free heat and all (#40).
    wood_temp = state.wood_tank_temperature
    two_tank = throttled and two_tank_active(p, state)
    thermal_power = pump_heat_kw + (0.0 if two_tank else ext)
    if throttled and buffer_exo_kw:
        thermal_power += buffer_exo_kw

    area_ratio = p.upper_floor_area_ratio

    T_upper = state.upper_floor_temperature
    T_lower = state.lower_floor_temperature
    T_slab = state.slab_temperature
    T_buf = state.buffer_tank_temperature

    C_buf = buffer_capacity(p)

    rad_fraction = p.radiator_power_fraction

    q_buf_loss = buffer_loss_kw(p, T_buf)

    src_rad = src_floor = refused = 0.0
    if throttled:
        flow_set = two_zone_flow_set(p, valve_target, outdoor_temp, (u_upper, u_lower), room_heat_kw)
        (q_rad_from_buf, q_floor_from_buf, wood_draw, q_wood_loss,
         C_w) = valve_two_zone_delivery(
            p, state, thermal_power, ext, q_buf_loss, flow_set, dt_hours, two_tank,
            emitter_factor=model._emitter_factor, c_buf=C_buf,
        )
        if source is not None:
            q_rad_from_buf, q_floor_from_buf, src_rad, src_floor = lift_delivery(
                p, state, (q_rad_from_buf, q_floor_from_buf), thermal_power, q_buf_loss,
                flow_set, dt_hours, source, emitter_factor=model._emitter_factor)
        model._step_emitter_kwh += (q_rad_from_buf + q_floor_from_buf + src_rad + src_floor) * dt_hours
    else:
        q_rad_from_buf = rad_fraction * thermal_power
        q_floor_from_buf = (1.0 - rad_fraction) * thermal_power
        over_rad, over_floor = step_two_zone_excess(
            p, limits, metered, pump_heat_kw, T_upper, T_slab, dt_hours)
        q_rad_from_buf -= over_rad
        q_floor_from_buf -= over_floor
        refused = over_rad + over_floor
        thermal_power -= refused

    new_wood, q_x = state.wood_tank_temperature, None
    # Reset before the wood block, whose booking must survive it, and so that a
    # step without a wood reading clears a stale figure. The ceiling clamps only
    # a real burn, and what it refuses is booked, never deleted: 12 kW for 6 h into
    # 200 L once lost 18.35 kWh from every balance (R5-D2-01).
    model._step_wood_refused = model._step_wood_draw_kw = model._step_wood_loss_kw = 0.0
    if two_tank and wood_temp is not None:
        model._step_wood_draw_kw, model._step_wood_loss_kw = wood_draw, q_wood_loss
        q_x = two_tank_coupling_kw(p, pump_heat_kw, T_buf, wood_temp, (C_buf, C_w), dt_hours)
        dT_buf, dT_wood = two_tank_rates(
            thermal_power, q_rad_from_buf, q_floor_from_buf, q_buf_loss,
            wood_draw, ext, q_wood_loss, C_buf, C_w, q_x,
        )
        dT_wood_cap = max(0.0, WOOD_TANK_MAX_TEMP - wood_temp) / max(dt_hours, 1e-6)
        if dT_wood > dT_wood_cap:
            model._step_wood_refused = (dT_wood - dT_wood_cap) * C_w
            dT_wood = dT_wood_cap
        new_wood = wood_temp + dT_wood * dt_hours
    else:
        dT_buf = (thermal_power - q_rad_from_buf - q_floor_from_buf - q_buf_loss) / C_buf
    model._step_buffer_refused = refused
    if throttled:
        dT_buf, model._step_buffer_refused = map(float, tank_charge_rate(
            p, dT_buf, pump_heat_kw, T_buf, C_buf, dt_hours, flow_set, q_x, limits))
    model._step_source_kw = src_rad + src_floor

    dT_upper, dT_lower, dT_slab = model._two_zone_rates(
        T_upper, T_lower, T_slab, outdoor_temp, q_rad_from_buf + src_rad,
        q_floor_from_buf + src_floor, (u_upper, u_lower), solar_radiation, hour_of_day, room_heat_kw,
    )

    new_upper = T_upper + dT_upper * dt_hours
    new_lower = T_lower + dT_lower * dt_hours
    new_slab = T_slab + dT_slab * dt_hours
    new_buf = T_buf + dT_buf * dt_hours

    avg_room = floor_weighted_room(new_upper, new_lower, area_ratio)

    return replace(
        state,
        room_temperature=avg_room,
        slab_temperature=new_slab,
        outdoor_temperature=outdoor_temp,
        upper_floor_temperature=new_upper,
        lower_floor_temperature=new_lower,
        buffer_tank_temperature=new_buf,
        wood_tank_temperature=new_wood,
        solar_radiation=solar_radiation,
    )
