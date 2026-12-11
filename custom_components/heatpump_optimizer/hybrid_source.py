"""The hybrid second heat source's state: its two switches, their store and its availability.

Outside request #4001 (Markus8510), design 558aa60aa6 section 3. Pure: the
flags live in a per-coordinator side table, written only through
``coordinator.async_set_hybrid_source``; ``boost.py`` persists and restores
them with the session's other held switches, so this module reaches no
Home Assistant import. Nothing here reads an entity: the coordinator passes
the read.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Any, TypeGuard
from weakref import WeakKeyDictionary


#: The mode's keys (part 3b offers them): the mode, the entity saying the
#: source is enabled for the season, and whether the source owns hot water.
CONF_HYBRID_SOURCE_ENABLED = "hybrid_source_enabled"
CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY = "hybrid_source_availability_entity"
CONF_HYBRID_SOURCE_OWNS_DHW = "hybrid_source_owns_dhw"

STORE_VERSION = 1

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


def configured(config: Mapping[str, Any] | None) -> TypeGuard[Mapping[str, Any]]:
    """Whether the hybrid mode is configured on this entry."""
    return bool((config or {}).get(CONF_HYBRID_SOURCE_ENABLED))


def flags_of(coord: Any) -> HybridFlags:
    """The live flags of ``coord``; the defaults before a write or a restore."""
    return _FLAGS.get(coord, HybridFlags())


def flags_from(raw: Mapping[str, Any] | None) -> HybridFlags:
    """The stored flags; a missing, unreadable or predating field reads as its default."""
    raw = raw or {}
    enabled, manual = raw.get("enabled"), raw.get("manual")
    return HybridFlags(enabled=enabled if isinstance(enabled, bool) else True,
                       manual=manual if isinstance(manual, bool) else False)


def adopt(coord: Any, flags: HybridFlags) -> HybridFlags:
    """Publish ``flags`` as ``coord``'s live flags."""
    _FLAGS[coord] = flags
    return flags


def changed(flags: HybridFlags, enabled: bool | None, manual: bool | None) -> HybridFlags:
    """``flags`` with each given switch set; ``None`` keeps it."""
    return replace(flags, enabled=flags.enabled if enabled is None else bool(enabled),
                   manual=flags.manual if manual is None else bool(manual))


def payload(flags: HybridFlags) -> dict[str, bool]:
    """The stored record (``store.DOMAINS["hybrid_source"]``)."""
    return {"enabled": flags.enabled, "manual": flags.manual}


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


def freeze_fields(
    config: Mapping[str, Any] | None, flags: HybridFlags, *,
    cooling: bool, read: Callable[[Mapping[str, Any], str], Any],
) -> dict[str, bool]:
    """The hybrid ``learning_freeze.Facts`` fields; none, and nothing read, with the mode unconfigured.

    ``read(config, key)`` returns the availability entity's ``InputReading``
    (``read_bool``), called only when one is mapped.
    """
    if not configured(config):
        return {}
    reading = read(config, CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY) if config.get(
        CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY) else None
    reason = availability_reason(
        flags, cooling=cooling, mapped=reading is not None,
        state=reading.flag if reading is not None and reading.ok else None,
        stale=reading is not None and reading.stale)
    return {
        "hybrid_source": reason in _UNMODELLED,
        "hybrid_owns_dhw": reason is None and bool(config.get(CONF_HYBRID_SOURCE_OWNS_DHW)),
    }
