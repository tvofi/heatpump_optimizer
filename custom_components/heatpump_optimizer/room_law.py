"""What a room's thermostat does to the heat of a house without a throttling valve.

THE LAW. A thermostat opens by how far its setpoint, or the ceiling the plan
gives it, stands over the room: half open at the setpoint, and fully open or
closed half of ``BAND_K`` to either side (``openings``). Every reader of "how open"
asks that one function: the walk, the choice of ceilings and its judge
(``room_alloc``), and the command for the pump.

THE WATER. An open circuit takes heat by its conductance and by how much hotter
the water is than what it heats, so the pump's heat splits by water, not by
share. When a circuit closes, the others need hotter water for the same heat.
That costs the pump efficiency, and heat past the hottest flow is refused.

A VALVE WITHOUT A THERMOSTAT stays where it was told to stand. ``lowered`` says which of them may be turned
down at once, for the plan and for the house alike (``bare_valves.judge``).

It applies to a walk that carries a :class:`RoomLaw` (``WeatherSeries.rooms``), and
only ``room_alloc`` makes one. Without one no line here runs.

Pure: no Home Assistant import, and nothing here reads ``zone_physics`` at run
time, which imports this module.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from . import cop_law
from .valve_store import circuit_supply
from .zone_groups import ZoneArrays, sum_circuits

if TYPE_CHECKING:
    from .thermal_model import ThermalModel, ThermalParameters
    from .zone_physics import _Span, _SpanPlan

#: From closed to fully open, kelvin: a thermostatic valve's usual proportional band. A plan made for it lost at most 0.3 a
#: day to one twice as wide and to one that is nearly on and off.
BAND_K = 1.0
#: The coldest room a walk is kept monotone for, degC: the water's greatest pull on a thermostat.
COLDEST_ROOM_C = 15.0
#: The most the ceilings are lifted for the pump's least flow, kelvin: at it a room that is not overheated is fully open.
MOST_LIFT_K = 12.0
#: The conductance, kW/K, under which no circuit passes anything.
_SHUT = 1e-9


class ValveReading(NamedTuple):
    """One valve without a thermostat, as it reads now."""

    kind: str | None  #: ``position``, ``switch`` (only open or shut), or None for an entity that is neither
    opening_pct: float | None  #: percent open; None while it does not answer


class BareReading(NamedTuple):
    """A room whose valves have no thermostat: what steers them is ours (``bare_valves``)."""

    valves: tuple[ValveReading, ...]
    air_c: float | None = None  #: the room's own sensor
    still_hours: float | None = None  #: since that sensor's value last changed; None unknown


class Thermostat(NamedTuple):
    """What a zone group's thermostats said when they were read (``inputs.read_setpoints``)."""

    setpoint_c: float | None  #: the lowest setpoint among them; None where there is none or none has ever said
    answers: bool = True  #: False counts nothing towards the pump's least flow
    off: bool = False  #: closed, whatever its setpoint
    stale: bool = False  #: it would answer but for a fresh room temperature: what it is set to still holds
    bare: BareReading | None = None  #: in place of a thermostat, the valves that have none


class BareValves(NamedTuple):
    """The valves without a thermostat of one walk, by zone group; a ceiling lowers them instead of a setpoint.

    ``least`` is the share of its heat a lowered valve leaves at each step, ``[n, K]``, 1 where it may not be lowered (``rooms.may``);
    ``most`` the rooms that may be lowered at once at each step, ``[n]``. The rest is :func:`lowered`'s, ``[K]``.
    """

    bare: np.ndarray
    least: np.ndarray
    most: np.ndarray
    radiators: np.ndarray
    unproven: np.ndarray
    answers: np.ndarray


def lowered(
    want: np.ndarray, over_k: np.ndarray, flow: np.ndarray, radiators: np.ndarray, unproven: np.ndarray, answers: np.ndarray, most: np.ndarray,
) -> np.ndarray:
    """Which of the rooms that ``want`` it stay lowered, ``[K, b]``: a schedule of the plan or the house itself a column.

    Three limits hold at once. Of all ``radiators``, ``[K]``, at most half are shut by valves only open or shut and ``unproven``.
    At most ``most`` rooms, ``[b]``, are lowered. And what stands open carries the pump's least flow, ``flow`` being each room's part, 0 for a thermostat,
    which may close by itself. Until they do, the room coolest against its ceiling (``over_k``) opens, of those that help.
    One that does not ``answer`` cannot open, and counts as it stands.
    """
    down, every = want.copy(), radiators.sum()
    down[unproven & answers & (2 * radiators > every)] = False
    parts, shut = (flow * answers)[:, None], (radiators * unproven)[:, None]
    for _ in range(len(down)):
        half = 2 * sum_circuits(shut * down) > every
        beyond = half | (down.sum(axis=0) > most) | (sum_circuits(parts * ~down) < 1.0 - 1e-9)
        can = down & answers[:, None] & (unproven[:, None] | ~half)
        opens = beyond & can.any(axis=0)
        if not opens.any():
            break
        coolest = np.where(can, over_k, np.inf).argmin(axis=0)
        down[coolest[opens], np.flatnonzero(opens)] = False
    return down


