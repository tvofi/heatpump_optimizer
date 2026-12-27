"""The pump's fault record (R11-OWNER-FAULT-TEXT): each fault's code, start and end.

One record per config entry, in a ``WeakKeyDictionary`` keyed by the entry
(``off_restore``'s precedent), with its own ``QuarantiningStore``. The source is
one rule per install:

* ``text``: the fault-text slot, 1 to 4 entities whose state is ``OK`` or a
  comma list of codes. A member is healthy when its state is in
  :data:`HEALTHY`; every other text is recorded as the code, because the slot
  exists for vocabularies this integration does not know.
* ``bitmap`` / ``flag``: no text slot, so the fault-alarm flag slot, read as
  ``InputReader.read_bool`` reads it. An integral number is kept as hex (the
  register), anything else as a time span with no code.
* neither: no record, no listener, no store.

A state-change listener stamps every change with the state's ``last_changed``,
so a fault that clears inside an update cycle is still a row. The record is
saved on every row opened or closed, at most once per :data:`SAVE_MIN_S`: a
save asked for inside that window is deferred to its end, never dropped.

Only ``__init__`` (setup, unload) and ``diagnostics`` (the view) import this.
The pure core -- :func:`note`, :func:`code_text`, :func:`flag_text`,
:func:`loaded`, :func:`stored` -- runs without Home Assistant.
"""
from __future__ import annotations

import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_call_later, async_track_state_change_event

from .const import DOMAIN, FAULT_TEXT_ENTITIES_MAX
from .entry_config import EntryConfig
from .inputs import AMBIGUOUS_ACTIVITY_TOKENS, BOOL_FALSE, is_flag_domain, parse_bool
from .store import QuarantiningStore, load_mapping, save_held
from .store_schema import admitted

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

FAULT_LOG_STORE_VERSION = 1
#: Closed rows kept, oldest evicted first (a row is at most ~361 B in memory).
EPISODES_MAX = 200
#: Distinct code texts tallied; the rest fold into :data:`OTHER`.
CODES_MAX = 32
OTHER = "other"
#: A row's code text keeps whole items within this many characters.
TEXT_MAX_CHARS = 160
#: At most one save per this many seconds; a 1 Hz flap writes once a minute.
SAVE_MIN_S = 60.0
#: A member reading one of these, stripped and case-folded, reports no fault.
HEALTHY: frozenset[str] = frozenset(
    {"ok", "none", "normal", "no fault", ""} | BOOL_FALSE | AMBIGUOUS_ACTIVITY_TOKENS
)
#: The widest register read as a code (32 bits); a larger number is a flag, so
#: a row's text stays within its bound.
REGISTER_MAX = 0xFFFFFFFF
#: A flag-slot fault with no code: recorded as a span, shown with a null code.
NO_CODE = ""
_UNREAD = ("unavailable", "unknown")


@dataclass
class Log:
    """The pure record: closed rows, the open one, the per-code tally."""

    since_s: int
    source: str | None = None
    #: ``[start_s, end_s, text, late]``, oldest first.
    episodes: list[list[Any]] = field(default_factory=list)
    dropped: int = 0
    #: ``[start_s, text]`` while a fault is open.
    open: list[Any] | None = None
    #: ``text -> [count, total_s, last_end_s]``.
    codes: dict[str, list[int]] = field(default_factory=dict)


def _tally(log: Log, text: str, start_s: int, end_s: int) -> None:
    if text == NO_CODE:
        return
    key = text if text in log.codes or len(log.codes) < CODES_MAX else OTHER
    row = log.codes.setdefault(key, [0, 0, 0])
    row[0] += 1
    row[1] += end_s - start_s
    row[2] = end_s


def note(log: Log, now_s: int, text: str | None, *, late: bool = False) -> bool:
    """Apply one reading: ``text`` is the fault's code text, ``None`` healthy.

    Whether a row opened or closed. A change of text while open closes the row
    and opens the next at the same instant. ``late`` marks the row this
    reading closes as one that ended while nothing was watching.
    """
    if log.open is not None and log.open[1] == text:
        return False
    if log.open is None and text is None:
        return False
    if log.open is not None:
        start_s, was = log.open
        end_s = max(now_s, start_s)
        log.episodes.append([start_s, end_s, was, late])
        _tally(log, was, start_s, end_s)
        if len(log.episodes) > EPISODES_MAX:
            del log.episodes[0]
            log.dropped += 1
        log.open = None
    if text is not None:
        log.open = [now_s, text]
    return True


def _clip(item: str) -> str:
    """An item longer than the cap keeps its tail: GCHV names end in the code."""
    return item if len(item) <= TEXT_MAX_CHARS else "…" + item[-TEXT_MAX_CHARS:]


