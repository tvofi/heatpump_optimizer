"""The room history's record (#3616, phase 3a): one ring per coordinator, its store.

The glue around ``room_history.py``'s pure ring and report: one record per
coordinator in a ``WeakKeyDictionary`` with its own ``QuarantiningStore``
(``duty_switch.py``'s pattern), loaded on first use, saved every
:data:`SAVE_EVERY_ROWS` closed rows, at unload and at Home Assistant's stop. An install with no room list
makes no record, no store file and no row.
"""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .room_history import History, House, Period, drop_ahead, identifiability_report, loaded, note, stored
from .rooms import RoomReading
from .store import QuarantiningStore, save_held

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

__all__ = ["House", "async_flush", "async_note_and_refresh", "async_note_cycle", "async_refresh_report", "identifiability_report", "record_of", "report_of"]

_LOGGER = logging.getLogger(__name__)

ROOM_HISTORY_STORE_VERSION = 1
#: Saved every 12th closed period (gap null rows are not counted). At a
#: 30-minute interval that is 6 h (four writes a day, not 48); at 60 or
#: 120 minutes it is 12 h or 24 h, and a crash loses at most that span.
SAVE_EVERY_ROWS = 12


@dataclass
class _Record:
    hass: HomeAssistant
    store: QuarantiningStore[dict[str, Any]]
    history: History = field(default_factory=History)
    period: Period | None = None
    loaded: bool = False
    unsaved: int = 0
    cached: tuple[tuple[int, int], dict[str, Any]] | None = None


_RECORDS: WeakKeyDictionary[Any, _Record] = WeakKeyDictionary()


def record_of(coord: Any) -> _Record | None:
    """The record, None until a cycle with a room list made one."""
    return _RECORDS.get(coord)


def _new_record(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> _Record:
    """An empty record over the entry's store, saved at Home Assistant's stop, which unloads no entry."""
    rec = _Record(hass, QuarantiningStore(
        hass, ROOM_HISTORY_STORE_VERSION, f"{DOMAIN}_{entry.entry_id}_room_history"))

    async def _stop(_event: Any) -> None:
        await _flush(rec)

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stop))
    return rec


def _record_for(coord: Any) -> _Record:
    rec = _RECORDS.get(coord)
    if rec is None:
        rec = _RECORDS[coord] = _new_record(coord.hass, coord.entry)
    return rec


async def _load(rec: _Record, now: datetime) -> None:
    """Read the stored ring; a failed read leaves the record unloaded, so the next cycle reads again.

    Rows the cycles note meanwhile are kept in memory and replaced by the read
    that lands: the stored ring is the longer record, and a save before that
    read would replace it (#4496; the store refuses one too).
    """
    try:
        raw = await rec.store.async_load()
    except Exception as err:  # noqa: BLE001 - an unreadable record is read again
        _LOGGER.debug("Could not load the room history: %s", err)
        return
    if rec.loaded:  # an overlapping read landed first and may hold a newer row
        return
    rec.history, rec.loaded = loaded(raw), True
    if ahead := drop_ahead(rec.history, int(now.timestamp()) // 60):
        _LOGGER.warning("Room history: %d stored row(s) are ahead of the clock; dropped", ahead)


async def _persist(rec: _Record) -> None:
    if await save_held(
        rec.store, "the room history", lambda: rec.store.async_save(lambda: stored(rec.history)),
    ):
        rec.unsaved = 0  # a failed save stays unsaved: saved on the next pass


async def async_note_cycle(
    coord: Any, now: datetime, readings: Sequence[RoomReading], house: House,
    controlled_entities: set[str] | frozenset[str] = (),
) -> None:
    """One cycle's step: nothing at all without a room list."""
    if not readings:
        return
    rec = _record_for(coord)
    if not rec.loaded:
        await _load(rec, now)
    rec.period, closed = note(rec.history, rec.period, int(now.timestamp()) // 60, readings, house, controlled_entities)
    rec.unsaved += closed
    if rec.unsaved >= SAVE_EVERY_ROWS:
        await _persist(rec)


async def _refresh(rec: _Record, run_report: Callable[[History], Awaitable[dict[str, Any]]]) -> None:
    key = (len(rec.history.times), rec.history.times[-1] if rec.history.times else 0)
    if rec.cached is None or rec.cached[0] != key:
        rec.cached = (key, await run_report(rec.history))


async def async_refresh_report(
    coord: Any, run_report: Callable[[History], Awaitable[dict[str, Any]]],
) -> None:
    """Recompute the cached identifiability report off the event loop when the ring changed (#4558)."""
    if (rec := _RECORDS.get(coord)) is not None and rec.loaded:
        await _refresh(rec, run_report)


async def async_note_and_refresh(
    coord: Any, now: datetime, readings: Sequence[RoomReading], house: House,
    run_report: Callable[[History], Awaitable[dict[str, Any]]],
    controlled_entities: set[str] | frozenset[str] = (),
) -> None:
    """Note one cycle of room history and refresh its report off the event loop (#4558)."""
    await async_note_cycle(coord, now, readings, house, controlled_entities)
    await async_refresh_report(coord, run_report)


async def _flush(rec: _Record) -> None:
    """Save what the last save missed; a record not yet read has nothing to save."""
    if rec.loaded and rec.unsaved:
        await _persist(rec)


async def async_flush(coord: Any) -> None:
    """The unload's save."""
    rec = _RECORDS.get(coord)
    if rec is not None:
        await _flush(rec)


def report_of(coord: Any) -> dict[str, Any] | None:
    """The cached report of ``coord``'s ring; never computes on the event loop (#4558)."""
    rec = _RECORDS.get(coord)
    return rec.cached[1] if rec is not None and rec.loaded and rec.cached is not None else None
