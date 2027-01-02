"""The hold ledger: what the optimizer still has to give back, and when (ADR-R13-001).

Owner rulings: turning the optimizer off restores the baseline (tvofi, #201,
2026-11-07), and each written entity is returned to its baseline once (D16,
tvofi, 2026-11-15; ADR-004). Every entity the optimizer writes is one
:class:`Hold`: the entity, the value before the first write, the value
written. :data:`HOLDS` is the one table of them: which exit gives which hold
back, in the order they are given back. Everything is keyed on the config
entry, never the coordinator, so a restart's new coordinator finds the same
persisted record.

**A writer** registers a factory at import (:func:`register_consumer`), which
answers a :class:`Restorer` for a config, and calls :func:`async_arm` before
each write and :func:`landed` after it. The first arm makes the hold: the restorer's ``neutral`` (the
power switch: on; the heat curve's offset: 0) or else the reading. It is
saved before the write goes out, so a restart never takes a value the
optimizer wrote for the one before it. :func:`async_rebaseline` is the one
way the value before moves (a user's edit adopted). A writer may keep a small
persisted mapping of its own in the same record (:func:`async_consumer_state`),
which giving back leaves alone.

**A hold is given back by its own record**, its value to its entity, whatever
the config names now. A hold this config does not command any more -- another
entity in the slot, none, or the control turned off -- is given back at setup
and on every cycle until it lands. One whose slot holds another entity by now
waits in ``left`` meanwhile, so the new entity is written at once and a
device that is gone blocks nothing.

**Owed.** Each hold is tried by itself: one that cannot be reached keeps no
other waiting. A try that fails is logged once, leaves the hold, and is made
again: by the cycle while the exit lasts, and by a timer after an unload
(:data:`UNLOAD_GRACE_S`), where no cycle runs. After :data:`OWED_FOR` a repair
names the entity and the value to set by hand. A hold in ``left`` ends there;
any other is still given back when its entity answers, which clears the repair.

**Unload grace** (owner ruling, tvofi, 2026-12-12, "B", on #3529; narrowing
ADR-004's hand-back at unload). The heat pump's mode, hot-water set-point,
silent switch and night registers (:data:`GRACE`) are not given back by an
unload at once but after :data:`UNLOAD_GRACE_S`. A setup inside the window
keeps those its config still commands, so a reload never writes the pump's
baseline between two plans, and gives the rest back. A disable is final at the
unload itself.

**In flight** (D1-k1-1). A writer's arm and the write it guards are one
unit against giving back: the writer opens :func:`writing` around both, and a
restore of that key first waits for every write in flight on it to land, so
the restore's write comes after the optimizer's and leaves the baseline. A
write whose arm the restore refused (its key in flight) simply ends.

**Home Assistant's stop** (owner ruling, tvofi, 2026-12-24) runs no unload. The
holds whose exits name :data:`STOP` -- the heat pump's power switch -- are given
back by :func:`async_let_go`: in a shutdown job, which Home Assistant awaits
before the stop event on which MQTT, ZHA and Z-Wave JS disconnect. A failed try
is made once more, both inside one :data:`STOP_WAIT_S`. From the first on
nothing arms, so no write follows. Every other hold stays on disk: the next
start finds it, and says that the switch was left off where it was. A
restorer's ``before_stop`` (``circulation.SPACE``) runs first, inside half of
:data:`STOP_WAIT_S` and with one stop-time write exemption, so a heating
circulation pump that only the tank stop holds is told to run and stays held.
"""
from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Container, Iterable, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, TypeVar
from weakref import WeakKeyDictionary

from homeassistant.core import HassJob, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_call_later, async_track_state_change_event, async_track_time_interval
from homeassistant.util import dt as dt_util

from . import entry_tasks, fault_hold, hold_migration, issues
from .const import DOMAIN, MODE_OFF, SOLVING_MODES, finite_float
from .drift import stored_instant
from .entry_config import EntryConfig
from .inputs import number_reading, read_setpoint, reads_on, switch_reads
from .log_latch import log_held
from .pump_mode import MODES, resolve
from .store import QuarantiningStore, load_mapping, save_held
from .write_record import Sent, Standing, by_person, delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)
_T = TypeVar("_T")

OFF_RESTORE_STORE_VERSION = 1

#: How long an unload holds back the :data:`GRACE` holds for the setup that follows, and how
#: often an unloaded entry tries again what it still owes (:func:`async_unload`). A reload's setup skips the cold solve and lands in
#: seconds; five minutes also covers a slow host's first refresh, while a pump
#: left by a reload that never sets up is handed back within one plan step.
UNLOAD_GRACE_S = 300.0

#: How often a start hands back while no cycle has commanded the pump (:func:`async_begin`).
_START_TICK = timedelta(minutes=1)

#: How long a stop or a removal waits for its restores in all: half
#: of the 20 s Home Assistant gives every integration's shutdown jobs together.
STOP_WAIT_S = 10.0


#: How long a hold is owed before a repair asks a person to set the value: longer than a
#: device is out of reach over a weekend or a holiday week without its radio.
OWED_FOR = timedelta(days=7)
#: The repair, one per entry and entity (its id carries both).
ISSUE_OWED = "hold_not_returned"
#: The entities that read one of two values.
_ON_OFF = ("switch.", "input_boolean.")
#: A set-point is held in this, whatever unit its entity takes.
_CELSIUS = " °C"

#: The exits of :data:`HOLDS`, which are also the reasons the log gives.
OFF, UNLOAD, GRACE, REMOVE, STALE, COOLING, STOP = (
    "mode_off", "unload", "grace", "remove", "plan_stale", "cooling", "stop")
#: Every cycle's reason for a hold its config does not command any more.
NOT_OURS = "not_ours"
#: The exits that run once the entry's writers are closed.
_CLOSING_REASONS = (UNLOAD, STOP, REMOVE)


@dataclass(frozen=True)
class Kind:
    """One row of :data:`HOLDS`: what the owner of the house calls the thing, the exits that give it back, and the
    unit of its value where that may not be the entity's own."""

    name: str
    exits: frozenset[str] = frozenset((OFF, UNLOAD, REMOVE))
    unit: str = ""


def _given_on(name: str, *also: str, unit: str = "") -> Kind:
    """A row given back on Off, at the unload, on removal, and on ``also``; with :data:`GRACE` the unload waits for a setup first."""
    return Kind(name, frozenset((OFF, UNLOAD, REMOVE, *also)), unit)


