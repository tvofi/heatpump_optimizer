"""One temperature ceiling a room and block of the day, and whether the house gains by them.

In a house without a throttling valve a room that is warm enough still takes
its part of the pump's heat. A lower setpoint on its thermostat sends that heat to
the rooms that need it. This module plans those setpoints, and nothing acts on
them yet: the result is shown in diagnostics, and the plan that runs is the
one it always was.

ONE RUN (:func:`choose`). The *first plan* is the pump's heat with every
thermostat where it was found. Then, with that heat held, the ceilings that cost least, and the
pump solved again beside them: the *candidate*. The last run's ceilings, moved on, give a second one.

THE JUDGE takes a candidate only if it gains ``MARGIN`` of the plan's objective
twice. First by the objective itself, which prices the heat left at the day's end as electricity. Then with that heat
at what it is worth to the day after (:func:`worth`): far more, in a house short of heat.

WHEN. After the live plan is published, once a block of the day, in the worker
process (:func:`review`). Another solve's or a person's ask ends the run, and it is tried again next cycle.

A house without a room chosen for control (:func:`steered`) is never read. :func:`refusal` names the others that stay out.

A ROOM WHOSE VALVE HAS NO THERMOSTAT gets its ceiling like any other; the plan lowers that valve only as far, and as many of them at once, as the limits
allow (``RoomLaw.valves``). After each run ``bare_valves.judge`` is asked what such valves would be told. Nothing writes to them.

Pure but for :func:`review`, whose reads and effects are handed in: no Home Assistant import.
"""
from __future__ import annotations

import asyncio
import logging
import math
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from functools import partial
from typing import TYPE_CHECKING, Any, NamedTuple, NoReturn
from weakref import WeakKeyDictionary

import numpy as np
from scipy.optimize import minimize

from . import bare_valves, mixing_valve, slot_drivers, solve_gate
from .drift import utc_elapsed_seconds, utc_step_starts
from .emitters import nzone_start_uas
from .optimizer import HeatPumpOptimizer, SolveInputs
from .room_law import BAND_K, BareReading, BareValves, RoomLaw, Thermostat, command_shift
from .rooms import Outlook, coldest_ahead, coldest_by_step, may, very_cold
from .thermal_model import ThermalModel, WeatherSeries, nzone_pump_heat
from .zone_groups import bare_valved, with_zone_temperatures, zone_arrays, zone_temperatures
from .zone_solver import schedule_targets, zone_configs

if TYPE_CHECKING:
    from .entry_config import EntryConfig
    from .solve_record import SolveRecord
    from .thermal_model import ThermalParameters
    from .zone_groups import ZoneGroupSpec

_LOGGER = logging.getLogger(__name__)

#: Hours of a block. A thermostat's setpoint falls at most once in one, so a day wears its battery four times.
BLOCK_HOURS = 6
#: The gain, in parts of the plan's objective, under which ceilings are left alone: two houses short of heat lost by less.
MARGIN = 0.01
#: A thermostat's own step, kelvin. Ceilings are rounded up to it: more heat is the safe side.
SETPOINT_STEP_K = 0.5
#: How far a ceiling, and a node's start, is moved to see what it changes, kelvin.
_CEILING_PROBE_K, _NODE_PROBE_K = 1e-3, 0.05
_DESCENT = {"maxiter": 60, "ftol": 1e-6}
#: The pause after a run that failed, hours: doubled by each one more in a row, and at most the second.
_PAUSE_H, _LONGEST_PAUSE_H = 1, 24


def controlled(group: ZoneGroupSpec) -> bool:
    """Whether a person chose this group's one thermostat for control: one room, one thermostat."""
    slot = group.actuation_slot
    return slot is not None and slot.control_mode == "climate" and len(group.rooms) == 1 == len(slot.climate_entities)


def steered(group: ZoneGroupSpec) -> bool:
    """Whether the plan gives this room a ceiling: by its thermostat, or by the valves it has without one."""
    return controlled(group) or bare_valved(group)


