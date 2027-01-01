"""The day record: what the pump did, quarter by quarter, over the last two weeks.

One fixed ring of :data:`QUARTERS` quarter hours. Each column is one array made
whole when the record is, so the record never grows. Its facts arrive from the
places that own them: the runs from ``running_signal``'s edges, the reason from
the action as it is adopted, energy and cost from the settlement, temperatures
from the cycle's read. Nothing here is read by the plan or a learner.
"""
from __future__ import annotations

import logging
from array import array
from collections import deque
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.const import EVENT_HOMEASSISTANT_STOP

from . import running_signal
from .const import CONF_BUFFER_TANK_TEMP_ENTITY, CONF_DHW_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, DOMAIN
from .ledger import Metered, SettledPart, drawn
from .plan_step import PLAN_STEP_MINUTES
from .room_history import pack, unpack
from .store import QuarantiningStore, save_held

if TYPE_CHECKING:
    from .accuracy import AccuracySample
    from .inputs import InputReader

_LOGGER = logging.getLogger(__name__)

DAY_RECORD_STORE_VERSION = 1
STEP_S = PLAN_STEP_MINUTES * 60
QUARTERS = 14 * 24 * 3600 // STEP_S
#: Six hours of quarters: four writes a day, whatever the interval.
SAVE_EVERY = 6 * 3600 // STEP_S
NONE = -(2**31)
#: Column -> (units in one, lowest, highest stored). Codes index ``Ring.codes``.
#: Every column of one kind shares one row here.
COLUMNS: dict[str, tuple[int, int, int]] = {
    name: bounds for names, bounds in (
        ("on", (1, 0, STEP_S)), ("metered", (1, 0, 1)), ("space dhw", (10_000, 0, 10**9)),
        ("cost price", (100_000, NONE + 1, -NONE - 1)),
        ("room lower outdoor tank buffer", (100, -9000, 15000)), ("mode why_space why_dhw", (1, 0, 99)),
    ) for name in names.split()
}
#: The temperatures read from a sensor of their own.
SENSORS = {"lower": CONF_LOWER_FLOOR_TEMP_ENTITY, "outdoor": CONF_OUTDOOR_TEMP_ENTITY,
           "tank": CONF_DHW_TEMP_ENTITY, "buffer": CONF_BUFFER_TANK_TEMP_ENTITY}
#: A held value is read anew each cycle (two hours at most): one unheard for longer is not known to have held.
HELD_MAX_S = 3 * 3600.0
#: Facts waiting for the settlement that opens their rows: more than a day of them, whatever the interval.
WAITING = 512
WHY = ("mode", "why_space", "why_dhw")


def _empty() -> dict[str, array[int]]:
    return {name: array("i", [NONE]) * QUARTERS for name in COLUMNS}


@dataclass
class Ring:
    """The quarters ``(last - QUARTERS, last]``, quarter ``q`` (epoch seconds over STEP_S) at ``q % QUARTERS``."""

    last: int = 0
    cells: dict[str, array[int]] = field(default_factory=_empty)
    codes: list[str] = field(default_factory=list)

    def reach(self, q: int) -> bool:
        """Whether ``q`` has a row, opened (and every one skipped with it) when it is new."""
        for new in range(max(self.last + 1, q - QUARTERS + 1), q + 1):
            self._clear(new)
        self.last = max(self.last, q)
        return q > self.last - QUARTERS

    def _clear(self, q: int) -> None:
        for cells in self.cells.values():
            cells[q % QUARTERS] = NONE

    def end_at(self, q: int) -> None:
        """Drop the rows after ``q``: a clock that ran ahead stamped them."""
        for ahead in range(max(q + 1, self.last - QUARTERS + 1), self.last + 1):
            self._clear(ahead)
        self.last = min(self.last, q)

    def put(self, name: str, q: int, value: float | None, add: bool = False) -> None:
        scale, lo, hi = COLUMNS[name]
        if value is None or not lo <= (units := value * scale) <= hi:  # NaN fails too
            return
        held = self.cells[name][q % QUARTERS]
        self.cells[name][q % QUARTERS] = min(hi, round(units) + (held if add and held != NONE else 0))

    def code(self, text: Any) -> int | None:
        if not isinstance(text, str) or not text:
            return None
        if text not in self.codes:
            if len(self.codes) > COLUMNS["mode"][2]:
                return None
            self.codes.append(text)
        return self.codes.index(text)


