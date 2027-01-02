"""The one owner of the off and unload restore (R10-GENERIC-HEAT-CURVE).

Owner ruling (tvofi, #201, 2026-11-07): turning the optimizer off restores the
baseline. A consumer is a writer of one entity that owes that entity a value
when the optimizer lets go of it: on ``MODE_OFF``, on ``async_unload_entry``,
and once more for a write left armed by a crash, at the first of either after
the restart. This module is that seam's one owner; a consumer registers a
factory at import (:func:`register_consumer`) and calls :func:`async_arm`
before each write. The coordinator calls :func:`async_mode_change` and
:func:`async_cycle`, and its shutdown runs :func:`async_unload` once no write is
in flight; ``__init__`` calls :func:`async_setup`, :func:`async_expire`, :func:`async_let_go`
and :func:`async_forget`. Everything is keyed on the
config entry, never the coordinator, so a consumer needs no coordinator to
reach it and a restart's new coordinator finds the same persisted record. A second consumer -- the pump
arbiter's space set-point (R10-ARBITER-OFF-RESTORE) -- registers its own
factory and edits nothing here.

**Every written entity** (ADR-004; D16 owner ruling, tvofi, 2026-11-15: each
written entity is returned to its baseline once). A writer of several
entities whose baseline is a computed row registers a release function
instead (:func:`register_release`), armed as a neutral entry. Restores run
in registration order, and :func:`async_cycle` runs them from every cycle, and each minute while one is in flight:
all of them while the mode is Off, which retries a restore that failed and
catches a write that raced the mode change, those registered
``stale=True`` while the plan is stale, when the cycle stops actuating, and
those registered ``cooling=True`` while the pump's mode reads cooling: the
space circuit's entities, which the user's season takes back
(``supply_hold``).

**Baseline.** A consumer with a fixed ``neutral`` (the heat curve's offset
kind: 0) is restored to it, on the entity its current config names; its armed
entry is ``None``. One without (``neutral=None``: the heat curve's persistent
kind) is restored to the reading captured by its first :func:`async_arm`,
before its first write, and its armed entry records that entity beside the
value: ``{"entity_id", "value"}``. The armed set is persisted per entry, so a
restart never re-captures a value the optimizer itself wrote: the baseline
read before the first write survives until the restore that spends it.

**Rule R** (design/R10-GENERIC-HEAT-CURVE-PERSISTENT, C1). A baseline entry is
restored by its own record -- its value to its entity -- whatever the config
now names, so a baseline never lands on an entity it was not read from, and a
key is armed on one entity at a time: an arm naming another entity, or a
neutral kind, first restores the recorded one. A consumer whose config is
cleared is restored through the writer it registered.
:func:`async_rebaseline` is the one way a captured baseline moves (a user's
edit adopted), and each consumer may keep a small persisted mapping of its own
in the same record (:func:`async_consumer_state`), which a restore leaves alone.

**Unload grace** (owner ruling, tvofi, 2026-12-12, "B", on #3529; narrowing
ADR-004's hand-back at unload). A release registered with ``keeps`` is not
handed back by an unload at once: :func:`async_unload` defers it by
:data:`UNLOAD_GRACE_S`, the deferral persisted beside the armed set. A setup of
the same entry inside the window (:func:`async_setup`) for which ``keeps``
answers True cancels it and leaves the key armed, so a reload never writes the
pump's baseline between two plans; a setup ``keeps`` refuses, the window's
expiry and :func:`async_expire` (a removal) hand it back. A disable is final at
the unload itself. An unload still deferred when Home Assistant stops loses its
timer with the process; the persisted deferral leaves the next start's setup to decide.

**In flight** (D1-k1-1). A consumer's arm and the write it guards are one
unit against a restore: the consumer opens :func:`writing` around both, and a
restore of that key first waits for every write in flight on it to land, so
the restore's write comes after the optimizer's and leaves the baseline. A
write whose arm the restore refused (its key in flight) simply ends.

**Restore.** One write per armed consumer, bypassing the consumer's own write
policy (its latch, its rate guard), and counted. A failure is latched and
keeps the consumer armed, so the next off or unload tries again; it never
raises into the caller.

**Home Assistant's stop** (owner ruling, tvofi, 2026-12-24) runs no unload. The
keys registered ``stop=True`` -- the heat pump's power switch -- are restored by
:func:`async_let_go`: in a shutdown job, which Home Assistant awaits before the
stop event on which MQTT, ZHA and Z-Wave JS disconnect. A failed try is made once
more, both inside one :data:`STOP_WAIT_S`. From the
first on nothing arms, so no write follows the restore. The next start
finds the key disarmed and the switch on: its first plan decides afresh. Every
other key, and one whose restore failed, stays armed on disk: the first off,
unload, stop or removal after the next start restores it, and that start's
setup says that the switch was left off. A consumer registered with
``before_stop`` (``circulation.SPACE``) runs inside :func:`async_let_go` on
``stop`` after arming closes, bounded inside :data:`STOP_WAIT_S` (at most half,
reserving the rest for ``stop=True`` restores) with a single stop-time write
exemption, so a heating circulation pump that only the tank stop holds is told
to run and stays armed like any other write.
"""
from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Iterable, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import timedelta
from typing import TYPE_CHECKING, Any, TypeVar
from weakref import WeakKeyDictionary

