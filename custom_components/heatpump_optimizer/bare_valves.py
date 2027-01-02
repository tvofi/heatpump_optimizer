"""Rooms whose valve has no thermostat: what each valve is told, when it counts as proven, and what a person is told first.

Such a valve stays where it was put. While it is turned down its room gets little heat or none, and if Home Assistant stops, nobody opens it.
So how far it may close follows the weather (``rooms.may``), how many at once follows the house (``room_law.lowered``), and only a valve
that was seen to open by itself (:func:`proven`) is free of the weather. Nothing is told before a person has accepted :func:`warning`.

:func:`judge` is the whole rule for one moment: the house and its rooms in, one :class:`Order` a room out. It writes nothing and
remembers nothing. Today ``room_alloc`` asks it behind each room plan and diagnostics show the answer; whoever
writes to the valves asks the same function.

Pure: no Home Assistant import, no clock, no state.
"""
from __future__ import annotations

import hashlib
import math
from collections.abc import Mapping, Sequence
from datetime import date, datetime
from typing import NamedTuple

import numpy as np

from .drift import utc_elapsed_seconds
from .room_law import BAND_K, lowered
from .rooms import AHEAD_HOURS, LOWER_FROM_C, OPEN, VERY_COLD_C, may, very_cold

#: Percent open from which a valve counts as open. A device rounds: what it reports may be :data:`ROUNDING_PCT` off.
OPEN_PCT, ROUNDING_PCT = 75.0, 2.0
#: Hours without a change in a room's reading after which it is no news: a frozen sensor still reports.
NEWS_HOURS = 2.0
#: Hours in which a valve left alone has to open by itself.
OPENS_WITHIN_HOURS = 2.0
#: Days after which a proven valve is left to open by itself once more.
REPEAT_DAYS = 30
#: Percent of charge under which a valve on a battery is not proven: a flat battery is the failure no test shows.
LEAST_BATTERY_PCT = 20.0
#: Room control starts after so many good days of the last so many: a day on which the plan gained by its ceilings.
GOOD_DAYS, OF_DAYS = 7, 10


# -- Proven to open by itself --


class Silence(NamedTuple):
    """One time a lowered valve was left alone: from when, how far it was down, and what came of it."""

    began: datetime  #: no order since; after a power cut, when the power was back
    lowest_pct: float
    opened: datetime | None
    opened_pct: float | None
    ordered: bool  #: Home Assistant sent it an order meanwhile
    pipe_warm: bool = False  #: a person felt it after it had opened
    power_cut: bool = False  #: a person cut its power, or took its battery out, right after it was lowered


class Proof(NamedTuple):
    """The evidence for one valve, as it was taken; :func:`proven` judges it anew each time."""

    entity_id: str
    registry_id: str
    opens_itself: bool  #: the person says that what opens it is set in the valve or its relay, not in Home Assistant or a hub
    alone: Silence
    cut: Silence
    repeated: Silence | None = None  #: the last monthly one


class Valve(NamedTuple):
    """One valve without a thermostat, and what is known of it."""

    entity_id: str
    registry_id: str
    kind: str  #: a key of ``rooms.LOWER_FROM_C``
    opening_pct: float | None  #: None while it does not answer
    on_battery: bool = True
    battery_pct: float | None = None
    accepted: Acceptance | None = None
    proof: Proof | None = None


def _opened_itself(one: Silence, kind: str, now: datetime) -> bool:
    if one.opened is None or one.opened_pct is None or one.ordered:
        return False
    took = utc_elapsed_seconds(one.opened, one.began) / 3600.0
    down = one.lowest_pct <= may(kind, True, None).opening_pct + ROUNDING_PCT
    return down and 0.0 <= took <= OPENS_WITHIN_HOURS and one.opened_pct >= OPEN_PCT and utc_elapsed_seconds(now, one.opened) >= 0.0


