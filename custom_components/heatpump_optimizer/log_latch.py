"""A transition latch for a persisting condition logged at WARNING.

R10 N-log-flood (#2226): a condition that persists (no forecast, no prices, a
malformed option) used to log WARNING on every cycle -- 48 a day, 192 for a
tariff option read four times a cycle. This helper logs WARNING when the
condition starts or its text changes, DEBUG while it holds, and INFO when it
clears: the outage latches' (``_tibber_fetch_failed``) shape, one helper
instead of per-site counters.

It lives in this leaf module so the coordinator, the pump arbiter and the input
reader each route a persisting condition through it without importing the
coordinator (which imports them all -- that would close an import cycle).
"""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any
from weakref import WeakKeyDictionary

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

#: Per owner, each persisting condition logged at WARNING and the text it was
#: logged with. A side table on boost.py's precedent, so the latch costs the
#: owner no attribute.
_HELD_CONDITIONS: WeakKeyDictionary[Any, dict[str, str]] = WeakKeyDictionary()


def log_held(
    owner: Any, key: str, active: bool, message: str = "", *args: Any,
    exc_info: BaseException | None = None,
) -> bool:
    """Whether condition ``key`` holds, logging only its transitions; returns ``active``.

    A condition that persists (no forecast, no prices, a malformed option)
    used to log WARNING on every cycle -- 48 a day, 192 for a tariff option
    read four times a cycle. Now WARNING when it starts or its text changes,
    DEBUG while it holds, INFO when it clears: the outage latches'
    (``_tibber_fetch_failed``) shape, one helper instead of per-site counters.

    ``owner`` is the object that outlives the call and carries the transition
    -- the coordinator for its own sites, ``hass`` for the pump arbiter and the
    input reader. It must be weak-referenceable; ``None`` (a snapshot built
    without its ``hass``) is logged every call rather than raising into a cycle.

    Every caller owes the clearing call (``active=False``) on the condition's
    recovery path: a key never cleared is a once-per-owner filter, and a
    condition that recovers and recurs would log nothing above DEBUG again.
    ``exc_info`` makes the start an ERROR carrying that exception's traceback.
    """
    # No stable owner means no transition to hold: a throwaway dict logs the
    # condition on every call, which is the only honest outcome without a key.
    held = {} if owner is None else _HELD_CONDITIONS.setdefault(owner, {})
    if not active:
        if held.pop(key, None) is not None:
            _LOGGER.info("Resolved: %s", key.replace("_", " "))
        return False
    text = message % args if args else message
    if held.get(key) == text:
        _LOGGER.debug("Still: %s", text)
    else:
        held[key] = text
        if exc_info is not None:
            _LOGGER.error("%s", text, exc_info=exc_info)
        else:
            _LOGGER.warning("%s", text)
    return True


def forget_entry(hass: Any, entry: Any) -> None:
    """Drop the conditions held on ``hass`` that are the leaving ``entry``'s, so a reload warns afresh.

    ``hass`` outlives its entries and holds the pump arbiter's and the input
    reader's conditions for all of them. A key is this entry's when it names
    it, or an entity no other loaded entry's config does; with no other entry
    loaded every key is.
    """
    held = _HELD_CONDITIONS.get(hass)
    if not held:
        return
    entries = getattr(hass, "config_entries", None)
    others = [e for e in (entries.async_entries(DOMAIN) if entries is not None else ())
              if e is not entry and getattr(e, "runtime_data", None) is not None]
    mine = _entity_ids(entry) - set().union(*map(_entity_ids, others))
    for key in [k for k in held if not others or entry.entry_id in k or any(e in k for e in mine)]:
        del held[key]


def _entity_ids(entry: Any) -> set[str]:
    """Every configured value of ``entry`` shaped as an entity id."""
    values = {**(entry.data or {}), **(entry.options or {})}.values()
    flat = [x for v in values for x in (v if isinstance(v, (list, tuple)) else (v,))]
    return {x for x in flat if isinstance(x, str) and "." in x and " " not in x}


async def async_call_held(
    owner: Any, key: str, msg: str, call: Callable[[], Awaitable[Any]],
) -> Any:
    """Await ``call()``, latching exceptions via :func:`log_held` and clearing on success (#4500)."""
    try:
        result = await call()
    except Exception as err:  # noqa: BLE001
        log_held(owner, key, True, msg, err)
        return None
    log_held(owner, key, False)
    return result