#: Which exit gives which hold back, in the order they are given back: the power switch
#: first, since the pump takes nothing while it is off. ``plan_stale``: the command is cut
#: from the plan. ``cooling``: the pump's mode reads cooling, the user's season, which takes
#: back the space circuit's entities and a power switch the plan had off. ``stop``: left as
#: it is, the house would have no heat.
HOLDS: dict[str, Kind] = {
    "pump_arbiter_supply": _given_on("the heat pump's power switch", STALE, COOLING, STOP),
    "pump_arbiter_mode": _given_on("the heat pump's mode", GRACE),
    "pump_arbiter_dhw_setpoint": _given_on("the heat pump's hot-water set-point", GRACE, unit=_CELSIUS),
    "pump_arbiter_silent": _given_on("the heat pump's silent switch", GRACE),
    "pump_arbiter_night_start_hour": _given_on("the heat pump's night mode", GRACE),
    "pump_arbiter_night_start_minute": _given_on("the heat pump's night mode", GRACE),
    "pump_arbiter_night_end_hour": _given_on("the heat pump's night mode", GRACE),
    "pump_arbiter_night_end_minute": _given_on("the heat pump's night mode", GRACE),
    "pump_arbiter_space": _given_on("the heating set-point", unit=_CELSIUS),
    "heat_curve": _given_on("the heat-curve entity", STALE, COOLING),
    "heat_curve_mqtt": _given_on("the heat curve's MQTT topic", STALE, COOLING),
    "compressor_frequency": _given_on("the compressor frequency", STALE),  # the compressor serves hot water in cooling too
    "mixing_valve_target": _given_on("the mixing valve", STALE, COOLING, unit=_CELSIUS),
    "circulation_space": _given_on("the heating circulation pump", STALE, COOLING),
    "circulation_dhw": _given_on("the hot-water circulation pump"),
    "room_thermostat/": _given_on("a room's thermostat", GRACE, STALE, COOLING, unit=_CELSIUS),
}
#: The row of a key :data:`HOLDS` does not name.
_PLAIN = Kind("an entity the optimizer wrote")


def _kind(key: str) -> Kind:
    if key in HOLDS:
        return HOLDS[key]
    for prefix, row in HOLDS.items():
        if prefix.endswith("/") and key.startswith(prefix):
            return row
    return _PLAIN


def _exits(key: str) -> frozenset[str]:
    return _kind(key).exits


def _names(keys: Iterable[str]) -> str:
    """``keys`` in words, for the log; the disinfection switch has a record of its own but is waited for too."""
    return " and ".join(sorted({"the disinfection switch" if k == "disinfection" else _kind(k).name if _kind(k) is not _PLAIN else k for k in keys}))


@dataclass
class Hold:
    """One entity the optimizer holds.

    ``before``: the value it goes back to, in its writer's unit, None where nothing was
    readable: nothing is written back then, and the entry only keeps a later reading from
    being taken for one. ``fixed``: ``before`` is the writer's ``neutral``, no reading.
    ``written``: the last value that landed, None from the next write's arm until that one has landed.
    ``owed_since``: the first failed try to give it back. ``registry_id``: what Home Assistant's registry calls
    the entity whatever its name, None for one it does not keep.
    """

    entity_id: str
    before: Any
    fixed: bool = False
    written: Any = None
    owed_since: datetime | None = None
    registry_id: str | None = None

    def as_row(self) -> dict[str, Any]:
        """The hold as the record keeps it; what is unset is left out."""
        return {"entity_id": self.entity_id, "value": self.before, **{k: v for k, v in (
            ("fixed", self.fixed or None), ("written", self.written),
            ("owed_since", self.owed_since and self.owed_since.isoformat()), ("registry_id", self.registry_id)) if v is not None}}


@dataclass(frozen=True)
class Restorer:
    """How one writer's entity is given back, built from the entry's config by its factory.

    ``entity_id``: the entity the config names, "" for none. ``write(hass, entity_id,
    value)`` sends ``value`` in the entity's own unit; raising or answering False is a
    failure. ``ours``: this config commands the entity. ``neutral``: the fixed value it goes
    back to; ``None`` takes ``baseline_of(hass, entity_id)`` at the first arm.
    ``restored(entry, entity_id, value)`` is told each value that landed, so the writer's own
    record names what the entity was last told. ``write_unread``: an unreadable baseline
    does not refuse the write; the hold then gives nothing back. ``is_entity``: services skip
    the target while it is unavailable (:func:`write_record.delivers_to`), so it stays owed;
    False for an MQTT topic. ``switch``: an on/off target whose ``neutral`` is on. Only an
    off the optimizer wrote is held: one found off is not, and a hold ends when it comes on
    or when the change to off is a signed-in person's (:func:`_watch_hold`). ``waits(hass,
    entry, config, reason)``: not now, and not owed either. ``theirs(hass, entity_id)``: a
    person has taken the entity over, so the hold ends unwritten. ``same_stands``: nothing is
    sent where the last value written is the one it goes back to. ``back_to(entry)``: the value it goes back to
    now, where an option may have moved it since the first write; None leaves the one recorded.
    """

    entity_id: str
    write: Writer
    neutral: float | None = None
    baseline_of: Callable[[HomeAssistant, str], Any] | None = None
    restored: Restored | None = None
    write_unread: bool = False
    is_entity: bool = True
    switch: bool = False
    ours: bool = True
    waits: Callable[[HomeAssistant, Any, Any, str], bool] | None = None
    theirs: Callable[[HomeAssistant, str], bool] | None = None
    same_stands: bool = False
    back_to: Callable[[Any], Any] | None = None
    before_stop: BeforeStop | None = None

    def would_arm(self, hold: Hold) -> bool:
        """Whether ``hold`` is the one this config's writer would arm: its entity, and its kind of value."""
        return hold.entity_id == self.entity_id and hold.fixed is (self.neutral is not None)


Factory = Callable[[EntryConfig], Restorer]
FamilyFactory = Callable[[EntryConfig, str], Restorer]
Writer = Callable[[HomeAssistant, str, Any], Awaitable[Any]]
#: ``restored(entry, entity_id, value)``: told each restore write that succeeded.
Restored = Callable[[Any, str, Any], None]
#: ``before_stop(hass, entry, config)``: run on Home Assistant's stop after arming closes, bounded inside STOP_WAIT_S.
BeforeStop = Callable[[HomeAssistant, Any, Any], Awaitable[None]]