class RoomLaw(NamedTuple):
    """The thermostats of one walk, in the zone groups' order.

    ``ceilings`` is the setpoint each acts on, degC, ``[n, K]`` or one plan of them a schedule, ``[B, n, K]``: infinite for a
    room without a thermostat, minus infinity for one that is off. ``uas`` is each circuit's conductance, kW/K. ``flow`` is the part
    of the pump's least flow each carries fully open, 0 for a thermostat that does not answer. ``ours`` are the rooms
    whose ceilings may be lifted for it.
    """

    ceilings: np.ndarray
    uas: np.ndarray
    flow: np.ndarray
    ours: np.ndarray
    valves: BareValves | None = None  #: None in a house where every valve has its thermostat

    def passes(self, steps: int | slice, setpoints: np.ndarray, air: np.ndarray) -> np.ndarray:
        """How open each circuit is at ``steps``, ``[K, b]``: :func:`openings`, which a valve without a thermostat meets as a room that is open or off.

        Such a valve goes between open and lowered around its ceiling, so over a while it passes what the band says and never under its
        ``least``. One that a limit keeps open is open."""
        if self.valves is None:
            return openings(setpoints, air, self.flow, self.ours)
        bare, valves = self.valves.bare, self.valves
        own, least = bare[:, None], valves.least[steps].T.reshape(len(bare), -1)
        want = own & (air > setpoints) & (least < 1.0)
        down = lowered(want, air - setpoints, np.where(bare, self.flow, 0.0), valves.radiators, valves.unproven, valves.answers, np.atleast_1d(valves.most[steps]))
        told = np.where(own, np.where(down, -np.inf, np.inf), setpoints)
        passing = np.where(want & ~down, 1.0, np.maximum(_opened(setpoints, air), least))
        return np.where(own, passing, openings(told, air, self.flow, self.ours & ~bare))

    def at(self, step: int, rows: np.ndarray) -> np.ndarray:
        """The setpoints at ``step`` for the schedules ``rows``, ``[K, b]``."""
        return self.ceilings[step][:, None] if self.ceilings.ndim == 2 else self.ceilings[rows, step].T

    @property
    def apart(self) -> np.ndarray | None:
        """What sets the schedules' thermostats apart, ``[B, n * K]`` with the steps in order; None where all share them."""
        return None if self.ceilings.ndim == 2 else self.ceilings.reshape(len(self.ceilings), -1)


def _opened(setpoints: np.ndarray, air: np.ndarray) -> np.ndarray:
    return np.minimum(np.maximum((setpoints - air) / BAND_K + 0.5, 0.0), 1.0)


def openings(setpoints: np.ndarray, air: np.ndarray, flow: np.ndarray, ours: np.ndarray) -> np.ndarray:
    """How open each circuit is, 0 to 1, ``[K, b]``, at the rooms' ``air`` temperatures.

    Where the open circuits carry less than the pump's least flow, the setpoints of ``ours`` are lifted by one common
    amount, the smallest that restores it, or by ``MOST_LIFT_K`` where none does. Arguments: :class:`RoomLaw`.
    """
    opened, parts = _opened(setpoints, air), flow[:, None]
    short = sum_circuits(parts * opened) < 1.0
    if not (ours.any() and short.any()):
        return opened
    low, high = np.zeros(air.shape[1]), np.full(air.shape[1], MOST_LIFT_K)
    for _ in range(14):  # halvings: the lift to a thousandth of a kelvin
        middle = 0.5 * (low + high)
        enough = sum_circuits(parts * _opened(setpoints + middle * ours[:, None], air)) >= 1.0
        low, high = np.where(enough, low, middle), np.where(enough, middle, high)
    return _opened(setpoints + np.where(short, high, 0.0) * ours[:, None], air)


def fastest_rate(p: ThermalParameters, zones: ZoneArrays, uas: np.ndarray) -> float:
    """The fastest rate at which a circuit's own opening moves what it heats, 1/h.

    The walk takes each sub-step's openings as they stood at its start. A radiator's thermostat reads the air it heats,
    so its draw falls with that air by the band too; a slab's reads the air over the slab, which one sub-step barely moves."""
    slope = np.where(zones.is_slab, 0.0, (p.flow_heat_c - COLDEST_ROOM_C) / BAND_K)
    beside = np.where(zones.is_slab, zones.k_slab, 0.0) + zones.conductance.sum(axis=1)
    return float(((uas * (1.0 + slope) + beside) / zones.c_node).max())