from homeassistant.core import HassJob, HomeAssistant, callback
from homeassistant.helpers.event import async_call_later, async_track_state_change_event, async_track_time_interval
from homeassistant.util import dt as dt_util

from . import entry_tasks
from .const import DOMAIN, MODE_OFF, SOLVING_MODES, finite_float
from .inputs import reads_on, switch_reads
from .log_latch import log_held
from .store import QuarantiningStore, load_mapping, save_held
from .write_record import Sent, Standing, by_person, delivers_to

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)
_T = TypeVar("_T")

OFF_RESTORE_STORE_VERSION = 1

#: How long an unload holds back a ``keeps`` release for the setup that follows
#: (:func:`async_unload`). A reload's setup skips the cold solve and lands in
#: seconds; five minutes also covers a slow host's first refresh, while a pump
#: left by a reload that never sets up is handed back within one plan step.
UNLOAD_GRACE_S = 300.0

#: How often a start hands back while no cycle has commanded the pump (:func:`async_begin`).
_START_TICK = timedelta(minutes=1)

#: How long a stop or a removal waits for the ``stop=True`` restores in all: half
#: of the 20 s Home Assistant gives every integration's shutdown jobs together.
STOP_WAIT_S = 10.0


@dataclass(frozen=True)
class Restorer:
    """What one consumer restores, built from the entry's config by its factory.

    ``write(hass, entity_id, value)`` sends ``value`` in the entity's own
    unit. ``neutral`` is the fixed restore value; ``None`` restores the
    baseline ``baseline_of(hass, entity_id)`` returned at the first arm.
    ``restored(entry, entity_id, value)``, when given, is told each restore
    write that succeeded, so the consumer's own write record names what the
    entity was last told; the restore never edits that record itself.
    ``write_unread``: an unreadable baseline arms a restore of nothing, and
    the write proceeds rather than waiting for a person to act. That entry is
    kept until a restore drops it, so the optimizer's own write is never
    captured as the baseline. ``unread_value``, when given, is what an entry
    an earlier release armed with no baseline restores; that entry is kept
    too, never replaced by a reading. None restores nothing there. ``is_entity``: True when
    the target is an HA entity (services skip it while unavailable per
    :func:`write_record.delivers_to`, so it stays armed); False for MQTT topics.
    ``switch``: an on/off target whose ``neutral`` is on. Only an off the optimizer
    wrote is restored: one found off is not armed, and a hold ends when it comes on or
    when the change to off is a signed-in person's (:func:`_watch_hold`).
    """

    entity_id: str
    write: Callable[[HomeAssistant, str, float], Awaitable[Any]]
    neutral: float | None = None
    baseline_of: Callable[[HomeAssistant, str], float | None] | None = None
    restored: Restored | None = None
    write_unread: bool = False
    unread_value: float | None = None
    is_entity: bool = True
    switch: bool = False