#: Hold key -> its writer's factory. Filled at import by each writer's module.
_FACTORIES: dict[str, Factory] = {}
#: Runtime key prefix (ending in ``/``) -> factory given ``(config, suffix)``.
_FAMILIES: dict[str, FamilyFactory] = {}


def register_consumer(key: str, factory: Factory) -> None:
    """``factory(config)`` is how ``key``'s holds are given back; its row in :data:`HOLDS` says when."""
    _FACTORIES[key] = factory


def register_family(prefix: str, factory: FamilyFactory) -> None:
    """``factory(config, item_id)`` serves every runtime key ``f"{prefix}{item_id}"`` (POC item 2)."""
    _FAMILIES[prefix] = factory


def _restorer(key: str, config: Any) -> Restorer | None:
    cfg = EntryConfig.from_mapping(config)
    factory = _FACTORIES.get(key)
    if factory is not None:
        return factory(cfg)
    for prefix, fam_factory in _FAMILIES.items():
        if key.startswith(prefix):
            return fam_factory(cfg, key[len(prefix):])
    return None


@dataclass
class _Held:
    """Per config entry: the persisted armed set, and the restores counted."""

    store: Any
    loaded: bool = False
    #: Hold key -> the hold on the entity the slot names now.
    armed: dict[str, Hold] = field(default_factory=dict)
    #: The holds on entities their slot does not name any more, each with its key.
    left: list[tuple[str, Hold]] = field(default_factory=list)
    #: Consumer key -> that consumer's own persisted mapping (C3), saved as ``state``.
    consumers: dict[str, dict[str, Any]] = field(default_factory=dict)
    restores: int = 0
    last_restore: str | None = None
    #: Held across the record's first read, so no caller sees it before it lands (D1-s2-04).
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    #: Keys whose restore is in flight: not restored twice, and not written over.
    busy: set[str] = field(default_factory=set)
    #: Key -> one event per write in flight on it (:func:`writing`), set as it ends.
    writing: dict[str, set[asyncio.Event]] = field(default_factory=dict)
    #: From an unload to the next setup: no consumer arms (:func:`async_close`).
    closing: bool = False
    #: The cancel of the timer that gives back what an unload left (:func:`async_unload`).
    later: Callable[[], None] | None = None
    #: The cancels of the switches' listeners (:func:`_watch_hold`).
    watches: list[Callable[[], None]] = field(default_factory=list)
    #: The loop time by which :func:`async_let_go`'s tries have ended, set by the first.
    let_go_by: float | None = None
    #: When a plan was first asked for, monotonic: the first setup since an unload, tried or done, or a plan mode entered.
    begun: float | None = None
    #: Consumer keys allowed one stop-time write while their ``before_stop`` hook runs.
    stopping: set[str] = field(default_factory=set)


_RECORDS: WeakKeyDictionary[HeatPumpOptimizerConfigEntry, _Held] = WeakKeyDictionary()
#: Config entry -> the entities :func:`watch_change` listens to.
_WATCHED: WeakKeyDictionary[HeatPumpOptimizerConfigEntry, set[str]] = WeakKeyDictionary()


def _store(hass: HomeAssistant, entry_id: str) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(hass, OFF_RESTORE_STORE_VERSION, f"{DOMAIN}_{entry_id}_off_restore")