def proven(valve: Valve, now: datetime) -> bool:
    """Whether ``valve`` opens by itself when nobody steers it: left alone, and again after its power was cut, each time with a warm pipe.

    The last monthly repeat must have shown it too, and a valve on a battery must report its charge."""
    proof, charged = valve.proof, not valve.on_battery or (valve.battery_pct is not None and valve.battery_pct >= LEAST_BATTERY_PCT)
    if proof is None or not charged or not proof.opens_itself or (proof.entity_id, proof.registry_id) != (valve.entity_id, valve.registry_id):
        return False
    alone, cut, again = proof.alone, proof.cut, proof.repeated
    return (all(one.pipe_warm and _opened_itself(one, valve.kind, now) for one in (alone, cut)) and cut.power_cut and not alone.power_cut
            and (again is None or _opened_itself(again, valve.kind, now)))


def _repeat_due(proof: Proof, now: datetime) -> bool:
    last = (proof.repeated or proof.cut).opened
    return last is not None and utc_elapsed_seconds(now, last) >= REPEAT_DAYS * 86400.0


# -- What a person is told, and accepts --

_STAYS = {
    "position": ("{valve} stays where it is when nobody steers it.", "is turned down", "gets only part of its heat"),
    "switch": ("{valve} stays shut if it is shut when nobody steers it. It has not been shown to open by itself.", "is shut", "gets no heat"),
}
#: The simulated house by kind of valve, its door shut, and the limits these figures belong to. First degC after a day, three days and two weeks at
#: ``LOWER_FROM_C``. Then for a stop between October and April from which the weather went on: one in so many under 5 degC within two weeks, and the
#: coldest, degC. Half of the rooms shut, or all at 25 % through an equal percentage valve.
FIGURES = {"position": ((2.0, 168), (10, 6, 5), (6, 0)), "switch": ((5.0, 168), (11, 7, 6), (3, 3))}
_LOWERS = {
    "position": "When it is {from_c:.0f} °C or warmer, now and in the forecast for the next {days:.0f} days, this integration turns the valve down to {mild:.0f} % open at the lowest. "
                "Otherwise it stays at least {cold:.0f} % open. Below {very:.0f} °C at most half of the rooms are turned down at the same time. That helps the other rooms, not {{room}}.",
    "switch": "This integration shuts the valve only when it is {from_c:.0f} °C or warmer, now and in the forecast for the next {days:.0f} days, "
              "and never more than half of the house's radiators at the same time.",
}
_WARNING = (
    "{stays} If Home Assistant stops, the valve's battery or radio dies, or this integration is removed while the valve {down}, {{room}} {heat} until someone opens the valve. "
    "If it then turns cold outdoors, the room can freeze, and water pipes in it too. Less water may also flow through the heat pump, which can stop it.",
    "{lowers}",
    "In simulated houses such a room, with its door shut, was at {day} °C after one day, {three} °C after three days and {weeks} °C after two weeks when it stayed {from_c:.0f} °C outdoors. "
    "When the weather went on as it does between October and April, about one room in {one_in} was below 5 °C within two weeks, and the coldest was at {coldest} °C. "
    "A forecast that is too warm makes it worse. Your room can become colder than that.",
    "Find out how to open this valve by hand before you go on. Do not go away in winter without someone who can.",
    "I have read this and accept it for {{valve}}.",
)
_PROVEN = (
    "{valve} opened by itself {minutes:.0f} minutes after this integration fell silent, and again after its power was cut. It may now be turned down in any weather. "
    "If the valve or its relay breaks while it is turned down, {room} can still freeze, and water pipes in it too. Test again if you change the valve, the relay or its settings.",
)
EARLY_WARNING = (
    f"Room control normally starts after {GOOD_DAYS} good days of the last {OF_DAYS}: days on which the plan would have gained by it. You start it before that. "
    "Nothing has shown yet that it helps in this house, and a wrong sensor or a wrong valve has not been found out yet. Rooms can become too cold. "
    "How far and how many valves may close stays as it is: starting early lifts none of those limits.",
    "I have read this and want to start now.",
)