def open_span(span: _Span, now: np.ndarray, buffer: np.ndarray, plan: _SpanPlan, law: RoomLaw, books: dict[int, np.ndarray]) -> np.ndarray:
    """``zone_physics._direct_span`` under ``law``: the nodes ``[steps, N, b]``, and in ``books[0]`` the heat refused in each sub-step, added up.

    The pump makes its planned heat at the efficiency of the water the open circuits need: the plan's own times the
    lift factor there over the one where every circuit is open. That water is at least the curve's where the plan prices the curve.
    """
    p, uas, whole = plan.p, law.uas[:, None], float(sum_circuits(law.uas))
    after = np.empty((span.last - span.first, *now.shape))
    driven = np.empty((plan.n_nodes + len(plan.places), now.shape[1]))
    hottest = np.inf if plan.limits is None else plan.limits.ceiling_c
    reference = p.cop_flow_reference_temp
    for at, i in enumerate(range(span.first, span.last)):
        setpoints, pump_kw, free_kw = law.at(i, span.rows), plan.pump_heat.at(i, span.rows)(buffer), plan.sky.ext[i]
        planned = pump_kw + free_kw
        lift, curve = cop_law.carnot_law(p.cop_reference_temp, plan.sky.outdoor[i], reference), plan.curve[i]
        for _ in range(plan.n_sub):
            driven[:plan.n_nodes] = now
            node = driven[plan.places]
            passing = uas * law.passes(i, setpoints, now[:plan.n_air])
            total, held = sum_circuits(passing), sum_circuits(passing * node)
            open_ua, runs = np.maximum(total, _SHUT), total > _SHUT
            heat = planned
            if (total < whole).any():
                every = circuit_supply(planned, whole, sum_circuits(uas * node))
                water = np.where(runs, circuit_supply(planned, open_ua, held), every)
                here, there = (np.maximum(np.minimum(one, hottest), curve) for one in (water, every))
                at_open, at_all = (np.where(hot > reference, lift(hot), 1.0) for hot in (here, there))
                heat = np.where(water > every, pump_kw * (at_open / at_all), pump_kw) + free_kw
            most = np.maximum(total * hottest - held, 0.0) if np.isfinite(hottest) else heat
            taken = np.where(runs, np.minimum(heat, most), 0.0)
            driven[plan.n_nodes:] = passing * (circuit_supply(taken, open_ua, held) - node)
            books[0][at] += heat - taken
            now = np.einsum("kj,jb->kb", plan.laws[i], driven)
            now += plan.rise[i]
        after[at] = now
    return after


def command_shift(model: ThermalModel, law: RoomLaw, heat_kw: np.ndarray, air: np.ndarray, node: np.ndarray) -> np.ndarray:
    """How much hotter than today's command the water must be at each step for the open circuits to take the planned heat, K ``[n]``.

    ``heat_kw`` ``[n]`` is the plan's, ``air`` and ``node`` the walk's tracks of the rooms and of what the circuits heat, from where the day opens. Never under 0 or
    past the hottest flow, 0 where no heat is planned, and exactly 0 with every circuit open.
    """
    uas, hottest = law.uas[:, None], model.params.flow_heat_c
    air, node = (track[:, :len(heat_kw)] for track in (air, node))
    passing = uas * law.passes(slice(None), law.ceilings.T, air)
    every, total = circuit_supply(heat_kw, sum_circuits(uas), sum_circuits(uas * node)), sum_circuits(passing)
    shift = np.where(total > _SHUT, circuit_supply(heat_kw, np.maximum(total, _SHUT), sum_circuits(passing * node)), hottest) - every
    return np.asarray(np.where((heat_kw > 0.0) & ~(passing == uas).all(axis=0), np.clip(shift, 0.0, np.maximum(hottest - every, 0.0)), 0.0))


def priced_curve(model: ThermalModel, outdoor: Sequence[float]) -> list[float]:
    """The curve's water at each step, degC, where the plan already prices the pump's heat at it; minus infinity where it does not."""
    priced = model.params.flow_curve_cop and not model.params.cop_flow_carnot
    return [-np.inf if not priced or (curve := model.curve_flow_temp(out)) is None else curve for out in outdoor]


def lawful(rooms: Any, throttled: bool) -> RoomLaw | None:
    """The law a walk runs under: none behind a throttling valve, whose delivery it does not describe."""
    return None if throttled else rooms
