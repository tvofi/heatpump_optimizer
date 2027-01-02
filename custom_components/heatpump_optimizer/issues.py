"""The repair-notice writer: the one place a notice is raised or cleared.

It imports only ``const``, ``plan_breach`` and ``solve_gate``, all pure. So a module that raises a notice -- the
store boundary, the legionella guard, the notifier, the pump-duty arbiter --
does not inherit the set-point consistency check's own imports (the quiet
windows and, through them, the solver).
"""
from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.helpers import issue_registry as ir
from homeassistant.util import dt as dt_util

from . import plan_breach
from .const import (
    COMBI_STORE_UNASKED,
    DOMAIN,
    ISSUE_COMBI_STORE_LAYERED,
    MODE_AUTO,
    MODE_ECONOMY,
)
from .solve_gate import SolveGate

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

# Manifest ``documentation`` — the URL every repair notice links to (#558 F2).
DOCUMENTATION_URL = "https://github.com/tvofi/heatpump_optimizer"

_LOGGER = logging.getLogger(__name__)

#: The repair raised where no plan is out two intervals after a start.
ISSUE_UNPLANNED = "no_plan_after_start"


#: Per Home Assistant, each notice's holders: entry id -> what that entry raised.
_HOLDERS: WeakKeyDictionary[Any, dict[str, dict[str, dict[str, Any]]]] = WeakKeyDictionary()


def _notice_holders(hass: Any, issue_id: str) -> dict[str, dict[str, Any]]:
    """The entries that hold ``issue_id`` now."""
    return _HOLDERS.setdefault(hass, {}).setdefault(issue_id, {})


def create_issue(hass: Any, domain: str, issue_id: str, entry_id: str | None = None, **kwargs: Any) -> None:
    """Raise a repair notice, defaulting the documentation link (#558 F2).

    ``entry_id`` is the entry whose state it speaks of. A notice id is shared
    by every entry, so its holders are kept (D10-s2-02): :func:`clear_issue`
    of one entry leaves another's up, and :func:`release` drops an entry's own.
    """
    kwargs.setdefault("learn_more_url", DOCUMENTATION_URL)
    if entry_id is not None:
        _notice_holders(hass, issue_id)[entry_id] = kwargs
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
    entry_id: str | None = None,
) -> None:
    """Raise or clear one repair: the writer every pure finding feeds.

    Its ``translation_key`` is its ``issue_id`` unless one is named (a
    variant of the issue's text, such as one text per value a placeholder
    would splice untranslated). Its severity is a warning; it is called
    each cycle, since creating an existing issue updates it and deleting
    an absent one does nothing.
    """
    if not raise_it:
        clear_issue(hass, issue_id, entry_id)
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
    create_issue(hass, DOMAIN, issue_id, entry_id, **kwargs)


def clear_issue(hass: Any, issue_id: str, entry_id: str | None = None) -> bool:
    """Clear one repair, best-effort: a failed clear is logged, never raised, and answers False.

    For ``entry_id``'s part only: while another entry holds the notice it
    stays, showing what that entry raised. Without one, for every holder.
    """
    held = _notice_holders(hass, issue_id)
    if entry_id is None:
        held.clear()
    mine = held.pop(entry_id, None) if entry_id is not None else None
    try:
        if not held:
            ir.async_delete_issue(hass, DOMAIN, issue_id)
        elif mine is not None:
            holder, raised = list(held.items())[-1]
            create_issue(hass, DOMAIN, issue_id, holder, **raised)
    except Exception as err:  # noqa: BLE001 - clearing is best-effort
        _LOGGER.debug("Could not clear %s: %s", issue_id, err)
        return False
    return True


def note_plan_breaches(hass: Any, entry: HeatPumpOptimizerConfigEntry, data: Any) -> None:
    """Raise or clear this entry's notices that its plan goes under a floor (D6-s6-01).

    ``data`` is the published payload, the plan sensors' own source;
    ``None`` clears both (the entry unloads), and so does a payload of a
    mode that does not solve (``plan_breach.breach_of``). The ids carry the entry,
    so one entry's recovered plan never clears another's notice.
    """
    for kind, issue in plan_breach.ISSUES.items():
        breach = plan_breach.breach_of(data, kind)
        key = plan_breach.notice(breach, kind)
        set_issue(
            hass, f"{issue}_{entry.entry_id}", key is not None, translation_key=key,
            placeholders={"name": entry.title, "shortfall": f"{breach['floor_breach_c'] if breach else 0.0:.1f}"},
        )