async def _armed_record(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> _Held:
    held = _RECORDS.get(entry)
    if held is None:
        held = _RECORDS[entry] = _Held(_store(hass, entry.entry_id))
    if held.loaded:
        return held
    async with held.lock:
        if not held.loaded:
            raw = await load_mapping(held.store, "off-restore store") or {}
            if older := hold_migration.older(raw):
                raw = await hold_migration.async_migrated(hass, entry, raw, _FACTORIES)
            held.armed, held.left = _holds_of(entry, raw)
            state = raw.get("state")
            if isinstance(state, Mapping):
                held.consumers = {str(k): dict(v) for k, v in state.items() if isinstance(v, Mapping)}
            if _identify(hass, held) or older:
                await _save(held)
            held.loaded = True
    return held


def armed(entry: HeatPumpOptimizerConfigEntry, key: str) -> bool:
    """Whether ``key`` owes a restore; for a caller inside :func:`writing`, whose record is loaded."""
    held = _RECORDS.get(entry)
    return held is not None and key in held.armed


async def async_disarm(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str) -> None:
    """The entity is back at its value by another write than a restore's: nothing is owed any more."""
    if armed(entry, key):
        held = await _armed_record(hass, entry)
        _not_owed(hass, entry, held.armed.pop(key))
        await _save(held)


def _hold_of(stored: Mapping[str, Any]) -> Hold | None:
    """One stored hold, or None for one without an entity or with no usable value: read as
    anything else, it could switch on a pump that was off (D1-s2-08)."""
    if not isinstance(stored.get("entity_id"), str) or "value" not in stored:
        return None
    value, written = (v if isinstance(v, str) and v in MODES else finite_float(v) for v in (stored["value"], stored.get("written")))
    if value is None and stored["value"] is not None:
        return None
    return Hold(stored["entity_id"], value, stored.get("fixed") is True, written,
                stored_instant(stored.get("owed_since")), stored.get("registry_id"))


def _holds_of(owner: Any, raw: Mapping[str, Any]) -> tuple[dict[str, Hold], list[tuple[str, Hold]]]:
    """The stored holds, and those on entities their slot had already left; each unusable one is logged once per ``owner``."""
    armed, left = raw.get("armed"), raw.get("left")
    now = _sound_holds(owner, armed.items() if isinstance(armed, Mapping) else ())
    past = _sound_holds(owner, ((key, v) for key, rows in (left.items() if isinstance(left, Mapping) else ())
                         for v in (rows if isinstance(rows, list) else ())))
    return dict(now), past


def _sound_holds(owner: Any, rows: Iterable[tuple[Any, Any]]) -> list[tuple[str, Hold]]:
    found: list[tuple[str, Hold]] = []
    for key, stored in rows:
        hold = _hold_of(stored) if isinstance(stored, Mapping) else None  # the pump's mode is its only word
        log_held(owner, f"off_restore_unusable_{key}", hold is None,
                 "The value stored to restore for %s is unusable (%r): nothing is restored", key, stored)
        if hold is not None:
            found.append((str(key), hold))
    return found


async def _save(held: _Held) -> None:
    data: dict[str, Any] = {"armed": {key: hold.as_row() for key, hold in held.armed.items()}}
    if held.left:
        data["left"] = {}
        for key, hold in held.left:
            data["left"].setdefault(key, []).append(hold.as_row())
    if held.consumers:
        data["state"] = held.consumers
    await save_held(
        held.store, "the off-restore store", lambda: held.store.async_save(data),
    )  # a store failure never blocks a write


@asynccontextmanager
async def writing(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str) -> AsyncIterator[None]:
    """Hold a write by consumer ``key`` in flight: its :func:`async_arm` and its send go inside.

    A restore of ``key`` waits until every such block on it has ended, so a
    write armed before the restore lands before the restore's own write, never
    over it (D1-k1-1). Nothing inside a block restores, so no block waits on
    itself; a release's own writes open one after its restore's wait has passed.
    """
    held = await _armed_record(hass, entry)
    done = asyncio.Event()
    marks = held.writing.setdefault(key, set())
    marks.add(done)
    try:
        yield
    finally:
        marks.discard(done)
        if not marks and held.writing.get(key) is marks:
            held.writing.pop(key)
        done.set()


async def in_flight(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str, write: Awaitable[_T]) -> _T:
    """Await ``write`` -- a coroutine holding ``key``'s arm and its send, not yet started -- inside :func:`writing`."""
    async with writing(hass, entry, key):
        return await write


async def may_write(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> bool:
    """Whether the entry still commands: the one closing test, of an arm and of a write that arms no restore."""
    return not ((await _armed_record(hass, entry)).closing or entry_tasks.abandoned())


def may_stop(entry: HeatPumpOptimizerConfigEntry, key: str) -> bool:
    """Whether ``key`` currently holds a stop-time write exemption inside ``before_stop``."""
    held = _RECORDS.get(entry)
    return held is not None and key in held.stopping and key not in held.busy and not entry_tasks.abandoned()


def take_stop(entry: HeatPumpOptimizerConfigEntry, key: str) -> bool:
    """Consume ``key``'s single stop-time write exemption inside ``before_stop``."""
    if not may_stop(entry, key):
        return False
    _RECORDS[entry].stopping.discard(key)
    return True


async def guarded(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str, write: Callable[[], Awaitable[bool]],
) -> bool:
    """A write that arms no restore, in flight like any other; False, never started, once the entry lets go."""
    async with writing(hass, entry, key):
        return await may_write(hass, entry) and await write()


async def _writes_ended(held: _Held, key: str) -> None:
    """Wait until no write is in flight on ``key``."""
    while marks := held.writing.get(key):
        await next(iter(marks)).wait()


async def async_landed(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str) -> None:
    """Wait until no write by consumer ``key`` is in flight; it still arms and writes afterwards."""
    await _writes_ended(await _armed_record(hass, entry), key)


async def async_close(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """An unload's first step: arm nothing more, then wait until no write is in flight.

    The wait has no bound (ADR-R12-008), so past :data:`~.entry_tasks.END_WAIT_S`
    one warning says what holds the unload.
    """
    held = await _armed_record(hass, entry)
    held.closing = True
    late = asyncio.get_running_loop().call_later(entry_tasks.END_WAIT_S, _warn_waiting, held)
    try:
        while held.writing:
            await _writes_ended(held, next(iter(held.writing)))
    finally:
        late.cancel()


def _warn_waiting(held: _Held) -> None:
    """Name the writes an unload still waits for."""
    _LOGGER.warning(
        "Still waiting for %s to answer the last command after %g s. The integration cannot unload, "
        "reload or be removed until it does; check the device or script behind it",
        _names(held.writing), entry_tasks.END_WAIT_S)


async def async_arm(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, key: str, *, before: Any = None,
) -> bool:
    """Before a write to ``key``'s entity: hold it; False refuses the write.

    The first arm captures the value before and saves it with its entity:
    the restorer's ``neutral``, else ``before`` where the writer knows the reading
    is no baseline (its own last write), else the reading. A later arm, in this run
    or after a restart, keeps it. An unreadable one refuses the write, what it would
    give back being unknown, unless the restorer is ``write_unread``. A hold on
    another entity is given back first, or waits in ``left``. A key whose restore is in
    flight refuses the write, which would land over the restore's.
    """
    restorer = _restorer(key, config)
    if restorer is None or not restorer.entity_id:
        return False  # unregistered or unconfigured: no record is made for it
    held = await _armed_record(hass, entry)
    if key in held.busy or not await may_write(hass, entry):
        return False
    hold = await _current(hass, entry, config, held, key, restorer)
    if hold is None and _reads_off(hass, restorer):
        return True  # already off, and not by the optimizer: written, never claimed
    if hold is None or (hold.before is None and not restorer.write_unread):
        baseline = _captured(hass, entry, key, restorer, before)
        if baseline is None and not restorer.write_unread:
            return False
        held.armed[key] = hold = Hold(
            restorer.entity_id, baseline, restorer.neutral is not None, registry_id=_registry_id(hass, restorer.entity_id))
        await _save(held)
    _not_owed(hass, entry, hold)
    await _in_doubt(held, hold)
    return True


async def _current(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, held: _Held, key: str, restorer: Restorer,
) -> Hold | None:
    """The hold on the entity ``key``'s slot names now; one on another entity is given back first, or waits in ``left``."""
    hold = held.armed.get(key)
    leaves = hold is not None and not restorer.would_arm(hold) and _leave(held, key, hold, restorer)
    if held.left and _follow(hass, held, config):
        await _save(held)
    if leaves:
        await _restore_one(hass, entry, config, held, key, hold, "rearm")
    return held.armed.get(key)


def _registry_id(hass: HomeAssistant, entity_id: str) -> str | None:
    row = er.async_get(hass).entities.get(entity_id)
    return None if row is None else row.id


def _identify(hass: HomeAssistant, held: _Held) -> bool:
    """Ask the registry what it calls each hold that names no id, as none v12.0.0 stored does; whether one was found."""
    unnamed = [hold for hold in (*held.armed.values(), *(hold for _key, hold in held.left)) if hold.registry_id is None]
    for hold in unnamed:
        hold.registry_id = _registry_id(hass, hold.entity_id)
    return any(hold.registry_id for hold in unnamed)


def _follow(hass: HomeAssistant, held: _Held, config: Any) -> bool:
    """Put each hold in ``left`` under a slot that names its entity now, also by a new name; whether one moved."""
    moved = False
    for was, hold in list(held.left):
        for key in (was, *_FACTORIES):
            restorer = _restorer(key, config)
            if key in held.armed or restorer is None or not (
                    restorer.would_arm(hold) or (key == was and _renamed(hass, hold, restorer))):
                continue
            held.left.remove((was, hold))
            held.armed[key], hold.entity_id = hold, restorer.entity_id
            hold.registry_id, moved = _registry_id(hass, hold.entity_id), True
            break
    return moved


def _renamed(hass: HomeAssistant, hold: Hold, restorer: Restorer) -> bool:
    """Whether ``restorer``'s entity is ``hold``'s by another name: the registry says so, or where it keeps one of the
    two not, the old name is gone and the new one shows the value last written. Where it keeps neither and nobody knows what
    was written (a hold of v12.0.0's, a call that raised), a new name is likelier than a new device."""
    if not restorer.is_entity or hold.fixed is not (restorer.neutral is not None) or hass.states.get(hold.entity_id) is not None:
        return False
    now = _registry_id(hass, restorer.entity_id)
    if now and hold.registry_id:
        return now == hold.registry_id
    return not (now or hold.registry_id) if hold.written is None else _shows(hass, restorer.entity_id, hold.written)


def _shows(hass: HomeAssistant, entity_id: str, value: Any) -> bool:
    """Whether the entity reads ``value``, a hold's, as it was written."""
    text = getattr(hass.states.get(entity_id), "state", None)
    if value is None or text is None:
        return False
    if value in MODES:
        return bool(resolve(text) == value)
    if entity_id.startswith(_ON_OFF):
        return reads_on(text, entity_id) is bool(value)
    own = getattr(number_reading(hass, entity_id), "value", None)  # in the entity's unit, as a frequency is held
    return any(read is not None and abs(read - value) <= 0.1 for read in (own, read_setpoint(hass, entity_id)))


async def _in_doubt(held: _Held, hold: Hold) -> None:
    """A command goes out: one that raises may have arrived, so until one lands nobody knows what the entity was told.

    Saved where the record says that the value before stands, which an exit after a restart would leave at that."""
    was, hold.written = hold.written, None
    if was is not None and was == hold.before:
        await _save(held)


async def landed(entry: HeatPumpOptimizerConfigEntry, key: str, value: Any) -> None:
    """``value`` arrived at ``key``'s entity: what its hold last wrote, saved so that a restart knows it too."""
    if (held := _RECORDS.get(entry)) is not None and (hold := held.armed.get(key)) is not None:
        hold.written = value
        await _save(held)


def _leave(held: _Held, key: str, hold: Hold, restorer: Restorer) -> bool:
    """``hold`` leaves its slot; whether it is to be given back by its own record. A fixed value never goes to an
    entity its config now says has none (the heat curve's offset 0 to a curve level)."""
    held.armed.pop(key, None)
    owed = hold.before is not None and not (hold.fixed and hold.entity_id == restorer.entity_id)
    if owed:
        held.left.append((key, hold))
    return owed


def _captured(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str, restorer: Restorer, before: Any,
) -> Any:
    """The value before a first write, or None unreadable (logged once, written or not)."""
    if restorer.neutral is not None:
        return restorer.neutral
    baseline = before if before is not None else (
        restorer.baseline_of(hass, restorer.entity_id) if restorer.baseline_of else None)
    log_held(entry, f"off_restore_baseline_{key}", baseline is None,
             "No baseline readable from %s: %s, nothing to restore it to", restorer.entity_id,
             "written" if restorer.write_unread else "not written")
    return baseline


async def _give_back(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, key: str, hold: Hold, restorer: Restorer, reason: str,
) -> bool | None:
    """Write ``hold``'s value before to its entity: True landed, None ended with nothing to write, False still held.

    A failure is logged once and owed (:func:`_owe`); it never raises into off or unload.
    """
    if restorer.back_to is not None and (now := restorer.back_to(entry)) is not None:
        hold.before = now
    entity_id, value = hold.entity_id, hold.before
    if restorer.waits is not None and restorer.waits(hass, entry, config, reason):
        return False
    if value is None or (restorer.theirs is not None and restorer.theirs(hass, entity_id)):
        _not_owed(hass, entry, hold)
        return None
    err = await _refusal(hass, hold, restorer)
    if log_held(entry, f"off_restore_{key}", err is not None,
                "Restore of %s to %s on %s failed: %s", entity_id, value, reason, err):
        return None if _owe(hass, entry, key, hold) else False
    _not_owed(hass, entry, hold)
    if restorer.restored is not None:
        restorer.restored(entry, entity_id, value)
    _LOGGER.info("Restored %s to %s (%s)", entity_id, value, reason)
    return True


async def _refusal(hass: HomeAssistant, hold: Hold, restorer: Restorer) -> Any:
    """Send ``hold``'s value before; why it did not land, or None. An entity Home Assistant would skip is never called (D16-k3-2)."""
    if restorer.is_entity and not delivers_to(hass.states.get(hold.entity_id)):
        return "the entity is unavailable, so Home Assistant would drop the call"
    if restorer.same_stands and hold.written == hold.before:
        return None
    try:
        answer = await restorer.write(hass, hold.entity_id, hold.before)
    except Exception as exc:  # noqa: BLE001 - told by the caller's latch
        return exc
    return None if answer is None or answer else "the entity takes no set-point write"


def _owed_issue(entry: HeatPumpOptimizerConfigEntry, entity_id: str) -> str:
    return f"{ISSUE_OWED}_{entry.entry_id}_{entity_id}"


def _in_words(key: str, hold: Hold) -> str:
    """The value before, as a person sets it by hand."""
    if hold.entity_id.startswith(_ON_OFF):
        return "on" if hold.before else "off"
    return str(MODES[hold.before].options[0]) if hold.before in MODES else f"{hold.before}{_kind(key).unit}"


def _not_owed(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, hold: Hold) -> None:
    """``hold`` was given back, or its entity is commanded again: nothing is asked of a person."""
    if hold.owed_since is not None:
        issues.clear_issue(hass, _owed_issue(entry, hold.entity_id))
        hold.owed_since = None


def _owe(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str, hold: Hold) -> bool:
    """A try failed: past :data:`OWED_FOR` the repair asks a person to set the value, and a hold
    whose slot has left its entity ends there: True, and nothing is written over what the person sets. Any other is kept,
    since its slot may be written again, and its repair raised again at each try."""
    now = dt_util.utcnow()
    if hold.owed_since is None or hold.owed_since > now:
        hold.owed_since = now
    if now - hold.owed_since < OWED_FOR:
        return False
    issues.set_issue(hass, _owed_issue(entry, hold.entity_id), True, translation_key=ISSUE_OWED,
                     placeholders={"entity": hold.entity_id, "value": _in_words(key, hold)})
    held = _RECORDS[entry]
    return held.armed.get(key) is not hold


async def async_restore(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, reason: str, *, only: Container[str] | None = None,
    still: Callable[[], bool] = lambda: True,
) -> int:
    """Give back the holds whose exits name ``reason``, or those of ``only``, and every one in ``left``; how many landed.

    One try each in the order of :data:`HOLDS`, those with a write in flight last, whatever the one before it did. A key
    whose restore is in flight is left to that restore. Each waits for the writes in flight on it (:func:`writing`), so a
    call that never returns holds back its own key alone. Saved after each hold that changed: a pass cut short repeats no
    landed restore.
    """
    held = await _armed_record(hass, entry)
    if held.closing and reason not in _CLOSING_REASONS:
        return 0  # the unload, stop or removal gives back what is held itself
    sent = 0
    for key, hold in list(held.left):
        sent += still() and await _restore_one(hass, entry, config, held, key, hold, reason)
    keys = held.armed.keys() | held.writing.keys()  # a write in flight may not have armed yet
    selected = [
        key for key in sorted([k for k in HOLDS if k in keys] + [k for k in keys if k not in HOLDS], key=lambda k: k in held.writing)
        if (reason in _exits(key) if only is None else key in only)
    ]
    family_batch = [k for k in selected if reason in (REMOVE, STOP) and any(k.startswith(p) for p in _FAMILIES)]
    if family_batch and still():
        results = await asyncio.gather(*(_restore_one(hass, entry, config, held, k, None, reason) for k in family_batch))
        sent += sum(1 for ok in results if ok)
    for key in selected:
        if key in family_batch:
            continue
        if still():
            sent += await _restore_one(hass, entry, config, held, key, None, reason)
    held.restores += sent
    held.last_restore = reason if sent else held.last_restore
    return sent


async def _restore_one(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, held: _Held, key: str, past: Hold | None, reason: str,
) -> bool:
    """One try for ``key``'s hold, or for ``past``, one in ``left``; True when its value landed."""
    mark = key if past is None else f"{key} {past.entity_id}"
    if mark in held.busy:
        return False
    held.busy.add(mark)  # a write not yet armed is refused from here on
    try:
        if past is None:  # an entity its slot has left has no write in flight
            await _writes_ended(held, key)
        # either may have been given back meanwhile
        hold = held.armed.get(key) if past is None else next((h for _was, h in held.left if h is past), None)
        if hold is None:
            return False
        restorer, was = _restorer(key, config), hold.as_row()
        if restorer is None:
            _LOGGER.warning("No writer left for %s: %s keeps the optimizer's value; set it to %s by hand",
                            key, hold.entity_id, _in_words(key, hold))
            done: bool | None = None
        else:
            async with writing(hass, entry, key):  # an unload waits for this restore too
                done = await _give_back(hass, entry, config, key, hold, restorer, reason)
        if done is not False:
            held.left = [row for row in held.left if row[1] is not hold]
            if held.armed.get(key) is hold:  # the write's own echo may have ended the hold already
                held.armed.pop(key)
        if done is not False or hold.as_row() != was:
            await _save(held)
        return done is True
    finally:
        held.busy.discard(mark)


def _reads_off(hass: HomeAssistant, restorer: Restorer) -> bool:
    """Whether the restorer's ``switch`` reads off; False for any other target."""
    return restorer.switch and switch_reads(hass, restorer.entity_id) is False


def _watch_hold(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str, entity_id: str,
) -> Callable[[], None]:
    """End ``key``'s hold when its switch comes on, whoever turned it on, or is turned off by a person.

    Both are read from the change itself, never from the state as it stands: its
    context is the last write's, and a person who moves the set-point of a held
    ``climate`` did not turn it off. ``was`` is the last reading that said on or off,
    so a dropout between two readings hides no change. A hold an unload could not
    restore is watched on with no entry loaded (:func:`_unwatch`).
    """
    was = switch_reads(hass, entity_id)

    @callback
    def _changed(event: Any) -> None:
        nonlocal was
        old, new = event.data.get("old_state"), event.data.get("new_state")
        before, now = reads_on(getattr(old, "state", None), entity_id), reads_on(getattr(new, "state", None), entity_id)
        if now is None:
            return
        before, was = was if before is None else before, now
        if now:  # from off only: just after the off write a slow device still reads on
            over = before is False
        else:  # a call the switch had already answered while on is not the one that turned it off
            over = before is True and by_person(new) and new.context != getattr(old, "context", None)
        if over:
            entry.async_create_task(hass, async_disarm(hass, entry, key))  # not the run's tasks: they end at its unload

    return async_track_state_change_event(hass, [entity_id], _changed)


def watch_change(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, entity_id: str,
    standing: Callable[[], Standing | None], shown: Callable[[Any], float | None], tolerance: Callable[[], float],
) -> None:
    """Keep ``standing``'s marks of what happened to its entity: gone away, left by a person, or kept for a while.

    Read from each change itself, never from the state as it stands at the next step: a
    thermostat's next room reading names no one. ``shown`` is the value a state shows, in the
    unit of the record. One listener per entry and entity, until the entry unloads.
    """
    watched = _WATCHED.setdefault(entry, set())
    if entity_id in watched:
        return

    @callback
    def _changed(event: Any) -> None:
        old, new = (event.data.get(key) for key in ("old_state", "new_state"))
        if (held := standing()) is not None:
            away = getattr(new, "state", None) in (None, "unavailable", "unknown")
            held.saw(shown(old), shown(new), by_person(new), away, tolerance(), dt_util.utcnow().timestamp())
    unsubscribe = async_track_state_change_event(hass, [entity_id], _changed)
    watched.add(entity_id)

    def _end() -> None:
        watched.discard(entity_id)
        unsubscribe()
    entry.async_on_unload(_end)


def watch_switch(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, entity_id: str, standing: Callable[[], Standing | None]) -> None:
    """:func:`watch_change` of an entity that is on or off (``inputs.reads_on``): 1.0 on, 0.0 off, None for neither."""
    def shown(state: Any) -> float | None:
        on = reads_on(getattr(state, "state", None), entity_id)
        return None if on is None else float(on)
    watch_change(hass, entry, entity_id, standing, shown, lambda: 0.0)


async def tell_switch(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, entity_id: str, told: Standing, on: bool, write: Awaitable[Sent],
) -> None:
    """Await ``write``, which switches the entity ``on`` or off; ``told`` asks for it until it has landed or is held, and
    where it is owed until the switch shows it or a person sets another value (:meth:`.Standing.saw`)."""
    told.sending(float(on))
    watch_switch(hass, entry, entity_id, lambda: told)
    told.under_way += 1
    try:
        sent = await write
    finally:
        told.under_way -= 1
    if sent is not Sent.OWED or switch_reads(hass, entity_id) is on:
        told.asked = None


def _stop_switches(config: Any) -> dict[str, Restorer]:
    """The configured switches Home Assistant's stop gives back, by key."""
    made = {key: _restorer(key, config) for key in HOLDS if STOP in _exits(key)}
    return {key: restorer for key, restorer in made.items() if restorer is not None and restorer.switch and restorer.entity_id}


async def _disarm_unwatched(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any) -> None:
    """End the holds a person's off ended while no :func:`_watch_hold` ran, as far as the state still tells.

    That is between a restart and the setup: the state's context is its off's while no later write followed the change.
    """
    for key, restorer in _stop_switches(config).items():
        state: Any = hass.states.get(restorer.entity_id)
        if _reads_off(hass, restorer) and by_person(state) and state.last_changed == state.last_updated:
            await async_disarm(hass, entry, key)


def _holds(keys: Iterable[str], reason: str = STOP) -> bool:
    """Whether ``reason`` gives one of ``keys`` back."""
    return any(reason in _exits(key) for key in keys)


@callback
def _unwatch(held: _Held, *, owed: bool = False) -> None:
    """End the switches' listeners; ``owed``: not while a switch is still held."""
    while held.watches and not (owed and _holds(held.armed)):
        held.watches.pop()()


async def async_unload(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, *, final: bool,
) -> None:
    """``async_unload_entry``'s restore: every hold, the :data:`GRACE` ones after the window unless ``final``.

    A timer gives back what stays held after :data:`UNLOAD_GRACE_S`, and again as long, until nothing is owed or a
    setup takes over. Called once, after :meth:`~.entry_tasks.EntryTasks.end`: nothing can arm behind it.
    """
    held = await _armed_record(hass, entry)
    held.begun = None
    await async_restore(hass, entry, config, UNLOAD, only=None if final else {k for k in held.armed if GRACE not in _exits(k)})

    async def _due(_now: Any) -> None:
        mine = held.later  # None or another once a setup or a removal decides, also while a device is slow to answer
        await async_restore(hass, entry, config, UNLOAD, still=lambda: held.later is mine)
        if held.later is mine:
            _end_grace(held)
            _later()

    def _later() -> None:
        held.later = async_call_later(hass, UNLOAD_GRACE_S, _due) if held.armed or held.left else None
    _later()


def _end_grace(held: _Held) -> None:
    """Cancel the timer an unload left: a setup or a removal decides now."""
    if held.later is not None:
        held.later()
        held.later = None


async def _async_open(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any) -> _Held:
    """A setup's start, tried or done: writes are taken again and the held switch is watched."""
    held = await _armed_record(hass, entry)
    held.closing = False
    held.begun = time.monotonic() if held.begun is None else held.begun
    await _disarm_unwatched(hass, entry, config)
    _unwatch(held)  # what the last run left listening
    held.watches = [_watch_hold(hass, entry, key, r.entity_id) for key, r in _stop_switches(config).items()]
    entry.async_on_unload(lambda: _unwatch(held, owed=True))
    return held


async def async_begin(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any,
                      hand_back: Callable[[], Awaitable[Any]], cycled: Callable[[], bool]) -> None:
    """Before a setup's first read, which may fail or never return. Where the last run left a write owed (a crash), ``hand_back``
    runs each minute until a cycle has ``cycled``, whose own tick goes on; and at once, all that a setup failing each time gets."""
    held = await _async_open(hass, entry, config)
    if not (held.armed or held.left):
        return
    ended: list[Callable[[], None]] = []

    def _end() -> None:
        while ended:
            ended.pop()()

    async def _tick(_now: Any = None) -> None:
        if cycled():
            _end()
        else:
            await hand_back()

    ended.append(async_track_time_interval(hass, _tick, _START_TICK))
    entry.async_on_unload(_end)  # a failed setup runs these too
    await hand_back()


def plan_overdue(entry: HeatPumpOptimizerConfigEntry, limit: float | None) -> bool:
    """Whether ``limit`` minutes have passed since a plan was first asked for, by a clock no time change moves."""
    held = _RECORDS.get(entry)
    return held is not None and held.begun is not None and limit is not None and time.monotonic() - held.begun > limit * 60.0


async def async_setup(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any) -> None:
    """``async_setup_entry``, its runtime set: keep the holds this config still commands, give the others back."""
    _end_grace(await _armed_record(hass, entry))  # before the rest: the timer gives back what this config keeps
    held = await _async_open(hass, entry, config)
    if stood := [key for key in held.armed if STOP in _exits(key)]:
        _LOGGER.warning("The last run ended without switching %s back on; the first plan decides on it now", _names(stood))

    async def _stop() -> None:
        await async_let_go(hass, entry, config, STOP)

    entry.async_on_unload(hass.async_add_shutdown_job(HassJob(_stop)))
    if _reslot(hass, held, config):
        await _save(held)
    back = _not_ours(held, config)
    for key in held.armed.keys() - back:
        _not_owed(hass, entry, held.armed[key])  # commanded again
    await async_restore(hass, entry, config, UNLOAD, only=back)


def _reslot(hass: HomeAssistant, held: _Held, config: Any) -> bool:
    """Put each hold under the slot that names its entity now; one that no slot names waits in ``left``. Whether one moved."""
    moved = False
    for key, hold in list(held.armed.items()):
        restorer = _restorer(key, config)
        if restorer is not None and not restorer.would_arm(hold):
            moved = _leave(held, key, hold, restorer) or moved
    return _follow(hass, held, config) or moved


def _not_ours(held: _Held, config: Any) -> set[str]:
    """The keys whose hold ``config`` does not command any more."""
    made = {key: _restorer(key, config) for key in held.armed}
    return {key for key, r in made.items() if r is not None and not (r.ours and r.would_arm(held.armed[key]))}


async def _run_before_stop(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, held: _Held, before_by: float,
) -> None:
    """Run the restorers' ``before_stop`` bounded by ``before_by``, each with one stop-time write exemption."""
    hooks = {key: r.before_stop for key in HOLDS if (r := _restorer(key, config)) is not None and r.before_stop is not None}
    try:
        async with asyncio.timeout_at(before_by):
            for key, hook in hooks.items():
                held.stopping.add(key)
                try:
                    await hook(hass, entry, config)
                except TimeoutError:
                    raise
                except Exception as err:  # noqa: BLE001 - a stop hook never blocks stop restores
                    log_held(entry, f"off_restore_before_stop_{key}", True,
                             "Before-stop hook for %s failed: %s", _names((key,)), err)
                finally:
                    held.stopping.discard(key)
    except TimeoutError:
        log_held(entry, "off_restore_before_stop_timeout", True,
                 "Gave up running before-stop hooks for %s; continuing shutdown",
                 _names(hooks))


async def async_let_go(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, reason: str) -> None:
    """Give back what ``reason`` names, as Home Assistant stops or as the entry is removed; never raises.

    Nothing arms from here on. What failed is tried once more; what has not
    landed within :data:`STOP_WAIT_S` is given up, still held.
    """
    held = await _armed_record(hass, entry)
    first_stop = reason == STOP and not held.closing
    held.closing = True
    now = asyncio.get_running_loop().time()
    if held.let_go_by is None:
        held.let_go_by = now + STOP_WAIT_S
    elif now >= held.let_go_by:
        return  # the first try used the whole wait, and said so
    if first_stop:
        await _run_before_stop(hass, entry, config, held, min(held.let_go_by, now + STOP_WAIT_S / 2))
    if reason == REMOVE:  # no listener since the unload, or in this process at all
        _end_grace(held)
        await _disarm_unwatched(hass, entry, config)
    try:
        async with asyncio.timeout_at(held.let_go_by):
            for _try in range(2):
                if _holds(held.armed.keys() | held.writing.keys(), reason) or (held.left and reason == REMOVE):
                    await async_restore(hass, entry, config, reason)
    except TimeoutError:
        _LOGGER.warning("Gave up handing back %s after %g s; it may still be as the optimizer left it",
                        _names(k for k in held.armed if reason in _exits(k)), STOP_WAIT_S)
    _unwatch(held)


async def async_cycle(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, off: bool, stale: bool,
    cooling: bool = False,
) -> int:
    """Once per cycle, and each minute one is in flight: give back what is still held while the optimizer has let go.

    ``off`` (the mode is Off) gives every hold back, which retries one that
    failed at the mode change (D16-s3-04). ``stale`` (the plan is stale in a plan
    mode) and ``cooling`` (the pump's mode reads cooling) give back what
    :data:`HOLDS` names for them, and every cycle what this config does not
    command any more (D16-s3-71). A latched fault holds all but Off.
    """
    held = await _armed_record(hass, entry)
    if held.left and _follow(hass, held, config):
        await _save(held)
    if off:
        return await async_restore(hass, entry, config, OFF)
    if fault_hold.held(entry):
        return 0
    asked = [reason for reason, on in ((STALE, stale), (COOLING, cooling)) if on]
    only = _not_ours(held, config) | {k for k in held.armed for reason in asked if reason in _exits(k)}
    return await async_restore(hass, entry, config, (*asked, NOT_OURS)[0], only=only) if only or held.left else 0


async def async_mode_change(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, old: str, new: str
) -> int:
    """The off rule's mode half (tvofi, 2026-11-07): entering ``MODE_OFF`` restores.

    Called by ``async_set_mode`` before the mode is set; staying off, or any
    other change, writes nothing.
    """
    if new in SOLVING_MODES and old not in SOLVING_MODES:
        (await _armed_record(hass, entry)).begun = time.monotonic()  # no plan was asked for before
    if new != MODE_OFF or old == MODE_OFF:
        return 0
    return await async_restore(hass, entry, config, OFF)


async def async_armed_entry(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str) -> Hold | None:
    """The key's hold, or None."""
    return (await _armed_record(hass, entry)).armed.get(key)


async def async_rebaseline(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str, entity_id: str, value: Any
) -> bool:
    """C2: move the key's value before to ``value`` while it is held on ``entity_id``.

    The only way a captured one moves (a user's edit adopted, a set-point of the user's changed in the options); False,
    and nothing saved, when the key is not held on that entity.
    """
    held = await _armed_record(hass, entry)
    hold = held.armed.get(key)
    if hold is None or hold.entity_id != entity_id:
        return False
    if hold.before != value:
        hold.before = value
        await _save(held)
    return True


async def async_consumer_state(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str) -> dict[str, Any]:
    """C3: the consumer's own persisted mapping, mutable; a restore leaves it.

    Saved by :func:`async_save_state`, and by the restore that follows a
    ``restored`` callback; never read here.
    """
    await _armed_record(hass, entry)
    return consumer_state(entry, key)


def consumer_state(entry: HeatPumpOptimizerConfigEntry, key: str) -> dict[str, Any]:
    """C3 for a caller inside a restore (``restored``), whose record is loaded; else empty."""
    held = _RECORDS.get(entry)
    return {} if held is None else held.consumers.setdefault(key, {})


async def async_save_state(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """C3: persist the record, consumer state included."""
    await _save(await _armed_record(hass, entry))


async def async_forget(hass: HomeAssistant, entry_id: str) -> None:
    """``async_remove_entry``: drop the entry's persisted record.

    The removal before it gave back what it could; nothing is written here. A
    hold that is still there is named once, with the value to set by hand (C4).
    """
    store = _store(hass, entry_id)
    raw = await load_mapping(store, "off-restore store") or {}
    now, past = _holds_of(store, raw)
    for key, hold in (*now.items(), *past):
        _LOGGER.warning("Removed with %s still displaced by %s: set it to %s by hand",
                        hold.entity_id, _kind(key).name, _in_words(key, hold))
    for key in hold_migration.older(raw):
        _LOGGER.warning("Removed with %s still armed: what it wrote keeps the optimizer's value", key)
    try:
        await store.async_erase()
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Could not remove the off-restore store: %s", err)


def diagnostics(entry: HeatPumpOptimizerConfigEntry) -> dict[str, Any]:
    """The armed consumers and the restores counted for ``entry``."""
    held = _RECORDS.get(entry)
    if held is None:
        return {"armed": [], "restores": 0, "last_restore": None}
    return {"armed": sorted(held.armed), "restores": held.restores, "last_restore": held.last_restore,
            **({"left": sorted(key for key, _hold in held.left)} if held.left else {})}
