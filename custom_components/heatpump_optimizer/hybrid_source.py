"""The hybrid second heat source's state: its two switches, their store and its availability.

Outside request #4001 (Markus8510), design 558aa60aa6 section 3. The flags
live in a per-coordinator side table, written only through
``coordinator.async_set_hybrid_source`` and persisted through
``store.save_held`` / ``store.load_mapping`` as ``away.py`` persists its
override. Nothing here reads an entity: the coordinator passes the reading.
A mode that is not configured neither reads nor writes the store.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any
from weakref import WeakKeyDictionary

from .const import CONF_HYBRID_SOURCE_ENABLED, CONF_HYBRID_SOURCE_OWNS_DHW, DOMAIN
from .store import QuarantiningStore, load_mapping, save_held

STORE_VERSION = 1
_WHAT = "hybrid source flags"

#: Why the source is not available this cycle (``availability_reason``).
REASON_DISABLED = "disabled"
REASON_MANUAL = "manual"
REASON_COOLING = "cooling"
REASON_OFF = "off"
REASON_UNKNOWN = "unknown"
REASON_STALE = "stale"
#: Nothing models the source under these, yet it may be heating: the
#: house-response learners idle (D8; the parent's carry r2).
_UNMODELLED = frozenset({REASON_MANUAL, REASON_UNKNOWN, REASON_STALE})


@dataclass(frozen=True)
class HybridFlags:
    """The two switches. Defaults: a configured mode runs on its availability entity alone."""

    #: the source may run; off is a definite "not available"
    enabled: bool = True
    #: manual control: the mode is suspended, and the integration commands no boiler
    manual: bool = False


_FLAGS: WeakKeyDictionary[Any, HybridFlags] = WeakKeyDictionary()


def configured(config: Mapping[str, Any] | None) -> bool:
    """Whether the hybrid mode is configured on this entry."""
    return bool((config or {}).get(CONF_HYBRID_SOURCE_ENABLED))


def flags_of(coord: Any) -> HybridFlags:
    """The live flags of ``coord``; the defaults before a write or a restore."""
    return _FLAGS.get(coord, HybridFlags())


def _store(coord: Any) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(coord.hass, STORE_VERSION, f"{DOMAIN}_{coord.entry.entry_id}_hybrid_source", lead=None)


def flags_from(raw: Mapping[str, Any] | None) -> HybridFlags:
    """The stored flags; a missing, unreadable or predating field reads as its default."""
    raw = raw or {}
    enabled, manual = raw.get("enabled"), raw.get("manual")
    return HybridFlags(enabled=enabled if isinstance(enabled, bool) else True,
                       manual=manual if isinstance(manual, bool) else False)


async def set_flags(
    coord: Any, config: Mapping[str, Any] | None, *, enabled: bool | None = None, manual: bool | None = None,
) -> HybridFlags:
    """Publish the changed flags on ``coord``, then persist them whole; an unconfigured mode writes nothing."""
    old = flags_of(coord)
    if not configured(config):
        return old
    flags = replace(old, enabled=old.enabled if enabled is None else bool(enabled),
                    manual=old.manual if manual is None else bool(manual))
    _FLAGS[coord] = flags
    await save_held(coord, _WHAT, lambda: _store(coord).async_save(
        {"enabled": flags.enabled, "manual": flags.manual}))
    return flags


async def restore_flags(coord: Any, config: Mapping[str, Any] | None) -> None:
    """Load the stored flags onto ``coord``; an unconfigured mode reads nothing."""
    if configured(config):
        _FLAGS[coord] = flags_from(await load_mapping(_store(coord), _WHAT))


def availability_reason(
    flags: HybridFlags, *, cooling: bool, mapped: bool, state: bool | None, stale: bool
) -> str | None:
    """Why the source is not available, or ``None``: the flag AND the entity, when one is mapped.

    ``state`` is the availability entity's flag when it reads one; an
    unmapped entity means always available (D6).
    """
    if not flags.enabled:
        return REASON_DISABLED
    if flags.manual:
        return REASON_MANUAL
    if cooling:
        return REASON_COOLING
    if not mapped:
        return None
    if stale:
        return REASON_STALE
    if state is None:
        return REASON_UNKNOWN
    return None if state else REASON_OFF


def freeze_fields(config: Mapping[str, Any] | None, reason: str | None) -> dict[str, bool]:
    """The hybrid ``learning_freeze.Facts`` fields under availability ``reason``; none when unconfigured."""
    if not configured(config):
        return {}
    return {
        "hybrid_source": reason in _UNMODELLED,
        "hybrid_owns_dhw": reason is None and bool((config or {}).get(CONF_HYBRID_SOURCE_OWNS_DHW)),
    }