Factory = Callable[[Any], "Restorer | None"]
Writer = Callable[[HomeAssistant, str, float], Awaitable[Any]]
#: ``restored(entry, entity_id, value)``: told each restore write that succeeded.
Restored = Callable[[Any, str, float], None]
#: ``release(hass, entry, config, reason)``: hand a consumer's entities back;
#: True once nothing is owed, False keeps the key armed for the next cycle.
Release = Callable[[HomeAssistant, Any, Any, str], Awaitable[bool]]
#: ``before_stop(hass, entry, config)``: run on Home Assistant's stop after arming closes, bounded inside STOP_WAIT_S.
BeforeStop = Callable[[HomeAssistant, Any, Any], Awaitable[None]]

#: The restores that run once the entry's writers are closed.
_CLOSING_REASONS = ("unload", "stop", "remove")

#: Consumer key -> its factory. Filled at import by each consumer module.
_CONSUMERS: dict[str, Factory] = {}
#: Consumer key -> the write that restores a baseline entry once its factory
#: answers None (rule R: the entity was cleared from the config), and who is told.
_WRITERS: dict[str, tuple[Writer, Restored | None]] = {}
#: Consumer key -> its release function, for a consumer registered with one.
_RELEASES: dict[str, Release] = {}
#: Every registered key in registration order, the order restores run in ->
#: whether a stale plan restores it too.
_STALE: dict[str, bool] = {}
#: Consumer key -> whether the pump's mode reading cooling restores it too.
_COOLING_RESTORES: dict[str, bool] = {}
#: The keys Home Assistant's stop and a removal restore too (:func:`async_let_go`).
_STOP_RESTORES: dict[str, bool] = {}
#: Consumer key -> hook awaited on Home Assistant's stop after arming closes (:func:`async_let_go`).
_BEFORE_STOP: dict[str, BeforeStop] = {}
#: Release key -> its ``keeps(entry)``, for a release an unload defers (:func:`async_unload`).
_KEEPS: dict[str, Callable[[Any], bool]] = {}


@dataclass(frozen=True)
class LetGo:
    """What a release is handed in place of the entry once the unload's runtime is gone.

    At the grace window's expiry or a removal Home Assistant has deleted the
    entry's ``runtime_data``; this carries the one the unload let go of.
    """

    entry_id: str
    runtime_data: Any


def register_consumer(
    key: str, factory: Factory, write: Writer | None = None, *, restored: Restored | None = None,
    stale: bool = False, cooling: bool = False, stop: bool = False,
    before_stop: BeforeStop | None = None,
) -> None:
    """Make ``key`` restorable: ``factory(config)`` is its restorer, or None unconfigured.

    ``write`` restores a baseline once the entity is cleared from the config, and tells ``restored``.
    ``stale``: restored on a stale plan too, for an entity whose command is cut from the plan.
    ``cooling``: restored while the pump's mode reads cooling, for an entity of the space circuit.
    ``stop``: restored as Home Assistant stops, for an entity that would leave the house without heat.
    ``before_stop``: awaited on Home Assistant's stop after arming closes, bounded inside :data:`STOP_WAIT_S`.
    """
    _CONSUMERS[key] = factory
    _STALE[key] = stale
    _COOLING_RESTORES[key] = cooling
    _STOP_RESTORES[key] = stop
    if write is not None:
        _WRITERS[key] = (write, restored)
    if before_stop is not None:
        _BEFORE_STOP[key] = before_stop


def register_release(key: str, release: Release, *, keeps: Callable[[Any], bool] | None = None) -> None:
    """Make ``key`` restorable by ``release``, which owns what it writes and to which entities.

    ``keeps``: an unload defers this release, and a setup it answers True for keeps the key armed.
    """
    _RELEASES[key] = release
    _STALE[key] = False
    _COOLING_RESTORES[key] = False
    if keeps is not None:
        _KEEPS[key] = keeps


@dataclass
class _Held:
    """Per config entry: the persisted armed set, and the restores counted."""

    store: Any
    loaded: bool = False
    #: Consumer key -> None (neutral or unreadable ``write_unread``), else
    #: ``{"entity_id": str, "value": float}``.
    armed: dict[str, Any] = field(default_factory=dict)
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
    #: Keys an unload deferred (:func:`async_unload`), persisted as ``deferred``.
    deferred: set[str] = field(default_factory=set)
    #: The deferral's timer cancel, its config and the runtime the unload let go of.
    grace: tuple[Callable[[], None], Any, Any] | None = None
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
            held.armed = _armed_of(entry, raw)
            deferred = raw.get("deferred")
            if isinstance(deferred, list):
                held.deferred = {str(k) for k in deferred}
            state = raw.get("state")
            if isinstance(state, Mapping):
                held.consumers = {str(k): dict(v) for k, v in state.items() if isinstance(v, Mapping)}
            held.loaded = True
    return held