def _warning(kind: str) -> tuple[str, ...]:
    stays, down, heat = _STAYS[kind]
    _, (day, three, weeks), (one_in, coldest) = FIGURES[kind]
    told = {"from_c": LOWER_FROM_C[kind], "days": AHEAD_HOURS / 24, "very": VERY_COLD_C, "mild": may(kind, True, None).opening_pct, "cold": may(kind, False, None).opening_pct}
    return tuple(part.format(stays=stays, down=down, heat=heat, lowers=_LOWERS[kind].format(**told), day=day, three=three, weeks=weeks, one_in=one_in, coldest=coldest, **told)
                 for part in _WARNING)


def warning(valve: Valve, name: str, room: str, now: datetime) -> tuple[str, ...]:
    """What a person reads about ``valve`` by paragraph: before it is used, where the last one is ticked; and once it is proven, when that yes stands."""
    if (proof := valve.proof) is not None and proof.alone.opened is not None and proven(valve, now):
        return tuple(part.format(valve=name, room=room, minutes=utc_elapsed_seconds(proof.alone.opened, proof.alone.began) / 60.0) for part in _PROVEN)
    return tuple(part.format(valve=name, room=room) for part in _warning(valve.kind))


def words_version(words: Sequence[str]) -> str:
    """Which words were accepted. A moved limit changes the words, so it asks again."""
    return hashlib.sha256("\n".join(words).encode()).hexdigest()[:12]


class Acceptance(NamedTuple):
    """One person's yes: to which words, and for which entity. For an early start the entity and its registry id are empty."""

    entity_id: str
    registry_id: str
    words: str


def acceptance(valve: Valve) -> Acceptance:
    """The yes that lets ``valve`` be used: to today's words, for this entity and no other."""
    return Acceptance(valve.entity_id, valve.registry_id, words_version(_warning(valve.kind)))


EARLY_START = Acceptance("", "", words_version(EARLY_WARNING))


def good_days(days: Mapping[date, bool], today: date) -> int:
    """How many of the last :data:`OF_DAYS`, ``today`` among them, were good."""
    return sum(good for day, good in days.items() if 0 <= (today - day).days < OF_DAYS)


# -- What each valve is told --


class BareRoom(NamedTuple):
    """One room with valves and no thermostat. They move together."""

    valves: tuple[Valve, ...]
    flow_share: float  #: its part of the pump's least flow while open
    air_c: float | None
    still_hours: float | None  #: since the sensor's value last changed; None unknown
    ceiling_c: float | None  #: the plan's; None where it has none
    least_c: float  #: the lowest temperature wanted here
    is_lowered: bool = False  #: our last order turned it down
    held_open: bool = False  #: a limit opened it in this block of the day
    by_hand: bool = False  #: a person moved it, and that still stands


class House(NamedTuple):
    """What the rule asks about the house."""

    now: datetime
    coldest_c: float | None  #: ``rooms.coldest_ahead``
    other_rooms: int  #: the rooms without such a valve
    other_radiators: int  #: and their radiators, as many as are known
    days: Mapping[date, bool]  #: by day, whether it was good
    early: Acceptance | None = None  #: a person's yes to start before the good days
    stands_open: str | None = None  #: why every valve stands open now: off, cooling, a stale plan, free heat in the water


class Order(NamedTuple):
    """What the valves of one room are told: percent open by valve, or None for nothing at all; why; and whether it is sent again each cycle."""

    opening_pct: tuple[float, ...] | None
    reason: str
    repeat: bool = False