def refusal(p: ThermalParameters, config: EntryConfig, *, cooling: bool) -> str | None:
    """Why this house plans no ceilings, or None: its plumbing, or a pump that would not follow the plan."""
    shares = [0.0 if g.actuation_slot is None else g.actuation_slot.min_flow_share for g in p.zone_groups]
    return next((why for why, holds in (
        ("throttled_valve", mixing_valve.is_throttling(p.mixing_valve_mode)),
        ("minimum_flow", sum(shares) < 1.0),
        ("pump_not_driven", cooling or config.pump_duty_mode != "control"
         or (bool(config.space_setpoint_entity) and config.space_setpoint_unit == "indoor")),
    ) if holds), None)


def _room_count(groups: Sequence[ZoneGroupSpec]) -> int:
    return sum(max(1, len(g.rooms)) for g in groups)


def _radiators(group: ZoneGroupSpec) -> int:
    """The radiators and floor loops known in a group: its valves and its thermostats."""
    slot = group.actuation_slot
    named = () if slot is None else (*slot.climate_entities, *slot.valve_entities)
    return len(dict.fromkeys([*named, *(room for room in group.rooms if room.startswith("climate."))]))


class Ceilings(NamedTuple):
    """The setpoints a day may use, ``[blocks, K]`` degC: as ``found``, and between ``low`` and ``high`` where ``ours``, ``[K]``."""

    found: np.ndarray
    low: np.ndarray
    high: np.ndarray
    ours: np.ndarray


class Choice(NamedTuple):
    """What :func:`choose` settled on: the heat plan, its ceilings or None, and the best candidate's gain over the first plan."""

    heat: np.ndarray
    ceilings: np.ndarray | None
    gain: float


def _least_cost_ceilings(day: Day, heat: np.ndarray, start: np.ndarray) -> np.ndarray:
    """The ceilings that cost least with ``heat`` held, by descent from ``start``, rounded up to a thermostat's step.

    The last block is probed first, so that the probes of a block share the walk up to it."""
    found, low, high, ours = day.ceilings
    places = [(b, k) for b in reversed(range(len(found))) for k in np.flatnonzero(ours).tolist()]
    probes = np.zeros((len(places) + 1, *found.shape))
    for row, place in enumerate(places, 1):
        probes[(row, *place)] = _CEILING_PROBE_K
    at = tuple(np.array(places).T)

    def slope(free: np.ndarray) -> tuple[float, np.ndarray]:
        setpoints = found.copy()
        setpoints[at] = free
        costs = day.scores(heat, setpoints + probes)
        return float(costs[0]), (costs[1:] - costs[0]) / _CEILING_PROBE_K

    best = minimize(slope, start[at], jac=True, method="L-BFGS-B", bounds=list(zip(low[at], high[at])), options=_DESCENT).x
    out = found.copy()
    out[at] = np.minimum(np.ceil(best / SETPOINT_STEP_K - 1e-9) * SETPOINT_STEP_K, high[at])
    return out


def worth(day: Day, heat: np.ndarray, ends: np.ndarray) -> np.ndarray:
    """What a kelvin in each node is worth at a day's start, if every later day is like this one and ``heat`` runs in each.

    A kelvin changes what its own day costs, and what is left of it at the end changes the next: ``worth = saved + carried @ worth``,
    by each node moved a little to both sides. ``ends`` names the nodes."""
    saved, carried = np.empty(len(ends)), np.empty((len(ends), len(ends)))
    for node in range(len(ends)):
        up, down = (day.played(heat, day.ceilings.found, (node, step)) for step in (_NODE_PROBE_K, -_NODE_PROBE_K))
        saved[node] = (down[0] - up[0]) / (2.0 * _NODE_PROBE_K)
        carried[node] = (up[1] - down[1]) / (2.0 * _NODE_PROBE_K)
    return np.asarray(np.linalg.solve(np.eye(len(ends)) - carried, saved))


