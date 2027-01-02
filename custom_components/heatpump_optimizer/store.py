"""The store-load boundary: a ``Store`` whose loads cannot hand back a non-finite number.

Learned/live state uses multiple ``QuarantiningStore`` and ``LedgerStore``
constructions feeding loader seams over ``float()`` guards that miss non-finite
floats (``float('nan')`` raises nothing; ``np.clip`` propagates NaN and clamps
+-inf). Finiteness was therefore enforced per demonstrated field, leaving
siblings open. Round-6 instances (#1296/#1345): the former
``apply_cooling_rate`` and ``DefrostDerate.from_dict``'s ``duty`` grid.

This module closes the class by construction instead of one more guard: every
store is a ``QuarantiningStore``, whose ``async_load`` scrubs poisoned numeric
leaves (non-finite, or of a magnitude no writer produces) to ``None`` — the
loaders' own absent-data default — so a poisoned leaf is quarantined at the
one persistence boundary and no per-seam guard can be forgotten, because no
seam decides finiteness or magnitude any more.

The rule that a store must be this type is enforced, not remembered: the
standing sweep ``tests/finite_boundary.py`` derives the boundary set from the
tree (every ``QuarantiningStore(...)`` construction, and zero raw ``Store(...)``
constructions outside it) and drives a non-finite leaf through each boundary.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import math
import os
from collections.abc import Awaitable, Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone, tzinfo
from types import MappingProxyType
from typing import Any, TypeVar, cast

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import const as c
from .drift import stored_instant
from .ledger import migrate_ledger_v1
from .issues import create_issue
from .log_latch import log_held
from .store_schema import (
    Domain,
    UNDECLARED,
    trie_child,
    flags_apart,
    domain_tries,
    off_domain,
    store_name,
    stored_fields,
)

_LOGGER = logging.getLogger(__name__)

#: Home Assistant's ``Store`` bounds its payload to a JSON-shaped container
#: (a mapping or a sequence). The boundary never widens that; it scrubs leaves.
_StorePayload = TypeVar("_StorePayload", bound=Mapping[str, Any] | Sequence[Any])

#: Home Assistant's refusal of a downgrade, raised before the migration hook,
#: exists from 2026.3 only; the floor hacs.json declares has no such class and hands a
#: newer document to the hook instead, which surfaces it there. Imported only
#: where it exists: an unguarded import fails every store, and the
#: integration, on the floor (#1869). Empty, ``except`` catches nothing.
_DOWNGRADE: tuple[type[Exception], ...] = ()
try:
    from homeassistant.exceptions import UnsupportedStorageVersionError
except ImportError:  # the declared floor
    pass
else:
    _DOWNGRADE = (UnsupportedStorageVersionError,)

#: Store keys whose last load found a newer release's document. Keyed, not
#: per instance: a writer may build a fresh store to save (away's does), and
#: no store of the key may save over it (#1869).
_NEWER_ON_DISK: set[str] = set()

#: Store keys whose owner's last load was cancelled or raised: an unreadable
#: file, which Home Assistant re-raises as ``HomeAssistantError`` (only corrupt
#: JSON is moved aside and reads as none). The loader starts from its defaults
#: in memory, and a save of those would replace the intact document, so none
#: lands until the owner's read does (#4496). Keyed, as ``_NEWER_ON_DISK`` is;
#: the value is the WARNING that says so, held until a read lands.
_UNREAD: dict[str, str] = {}


def _unread_text(key: str, why: str) -> str:
    return (f"{key}: {why}; its loader starts afresh, and nothing is saved over the stored file until a "
            "restart reads it (delete the file to start over)")


#: No writer stores a number this large (an epoch in ms is 1.8e12), so one that
#: is -- ``2**64``, ``1e300``, a key of that size -- is a corrupt leaf, and is
#: quarantined here exactly as a non-finite one is (round-9 class P1).
ABSURD = 1e15


def _poisoned(value: Any) -> bool:
    """A leaf no writer produces: non-finite, or of magnitude ``ABSURD`` or more.

    A ``str`` counts by what ``float()`` makes of it (``"NaN"``, ``"Infinity"``,
    ``"1e300"`` …): those are the spellings a loader's coercion turns into a
    poisoned number without raising, which its ``(TypeError, ValueError)``
    guard cannot see. ``bool`` is an ``int`` to Python and never poisoned.
    """
    if isinstance(value, bool):
        return False
    if isinstance(value, str):
        try:
            value = float(value)
        except (TypeError, ValueError, OverflowError):
            return False
    if isinstance(value, int):
        return abs(value) >= ABSURD
    if isinstance(value, float):
        return not math.isfinite(value) or abs(value) >= ABSURD
    return False


def _sanitize(value: Any) -> Any:
    """Recursively scrub poisoned numeric leaves (``_poisoned``) to ``None``.

    A dict entry whose key is poisoned is dropped. Anything else -- a finite
    number below ``ABSURD``, a non-numeric string the loader will refuse on its
    own -- passes through untouched, so the boundary never rewrites a healthy
    payload.
    """
    if isinstance(value, dict):
        return {k: _sanitize(v) for k, v in value.items() if not _poisoned(k)}
    if isinstance(value, list):
        return [_sanitize(child) for child in value]
    if isinstance(value, tuple):
        return tuple(_sanitize(child) for child in value)
    return None if _poisoned(value) else value


def _rewritten(before: Any, after: Any, path: str = "") -> list[str]:
    """The ``/``-joined path of each leaf or key ``after``, a load's scrub of ``before``, does not carry over.

    The scrub keeps every container, so ``after`` is walked by ``before``'s shape.
    """
    if isinstance(before, dict):
        return [p for k, v in before.items() for p in (
            _rewritten(v, after[k], f"{path}/{k}") if k in after else [f"{path}/{k}"])]
    if isinstance(before, (list, tuple)):
        return [p for i, (v, w) in enumerate(zip(before, after)) for p in _rewritten(v, w, f"{path}/{i}")]
    return [] if after is before or after == before else [path]


def _bound_instants(
    value: Any,
    bound: datetime,
    where: str,
    naive_zone: tzinfo | None = None,
    hits: list[str] | None = None,
    path: tuple[str | int, ...] = (),
    node: Mapping[str, Any] = MappingProxyType({}),
) -> Any:
    """Bound every stored instant to ``bound``: none may lie beyond it.

    A stored instant was stamped by the clock that ran when it was written. A
    clock that ran ahead then (no RTC, NTP not yet synced) leaves a stamp the
    corrected clock has not reached, and every ``now - stamp`` window the
    stamp opens then holds for the clock's whole error -- a cooldown, a grace
    period, a disinfection timer, one sibling at a time (round 9). Bounded
    here, once, so no loader and no later parse of the string decides it.
    A leaf is an instant when it is a date *and* a time; a date-only day key
    is not one. A number is one where ``node`` declares its unit
    (``_bound_epoch``). A naive leaf is read in ``naive_zone``, the zone its loader
    reads it in, and bounded as a naive wall time there (``None``: a store whose
    fields are read in UTC or in Home Assistant's zone, so held to both). Only a leaf beyond the bound is rewritten, so a
    healthy payload comes back unchanged. ``hits`` collects the ``/``-joined
    path of every leaf it rewrote: a loader whose rule differs for a stamp
    ahead of the clock (the outage heartbeat, card C13) reads it there, since
    the bound leaves it equal to now. ``node`` is the store's ``DOMAINS``
    trie at ``path``: a field declaring ``ahead_h`` may lie that much past
    ``bound`` -- wherever it is stored, since an embedded payload's alias
    carries its writer's declaration with it (D1-s2-01).
    """
    if isinstance(value, dict):
        return {
            k: _bound_instants(v, bound, where, naive_zone, hits, path + (k,), trie_child(node, k, "*"))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [
            _bound_instants(child, bound, where, naive_zone, hits, path + (i,), trie_child(node, str(i), "#"))
            for i, child in enumerate(value)
        ]
    domain = node.get("")
    kept = _bound_leaf(value, domain if isinstance(domain, Domain) else UNDECLARED, bound, naive_zone)
    if kept != value:
        _LOGGER.warning("%s: stored instant %s is ahead of the clock; bounded to %s", where, value, kept)
        if hits is not None:
            hits.append("/".join(map(str, path)))
    return kept


def _bound_leaf(value: Any, domain: Domain, bound: datetime, naive_zone: tzinfo | None) -> Any:
    """One stored leaf held to ``bound``, as ``_bound_instants`` states; ``value`` itself when inside it."""
    if domain.epoch_s:
        return _bound_epoch(value, domain, bound)
    # A declared instant is parsed as its loader parses it, whatever its spelling (D1-s2-72).
    if not isinstance(value, str) or (
            domain.kind != "instant" and not (len(value) >= 16 and value[10:11] in ("T", " "))):
        return value
    when = stored_instant(value, None)
    if when is None:
        return value
    limit = bound + timedelta(hours=domain.ahead_h)  # undeclared: 0
    if when.tzinfo is not None:
        limit = limit.astimezone(when.tzinfo)
    else:
        # No stated zone: the smaller offset gives the earlier wall time.
        zone = naive_zone or min((timezone.utc, dt_util.DEFAULT_TIME_ZONE),
                                 key=lambda z: limit.astimezone(z).utcoffset() or timedelta(0))
        limit = limit.astimezone(zone).replace(tzinfo=None)
    if when <= limit:
        return value
    return limit.isoformat()


def _bound_epoch(value: Any, domain: Domain, bound: datetime) -> Any:
    """An epoch stamp held to ``bound`` (#4482).

    One ahead reads as the bound, or as ``None`` where its field declares
    ``ahead_unset``.
    """
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return value
    limit = bound.timestamp() / domain.epoch_s
    if value <= limit:
        return value
    if domain.ahead_unset:
        return None
    return int(limit) if isinstance(value, int) else limit


def _saved_back(key: str, payload: Any, bounded: Sequence[str]) -> bool:
    """Whether a load of the store keyed ``key`` may save ``payload``, none of its ``bounded`` paths ``ahead_told``."""
    told = {"/".join(map(str, p)) for p, _k, d, _v in stored_fields(store_name(key) or "", payload) if d and d.ahead_told}
    return told.isdisjoint(bounded)


def quarantines(payload: Any) -> bool:
    """Whether the next load would scrub a poisoned leaf of ``payload`` (``_sanitize``)."""
    return bool(_sanitize(payload) != payload)


def _where(store: Any) -> str:
    """``store``'s key, as the log and the repairs name it."""
    return str(getattr(store, "key", None) or getattr(store, "_key", "store"))


def _log_off_domain(store: Any, data: Any) -> None:
    """Name the stored fields no declaration covers, or that lie outside theirs.

    Diagnostic only: each loader enforces its fields' domains, and a field no
    entry in ``DOMAINS`` declares is refused by the standing sweep, not here.
    """
    where = _where(store)
    off = off_domain(where, data) if store_name(where) else []
    if off:
        _LOGGER.debug("%s: %d stored field(s) off their declared domain: %s", where, len(off), off[:5])


async def load_mapping(store: Any, what: str) -> dict[str, Any] | None:
    """``store``'s payload when it is a dict, else ``None``; a failed load is logged and reads as none.

    Shared prelude for restores that start from nothing on a bad read
    (``boost``, ``away``, the pump arbiter). ``room_record._load`` and
    ``slab_keep.py`` handle their own load errors directly.
    """
    try:
        raw = await store.async_load()
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Could not load %s: %s", what, err)
        return None
    return raw if isinstance(raw, dict) else None


async def save_held(owner: Any, what: str, save: Callable[[], Awaitable[object]]) -> bool:
    """Run ``save``; whether it landed. A failure is held per ``(owner, what)``.

    D1-s3-05: every persist handler logged its failure at DEBUG, so a save that
    failed on every pass, or a payload builder that raised, stopped the store
    persisting with nothing above Home Assistant's default level. ``save``
    builds its payload inside the call, so a builder bug is held with the
    transport failures: an ERROR with its traceback when the outage starts,
    DEBUG while it holds, ``Resolved`` on the first save that lands
    (``log_held``). ``owner`` outlives the call, as ``log_held`` requires: the
    kept store, or the coordinator where a store is built per call; a record
    dataclass is unhashable and cannot key the latch.
    """
    key = "persist_" + what.replace(" ", "_")
    try:
        await save()
    except Exception as err:  # noqa: BLE001 - a lost save never breaks its caller
        log_held(owner, key, True, "Could not persist %s: %s", what, err, exc_info=err)
        return False
    log_held(owner, key, False)
    return True

class _Reads:
    """The reads of one store key in flight, whichever store object runs them (D1-s2-74).

    Keyed, as ``_UNREAD`` is: several modules build a store per call, so a
    save from one object must wait for the latest load another started.
    """

    #: The latest read, kept until the next one, and the tasks reading.
    latest: asyncio.Future[None] | None = None
    tasks: frozenset[asyncio.Task[Any] | None] = frozenset()


_READS: dict[str, _Reads] = {}


def _delete_set_aside(path: str) -> None:
    """Delete ``path``'s ``.corrupt.<time>`` copies. One that will not go stops no other, and is raised after them."""
    folder, name = os.path.split(path)
    failed: OSError | None = None
    for beside in os.listdir(folder) if os.path.isdir(folder) else ():
        if beside.startswith(f"{name}.corrupt."):
            try:
                os.remove(os.path.join(folder, beside))
            except OSError as err:
                failed = err
    if failed is not None:
        raise failed


class QuarantiningStore(Store[_StorePayload]):
    """A ``Store`` whose ``async_load`` scrubs poisoned numeric leaves.

    The finiteness and magnitude properties live here, at the single
    persistence boundary, instead of at each loader seam. A corrupted store
    reaches a loader already sanitized, so a poisoned leaf becomes that
    loader's own absent-data default and nothing poisoned is reachable from
    the live model — whatever store, field or class the poison arrived in.
    """

    #: Digest of the payload the last ``async_save_if_changed`` saw accepted;
    #: ``None`` once anything else wrote the store, or before any write.
    _digest: str | None = None

    def __init__(
        self,
        hass: Any,
        version: int,
        key: str,
        *args: Any,
        lead: timedelta | None = timedelta(0),
        naive_zone: tzinfo | None = None,
        **kwargs: Any,
    ) -> None:
        """``lead``: how far ahead of the clock a stored instant may lie.

        Zero for a store of things that happened; the longest legitimate lead
        for one holding expiries (a boost's maximum); ``None`` disables the
        bound (used for user-set instants and ``boost._hybrid_store``).
        ``naive_zone``: the one zone the store's loader reads every naive instant in,
        the one it passes ``drift.stored_instant``; unstated, a naive instant
        is held to both that rule's zones, UTC and Home Assistant's.
        """
        super().__init__(hass, version, key, *args, **kwargs)
        #: Where a version mismatch is surfaced (``_surface_version``).
        self._issue_hass = hass
        self._major = version
        self._store_key = key
        self._reads = _READS.setdefault(key, _Reads())
        self._lead = lead
        self._naive_zone = naive_zone
        #: Paths of the instants the last load rewrote to the bound.
        self.bounded: list[str] = []

    @contextmanager
    def _in_flight(self) -> Iterator[None]:
        """Mark this task's read as the one a save waits for, until the block ends."""
        self._reads.latest = reading = asyncio.get_running_loop().create_future()
        task = asyncio.current_task()
        self._reads.tasks = self._reads.tasks | {task}
        try:
            yield
        finally:
            self._reads.tasks = self._reads.tasks - {task}
            reading.set_result(None)

    async def _async_read(self) -> tuple[_StorePayload | None, list[str]]:
        """The document scrubbed and bounded, and the paths bounded; no verdict on who may save."""
        where = _where(self)
        node = domain_tries().get(store_name(where) or "", {})
        data = self._scrubbed(await super().async_load(), node, where)
        hits: list[str] = []
        if self._lead is not None:
            bound = dt_util.as_utc(dt_util.now()) + self._lead
            data = _bound_instants(data, bound, where, self._naive_zone, hits, (), node)
        return cast(_StorePayload | None, data), hits

    async def async_load(self) -> _StorePayload | None:
        """The document, for the owner, which installs it: this read alone decides whether saves are blocked."""
        with self._in_flight():
            try:
                _NEWER_ON_DISK.discard(self._store_key)
                data, self.bounded = await self._async_read()
                _UNREAD.pop(self._store_key, None)
                if self.bounded and _saved_back(_where(self), data, self.bounded):
                    # Saved as bounded, so no later boot bounds it afresh and re-opens
                    # its window (#4481). A reader's save does not wait on its own load.
                    await save_held(self._issue_hass, f"the bounded {_where(self)}", lambda: self.async_save(data))
                _log_off_domain(self, data)
                for held in ("unread", "version"):
                    log_held(self._issue_hass, f"store_{held}_{self._store_key}", False)
                return data
            except _DOWNGRADE:
                _NEWER_ON_DISK.add(self._store_key)
                self._surface_version("store_version_newer", "it was saved by a newer release than this one")
                raise
            except NotImplementedError:  # read, at a version no migration reads: a reset, saved
                _UNREAD.pop(self._store_key, None)
                raise
            except asyncio.CancelledError:  # nothing installed: a save is refused, and says so (a shutdown makes none)
                _UNREAD.setdefault(self._store_key, _unread_text(self._store_key, "its read was cancelled"))
                raise
            except Exception as err:
                _UNREAD[self._store_key] = _unread_text(self._store_key, f"could not be read ({err})")
                # Latched on hass: a loader that reads again each cycle warns once.
                log_held(self._issue_hass, f"store_unread_{self._store_key}", True, _UNREAD[self._store_key])
                raise

    async def async_peek(self) -> _StorePayload | None:
        """The document, for a caller that does not install it as this store's state.

        Whether saves are blocked is the owner's read's to decide (#4496), so
        this one records no verdict, landed or failed. It starts once the read
        in flight is over: Home Assistant parks a second load on the first, so
        a cancelled peek would otherwise break the owner's read, or the reverse.
        """
        while self._reads.latest is not None and not self._reads.latest.done():
            await self.async_wait_for_read()
        with self._in_flight():
            return (await self._async_read())[0]

    def _scrubbed(self, raw: Any, node: Mapping[str, Any], where: str) -> Any:
        """``raw`` without its unreadable leaves; ``None`` for a declared store whose root is no mapping.

        Whatever that rewrites is named in one WARNING a load (#4483).
        """
        if node and raw is not None and not isinstance(raw, dict):
            _LOGGER.warning("%s: the stored document is a %s, not a mapping; read as none", where, type(raw).__name__)
            return None
        data = flags_apart(_sanitize(raw), node)
        lost = _rewritten(raw, data)
        if lost:
            _LOGGER.warning("%s: %d stored field(s) unreadable, read as absent: %s", where, len(lost), lost[:5])
        return data

    async def _async_migrate_func(
        self, old_major_version: int, old_minor_version: int, old_data: Any
    ) -> Any:
        """Home Assistant's migration hook; this default migrates nothing.

        Home Assistant calls it when a stored document's version differs from
        this store's. A store whose version is bumped overrides it (a subclass),
        and the standing sweep refuses a version above 1 on a store that does
        not (``tests/finite_boundary.py``, #1740). Reached anyway -- an override
        handed a version it does not know -- a major mismatch is surfaced, where
        the loader would otherwise reset at DEBUG; then ``NotImplementedError``,
        the base hook's own answer, so the document is not re-saved unmigrated
        and a minor-only mismatch is read as stored, as Home Assistant does.
        """
        # The declared floor hands a downgrade here rather than refusing it.
        if old_major_version > self._major:
            _NEWER_ON_DISK.add(self._store_key)
        if old_major_version != self._major:
            self._surface_version(
                "store_version", f"it was saved at version {old_major_version} and this release reads "
                f"{self._major}", stored=str(old_major_version), reads=str(self._major))
        raise NotImplementedError

    def _surface_version(self, key: str, detail: str, **numbers: str) -> None:
        """A WARNING (``detail``) and a ``key`` repair from ``numbers``, never the prose (#3798).

        Latched on hass, as the unread one is: a loader that reads again each cycle warns once.
        """
        where = _where(self)
        log_held(
            self._issue_hass, f"store_version_{self._store_key}", True,
            "%s: %s; no migration reads it, so its loader starts afresh", where, detail,
        )
        create_issue(
            self._issue_hass, c.DOMAIN, f"store_version_{where}",
            is_fixable=False, severity=ir.IssueSeverity.WARNING,
            translation_key=key,
            translation_placeholders={"store": where, **numbers},
        )

    async def async_save(self, data: Any) -> None:
        """Save, once this store's read in flight, if any, has landed.

        A document built from memory before the startup read lands replaces
        the persisted state with the defaults that read is about to
        overwrite (D1-s2-52). So ``data`` may be a function, called after the
        wait; a writer passes one, or waits before building. Nor a newer
        release's document the last load could not read: the loader starts
        afresh in memory, and reinstalling that release finds it intact
        (#1869). A reading task does not wait: Home Assistant saves a
        migration's result from inside the load, and waiting there would wait
        on itself (#1740) -- or on a second load, which Home Assistant parks
        on the first (#1869). Nor a document the last load could not read at
        all: the loader's defaults are not the state on disk (#4496).
        """
        self._digest = None
        if asyncio.current_task() not in self._reads.tasks:
            await self.async_wait_for_read()
        if self.keeps_document():
            if self._store_key in _UNREAD:  # said already after a failed read; first here after a cancelled one
                log_held(self._issue_hass, f"store_unread_{self._store_key}", True, _UNREAD[self._store_key])
            _LOGGER.debug("%s: a newer release's or an unread document is kept; not saved", self._store_key)
            return
        await super().async_save(data() if callable(data) else data)

    def keeps_document(self) -> bool:
        """Whether the document on disk is one no save may replace: a newer release's, or one not read."""
        return self._store_key in _NEWER_ON_DISK or self._store_key in _UNREAD

    async def async_read_landed(self) -> bool:
        """Whether this store's document was read, once any read in flight is over.

        For a factory reset, whose undo point is the documents as read: with
        one unread it would keep defaults, so the reset is refused whole.
        """
        await self.async_wait_for_read()
        if self.keeps_document():
            _LOGGER.warning("%s: could not be read, so a factory reset would lose it and is refused; restart "
                            "Home Assistant, or delete the file to start over", self._store_key)
        return not self.keeps_document()

    async def async_replace(self, data: Any) -> None:
        """Save ``data`` over a document no read landed on: a user's undo, whole and deliberate."""
        _UNREAD.pop(self._store_key, None)
        await self.async_save(data)

    async def async_erase(self) -> None:
        """For good, as the entry is removed: the file, and every copy Home Assistant set aside because it could not read it.

        ``async_remove`` leaves those copies, which a store that only starts over keeps for a repair by hand.
        """
        try:
            await self.async_remove()
        finally:
            await self._issue_hass.async_add_executor_job(_delete_set_aside, self.path)

    async def async_save_if_changed(self, data: Any) -> None:
        """``async_save``, unless this store last accepted exactly ``data``.

        For a writer that runs every cycle and mostly changes nothing: a
        rewrite is disk wear. The digest is the store's own, so it describes
        what this store holds and no other writer can go round it -- a plain
        ``async_save`` forgets it -- and it is recorded only after the save
        returned, so a failed write is retried, not skipped as written.
        """
        digest = hashlib.sha256(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()
        if digest == self._digest:
            return
        await self.async_save(data)
        self._digest = None if self.keeps_document() else digest

    async def async_wait_for_read(self) -> None:
        """Return once the read in flight, if any, has landed.

        A writer that saves its whole payload from memory waits here first: a
        write before a startup read lands replaces the stored state with the
        fresh defaults that read is about to overwrite (R6, round 9: a mode set
        during startup zeroed the comfort learner). Shielded, so a cancelled
        writer does not cancel the future another writer awaits.
        """
        if self._reads.latest is not None:
            await asyncio.shield(self._reads.latest)


class LedgerStore(QuarantiningStore[_StorePayload]):
    """The money store; v2 stamps what a v1 document holds as the old basis."""

    async def _async_migrate_func(
        self, old_major_version: int, old_minor_version: int, old_data: Any
    ) -> Any:
        if old_major_version == 1 and isinstance(old_data, dict):
            return migrate_ledger_v1(old_data)
        return await super()._async_migrate_func(old_major_version, old_minor_version, old_data)


class EntryRecord:
    """One entry's small record, ``<domain>_<entry>_<name>``; its owner builds the store per call.

    Built per call, as ``save_held`` allows, so the owner holds no loaded store
    and its read future: a coordinator copied with ``copy.deepcopy`` copies it as data.
    """

    def __init__(self, hass: HomeAssistant, entry_id: str, name: str) -> None:
        self.hass, self.key = hass, f"{c.DOMAIN}_{entry_id}_{name}"
        self.saved_at: datetime | None = None
