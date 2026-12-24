"""The repair-notice writer: the one place a notice is raised or cleared.

A leaf: it imports only ``const``. So a module that raises a notice -- the
store boundary, the legionella guard, the notifier, the pump-duty arbiter --
does not inherit the set-point consistency check's own imports (the quiet
windows and, through them, the solver).
"""
from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

# Manifest ``documentation`` — the URL every repair notice links to (#558 F2).
DOCUMENTATION_URL = "https://github.com/tvofi/heatpump_optimizer"

_LOGGER = logging.getLogger(__name__)


def create_issue(hass: Any, domain: str, issue_id: str, **kwargs: Any) -> None:
    """Raise a repair notice, defaulting the documentation link (#558 F2)."""
    kwargs.setdefault("learn_more_url", DOCUMENTATION_URL)
    ir.async_create_issue(hass, domain, issue_id, **kwargs)


def set_issue(
    hass: Any,
    issue_id: str,
    raise_it: bool,
    *,
    fixable: bool = False,
    persistent: bool = False,
    placeholders: dict[str, str] | None = None,
    data: dict[str, Any] | None = None,
    translation_key: str | None = None,
) -> None:
    """Raise or clear one repair: the writer every pure finding feeds.

    Its ``translation_key`` is its ``issue_id`` unless one is named (a
    variant of the issue's text, such as one text per value a placeholder
    would splice untranslated). Its severity is a warning; it is called
    each cycle, since creating an existing issue updates it and deleting
    an absent one does nothing.
    """
    if not raise_it:
        clear_issue(hass, issue_id)
        return
    kwargs: dict[str, Any] = {
        "is_fixable": fixable,
        "severity": ir.IssueSeverity.WARNING,
        "translation_key": translation_key or issue_id,
        "translation_placeholders": placeholders or {},
    }
    if persistent:
        kwargs["is_persistent"] = True
    if data is not None:
        kwargs["data"] = data
    create_issue(hass, DOMAIN, issue_id, **kwargs)


def clear_issue(hass: Any, issue_id: str) -> None:
    """Clear one repair, best-effort: a failed clear is logged, never raised."""
    try:
        ir.async_delete_issue(hass, DOMAIN, issue_id)
    except Exception as err:  # noqa: BLE001 - clearing is best-effort
        _LOGGER.debug("Could not clear %s: %s", issue_id, err)


def clear_raised(hass: Any, raised: Mapping[str, bool]) -> None:
    """At an entry's release, clear each notice its own memory still holds raised.

    A notice raised on a change is cleared on the opposite change, by the
    instance that remembers raising it. Saving an option reloads the entry, so
    the next instance never raised it and would leave it up (D6-s6-03). It goes
    here instead, and a cause that stands raises it again from the empty
    memory. ``raised`` is the releasing entry's own, so a second entry's
    notice stays.
    """
    for issue_id, up in raised.items():
        if up:
            clear_issue(hass, issue_id)


def note_price_outage(
    hass: Any, reason: str, cycles: int, exc_info: bool, covering: list[float] | bool,
    stale: tuple[str, dict[str, str]] | None = None,
) -> bool:
    """Log one failed price fetch, raise its repair, and say whether planning goes on.

    ``covering``: the last published prices still covering now (falsy when none
    do, or for a refused token). While they do, planning goes on and the failure
    is a warning plus the ``price_feed_stale`` repair; otherwise the update fails
    and it is an error. ``cycles`` counts this one: only an outage's first cycle
    logs above DEBUG (D10-09). ``stale`` is the repair's translation key and
    placeholders for the failure's class (#3798); without it, the marked
    ``price_feed_stale`` text shows ``reason``.
    """
    bridged = bool(covering)
    if cycles > 1:
        _LOGGER.debug("Tibber still failing (%s)", reason)
    elif bridged:
        _LOGGER.warning("%s; planning on the last published prices", reason)
    else:
        # Unbridged failures raise UpdateFailed / ConfigEntryAuthFailed right after (#4468).
        _LOGGER.debug("%s", reason, exc_info=exc_info)
    if bridged:  # once raised it stays through the failed update; recovery clears it
        key, placeholders = stale or ("price_feed_stale", {"error": reason})
        set_issue(hass, "price_feed_stale", True, placeholders=placeholders, translation_key=key)
    return bridged


def log_price_recovered(cycles: int | None, bridged: bool) -> None:
    """Log price recovery at INFO only when Home Assistant will not (#4468)."""
    if not cycles:
        return
    if bridged:
        _LOGGER.info("Tibber prices recovered after %d failed cycle(s)", cycles)
    else:
        _LOGGER.debug("Tibber prices recovered after %d failed cycle(s)", cycles)