def note_power_limit(hass: Any, entry: HeatPumpOptimizerConfigEntry, data: Any) -> None:
    """Raise or clear this entry's two notices on another automation's power limit: one under the pump's lowest level, and a boost over one.

    ``data`` is the published payload, ``None`` at the unload. Each stands for as long as its fact does, not for one
    plan: tied to a plan the first came and went with the pump's starts, 14 times in two days.
    """
    limit = (data or {}).get("power_limit") or {}
    over = limit.get("boost") or {}
    named = {"name": entry.title, "entity": str(limit.get("entity_id")), "limit": f"{limit.get('limit_kw') or 0.0:g}"}
    set_issue(hass, f"power_limit_under_lowest_{entry.entry_id}", bool(limit.get("stops_pump")), translation_key="power_limit_under_lowest", placeholders={
        **named, "lowest": f"{limit.get('lowest_kw', 0.0):g}", "hours": f"{limit.get('over_hours', 0.0):g}", "span": f"{limit.get('span_hours', 0.0):g}"})
    until, cost = over.get("until"), over.get("cost")
    set_issue(hass, f"boost_over_power_limit_{entry.entry_id}", bool(over), translation_key="boost_over_power_limit" if until else "boost_mode_over_power_limit", placeholders={
        **named, "power": f"{over.get('power_kw', 0.0):g}", "energy": f"{over.get('energy_kwh', 0.0):.1f}",
        "until": dt_util.as_local(datetime.fromisoformat(until)).strftime("%H:%M") if until else "",
        "cost": f"{'?' if cost is None else format(cost, '.0f')} {(data or {}).get('currency') or ''}".strip()})


async def async_warn_unplanned(hass: Any, gate: SolveGate, title: str, minutes: float, mode_of: Callable[[], str], _now: Any) -> None:
    """Say so, in the log and as a repair, where no plan is out ``minutes`` after a start: a long first solve is silent otherwise.

    The first plan published, or a mode without plans, takes it down (``solve_gate.async_publish_solved``).
    """
    if gate.landed or mode_of() not in (MODE_AUTO, MODE_ECONOMY):
        return
    _LOGGER.warning("No heating plan %g minutes after the start; the first optimization %s", minutes,
                    "is still running" if gate.solving else "has not finished")
    set_issue(hass, ISSUE_UNPLANNED, True, entry_id=gate.entry_id, placeholders={"name": title, "minutes": f"{minutes:g}"})
    gate.unplanned = lambda: clear_issue(hass, ISSUE_UNPLANNED, gate.entry_id)


def release(hass: Any, entry_id: str) -> None:
    """At an entry's release, clear the notices it holds that a restart would drop.

    A notice raised on a change is cleared by the instance that remembers
    raising it. Saving an option reloads the entry, so the next instance never
    raised it and left it up (D6-s6-03). A cause that stands raises it again.
    A persistent notice stays: its fact is in a store or the configuration.
    """
    for issue_id, held in dict(_HOLDERS.get(hass, {})).items():
        if not held.get(entry_id, {"is_persistent": True}).get("is_persistent"):
            clear_issue(hass, issue_id, entry_id)
        held.pop(entry_id, None)


def note_price_outage(
    hass: Any, reason: str, cycles: int, exc_info: bool, covering: list[float] | bool,
    stale: tuple[str, dict[str, str]] | None = None, entry_id: str | None = None,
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
        set_issue(hass, "price_feed_stale", True, placeholders=placeholders, translation_key=key, entry_id=entry_id)
    return bridged


def log_price_recovered(cycles: int | None, bridged: bool) -> None:
    """Log price recovery at INFO only when Home Assistant will not (#4468)."""
    if not cycles:
        return
    if bridged:
        _LOGGER.info("Tibber prices recovered after %d failed cycle(s)", cycles)
    else:
        _LOGGER.debug("Tibber prices recovered after %d failed cycle(s)", cycles)


def sync_combi_store_issue(
    hass: Any, entry: HeatPumpOptimizerConfigEntry | None, one_store: bool, combi_store: Any
) -> None:
    """Raise or clear the persistent combi-store migration notice for ``entry``."""
    entry_id = getattr(entry, "entry_id", None)
    set_issue(
        hass,
        ISSUE_COMBI_STORE_LAYERED,
        bool(one_store and combi_store == COMBI_STORE_UNASKED),
        fixable=True,
        data={"entry_id": entry_id} if entry_id is not None else None,
        entry_id=entry_id,
    )


#: Shortened plans in a row before the notice: a day of them at the default interval.
SHORTENED_NOTICE_AFTER = 48


def note_shortened(hass: Any, entry_id: str, in_a_row: int) -> None:
    """The notice that this computer is too slow for a full plan: raised once, cleared by the first plan that is not
    shortened. Not kept over a restart, which counts anew: nothing in it asks for an answer."""
    if in_a_row == SHORTENED_NOTICE_AFTER:
        set_issue(hass, "solve_shortened", True, entry_id=entry_id)
    elif not in_a_row:
        clear_issue(hass, "solve_shortened", entry_id)