def code_text(states: Sequence[str | None]) -> str | None:
    """The fault members' items in slot order, or ``None`` when every member is healthy.

    ``None`` members (never read) count as healthy. Items are kept whole while
    the text stays within :data:`TEXT_MAX_CHARS`; `` +N`` counts those dropped.
    """
    items = [
        part.strip()
        for state in states
        if state is not None and state.strip().casefold() not in HEALTHY
        for part in state.split(",")
        if part.strip()
    ]
    if not items:
        return None
    kept: list[str] = []
    length = 0
    for item in map(_clip, items):
        add = len(item) + (2 if kept else 0)
        if kept and length + add > TEXT_MAX_CHARS:
            break
        kept.append(item)
        length += add
    dropped = len(items) - len(kept)
    return ", ".join(kept) + (f" +{dropped}" if dropped else "")


def flag_text(entity_id: str, state: str) -> tuple[str, str | None] | None:
    """The flag slot's reading as ``(source, text)``, or ``None`` when it is no reading.

    The canonical strict read: free text that only names an activity is no
    evidence. An integral number is a register (``bitmap``), healthy at zero,
    and a positive one is the fault's code, in hex.
    """
    flag = parse_bool(state, strict=not is_flag_domain(entity_id))
    if flag is None:
        return None
    try:
        number: float | None = float(state)
    except (TypeError, ValueError):
        number = None
    source = "bitmap" if number is not None and number.is_integer() else "flag"
    if not flag:
        return (source, None)
    if source == "bitmap" and number is not None and 0 < number <= REGISTER_MAX:
        return (source, f"0x{int(number):04X}")
    return (source, NO_CODE)


def stored(log: Log) -> dict[str, Any]:
    """The record as its store document, copied: the store serialises it off the loop."""
    return {
        "since_s": log.since_s, "source": log.source, "episodes": [list(r) for r in log.episodes],
        "dropped": log.dropped, "open": None if log.open is None else list(log.open),
        "codes": {k: list(v) for k, v in log.codes.items()},
    }


def loaded(raw: Any, now_s: int) -> Log:
    """A store document as a record; one outside its declaration starts afresh at ``now_s``."""
    if not isinstance(raw, Mapping) or not raw or not admitted("fault_log", raw):
        return Log(now_s)
    episodes = [list(row) for row in raw.get("episodes") or () if len(row) == 4][-EPISODES_MAX:]
    opened = raw.get("open")
    return Log(
        since_s=int(raw.get("since_s", now_s)),
        source=raw.get("source"),
        episodes=episodes,
        dropped=int(raw.get("dropped", 0)),
        open=list(opened) if isinstance(opened, list) and len(opened) == 2 else None,
        codes={k: list(v) for k, v in (raw.get("codes") or {}).items() if len(v) == 3},
    )


def sources(config: EntryConfig) -> tuple[str, list[str]] | None:
    """``("text", members)`` or ``("flag", [slot])`` from the entry's config, else ``None``."""
    members = list(config.heat_pump_fault_text_entities)
    if members:
        return ("text", members[:FAULT_TEXT_ENTITIES_MAX])
    flag = config.heat_pump_fault_entity
    return ("flag", [flag]) if flag else None


@dataclass
class _Record:
    hass: HomeAssistant
    store: QuarantiningStore[dict[str, Any]]
    kind: str
    entities: list[str]
    log: Log
    #: The entry's :meth:`~.entry_tasks.EntryTasks.spawn`.
    spawn: Callable[..., Any]
    #: Each text member's last readable state; an unavailable one keeps it.
    last: dict[str, str] = field(default_factory=dict)
    #: True until the first reading after load decides the restored open row.
    fresh: bool = True
    closed: bool = False
    #: What release cancels: the state listener.
    releases: list[Callable[[], None]] = field(default_factory=list)
    timer: Callable[[], None] | None = None
    saved_at: float | None = None
    #: The save a failed setup's on_unload callback leaves running.
    ending: Awaitable[None] | None = None


_RECORDS: WeakKeyDictionary[Any, _Record] = WeakKeyDictionary()


def _now_s() -> int:
    return int(datetime.now(timezone.utc).timestamp())


def _seconds(state: Any) -> int:
    """When ``state`` last changed, in epoch seconds; now where it carries no stamp."""
    stamp = getattr(state, "last_changed", None)
    return int(stamp.timestamp()) if isinstance(stamp, datetime) else _now_s()