def armed(entry: HeatPumpOptimizerConfigEntry, key: str) -> bool:
    """Whether ``key`` owes a restore; for a caller inside :func:`writing`, whose record is loaded."""
    held = _RECORDS.get(entry)
    return held is not None and key in held.armed


async def async_disarm(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str) -> None:
    """The entity is back at its ``neutral`` by another write than a restore's: nothing is owed any more."""
    if armed(entry, key):
        held = await _armed_record(hass, entry)
        held.armed.pop(key)
        await _save(held)


def _armed_of(owner: Any, raw: Mapping[str, Any]) -> dict[str, Any]:
    """The stored armed set, less every entry that holds no usable value.

    An entry is a baseline mapping, a bare number, or None for a neutral one.
    Anything else is dropped, never read as None: a None entry can restore a
    fixed value, which switched on a pump that was off (D1-s2-08). Each one
    dropped is logged once per ``owner``.
    """
    armed = raw.get("armed")
    entries: dict[str, Any] = {}
    for key, stored in armed.items() if isinstance(armed, Mapping) else ():
        if isinstance(stored, Mapping):
            entity_id, value = stored.get("entity_id"), finite_float(stored.get("value"))
            if isinstance(entity_id, str) and value is not None:
                entries[str(key)] = {"entity_id": entity_id, "value": value}
        elif stored is None or finite_float(stored) is not None:
            entries[str(key)] = finite_float(stored)
        log_held(owner, f"off_restore_unusable_{key}", str(key) not in entries,
                 "The value stored to restore for %s is unusable (%r): nothing is restored", key, stored)
    return entries


async def _save(held: _Held) -> None:
    data: dict[str, Any] = {"armed": dict(held.armed)}
    if held.consumers:  # a neutral consumer's record keeps #3299's one key (I4)
        data["state"] = held.consumers
    if held.deferred:  # a record with nothing deferred is unchanged
        data["deferred"] = sorted(held.deferred)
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


async def _landed(held: _Held, key: str) -> None:
    """Wait until no write is in flight on ``key``."""
    while marks := held.writing.get(key):
        await next(iter(marks)).wait()


async def async_landed(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str) -> None:
    """Wait until no write by consumer ``key`` is in flight; it still arms and writes afterwards."""
    await _landed(await _armed_record(hass, entry), key)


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
            await _landed(held, next(iter(held.writing)))
    finally:
        late.cancel()


#: Consumer key -> what the owner of the house calls the thing it writes.
_PLAIN_NAMES = {
    "pump_arbiter_supply": "the heat pump's power switch",
    "pump_arbiter_row": "the heat pump's mode, hot-water set-point or night mode",
    "pump_arbiter_space": "the heating set-point",
    "heat_curve": "the heat-curve entity",
    "heat_curve_mqtt": "the heat curve's MQTT topic",
    "compressor_frequency": "the compressor frequency",
    "mixing_valve_target": "the mixing valve",
    "circulation_space": "the heating circulation pump",
    "circulation_dhw": "the hot-water circulation pump",
    "disinfection": "the disinfection switch",
}


def _warn_waiting(held: _Held) -> None:
    """Name the writes an unload still waits for."""
    _LOGGER.warning(
        "Still waiting for %s to answer the last command after %g s. The integration cannot unload, "
        "reload or be removed until it does; check the device or script behind it",
        " and ".join(sorted(_PLAIN_NAMES.get(key, key) for key in held.writing)), entry_tasks.END_WAIT_S)


