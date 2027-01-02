"""The day record: what the pump did, quarter by quarter, over the last two weeks.

One fixed ring of :data:`QUARTERS` quarter hours. Each column is one array made
whole when the record is, so the record never grows. Its facts arrive from the
places that own them: the runs from ``running_signal``'s edges, the reason from
the action as it is adopted, energy and cost from the settlement, temperatures
from the cycle's read. Nothing here is read by the plan or a learner, and a
fault in here stops at :func:`hear` or at the cycle step's own fence.
"""
from __future__ import annotations

import logging
from array import array
from collections import deque
from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime
from functools import partial
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import running_signal
from .const import CONF_BUFFER_TANK_TEMP_ENTITY, CONF_DHW_TEMP_ENTITY, CONF_INDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, DOMAIN
from .ledger import Metered, SettledPart, drawn
from .log_latch import log_held
from .plan_step import PLAN_STEP_MINUTES
from .room_history import pack, unpack
from .store import QuarantiningStore, save_held

if TYPE_CHECKING:
    from .accuracy import AccuracySample
    from .coordinator import HeatPumpOptimizerConfigEntry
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
        ("lap", (1, 0, 10**6)), ("on", (1, 0, STEP_S)), ("metered", (1, 0, 1)), ("space dhw", (10_000, 0, 10**9)),
        ("cost price", (100_000, NONE + 1, -NONE - 1)),
        ("room lower outdoor tank buffer", (100, -9000, 15000)), ("sun", (1, 0, 2000)), ("mode why_space why_dhw", (1, 0, 99)),
    ) for name in names.split()
}
#: A held value is read anew each cycle (two hours at most): one unheard for longer is not known to have held.
HELD_MAX_S = 3 * 3600.0
#: Facts waiting for the settlement that opens their rows: more than a day of them, whatever the interval.
WAITING = 512
#: What the record holds of an action while none runs.
NO_STEP = (None, None, None)
WHY = ("mode", "why_space", "why_dhw")
#: One action's three codes, in the order of ``WHY``.
Codes = tuple[Any, ...]


def _empty() -> dict[str, array[int]]:
    return {name: array("i", [NONE]) * QUARTERS for name in COLUMNS}


@dataclass
class Ring:
    """One row per quarter, ``q`` (epoch seconds over STEP_S) at ``q % QUARTERS``. Its ``lap`` cell, ``q // QUARTERS``,
    says which quarter it holds, so a row out of date is known by itself."""

    cells: dict[str, array[int]] = field(default_factory=_empty)
    codes: list[str] = field(default_factory=list)
    #: The newest quarter told, and the quarters that may still be added to.
    last: int = 0
    open: set[int] = field(default_factory=set)
    #: The quarter told last, and how long each action has held in it.
    tally: tuple[int, dict[Codes, float]] = field(default_factory=lambda: (0, {}))

    def has(self, q: int) -> bool:
        return self.cells["lap"][q % QUARTERS] == q // QUARTERS

    def recent(self) -> Ring:
        """The ring as a file holds it: without the rows older than two weeks before the newest. They stay in memory,
        where one on a wrong clock costs none, until their place is written over."""
        kept = [v != NONE and v * QUARTERS + place > self.last - QUARTERS for place, v in enumerate(self.cells["lap"])]
        cells = {name: array("i", [v if keep else NONE for v, keep in zip(column, kept)]) for name, column in self.cells.items()}
        return replace(self, cells=cells)

    def begin(self, q: int) -> None:
        """Make ``q`` writable: a quarter not open is begun anew in its place, and costs the one row there."""
        if q not in self.open:
            for cells in self.cells.values():
                cells[q % QUARTERS] = NONE
            self.cells["lap"][q % QUARTERS] = q // QUARTERS
            self.open.add(q)

    def put(self, name: str, q: int, value: float | None, add: bool = False) -> None:
        scale, lo, hi = COLUMNS[name]
        if value is None or not lo <= (units := value * scale) <= hi:  # NaN fails too
            return
        held = self.cells[name][q % QUARTERS]
        self.cells[name][q % QUARTERS] = max(lo, min(hi, round(units) + (held if add and held != NONE else 0)))

    def longest(self, q: int, seconds: float, action: Codes) -> bool:
        """Whether ``action`` has now held ``q`` longer than any other, its stretches summed."""
        if q != self.tally[0]:
            self.tally = (q, {})
        held = self.tally[1]
        held[action] = held.get(action, 0.0) + seconds
        return all(held[action] > s for other, s in held.items() if other != action)

    def code(self, text: Any) -> int | None:
        if not isinstance(text, str) or not text:
            return None
        if text not in self.codes:
            if len(self.codes) > COLUMNS["mode"][2]:
                return None
            self.codes.append(text)
        return self.codes.index(text)