class _Known(NamedTuple):
    """One room as the rule sees it before the limits that count rooms."""

    room: BareRoom
    sure: bool  #: every valve of it is proven
    lowest_pct: tuple[float, ...]  #: how far each may be lowered now
    unused: str | None  #: why it gets no order
    stands_open: str | None  #: why it is open whatever its ceiling says
    stands_low: bool  #: as far as anyone can tell, it is turned down now

    @property
    def over_k(self) -> float:
        """Its air over its ceiling, kelvin; 0 where either is missing."""
        air, ceiling = self.room.air_c, self.room.ceiling_c
        return 0.0 if air is None or ceiling is None else air - ceiling

    @property
    def wants(self) -> bool:
        """Whether its ceiling asks for it to be turned down: from half a band over it until half a band under it."""
        if self.unused is not None or self.stands_open is not None:
            return False
        return self.over_k > -0.5 * BAND_K if self.room.is_lowered else self.over_k >= 0.5 * BAND_K

    @property
    def late(self) -> bool:
        """Turned down without being asked: a valve that is not ours to move, does not answer, or has not opened yet. It counts as it stands."""
        return self.stands_low and not self.wants

    def order_for(self, now: datetime, stays: bool) -> Order:
        """Its order, once it is known whether it ``stays`` lowered."""
        if self.unused is not None and (self.unused == "by_hand" or not self.room.is_lowered):
            return Order(None, self.unused)
        if not (self.wants and stays):
            why = self.unused or self.stands_open or ("limits" if self.wants else "under_ceiling")
            return Order((OPEN.opening_pct,) * len(self.room.valves), why)
        if self.sure and any(v.proof is not None and _repeat_due(v.proof, now) for v in self.room.valves):
            return Order(self.lowest_pct, "repeat_test")
        return Order(self.lowest_pct, "over_ceiling", self.sure)


def _unused(house: House, room: BareRoom) -> str | None:
    if any(v.accepted != acceptance(v) for v in room.valves):
        return "not_accepted"
    if good_days(house.days, house.now.date()) < GOOD_DAYS and house.early != EARLY_START:
        return "not_started"
    return "by_hand" if room.by_hand else None


def _answers(room: BareRoom) -> bool:
    return all(v.opening_pct is not None for v in room.valves)


def _is_news(room: BareRoom) -> bool:
    return room.air_c is not None and math.isfinite(room.air_c) and room.still_hours is not None and 0.0 <= room.still_hours < NEWS_HOURS


def _known(house: House, room: BareRoom) -> _Known:
    sure = [proven(v, house.now) for v in room.valves]
    lowest = tuple(may(v.kind, is_proven, house.coldest_c).opening_pct for v, is_proven in zip(room.valves, sure))
    low = any(room.is_lowered if v.opening_pct is None else v.opening_pct < OPEN_PCT - ROUNDING_PCT for v in room.valves)
    reasons = (("silent", not _answers(room)), ("too_cold", OPEN.opening_pct in lowest), ("no_news", not _is_news(room)), ("no_ceiling", room.ceiling_c is None),
               ("held_open", room.held_open))
    return _Known(room, all(sure), lowest, _unused(house, room), house.stands_open or next((why for why, holds in reasons if holds), None), low)


def _mixed_up(one: _Known) -> bool:
    """A room under its minimum behind valves that read open: sensors or valves are swapped, or one lies."""
    return one.room.air_c is not None and one.room.air_c < one.room.least_c and not one.stands_low


def judge(house: House, rooms: Sequence[BareRoom]) -> list[Order]:
    """What each of ``rooms`` is told now: turned down where it is over its ceiling, and only as far and as many as the limits allow.

    One room that is ``_mixed_up`` opens every valve: nobody knows which one is its own."""
    known = [_known(house, room) for room in rooms]
    if not known:
        return []
    if any(map(_mixed_up, known)):
        known = [one._replace(stands_open="cold_room") for one in known]
    # The house's other radiators are one more row, which is never lowered and answers to nobody.
    rows = [(one.wants or one.late, one.over_k, one.room.flow_share, len(one.room.valves), _unproven_switch(house, one), one.unused is None and not one.late and _answers(one.room)) for one in known]
    want, over_k, flow, radiators, unproven, answers = (np.array(column) for column in zip(*rows, (False, 0.0, 0.0, house.other_radiators, False, False)))
    count = len(rooms) + house.other_rooms
    most = np.array([count // 2 if very_cold(house.coldest_c) else count])
    down = lowered(want[:, None], over_k[:, None], flow, radiators, unproven, answers, most)[:, 0]
    return [one.order_for(house.now, bool(stays)) for one, stays in zip(known, down)]


def _unproven_switch(house: House, one: _Known) -> bool:
    return any(v.kind == "switch" and not proven(v, house.now) for v in one.room.valves)