async def async_arm(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, key: str,
    *, baseline_c: float | None = None,
) -> bool:
    """Before a write by consumer ``key``: arm its restore; False refuses the write.

    The first arm captures the baseline of a consumer with no ``neutral`` and
    persists it with its entity: ``baseline_c`` where the consumer knows the
    reading is no baseline (its own last write), else the reading. A later
    arm, in this run or after a restart, keeps it. An unreadable baseline refuses the write, what it would restore
    being unknown, unless the restorer is ``write_unread``. A baseline entry for another entity, or under a neutral
    restorer, is restored first (rule R), and a failure refuses the write; a
    neutral entry under a baseline restorer is dropped unwritten, so a neutral
    is never written to a target that has none. A key whose restore is in
    flight refuses the write, which would land over the restore's.
    """
    factory = _CONSUMERS.get(key)
    restorer = factory(config) if factory is not None else None
    if restorer is None and key not in _RELEASES:
        return False  # unregistered or unconfigured: no record is made for it
    held = await _armed_record(hass, entry)
    if key in held.busy or not await may_write(hass, entry):
        return False
    if restorer is not None and key not in held.armed and _reads_off(hass, restorer):
        return True  # already off, and not by the optimizer: written, never claimed
    if restorer is not None:
        return await _arm_restorer(hass, entry, held, key, restorer, baseline_c)
    if key not in held.armed:  # a release consumer: a neutral entry, armed once
        held.armed[key] = None
        await _save(held)
    return True


async def _arm_restorer(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, held: _Held, key: str,
    restorer: Restorer, baseline_c: float | None,
) -> bool:
    """:func:`async_arm` for a consumer with a restorer: keep, replace or capture its entry."""
    if key in held.armed:
        current = held.armed[key]
        if not isinstance(current, dict):
            if (current is not None or restorer.neutral is not None or restorer.write_unread
                    or restorer.unread_value is not None):
                return True  # #3299's entry, unchanged
            # A neutral entry under a baseline restorer: replaced below, never written.
        elif restorer.neutral is None and current["entity_id"] == restorer.entity_id:
            return True
        elif not await _restore_baseline(hass, entry, held, key, restorer, "rearm"):
            return False  # latched, still armed: nothing to save
        else:  # saved before the new entity is read, or a restart restores the old one again (D16-s3-04)
            await _save(held)
    baseline = None if restorer.neutral is not None else _captured(hass, entry, key, restorer, baseline_c)
    if baseline is None and restorer.neutral is None and not restorer.write_unread:
        return False
    held.armed[key] = None if baseline is None else {"entity_id": restorer.entity_id, "value": baseline}
    await _save(held)
    return True


def _captured(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str, restorer: Restorer, baseline_c: float | None,
) -> float | None:
    """The baseline a first arm captures, or None unreadable (logged once, written or not)."""
    baseline = baseline_c if baseline_c is not None else (
        restorer.baseline_of(hass, restorer.entity_id) if restorer.baseline_of else None)
    log_held(entry, f"off_restore_baseline_{key}", baseline is None,
             "No baseline readable from %s: %s, nothing to restore it to", restorer.entity_id,
             "written" if restorer.write_unread else "not written")
    return baseline


async def _restore_baseline(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, held: _Held, key: str,
    restorer: Restorer | None, reason: str,
) -> bool:
    """Rule R: write a baseline entry's value to its own entity; True when sent.

    The writer is the current restorer's, else the one registered for the key.
    A write that raises or answers False is a failure, latched and still armed.
    """
    entity_id, value = held.armed[key]["entity_id"], held.armed[key]["value"]
    # ``_land`` tells a restorer's own ``restored``; a cleared key's is told here.
    write, restored = (restorer.write, None) if restorer is not None else _WRITERS.get(key, (None, None))
    if write is None:
        _LOGGER.warning("No writer left for %s: %s keeps the optimizer's value; set it to %s by hand",
                        key, entity_id, value)
        held.armed.pop(key)
        return False
    landed = await _land(hass, entry, held, key, restorer, entity_id, value, reason, write, True)
    if landed and restored is not None:
        restored(entry, entity_id, value)
    return landed


