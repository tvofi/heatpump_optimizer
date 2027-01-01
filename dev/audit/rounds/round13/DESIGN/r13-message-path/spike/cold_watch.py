"""PROTOTYPE: a measured room that stays cold. Pure; the notifier owns the state and stores it."""
from __future__ import annotations
from datetime import datetime, timedelta
from typing import NamedTuple

BELOW_K, CLEAR_K, RISING_K = 2.0, 0.5, 0.2
HOLD, FLOOR_MEMORY = timedelta(hours=4), timedelta(hours=48)


class Cold(NamedTuple):
    floors: tuple[tuple[datetime, float], ...] = ()    # (last in force at, floor)
    readings: tuple[tuple[datetime, float], ...] = ()  # the last HOLD
    since: datetime | None = None
    standing: bool = False


def _last(series: tuple[tuple[datetime, float], ...], now: datetime, span: timedelta) -> tuple[tuple[datetime, float], ...]:
    return tuple(s for s in series if now - s[0] <= span)


def step(was: Cold, now: datetime, room_c: float | None, floor_c: float | None, heat_allowed: bool = True) -> Cold:
    """One cycle. ``room_c`` is a reading of this cycle, never a plan's or a held value; ``floor_c`` is the floor in
    force, None where no mode holds one; ``heat_allowed`` is False in the owner's own Off windows."""
    if floor_c is None:
        return Cold()
    floors = tuple(f for f in _last(was.floors, now, FLOOR_MEMORY) if f[1] != floor_c) + ((now, floor_c),)
    if room_c is None:  # nothing measured: nothing starts, fires or ends
        return was._replace(floors=floors)
    floor = min(c for _, c in floors)
    readings = _last(was.readings, now, HOLD) + ((now, room_c),)
    if was.standing:
        return Cold(floors, readings, None, room_c < floor - CLEAR_K)
    if room_c >= floor - BELOW_K or not heat_allowed:
        return Cold(floors, readings)
    since = was.since or now
    rising = room_c >= min(c for _, c in readings) + RISING_K
    return Cold(floors, readings, since, now - since > HOLD and not rising)