def _reading(rec: _Record, entity_id: str, state: Any) -> tuple[bool, str | None]:
    """``(readable, text)`` after ``entity_id`` reads ``state``."""
    raw = getattr(state, "state", None)
    if not isinstance(raw, str) or raw.strip().lower() in _UNREAD:
        return (False, None)
    if rec.kind == "text":
        rec.last[entity_id] = raw
        rec.log.source = "text"
        return (True, code_text([rec.last.get(e) for e in rec.entities]))
    read = flag_text(entity_id, raw)
    if read is None:
        return (False, None)
    rec.log.source = read[0]
    return (True, read[1])


def _apply(rec: _Record, changes: Sequence[tuple[str, Any]]) -> None:
    """Note what ``changes`` leave the source reading, stamped by the latest of them.

    Setup hands every member at once, so a restored open row is decided on the
    whole slot, never on its first member alone.
    """
    read = [(_seconds(state), text) for entity_id, state in changes
            for ok, text in [_reading(rec, entity_id, state)] if ok]
    if not read:
        return
    late, rec.fresh = rec.fresh, False
    if note(rec.log, max(s for s, _t in read), read[-1][1], late=late):
        _request_save(rec)


def _request_save(rec: _Record) -> None:
    """Save now, or once the window since the last save has passed."""
    if rec.closed or rec.timer is not None:
        return
    wait = 0.0 if rec.saved_at is None else rec.saved_at + SAVE_MIN_S - time.monotonic()
    if wait <= 0:
        rec.spawn(_save(rec))
        return

    @callback
    def _due(_now: Any) -> None:
        rec.timer = None
        rec.spawn(_save(rec))

    rec.timer = async_call_later(rec.hass, wait, _due)


async def _save(rec: _Record) -> None:
    rec.saved_at = time.monotonic()
    # A lost save never breaks its caller (the next open or close saves again);
    # D1-s3-05: its failure is held on the kept store, not logged at DEBUG.
    await save_held(rec.store, "the fault record", lambda: rec.store.async_save(stored(rec.log)))


async def async_setup(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig, spawn: Callable[..., Any],
) -> None:
    """Build the entry's record afresh, load it, read once, subscribe, hook the stop."""
    old = _RECORDS.pop(entry, None)
    if old is not None and old.ending is not None:
        await old.ending  # the previous record's last save lands before this load
    source = sources(config)
    if source is None:
        return
    kind, entities = source
    store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
        hass, FAULT_LOG_STORE_VERSION, f"{DOMAIN}_{entry.entry_id}_fault_log")
    raw = await load_mapping(store, "the fault record")
    rec = _RECORDS[entry] = _Record(
        hass, store, kind, entities, loaded(raw, _now_s()), spawn)
    _apply(rec, [(e, s) for e in entities if (s := hass.states.get(e)) is not None])

    @callback
    def _changed(event: Any) -> None:
        if not rec.closed:
            _apply(rec, [(event.data.get("entity_id"), event.data.get("new_state"))])

    rec.releases.append(async_track_state_change_event(hass, entities, _changed))

    async def _stop(_event: Any) -> None:
        await async_close(entry)

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _stop))

    @callback
    def _ended() -> None:
        """A setup that fails after this one runs only these callbacks, never the unload."""
        if _release(rec):
            rec.ending = rec.spawn(_save(rec))

    entry.async_on_unload(_ended)


def _release(rec: _Record) -> bool:
    """Unsubscribe and cancel the deferred save, once: whether this call did it."""
    if rec.closed:
        return False
    rec.closed = True
    for release in (*rec.releases, rec.timer):
        if release is not None:
            release()
    return True


async def async_close(entry: HeatPumpOptimizerConfigEntry) -> None:
    """Unsubscribe, cancel the deferred save, then save; a second call does nothing."""
    rec = _RECORDS.get(entry)
    if rec is not None and _release(rec):
        await _save(rec)


def _iso(seconds: int) -> str:
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()


def diagnostics_view(entry: HeatPumpOptimizerConfigEntry) -> dict[str, Any] | None:
    """The download's section: ``None`` with no source configured."""
    rec = _RECORDS.get(entry)
    if rec is None:
        return None
    log = rec.log
    now_s = _now_s()
    return {
        "source": log.source,
        "entities": list(rec.entities),
        "open": None if log.open is None else {
            "start": _iso(log.open[0]), "seconds": max(0, now_s - log.open[0]),
            "code": log.open[1] or None},
        "episodes": [
            {"start": _iso(s), "end": _iso(e), "seconds": e - s, "code": t or None, "late": late}
            for s, e, t, late in log.episodes
        ],
        "dropped": log.dropped,
        "codes": {k: {"count": n, "seconds": total, "last_end": _iso(end)} for k, (n, total, end) in log.codes.items()},
        "since": _iso(log.since_s),
    }