async def _land(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, held: _Held, key: str, restorer: Restorer | None,
    entity_id: str, value: float, reason: str, write: Writer, refusable: bool,
) -> bool:
    """Send one restore write and settle it: latched and still armed, or told and disarmed.

    A write that raises is a failure. So is one answering False where
    ``refusable``. An entity target Home Assistant skips is a failure too,
    never sent; a baseline entry's target is always an entity (D16-k3-2).
    """
    try:
        err: Any = "the entity takes no set-point write"
        if (restorer is None or restorer.is_entity) and not delivers_to(hass.states.get(entity_id)):
            sent, err = False, "the entity is unavailable, so Home Assistant would drop the call"
        else:
            answer = await write(hass, entity_id, value)
            sent = answer is None or bool(answer) or not refusable
    except Exception as exc:  # noqa: BLE001 - a restore never raises into off or unload
        sent, err = False, exc
    if log_held(entry, f"off_restore_{key}", not sent,
                "Restore of %s to %s on %s failed: %s", entity_id, value, reason, err):
        return False
    if restorer is not None and restorer.restored is not None:
        restorer.restored(entry, entity_id, value)
    held.armed.pop(key, None)  # the write's own echo may have ended the hold already
    _LOGGER.info("Restored %s to %s (%s)", entity_id, value, reason)
    return True


async def async_restore(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, reason: str,
    *, only: Mapping[str, bool] | None = None, let_go: Any = None,
) -> int:
    """Restore every armed consumer; the number of restores that landed.

    Called on the transition into ``MODE_OFF``, from ``async_unload_entry``
    and by :func:`async_cycle`; ``only`` keeps it to the keys it maps to
    True; ``let_go``, a runtime the unload let go of, is handed to a
    release as a :class:`LetGo`. In registration order, one attempt per key, a key
    whose restore is in flight left to that restore, each after the writes in
    flight on it have landed (:func:`writing`). Saved after each key that
    changed the armed set: a pass cut short repeats no landed restore.
    An unconfigured neutral consumer is disarmed unwritten;
    a baseline entry writes via ``_WRITERS`` if registered, else disarms.
    """
    held = await _armed_record(hass, entry)
    if held.closing and reason not in _CLOSING_REASONS:
        return 0  # the unload, stop or removal restores what is armed itself
    before, sent = dict(held.armed), 0
    keys = before.keys() | held.writing.keys()  # a write in flight may not have armed yet
    for key in [k for k in _STALE if k in keys] + [k for k in keys if k not in _STALE]:
        if key in held.busy or (only is not None and not only.get(key)):
            continue
        held.busy.add(key)  # a write not yet armed is refused from here on
        try:
            await _landed(held, key)
            if key in held.armed:
                was = dict(held.armed)
                async with writing(hass, entry, key):  # an unload waits for this restore too
                    sent += await _restore_key(hass, entry, config, held, key, reason, let_go)
                if held.armed != was:
                    await _save(held)
        finally:
            held.busy.discard(key)
    held.restores += sent
    held.last_restore = reason if sent else held.last_restore
    return sent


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
        held: Standing | None = standing()
        if held is not None:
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
    """The configured ``stop=True`` switches, by key."""
    made = {key: _CONSUMERS[key](config) for key, stop in _STOP_RESTORES.items() if stop}
    return {key: restorer for key, restorer in made.items() if restorer is not None and restorer.switch}


async def _disarm_unwatched(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any) -> None:
    """End the holds a person's off ended while no :func:`_watch_hold` ran, as far as the state still tells.

    That is between a restart and the setup: the state's context is its off's while no later write followed the change.
    """
    for key, restorer in _stop_switches(config).items():
        state: Any = hass.states.get(restorer.entity_id)
        if _reads_off(hass, restorer) and by_person(state) and state.last_changed == state.last_updated:
            await async_disarm(hass, entry, key)


def _holds(keys: Iterable[str]) -> bool:
    """Whether one of ``keys`` is restored as Home Assistant stops."""
    return any(_STOP_RESTORES.get(key) for key in keys)


@callback
def _unwatch(held: _Held, *, owed: bool = False) -> None:
    """End the switches' listeners; ``owed``: not while a switch is still held."""
    while held.watches and not (owed and _holds(held.armed)):
        held.watches.pop()()