def quarters(start: float, end: float) -> Iterator[tuple[int, float]]:
    """``(quarter, seconds)`` of ``[start, end)``, at most the ring's length."""
    start = max(start, end - QUARTERS * STEP_S)
    while start < end:
        q = int(start // STEP_S)
        edge = min(end, (q + 1) * float(STEP_S))
        yield q, edge - start
        start = edge


@dataclass
class Held:
    """A value in force since ``at`` (epoch s): credited to its quarters when the next one replaces it."""

    value: Any = None
    at: float = 0.0
    #: The open quarter, and the longest stretch one value has held in it.
    best: tuple[int, float] = (0, 0.0)

    def until(self, now: float) -> list[tuple[int, float, Any]]:
        known = self.value is not None and now - self.at <= HELD_MAX_S
        spans = [(q, s, self.value) for q, s in quarters(self.at, now)] if known else []
        self.at = now
        return spans

    def longest(self, q: int, seconds: float) -> bool:
        if q == self.best[0] and seconds <= self.best[1]:
            return False
        self.best = (q, seconds)
        return True


@dataclass
class DayRecord:
    store: QuarantiningStore[dict[str, Any]]
    ring: Ring = field(default_factory=Ring)
    run: Held = field(default_factory=Held)
    action: Held = field(default_factory=Held)
    waiting: deque[tuple[int, Any, float, Any]] = field(default_factory=lambda: deque(maxlen=WAITING))
    loaded: bool = False
    saved_at: int = 0

    def note_run(self, edge: running_signal.Edge) -> None:
        """One edge of the compressor: the stretch before it is known."""
        self.waiting.extend((q, self._ran, seconds, was) for q, seconds, was in self.run.until(edge[0].timestamp()))
        self.run.value = edge[1]

    def note_action(self, action: Mapping[str, Any] | None, at: datetime) -> None:
        """The action in force from ``at``; ``None`` leaves the one in force."""
        self.waiting.extend((q, self._acted, seconds, was) for q, seconds, was in self.action.until(at.timestamp()))
        if action is not None:
            self.action.value = (action.get("mode"), action.get("space_reason"), action.get("dhw_reason"))

    def _ran(self, q: int, seconds: float, on: bool) -> None:
        self.ring.put("on", q, seconds * on, add=True)

    def _acted(self, q: int, seconds: float, codes: tuple[Any, ...]) -> None:
        if self.action.longest(q, seconds):  # a quarter keeps the action that held it longest
            for name, code in zip(WHY, codes):
                self.ring.cells[name][q % QUARTERS] = NONE
                self.ring.put(name, q, self.ring.code(code))

    def _take_waiting(self, end: int) -> None:
        """Write what waited into the rows up to ``end``; a fact stamped after it came from a clock that ran ahead,
        unless it is of the quarter now open, which waits on."""
        kept = []
        for q, write, seconds, value in self.waiting:
            if q <= end and self.ring.reach(q):
                write(q, seconds, value)
            elif q == end + 1:
                kept.append((q, write, seconds, value))
        self.waiting.clear()
        self.waiting.extend(kept)

    def note_settled(self, sample: AccuracySample, parts: Sequence[SettledPart], metered: Metered | None,
                     export_price: float | None, reader: InputReader) -> None:
        """One settled interval: what the ledger booked, over its quarters, and the temperatures read at its
        close, in its last one. An unread sensor's cell stays empty."""
        pieces = [(piece.start.timestamp(), piece, part) for part in parts for piece in part.pieces if piece.start]
        if not pieces:
            return
        end = int(max(at + p.hours * 3600.0 - 1.0 for at, p, _ in pieces) // STEP_S)
        self.ring.end_at(end)
        for at, piece, _part in pieces:
            kw = metered.draw_kw if metered else 0.0
            one = SettledPart(_part.when, piece.hours, piece.spot, piece.fee, None, (piece,))
            (_, price, _surplus), = one.priced()
            paid = drawn(one.priced(), export_price, kw)[0]
            share = metered.dhw_share if metered else 0.0
            for q, seconds in quarters(at, at + piece.hours * 3600.0):
                if seconds < 1e-3 or not self.ring.reach(q):
                    continue
                kwh = kw * seconds / 3600.0
                self.ring.put("space", q, kwh * (1.0 - share), add=True)
                self.ring.put("dhw", q, kwh * share, add=True)
                self.ring.put("cost", q, kwh * paid, add=True)
                self.ring.put("price", q, price)
                self.ring.put("metered", q, float(sample.actual_power_kw is not None))
        for name, value in {"room": sample.actual_temp, **{n: reader.read(key).ok_value for n, key in SENSORS.items()}}.items():
            self.ring.put(name, end, value)
        self._take_waiting(end)


def stored(ring: Ring) -> dict[str, Any]:
    """The store document: from the first filled row to the last, one text per column."""
    rows = range(ring.last - QUARTERS + 1, ring.last + 1)
    filled = next((i for i, q in enumerate(rows) if any(c[q % QUARTERS] != NONE for c in ring.cells.values())), QUARTERS)
    return {"last": ring.last, "codes": list(ring.codes), "columns": {
        name: pack([None if (v := cells[q % QUARTERS]) == NONE else v for q in rows[filled:]])
        for name, cells in ring.cells.items()}}


def loaded(raw: Any) -> Ring:
    """The ring of a document; a column with a bad cell, or of another length than most, comes back empty."""
    ring = Ring()
    if not isinstance(raw, Mapping) or not isinstance(raw.get("last"), int) or raw["last"] < 0:
        return ring
    codes, columns = raw.get("codes"), raw.get("columns")
    if not isinstance(columns, Mapping) or not isinstance(codes, list) or not all(isinstance(c, str) for c in codes):
        return ring
    ring.last, ring.codes = raw["last"], list(codes[:100])
    for name, (_scale, lo, hi) in COLUMNS.items():
        text = columns.get(name)
        if not isinstance(text, str):
            continue
        width = min(QUARTERS, text.count(",") + 1)
        cells = unpack(text, (lo, len(ring.codes) - 1 if name in WHY else hi), width)
        for i, v in enumerate(cells or ()):
            if v is not None:
                ring.cells[name][(ring.last - width + 1 + i) % QUARTERS] = v
    return ring


_RECORDS: WeakKeyDictionary[Any, DayRecord] = WeakKeyDictionary()


def record_of(coord: Any) -> DayRecord:
    """The coordinator's record, made on first use."""
    rec = _RECORDS.get(coord)
    if rec is None:
        rec = _RECORDS[coord] = DayRecord(QuarantiningStore(
            coord.hass, DAY_RECORD_STORE_VERSION, f"{DOMAIN}_{coord.entry.entry_id}_day_record"))

        async def _stop(_event: Any, rec: DayRecord = rec) -> None:
            await _persist(rec)

        coord.entry.async_on_unload(coord.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stop))
        running_signal.subscribe(running_signal.signal_for(coord), rec.note_run)
    return rec


async def _load(rec: DayRecord) -> None:
    """The stored ring, with what was noted since the start laid on it."""
    fresh = rec.ring
    try:
        ring = loaded(await rec.store.async_load())
    except Exception as err:  # noqa: BLE001 - an unreadable record is read again next cycle
        _LOGGER.debug("Could not load the day record: %s", err)
        return
    for q in range(max(fresh.last - QUARTERS + 1, 0), fresh.last + 1):
        for name, cells in fresh.cells.items():
            if (v := cells[q % QUARTERS]) != NONE and ring.reach(q):
                ring.cells[name][q % QUARTERS] = (ring.code(fresh.codes[v]) or 0) if name in WHY else v
    rec.ring, rec.loaded, rec.saved_at = ring, True, ring.last


async def _persist(rec: DayRecord) -> None:
    if rec.loaded and await save_held(
            rec.store, "the day record", lambda: rec.store.async_save(stored(rec.ring))):
        rec.saved_at = rec.ring.last


async def async_note_cycle(coord: Any, now: datetime) -> None:
    """The cycle's step: the run and the action credited to now, and a save when one is due."""
    rec = record_of(coord)
    if not rec.loaded:
        await _load(rec)
    if (on := running_signal.running_now(running_signal.signal_for(coord))) is not None:
        rec.note_run((now, on))
    rec.note_action(None, now)
    if not 0 <= rec.ring.last - rec.saved_at < SAVE_EVERY:
        await _persist(rec)


async def async_flush(coord: Any) -> None:
    """The unload's save."""
    if (rec := _RECORDS.get(coord)) is not None:
        await _persist(rec)
