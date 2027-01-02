"""PROTOTYPE: a measured room that stays cold. Pure; the notifier owns the state and stores it."""
from __future__ import annotations
from datetime import datetime, timedelta
from typing import Any, NamedTuple

BELOW_K, CLEAR_K, RISING_K = 2.0, 0.5, 0.2
HOLD, SILENT, FLOOR_MEMORY = timedelta(hours=4), timedelta(hours=3), timedelta(days=5)


class Cold(NamedTuple):
    floors: tuple[tuple[datetime, float], ...] = ()    # (last in force at, floor)
    readings: tuple[tuple[datetime, float], ...] = ()  # the last HOLD
    since: datetime | None = None                      # cold without a break, an Off window or a silence over SILENT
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
    if room_c >= floor_c - CLEAR_K:  # the room is back at the floor in force: an older, lower one excuses nothing more
        floors = floors[-1:]
    floor = min(c for _, c in floors)
    readings = _last(was.readings, now, HOLD) + ((now, room_c),)
    if was.standing:
        return Cold(floors, readings, None, room_c < floor - CLEAR_K)
    if room_c >= floor - BELOW_K or not heat_allowed:
        return Cold(floors, readings)
    heard = bool(was.readings) and now - was.readings[-1][0] <= SILENT
    since = (was.since if heard else None) or now
    rising = room_c >= min(c for _, c in readings) + RISING_K
    return Cold(floors, readings, since, now - since > HOLD and not rising)


def worth_keeping(was: Cold, now: Cold) -> bool:
    """Whether a restart would lose something: always while the house is cold, else when the floors in memory changed."""
    return now.since is not None or (was.standing, was.since is None, [f[1] for f in was.floors]) != (
        now.standing, True, [f[1] for f in now.floors])


def dump(cold: Cold) -> dict[str, Any]:
    """``cold`` as the store holds it."""
    def series(rows: tuple[tuple[datetime, float], ...]) -> list[list[Any]]:
        return [[at.isoformat(), c] for at, c in rows]
    return {"floors": series(cold.floors), "readings": series(cold.readings), "standing": cold.standing,
            "since": cold.since and cold.since.isoformat()}


def load(raw: Any, now: datetime) -> Cold:
    """What :func:`dump` wrote, or a fresh start for anything else. The newest floor counts as in force until ``now``."""
    def series(rows: Any) -> tuple[tuple[datetime, float], ...]:
        return tuple((datetime.fromisoformat(at), float(c)) for at, c in rows)
    try:
        floors = series(raw["floors"])
        return Cold(floors[:-1] + tuple((now, c) for _, c in floors[-1:]), series(raw["readings"]), datetime.fromisoformat(raw["since"]) if raw["since"] else None, raw["standing"] is True)
    except (KeyError, TypeError, ValueError):
        return Cold()