async def _restore_key(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, held: _Held, key: str, reason: str,
    let_go: Any = None,
) -> bool:
    """One armed key's restore; True when it landed and the key is disarmed."""
    baseline = held.armed[key]
    factory = _CONSUMERS.get(key)
    restorer = factory(config) if factory is not None else None
    if isinstance(baseline, dict):
        return await _restore_baseline(hass, entry, held, key, restorer, reason)
    value = None if restorer is None else next(
        (v for v in (restorer.neutral, baseline, restorer.unread_value) if v is not None), None)
    if restorer is not None and value is not None:
        return await _land(hass, entry, held, key, restorer, restorer.entity_id, value, reason, restorer.write, False)
    release = _RELEASES.get(key)
    try:
        # A release answering False still owes a write: armed, and tried again next cycle.
        owner = entry if let_go is None else LetGo(entry.entry_id, let_go)
        done = release is None or await release(hass, owner, config, reason)
    except Exception as err:  # noqa: BLE001 - a restore never raises into off or unload
        done = not log_held(entry, f"off_restore_{key}", True, "Release of %s on %s failed: %s", key, reason, err)
    if done:
        held.armed.pop(key)
        log_held(entry, f"off_restore_{key}", False)
    return done and release is not None


async def async_unload(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, *, final: bool,
) -> None:
    """``async_unload_entry``'s restore: every armed key, the ``keeps`` releases deferred unless ``final``.

    A deferred key stays armed and is named in the persisted record; a timer
    hands it back after :data:`UNLOAD_GRACE_S` unless a setup takes it first.
    Called once, after :meth:`~.entry_tasks.EntryTasks.end`: nothing can arm behind it.
    """
    held = await _armed_record(hass, entry)
    held.begun = None
    defer = set() if final else {k for k in _KEEPS if k in held.armed}
    await async_restore(hass, entry, config, "unload", only={k: k not in defer for k in held.armed})
    if defer:
        async def _due(_now: Any) -> None:
            await async_expire(hass, entry)
        held.grace = (async_call_later(hass, UNLOAD_GRACE_S, _due), config, getattr(entry, "runtime_data", None))
    if defer - held.deferred:
        held.deferred |= defer
        await _save(held)