def quarters(start: float, end: float) -> Iterator[tuple[int, float]]:
    """``(quarter, seconds)`` of ``[start, end)``."""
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

    def until(self, now: float) -> list[tuple[int, float, Any]]:
        known = self.value is not None and now - self.at <= HELD_MAX_S
        spans = [(q, s, self.value) for q, s in quarters(self.at, now)] if known else []
        self.at = now
        return spans


@dataclass
class DayRecord:
    store: QuarantiningStore[dict[str, Any]]
    ring: Ring = field(default_factory=Ring)
    run: Held = field(default_factory=Held)
    action: Held = field(default_factory=Held)
    waiting: deque[tuple[int, Any, float, Any]] = field(default_factory=lambda: deque(maxlen=WAITING))
    settled: deque[tuple[Any, ...]] = field(default_factory=lambda: deque(maxlen=WAITING))
    loaded: bool = False
    saved_at: int = 0
    #: The entry was deleted: nothing writes its file again.
    removed: bool = False

    def note_run(self, edge: running_signal.Edge) -> None:
        """One edge of the compressor: the stretch before it is known."""
        self.waiting.extend((q, self._ran, seconds, was) for q, seconds, was in self.run.until(edge[0].timestamp()))
        self.run.value = edge[1]

    def note_action(self, action: Mapping[str, Any] | None, at: datetime) -> None:
        """The action in force from ``at``; ``None`` leaves the one in force."""
        self.waiting.extend((q, self._acted, seconds, was) for q, seconds, was in self.action.until(at.timestamp()))
        if action is not None:
            self.action.value = (action.get("mode"), action.get("space_reason"), action.get("dhw_reason"))

    def note_let_go(self, at: datetime) -> None:
        """No step runs from ``at``: the plan is too old and the pump was given back. Told each cycle or minute, heard once."""
        if self.action.value != NO_STEP:
            self.note_action({}, at)

    def _ran(self, q: int, seconds: float, on: bool) -> None:
        self.ring.put("on", q, seconds * on, add=True)

    def _acted(self, q: int, seconds: float, codes: Codes) -> None:
        if self.ring.longest(q, seconds, codes):  # a quarter keeps the action that held it longest
            for name, code in zip(WHY, codes):
                self.ring.cells[name][q % QUARTERS] = NONE
                self.ring.put(name, q, self.ring.code(code))

    def note_settled(self, sample: AccuracySample, parts: Sequence[SettledPart], metered: Metered | None,
                     export_price: float | None, reader: InputReader, listed_c: float | None = None,
                     sun: float | None = None) -> None:
        """One settled interval, as the ledger books it, with the temperatures and the sun (W/m2) read at its close. It waits for the cycle's step.
        ``listed_c``: the listed rooms' mean, for a house whose indoor sensor is absent or reads nothing.
        ``sun``: None for a house with no source of it, whose plan reckons with 0."""
        room = reader.read(CONF_INDOOR_TEMP_ENTITY).ok_value
        readings = {"sun": sun, "room": listed_c if room is None else room, "lower": reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY).ok_value,
                    "outdoor": reader.read(CONF_OUTDOOR_TEMP_ENTITY).ok_value, "tank": reader.read(CONF_DHW_TEMP_ENTITY).ok_value,
                    "buffer": reader.read(CONF_BUFFER_TANK_TEMP_ENTITY).ok_value}
        self.settled.append((sample.actual_power_kw is not None, parts, metered, export_price, readings))

    def take(self) -> None:
        """Write what was heard; each settlement leaves the queue first, so a bad one is not met twice."""
        while self.settled:
            self._settle(*self.settled.popleft())

    def _settle(self, measured: bool, parts: Sequence[SettledPart], metered: Metered | None,
                export_price: float | None, readings: Mapping[str, float | None]) -> None:
        """One interval over its quarters. A reading at its close stands for all of it."""
        pieces = [(piece.start.timestamp(), piece, part.when) for part in parts for piece in part.pieces if piece.start]
        if not pieces:
            return
        kw, share = (metered.draw_kw, metered.dhw_share) if metered else (0.0, 0.0)
        for at, piece, when in pieces:
            priced = SettledPart(when, piece.hours, piece.spot, piece.fee, None, (piece,)).priced()
            paid = drawn(priced, export_price, kw)[0]
            for q, seconds in quarters(at, round(at + piece.hours * 3600.0, 3)):  # hours are a quotient: no sliver past an edge
                kwh = kw * seconds / 3600.0
                self.ring.begin(q)
                for name, value in (("space", kwh * (1.0 - share)), ("dhw", kwh * share), ("cost", kwh * paid)):
                    self.ring.put(name, q, value, add=True)
                for name, reading in {"price": priced[0][1], "metered": float(measured), **readings}.items():
                    self.ring.put(name, q, reading)
        end = int(max(at + p.hours * 3600.0 - 1.0 for at, p, _ in pieces) // STEP_S)
        self._take_waiting(end)
        # A start or stop still under its debounce tells its seconds after this, from ``run.at`` on.
        self.ring.last = end
        self.ring.open &= {end, int(self.run.at // STEP_S)}

    def credit(self, now: datetime, run: running_signal.Edge) -> None:
        """The run credited as far as its class is known to have held, and the action up to ``now``; each goes on."""
        self.note_run(run)
        self.note_action(None, now)

    def close(self, now: datetime, run: running_signal.Edge) -> None:
        """The last call before a save at a stop: the run and the action are told up to ``now``, though the interval
        they fell in is never settled. Its quarters then have no energy, which says not known."""
        self.credit(now, run)
        self.take()
        self.ring.last = int((now.timestamp() - 1.0) // STEP_S)
        self._take_waiting(self.ring.last)

    def _take_waiting(self, end: int) -> None:
        """Write what waited into the rows up to ``end``, never over a row an earlier settlement closed. A fact stamped
        later came from a clock that ran ahead, unless it is of the quarter now open or of a settlement still to take."""
        kept = []
        for q, write, seconds, value in self.waiting:
            if q <= end and (q in self.ring.open or not self.ring.has(q)):
                self.ring.begin(q)
                write(q, seconds, value)
            elif q == end + 1 or self.settled:
                kept.append((q, write, seconds, value))
        self.waiting.clear()
        self.waiting.extend(kept)


def stored(ring: Ring) -> dict[str, Any]:
    """The store document: one text per column, a cell per place of the ring, and the open quarter's tally,
    four cells an action, so that the longest action is still the longest after a restart."""
    q, held = ring.tally
    rows = [(*map(ring.code, action), min(STEP_S, round(s))) for action, s in held.items()] if q == ring.last else []
    return {"last": ring.last, "codes": list(ring.codes), "tally": pack([cell for row in rows for cell in row]),
            "columns": {name: pack([None if v == NONE else v for v in cells]) for name, cells in ring.recent().cells.items()}}


def loaded(raw: Any) -> Ring:
    """The ring of a document; a column with a bad cell, or of another length, comes back empty."""
    doc = raw if isinstance(raw, Mapping) else {}
    last, codes, columns = doc.get("last"), doc.get("codes"), doc.get("columns")
    if not isinstance(columns, Mapping) or not isinstance(codes, list) or not all(isinstance(c, str) for c in codes):
        return Ring()
    ring = Ring(codes=codes[:COLUMNS["mode"][2] + 1])
    for name, (_scale, lo, hi) in COLUMNS.items():
        cells = unpack(columns.get(name), (lo, len(ring.codes) - 1 if name in WHY else hi), QUARTERS)
        if cells is not None:
            ring.cells[name] = array("i", [NONE if v is None else v for v in cells])
        elif name == "lap":  # no row has a time
            return Ring()
    if type(last) is int:  # a bool is one too
        ring.last = max(0, last)
        ring = ring.recent()
    if ring.has(ring.last):
        ring.open = {ring.last}
        ring.tally = (ring.last, _tally(doc.get("tally"), ring.codes))
    return ring


def _tally(text: Any, codes: list[str]) -> dict[Codes, float]:
    """``{action: seconds}`` of a stored tally, empty when any of it is bad."""
    cells = unpack(text, (0, STEP_S), text.count(",") + 1) if isinstance(text, str) else None
    rows = list(zip(*[iter(cells or ())] * 4))
    if any(s is None or any(c is not None and c >= len(codes) for c in action) for *action, s in rows):
        return {}
    return {tuple(None if c is None else codes[c] for c in action): float(s) for *action, s in rows if s is not None}


_RECORDS: WeakKeyDictionary[Any, DayRecord] = WeakKeyDictionary()


def _new_record(hass: HomeAssistant, entry_id: str) -> DayRecord:
    """An empty record over the entry's store."""
    return DayRecord(QuarantiningStore(hass, DAY_RECORD_STORE_VERSION, f"{DOMAIN}_{entry_id}_day_record"))


def record_of(coord: Any) -> DayRecord:
    """The coordinator's record, made on first use."""
    rec = _RECORDS.get(coord)
    if rec is None:
        rec = _RECORDS[coord] = _new_record(coord.hass, coord.entry.entry_id)

        async def _stop(_event: Any) -> None:
            await async_flush(coord)

        coord.entry.async_on_unload(coord.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stop))
        running_signal.subscribe(running_signal.signal_for(coord), partial(hear, coord, DayRecord.note_run))
    return rec


def hear(coord: Any, note: Callable[..., None], *facts: Any) -> None:
    """Hand the record one fact. The caller's work is done or goes on, whatever happens in here."""
    try:
        note(record_of(coord), *facts)
    except Exception as err:  # noqa: BLE001 - the record only listens: its fault is never its teller's
        log_held(coord, f"day_record.{note.__name__}", True, "Day record skipped a fact: %s", err)
    else:
        log_held(coord, f"day_record.{note.__name__}", False)


async def _load(rec: DayRecord) -> None:
    """The stored ring. What was heard since the start waits until it is here."""
    try:
        ring = loaded(await rec.store.async_load())
    except Exception as err:  # noqa: BLE001 - an unreadable record is read again next cycle
        log_held(rec.store, "load_the_day_record", True, "Could not read the day record, and no save is made until it reads: %s", err)
        return
    log_held(rec.store, "load_the_day_record", False)
    if not rec.loaded:  # an overlapping read may have landed first and hold a newer row
        rec.ring, rec.loaded, rec.saved_at = ring, True, ring.last


async def _persist(rec: DayRecord) -> None:
    if rec.loaded and not rec.removed and await save_held(
            rec.store, "the day record", lambda: rec.store.async_save(lambda: stored(rec.ring))):
        rec.saved_at = rec.ring.last


async def async_note_cycle(coord: Any, now: datetime) -> None:
    """The cycle's step: the run and the action credited to now, what was heard written, and a save when one is due."""
    rec = record_of(coord)
    hear(coord, DayRecord.credit, now, running_signal.held_until(running_signal.signal_for(coord), now))
    if not rec.loaded:
        await _load(rec)
    if rec.loaded:
        hear(coord, DayRecord.take)
        if not 0 <= rec.ring.last - rec.saved_at < SAVE_EVERY:
            await _persist(rec)


async def async_flush(coord: Any) -> None:
    """The save at unload and at Home Assistant's stop, with what still waited."""
    if (rec := _RECORDS.get(coord)) is not None and rec.loaded:
        now = dt_util.now()
        hear(coord, DayRecord.close, now, running_signal.held_until(running_signal.signal_for(coord), now))
        await _persist(rec)


async def async_forget(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """``async_remove_entry``: the record tells when someone was home, so it goes with the entry. A coordinator that lives
    on, because its unload was refused, writes it no more."""
    try:
        if (coord := getattr(entry, "runtime_data", None)) is not None:
            record_of(coord).removed = True
        await _new_record(hass, entry.entry_id).store.async_erase()
    except Exception as err:  # noqa: BLE001 - a removal goes through whatever the disk does
        _LOGGER.warning("Could not delete the day record of a removed entry: %s", err)