def choose(day: Day, start: np.ndarray, last: np.ndarray | None, whole: bool) -> Choice:
    """The first plan, or the best candidate the judge takes. ``start`` is the heat plan in hand, ``last`` the ceilings
    that ran with it, ``whole`` asks for the pump's whole search instead of one from the plan in hand.

    A candidate's heat may do better than the first plan with no ceiling beside it: then the first search only missed it.
    It takes the first plan's place, or rooms that are alike would be given ceilings that never close anything."""
    found = day.ceilings.found
    first, cost = day.pump(start, found, whole)
    candidates = []
    for heat, begun in [(first, day.warmest(first)), *([] if last is None else [(start, last)])]:
        setpoints = _least_cost_ceilings(day, heat, begun)
        candidates.append((*day.pump(heat, setpoints, whole), setpoints))
    for heat, _, _ in candidates:
        if (bare := float(day.scores(heat, found[None])[0])) < cost:
            first, cost = heat, bare
    candidates.sort(key=lambda one: one[1])
    gain, margin = cost - candidates[0][1], MARGIN * abs(cost)
    if gain > margin:
        paid, ends = day.played(first, found)
        kelvin = worth(day, first, ends)
        for heat, objective, setpoints in candidates:
            other, left = day.played(heat, setpoints)
            if cost - objective > margin and paid - other + float(kelvin @ (left - ends)) > margin:
                return Choice(heat, setpoints, cost - objective)
    return Choice(first, None, gain)