async def _end_grace(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> tuple[set[str], Any]:
    """Cancel the deferral: the armed keys it held back, and its (config, runtime) or None."""
    held = await _armed_record(hass, entry)
    keys, grace = held.deferred & set(held.armed), held.grace
    held.grace = None
    if grace is not None:
        grace[0]()
    if held.deferred:
        held.deferred = set()
        await _save(held)
    return keys, None if grace is None else grace[1:]


async def async_expire(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """The grace window's end, or a removal: hand the deferred keys back now, through the let-go runtime.

    With no runtime in this process (a removal after a stop inside the window) nothing can be
    written; :func:`async_forget` names what stays armed.
    """
    keys, grace = await _end_grace(hass, entry)
    if keys and grace is not None:
        await async_restore(hass, entry, grace[0], "unload", only={k: True for k in keys}, let_go=grace[1])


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
    if not (await _async_open(hass, entry, config)).armed:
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
    """``async_setup_entry``, its runtime set: end a deferral, keeping each key its ``keeps`` answers True for.

    The rest are handed back now through the new runtime, as the unload would
    have; the deferral read from the store covers a Home Assistant stop inside the window.
    """
    keys, _grace = await _end_grace(hass, entry)
    held = await _async_open(hass, entry, config)
    for key in (k for k in held.armed if _STOP_RESTORES.get(k)):
        _LOGGER.warning("The last run ended without switching %s back on; the first plan decides on it now",
                        _PLAIN_NAMES.get(key, key))

    async def _stop() -> None:
        await async_let_go(hass, entry, config, "stop")

    entry.async_on_unload(hass.async_add_shutdown_job(HassJob(_stop)))
    back = {k: True for k in keys if k not in _KEEPS or not _KEEPS[k](entry)}
    if back:
        await async_restore(hass, entry, config, "unload", only=back)


async def _run_before_stop(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, held: _Held, before_by: float,
) -> None:
    """Run ``before_stop`` hooks bounded by ``before_by``, each with one stop-time write exemption."""
    try:
        async with asyncio.timeout_at(before_by):
            for key, cb in _BEFORE_STOP.items():
                held.stopping.add(key)
                try:
                    await cb(hass, entry, config)
                except TimeoutError:
                    raise
                except Exception as err:  # noqa: BLE001 - a stop hook never blocks stop restores
                    log_held(entry, f"off_restore_before_stop_{key}", True,
                             "Before-stop hook for %s failed: %s", _PLAIN_NAMES.get(key, key), err)
                finally:
                    held.stopping.discard(key)
    except TimeoutError:
        log_held(entry, "off_restore_before_stop_timeout", True,
                 "Gave up running before-stop hooks for %s; continuing shutdown",
                 " and ".join(sorted(_PLAIN_NAMES.get(k, k) for k in _BEFORE_STOP)))


async def async_let_go(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, reason: str) -> None:
    """Restore the ``stop=True`` keys as Home Assistant stops, or as the entry is removed; never raises.

    Nothing arms from here on. A restore that failed is tried once more; one that has
    not landed within :data:`STOP_WAIT_S` is given up, still armed.
    """
    held = await _armed_record(hass, entry)
    first_stop = reason == "stop" and not held.closing
    held.closing = True
    now = asyncio.get_running_loop().time()
    if held.let_go_by is None:
        held.let_go_by = now + STOP_WAIT_S
    elif now >= held.let_go_by:
        return  # the first try used the whole wait, and said so
    if first_stop:
        await _run_before_stop(hass, entry, config, held, min(held.let_go_by, now + STOP_WAIT_S / 2))
    if reason == "remove":  # no listener since the unload, or in this process at all
        await _disarm_unwatched(hass, entry, config)
    if any(_STOP_RESTORES.get(key) for key in held.armed.keys() | held.writing.keys()):
        try:
            async with asyncio.timeout_at(held.let_go_by):
                for _try in range(2):
                    if _holds(held.armed.keys() | held.writing.keys()):
                        await async_restore(hass, entry, config, reason, only=_STOP_RESTORES)
        except TimeoutError:
            _LOGGER.warning("Gave up switching %s back on after %g s; it may still be off",
                            _PLAIN_NAMES["pump_arbiter_supply"], STOP_WAIT_S)
    _unwatch(held)


async def async_cycle(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, off: bool, stale: bool,
    cooling: bool = False,
) -> int:
    """Once per cycle, and each minute one is in flight: restore what is still armed while the optimizer has let go.

    ``off`` (the mode is Off) restores every armed key, which retries a
    restore that failed at the mode change (D16-s3-04). ``stale`` (the plan
    is stale in a plan mode) restores the ``stale=True`` keys (D16-s1-04),
    and ``cooling`` (the pump's mode reads cooling) the ``cooling=True`` keys.
    With none set nothing is written. Nothing armed is a dictionary test.
    """
    if not (off or stale or cooling) or not (await _armed_record(hass, entry)).armed:
        return 0
    only = None if off else {k: (stale and _STALE[k]) or (cooling and _COOLING_RESTORES[k]) for k in _STALE}
    return await async_restore(hass, entry, config, "mode_off" if off else "plan_stale" if stale else "cooling", only=only)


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
    return await async_restore(hass, entry, config, "mode_off")


async def async_armed_entry(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str) -> dict[str, Any] | None:
    """The key's baseline entry ``{"entity_id", "value"}``, or None when it has none."""
    current = (await _armed_record(hass, entry)).armed.get(key)
    return dict(current) if isinstance(current, dict) else None


async def async_rebaseline(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, key: str, entity_id: str, value: float
) -> bool:
    """C2: move the key's baseline to ``value`` while it is armed on ``entity_id``.

    The only way a captured baseline moves (a user's edit, adopted); False,
    and nothing saved, when the key is not armed on that entity.
    """
    held = await _armed_record(hass, entry)
    current = held.armed.get(key)
    if not isinstance(current, dict) or current["entity_id"] != entity_id:
        return False
    held.armed[key] = {"entity_id": entity_id, "value": float(value)}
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

    The unload before it restored what it could; nothing is written here, so
    the restore keeps one owner (the design note's O4). A baseline entry still
    armed -- its unload restore failed -- is named once, with the value to set
    by hand (C4).
    """
    store = _store(hass, entry_id)
    raw = await load_mapping(store, "off-restore store") or {}
    for key, current in _armed_of(store, raw).items():
        if isinstance(current, dict):
            _LOGGER.warning("Removed with %s still displaced by %s: set it to %s by hand",
                            current["entity_id"], key, current["value"])
        else:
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
    return {"armed": sorted(held.armed), "restores": held.restores,
            "last_restore": held.last_restore}
