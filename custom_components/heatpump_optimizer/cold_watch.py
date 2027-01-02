"""The cold alarm's rule: a measured room that stays too cold. Pure; the notifier owns the state and stores it.

It stands when a thermometer has read more than ``BELOW_K`` under the floor for over ``HOLD``, with no silence over
``LAPSE``, and the room is not rising. It ends within ``CLEAR_K`` of the floor. Airing, a defrost or hot water end
within the hold; a room that gains heat needs no alarm; a plan's value is no evidence, so none reaches this module.

A floor that rises (a return from away, a holiday date that ends, a raised minimum) is no fault, and how long the
house takes to follow is the house's own. So an older, lower floor counts on until the room is back at the one in
force, for ``FLOOR_MEMORY`` at most, and only while the room is on its way: once the floor has stood for ``STALLED``
and the room has gained nothing in that time, nothing heats it.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta
from typing import Any, Final, NamedTuple

from .drift import age_seconds, stored_instant

BELOW_K: Final = 2.0
CLEAR_K: Final = 0.5
#: The least gain that counts as a rise, K: over a thermometer's tenth and its noise.
RISING_K: Final = 0.2
HOLD: Final = timedelta(hours=4)
#: The longest gap between two readings that are one cold spell: past the longest cycle, 120 min.
LAPSE: Final = timedelta(hours=3)
FLOOR_MEMORY: Final = timedelta(days=5)
#: 24 h takes a healthy house's cold spell for a stall (one in 100 houses with weekday absences, in three winters of four).
STALLED: Final = timedelta(hours=36)
#: The floor is read down to this step, K, the one a minimum temperature is chosen in. The mold guard's floor follows
#: the outdoor reading, and each new floor is kept and stored.
FLOOR_STEP_K: Final = 0.5

Series = tuple[tuple[datetime, float], ...]


class Cold(NamedTuple):
    """The watch's state."""

    #: each floor of the memory with when it was last in force, the one in force last
    floors: Series = ()
    #: the readings of the last ``HOLD``; the last ones read, while the thermometer is silent
    readings: Series = ()
    #: cold since, without a break, an Off window or a silence over ``LAPSE``
    since: datetime | None = None
    standing: bool = False
    #: when the room last gained ``RISING_K`` under the floor in force, and what it read
    gained: tuple[datetime, float] | None = None


def _last(series: Series, now: datetime, span: timedelta) -> Series:
    """The part of ``series`` within ``span``. A stamp ahead of the clock has no age, and is dropped."""
    return tuple(s for s in series if timedelta(0) <= now - s[0] <= span)


def _floors_kept(
    was: Cold, now: datetime, room_c: float | None, floor_c: float,
) -> tuple[Series, tuple[datetime, float] | None]:
    """``Cold.floors`` and ``Cold.gained`` with ``floor_c`` in force now: an older floor goes once the room is back or has stalled."""
    floors = (*(f for f in _last(was.floors, now, FLOOR_MEMORY) if f[1] != floor_c), (now, floor_c))
    gained = was.gained if was.floors and was.floors[-1][1] == floor_c else None
    if room_c is None:
        return floors, gained
    if gained is None or age_seconds(gained[0], now) is None or room_c >= gained[1] + RISING_K:
        gained = (now, room_c)
    excused = room_c < floor_c - CLEAR_K and now - gained[0] < STALLED
    return floors if excused else floors[-1:], gained


def step(was: Cold, now: datetime, room_c: float | None, floor_c: float | None, heat_allowed: bool = True) -> Cold:
    """One cycle. ``room_c`` is a reading of this cycle, never a plan's or a held value; ``floor_c`` is the floor in
    force, None where no mode holds one; ``heat_allowed`` is False in the owner's own Off windows."""
    if floor_c is None:
        return Cold()
    floors, gained = _floors_kept(was, now, room_c, math.floor(floor_c / FLOOR_STEP_K) * FLOOR_STEP_K)
    if room_c is None:  # nothing measured: nothing starts, fires or ends
        return was._replace(floors=floors, gained=gained)
    floor = min(c for _, c in floors)
    earlier = _last(was.readings, now, HOLD)
    readings = (*earlier, (now, room_c))
    if was.standing:
        return Cold(floors, readings, None, room_c < floor - CLEAR_K, gained)
    if room_c >= floor - BELOW_K or not heat_allowed:
        return Cold(floors, readings, gained=gained)
    since = was.since if was.since is not None and measured(was, now) and age_seconds(was.since, now) is not None else now
    rising = room_c >= min(c for _, c in readings) + RISING_K
    return Cold(floors, readings, since, now - since > HOLD and not rising, gained)


def measured(cold: Cold, now: datetime) -> bool:
    """Whether the thermometer has been read within ``LAPSE`` of ``now``."""
    return bool(_last(cold.readings[-1:], now, LAPSE))


def needed(cycle: timedelta) -> timedelta:
    """The stretch without an Off window, which sets the clock back, that every day needs for a dead pump to be found:
    the hold, with one cycle to read and one to be past it."""
    return HOLD + 2 * cycle


def worth_keeping(was: Cold, now: Cold) -> bool:
    """Whether a restart would lose something: always while the house turns cold, else when what is kept changed."""
    return now.since is not None or (was.standing, was.since is None, [c for _, c in was.floors]) != (
        now.standing, True, [c for _, c in now.floors])


def dump(cold: Cold) -> dict[str, Any]:
    """``cold`` as the store holds it."""
    def rows(series: Series) -> list[list[Any]]:
        return [[at.isoformat(), c] for at, c in series]
    return {"floors": rows(cold.floors), "readings": rows(cold.readings), "standing": cold.standing,
            "since": cold.since and cold.since.isoformat(), "gained": rows((cold.gained,) if cold.gained else ())}


def _instant(raw: Any) -> datetime:
    """A stored time; what is none is refused."""
    at = stored_instant(raw)
    if at is None:
        raise ValueError(f"not a time: {raw}")
    return at


def revive(raw: Any, now: datetime) -> Cold:
    """What :func:`dump` wrote, or a fresh start for anything else. The newest floor counts as in force until ``now``."""
    def series(rows: Any) -> Series:
        return tuple((_instant(at), float(c)) for at, c in rows)
    try:
        floors, gained = series(raw["floors"]), series(raw["gained"])
        return Cold((*floors[:-1], *((now, c) for _, c in floors[-1:])), series(raw["readings"]),
                    _instant(raw["since"]) if raw["since"] else None, raw["standing"] is True, gained[0] if gained else None)
    except (KeyError, TypeError, ValueError):
        return Cold()