@dataclass(frozen=True)
class RoomPlan:
    """One finished run: the heat plan, kW by the horizon's steps, and the setpoints beside it, ``[n, K]`` degC, None where the first plan stood."""

    start: Any
    step_hours: float
    heat: np.ndarray
    ceilings: np.ndarray | None
    gain: float
    command_shift: np.ndarray | None

    def moved_on(self, start: Any, steps: int) -> tuple[np.ndarray, np.ndarray | None]:
        """Its heat and ceilings for a horizon of ``steps`` from ``start``: past its own end, the same clock time a day before, or its last step where it has none."""
        day, last = round(24.0 / self.step_hours), len(self.heat) - 1
        at = np.arange(steps) + round(utc_elapsed_seconds(start, self.start) / 3600.0 / self.step_hours)
        at -= day * np.maximum(0, -((last - at) // day))
        at = np.where(at < 0, last, at)
        return self.heat[at], None if self.ceilings is None else self.ceilings[at]


#: Nothing known of the weather: as if cold.
NO_OUTLOOK = Outlook(None, (), True)


class Ask(NamedTuple):
    """What a run is given besides the live solve's own optimizer and inputs: today's plan, kW, the thermostats, the last run."""

    heat: np.ndarray
    hot_water: np.ndarray | None
    thermostats: tuple[Thermostat, ...]
    last: RoomPlan | None
    outlook: Outlook = NO_OUTLOOK


def _ask(live: Any, thermostats: tuple[Thermostat, ...], last: RoomPlan | None, outlook: Outlook) -> Ask:
    """The ask beside the published ``live`` plan."""
    hot_water = live.dhw_power_schedule
    return Ask(np.asarray(live.power_schedule, dtype=float), None if hot_water is None else np.asarray(hot_water, dtype=float), thermostats, last, outlook)


class Day:
    """One day of the house as :func:`choose` asks about it: the product's own solver, objective and walk, on the horizon ``h``
    of a solve. The hot-water plan stands as it is, zeros without one. ``tests/room_plant.py`` brings another, of a plant of its own."""

    def __init__(self, optimizer: HeatPumpOptimizer, h: Any, ask: Ask) -> None:
        self.opt, self.h = optimizer, h
        self.hot_water = np.zeros(h.n_steps) if ask.hot_water is None else ask.hot_water
        p = optimizer.model.params
        blocks = np.asarray(h.step_hours) // BLOCK_HOURS
        self.block = np.cumsum(np.diff(blocks, prepend=blocks[0]) != 0)
        said = [(-math.inf if t.off else math.inf if t.setpoint_c is None else t.setpoint_c) for t in ask.thermostats]
        ours = np.array([steered(g) and t.answers and not t.off for g, t in zip(p.zone_groups, ask.thermostats)])
        slots = [(g.actuation_slot, t) for g, t in zip(p.zone_groups, ask.thermostats)]
        flow = np.array([slot.min_flow_share if slot is not None and t.answers else 0.0 for slot, t in slots])
        self.law = RoomLaw(np.empty(0), np.array(nzone_start_uas(p)), flow, ours, self._valves(ask, ours))
        self.slabs = np.flatnonzero(zone_arrays(p.zones).is_slab)
        self.ceilings = self._bounds(said, ours)

    def _valves(self, ask: Ask, ours: np.ndarray) -> BareValves | None:
        """The valves without a thermostat, none of them proven yet, under the limits at each step; None in a house that has none to lower."""
        bare = np.array([t.bare is not None for t in ask.thermostats]) & ours
        if not bare.any():
            return None
        groups = self.opt.model.params.zone_groups
        coldest = coldest_by_step(ask.outlook, utc_step_starts(self.h.start_time, self.h.n_steps, timedelta(hours=self.h.dt)))
        kinds = [() if t.bare is None or not own else tuple(v.kind for v in t.bare.valves) for t, own in zip(ask.thermostats, bare)]
        least = np.array([[max((may(kind, False, c).share for kind in room if kind is not None), default=1.0) for room in kinds] for c in coldest])
        count = _room_count(groups)
        return BareValves(bare, least, most=np.array([count // 2 if very_cold(c) else count for c in coldest]), radiators=np.array([_radiators(g) for g in groups]),
                          unproven=np.array(["switch" in room for room in kinds]), answers=bare)

    def _bounds(self, said: list[float], ours: np.ndarray) -> Ceilings:
        """A ceiling takes surplus and never heat a room still asks for. So it is at least the warmest a person wants there on any day
        at home, whatever mode lowers that now, plus half the thermostat's band, where it stands fully open. At most it is
        the room's maximum, and that at least in a block with heat the pump cannot turn down, which needs every emitter."""
        count = int(self.block[-1]) + 1
        config = self.opt.config
        own = zone_configs(replace(config, **config.home_fields, zone_bands=()))
        high = np.array([one.max_temp for one in own])
        low = np.array([max(t for t in schedule_targets(one).values() if t is not None) for one in own]) + 0.5 * BAND_K
        high = np.tile(np.maximum(low, high), (count, 1))
        free = np.zeros(len(self.block)) if self.h.external_heat_kw is None else np.asarray(self.h.external_heat_kw)
        given = np.array([np.any(free[self.block == b] > 0.0) for b in range(count)])
        return Ceilings(np.tile(said, (count, 1)), np.where(given[:, None], high, low), high, ours)

    def under(self, setpoints: np.ndarray, **changed: Any) -> Any:
        """The horizon with the thermostats at ``setpoints``, ``[..., blocks, K]``."""
        return replace(self.h, rooms=self.law._replace(ceilings=setpoints[..., self.block, :]), **changed)

    def pump(self, start: np.ndarray, setpoints: np.ndarray, whole: bool) -> tuple[np.ndarray, float]:
        """The heat plan that costs least under ``setpoints``, ``[blocks, K]``, searched from ``start``, and its objective."""
        h = self.under(setpoints, extra_starts=(start,) if whole else None)
        _, one, batch, _ = self.opt._solve_objectives(h)
        heat, status, objective = self.opt._solve_space(  # warm-started, it searches from ``start`` alone
            self.hot_water, None if whole else start, h, self.opt.model.params.max_electrical_power, start, start, one, batch)
        if status.startswith("failed"):
            raise RuntimeError(f"the room plan's pump solve {status}")
        return heat, objective

    def scores(self, heat: np.ndarray, setpoints: np.ndarray) -> np.ndarray:
        """The objective of ``heat`` under each of ``setpoints``, ``[B, blocks, K]``."""
        rows = np.broadcast_to(heat, (len(setpoints), len(heat)))
        return np.asarray(self.opt._solve_objectives(self.under(setpoints))[2](rows, self.hot_water, self.opt._space_avail))

    def _rooms(self, h: Any, heat: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Every room's air and every node's temperature through the day, ``[..., n + 1]``."""
        walk = self.opt._zone_walk(h, heat, self.hot_water)
        assert walk is not None  # a house with a room chosen for control has zone groups
        return walk[0], np.concatenate([walk[0], walk[1][self.slabs]])

    def warmest(self, heat: np.ndarray) -> np.ndarray:
        """Each room's highest temperature in each block under ``heat`` and the thermostats as found, ``[blocks, K]``."""
        air = self._rooms(self.under(self.ceilings.found), heat)[0][:, 1:]
        return np.array([air[:, self.block == b].max(axis=1) for b in range(len(self.ceilings.found))])

    def played(self, heat: np.ndarray, setpoints: np.ndarray, moved: tuple[int, float] | None = None) -> tuple[float, np.ndarray]:
        """What the day costs without its credit for heat left over, and where each node ends; with node ``moved[0]`` started ``moved[1]`` K off."""
        h = self.under(setpoints)
        if moved is not None:
            p, (node, kelvin) = self.opt.model.params, moved
            air, slab = (np.array(t, dtype=float) for t in zone_temperatures(p, h.initial_state))
            if node < len(air):
                air[node] += kelvin
            else:
                slab[self.slabs[node - len(air)]] += kelvin
            h = replace(h, initial_state=with_zone_temperatures(p, h.initial_state, air, slab))
        score = slot_drivers.scored(self.opt._solve_objectives(h)[1], heat, self.hot_water, self.opt._space_avail)
        return score.total - score.terms[("end_heat", "")], self._rooms(h, heat)[1][:, -1]

    def plan(self, choice: Choice) -> RoomPlan:
        """``choice`` by the horizon's steps, with what the pump would have to be told."""
        setpoints, shift = None, None
        if choice.ceilings is not None:
            h, model, setpoints = self.under(choice.ceilings), self.opt.model, choice.ceilings[self.block]
            heat_kw = nzone_pump_heat(model, choice.heat[None], (choice.heat + self.hot_water)[None], WeatherSeries.from_horizon(h)).known
            air, nodes = self._rooms(h, choice.heat)
            assert heat_kw is not None  # no valve throttles here, so no tank is read
            shift = command_shift(model, h.rooms, heat_kw[:, 0], air, nodes[zone_arrays(model.params.zones).heated])
        return RoomPlan(self.h.start_time, self.h.dt, choice.heat, setpoints, choice.gain, shift)


class _Planned(Exception):
    """Carries the finished run out of ``optimize``, as ``whatif.reference_cost`` carries its price."""


def _in_its_place(ask: Ask, optimizer: HeatPumpOptimizer, h: Any, planner: Any) -> NoReturn:
    """The run, in the place of the live solve's descent on its own horizon ``h``. The first run of a day searches whole."""
    day, heat, ceilings, whole = Day(optimizer, h, ask), ask.heat, None, True
    if ask.last is not None:
        whole = ask.last.start.date() != h.start_time.date()
        heat, by_step = ask.last.moved_on(h.start_time, h.n_steps)
        if by_step is not None:
            ceilings = by_step[np.unique(day.block, return_index=True)[1]]
    raise _Planned(day.plan(choose(day, heat, ceilings, whole)))


def plan_rooms(optimizer: HeatPumpOptimizer, inputs: SolveInputs, ask: Ask) -> RoomPlan:
    """One run on the live solve's own ``inputs``. Picklable, for the worker process."""
    try:
        optimizer.optimize(inputs=replace(inputs, instead=partial(_in_its_place, ask)))
    except _Planned as done:
        plan: RoomPlan = done.args[0]
        return plan
    raise RuntimeError("the solve ended before the room plan was made")


@dataclass
class RoomShadow:
    """One coordinator's last run, in memory: a restart begins with a whole search."""

    plan: RoomPlan | None = None
    #: Why there are no ceilings: ``refusal``'s, ``shortened_plan``, ``too_slow``, ``no_gain``, or the fault of a run that
    #: failed; None while there are, or nothing ran yet.
    reason: str | None = None
    #: The day and block the last finished run belongs to.
    block: Any = None
    #: Runs that failed in a row, and the start of the last of them.
    failed: tuple[int, Any] = (0, None)
    #: The last setpoint each group reported, for a thermostat that falls silent.
    setpoints: dict[str, float] = field(default_factory=dict)
    #: By day, whether a plan had ceilings on it: a good day for ``bare_valves``, which wants most of the last ones good before anything is steered.
    days: dict[date, bool] = field(default_factory=dict)
    #: What the valves without a thermostat would be told, by group; empty without one.
    valves: dict[str, Any] = field(default_factory=dict)


_SHADOWS: WeakKeyDictionary[Any, RoomShadow] = WeakKeyDictionary()


def _remembered(shadow: RoomShadow, groups: Sequence[ZoneGroupSpec], read: Sequence[Thermostat]) -> tuple[Thermostat, ...]:
    """``read``, each group that does not tell its setpoint at the last one it reported whole, else at what it does tell."""
    shadow.setpoints |= {g.group_id: t.setpoint_c for g, t in zip(groups, read) if (t.answers or t.stale) and t.setpoint_c is not None}
    return tuple(t if t.answers or t.stale else t._replace(setpoint_c=shadow.setpoints.get(g.group_id, t.setpoint_c)) for g, t in zip(groups, read))


def _spent(shadow: RoomShadow, start: Any, block: Any) -> bool:
    """Whether this cycle's turn is left to others: the block has had its run, or the runs that failed have a pause."""
    row, last = shadow.failed
    return shadow.block == block or row > 0 and 0.0 <= utc_elapsed_seconds(start, last) < 3600.0 * min(_PAUSE_H * 2 ** (row - 1), _LONGEST_PAUSE_H)


def _as_used(group: ZoneGroupSpec, bare: BareReading, ceiling_c: float | None, least_c: float) -> bare_valves.BareRoom:
    """The room as if a person had accepted each of its valves: what the limits say is worth showing before anyone has."""
    slot = group.actuation_slot
    assert slot is not None  # ``bare_valved``
    valves = [bare_valves.Valve(entity, "", valve.kind or "", valve.opening_pct) for entity, valve in zip(slot.valve_entities, bare.valves)]
    return bare_valves.BareRoom(tuple(v._replace(accepted=bare_valves.acceptance(v)) for v in valves), slot.min_flow_share, bare.air_c, bare.still_hours, ceiling_c, least_c)


def _judged(shadow: RoomShadow, record: SolveRecord, ask: Ask, plan: RoomPlan) -> dict[str, Any]:
    """What each valve without a thermostat would be told now, had a person accepted it and begun early; and what that person reads first."""
    now, rooms, others, own = plan.start, {}, [], zone_configs(record.config)
    for k, (group, found) in enumerate(zip(record.params.zone_groups, ask.thermostats)):
        if found.bare is None or any(v.kind is None for v in found.bare.valves):
            others.append(group)
            continue
        ceiling = None if plan.ceilings is None else float(plan.ceilings[0, k])
        rooms[group.group_id] = group.label, _as_used(group, found.bare, ceiling, own[k].get_temp_bounds(now.hour + now.minute / 60.0, when=now)[0])
    coldest = coldest_ahead(ask.outlook, now)
    house = bare_valves.House(now, coldest, _room_count(others), sum(map(_radiators, others)), shadow.days, bare_valves.EARLY_START)
    orders = bare_valves.judge(house, [room for _, room in rooms.values()])
    return {group_id: {"order": order.opening_pct, "reason": order.reason, "coldest_ahead": coldest, "lowest_opening": [may(v.kind, False, coldest).opening_pct for v in room.valves],
                       "warning": [bare_valves.warning(v, v.entity_id, label, now) for v in room.valves]}
            for (group_id, (label, room)), order in zip(rooms.items(), orders)}


def _keep(shadow: RoomShadow, record: SolveRecord, ask: Ask, plan: RoomPlan) -> None:
    """Remember a finished run: its plan, whether its day was good, and what the valves without a thermostat would be told."""
    gained, today = plan.ceilings is not None, plan.start.date()
    shadow.plan, shadow.reason = plan, None if gained else "no_gain"
    shadow.days = {day: good for day, good in shadow.days.items() if (today - day).days < bare_valves.OF_DAYS} | {today: gained or shadow.days.get(today, False)}
    shadow.valves = _judged(shadow, record, ask, plan)


async def review(
    owner: Any, gate: solve_gate.SolveGate, record: SolveRecord, live: Any, config: EntryConfig, cooling: bool,
    read: Callable[[], Sequence[Thermostat]], tell: Callable[[], Awaitable[Any]], run: Callable[..., Awaitable[RoomPlan]],
    outlook: Callable[[], Outlook] = lambda: NO_OUTLOOK,
) -> None:
    """Plan the rooms once in this block of the day, behind the published ``live`` plan that ``record`` made.

    The block is spent by a run that finished, or that took the whole interval. One that another ask ended is
    tried again next cycle, and one that failed after a pause that grows, which leaves the turn to the what-ifs behind it.
    ``run`` carries :func:`plan_rooms` to the worker.
    """
    if not any(map(steered, record.params.zone_groups)):
        return
    shadow = _SHADOWS.setdefault(owner, RoomShadow())
    shortened = record.inputs.limits.work_budget is not None
    if (why := refusal(record.params, config, cooling=cooling) or ("shortened_plan" if shortened else None)) is not None:
        shadow.reason = why
        return
    start = record.inputs.start_time
    assert start is not None  # the live solve's record always names it
    block = (start.date(), start.hour // BLOCK_HOURS)
    if _spent(shadow, start, block) or not solve_gate.admit_yielding(gate):
        return
    await solve_gate.Turn().announce(tell)
    ask = _ask(live, _remembered(shadow, record.params.zone_groups, read()), shadow.plan, outlook() if any(map(bare_valved, record.params.zone_groups)) else NO_OUTLOOK)
    try:
        plan = await solve_gate.until_asked(gate, run(plan_rooms, HeatPumpOptimizer(ThermalModel(record.params), record.config), record.inputs, ask))
    except asyncio.CancelledError:
        if not gate.trailing and gate.what_if is not None and gate.what_if.expired():
            shadow.block, shadow.reason = block, "too_slow"
        raise
    except Exception as err:  # noqa: BLE001 - it is no one's plan: its fault counts towards no failure of the live solve
        _LOGGER.debug("The room plan failed: %s", err)
        shadow.failed, shadow.reason = (shadow.failed[0] + 1, start), f"{type(err).__name__}: {err}"
        return
    if plan is not None:
        shadow.failed, shadow.block = (0, None), block
        _keep(shadow, record, ask, plan)


def _series(values: np.ndarray) -> list[float]:
    return [round(float(v), 2) for v in values]


def diagnostics_view(owner: Any, groups: Sequence[ZoneGroupSpec]) -> Mapping[str, Any] | None:
    """The last run as diagnostics show it; None for a house without a room chosen for control, or before its first look."""
    if (shadow := _SHADOWS.get(owner)) is None or not any(map(steered, groups)):
        return None
    plan = shadow.plan
    shown: dict[str, Any] = {"reason": shadow.reason, "room_ceilings": None, "room_gain": None, "command_shift": None, "planned_at": None}
    if shadow.valves and plan is not None:
        shown |= {"valves_without_thermostat": shadow.valves, "early_start_warning": bare_valves.EARLY_WARNING,
                  "good_days": bare_valves.good_days(shadow.days, plan.start.date())}
    if plan is None:
        return shown
    ceilings = None if plan.ceilings is None else {
        g.group_id: _series(series) for g, series in zip(groups, plan.ceilings.T) if np.isfinite(series).all()}
    return {**shown, "room_ceilings": ceilings, "room_gain": round(plan.gain, 3), "planned_at": plan.start.isoformat(),
            "command_shift": None if plan.command_shift is None else _series(plan.command_shift)}
