"""The repair-notice writer: the one place a notice is raised or cleared.

It imports only ``const``, ``plan_breach`` and ``solve_gate``, all pure. So a module that raises a notice -- the
store boundary, the legionella guard, the notifier, the pump-duty arbiter --
does not inherit the set-point consistency check's own imports (the quiet
windows and, through them, the solver).
"""
from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.helpers import issue_registry as ir

from . import messages, plan_breach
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
    from .setpoint_check import Finding

# Manifest ``documentation`` — the URL every repair notice links to (#558 F2).
DOCUMENTATION_URL = "https://github.com/tvofi/heatpump_optimizer"

_LOGGER = logging.getLogger(__name__)

#: The repair raised where no plan is out two intervals after a start.
ISSUE_UNPLANNED = "no_plan_after_start"


@dataclass
class _Standing:
    """One entry's notices that a restart would drop."""

    #: Raised since the entry was last set up.
    raised: set[str] = field(default_factory=set)
    #: Left up by the load before, and not raised again yet.
    left: set[str] = field(default_factory=set)


#: Per Home Assistant, entry id -> that entry's notices.
_STANDING: WeakKeyDictionary[Any, dict[str, _Standing]] = WeakKeyDictionary()


def _standing(hass: Any, entry_id: str) -> _Standing:
    return _STANDING.setdefault(hass, {}).setdefault(entry_id, _Standing())


def notice_id(issue_id: str, entry_id: str | None) -> str:
    """The registry's id for ``entry_id``'s notice: each entry has its own, and its removal finds them by it."""
    return issue_id if entry_id is None else f"{issue_id}_{entry_id}"


def create_issue(hass: Any, domain: str, issue_id: str, entry_id: str | None = None, **kwargs: Any) -> None:
    """Raise a repair notice, defaulting the documentation link (#558 F2).

    ``entry_id`` is the entry whose state it speaks of; without one the notice
    is the domain's. It lasts as long as its cause: :func:`release` keeps it
    over a reload and :func:`clear_unraised` ends it.
    """
    kwargs.setdefault("learn_more_url", DOCUMENTATION_URL)
    if entry_id is not None:
        standing = _standing(hass, entry_id)
        standing.left.discard(issue_id)
        if not kwargs.get("is_persistent"):
            standing.raised.add(issue_id)
    ir.async_create_issue(hass, domain, notice_id(issue_id, entry_id), **kwargs)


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
    row = messages.row_of(translation_key or issue_id)
    if row.urgency == "log":
        clear_issue(hass, issue_id, entry_id)
        _LOGGER.info("%s %s", issue_id, placeholders or "")
        return
    kwargs: dict[str, Any] = {
        "is_fixable": fixable,
        "severity": ir.IssueSeverity.ERROR if row.urgency == "act_now" else ir.IssueSeverity.WARNING,
        "translation_key": translation_key or issue_id,
        "translation_placeholders": placeholders or {},
    }
    if persistent:
        kwargs["is_persistent"] = True
    if fixable and entry_id is not None:  # a fix flow answers for this entry
        data = {**(data or {}), "entry_id": entry_id}
    if data is not None:
        kwargs["data"] = data
    create_issue(hass, DOMAIN, issue_id, entry_id, **kwargs)


def clear_issue(hass: Any, issue_id: str, entry_id: str | None = None) -> bool:
    """Clear one repair, best-effort: a failed clear is logged, never raised, and answers False."""
    try:
        ir.async_delete_issue(hass, DOMAIN, notice_id(issue_id, entry_id))
    except Exception as err:  # noqa: BLE001 - clearing is best-effort
        _LOGGER.debug("Could not clear %s: %s", issue_id, err)
        return False
    if entry_id is not None:
        standing = _standing(hass, entry_id)
        standing.raised.discard(issue_id)
        standing.left.discard(issue_id)
    return True


class ConfigNotices:
    """The standing warnings about stored configuration, one rule for all of them.

    Each is a persistent WARNING whose translation key is its issue id: the
    configuration survives a restart unchanged, so the notice must too.

    * Raised once per offending value. Re-raising every cycle refreshes the
      issue's timestamp and buries when the bad value first appeared, so
      ``report`` creates only when the value it is told about changes.
    * Cleared UNCONDITIONALLY. Correcting the configuration writes options,
      which reloads the entry and builds a new instance whose memory starts
      empty -- a delete gated on that memory can never run, and a persistent
      notice saying "this clears when you fix it" would stay up forever (the
      fee audit had exactly that defect until v5.1.7). The memory only ever
      suppresses a repeated create; deleting an absent issue is a no-op.
    """

    def __init__(self, entry_id: str | None = None) -> None:
        self._entry_id = entry_id
        self._raised: dict[str, object] = {}

    def report(
        self,
        hass: Any,
        issue_id: str,
        offending: object | None,
        placeholders: dict[str, str] | None = None,
        translation_key: str | None = None,
    ) -> None:
        """``offending`` is what is wrong now, or ``None`` when nothing is.

        ``translation_key`` names a variant of the issue's text (default: the
        issue id); the issue, and so its clearing, stays keyed by the id.
        """
        if offending is None:
            clear_issue(hass, issue_id, self._entry_id)
            self._raised.pop(issue_id, None)
            return
        if self._raised.get(issue_id) == offending:
            return
        set_issue(
            hass, issue_id, True, persistent=True, placeholders=placeholders,
            translation_key=translation_key, entry_id=self._entry_id,
        )
        self._raised[issue_id] = offending


def sync_findings(hass: Any, findings: Iterable[Finding], entry_id: str) -> None:
    """Raise or clear each of a check's notices, best-effort: a refused notice costs that one alone, never a solve."""
    for found in findings:
        try:
            set_issue(hass, found.issue_id, found.stands, fixable=found.fixable,
                      placeholders=found.placeholders, data=found.data, entry_id=entry_id)
        except Exception as err:  # noqa: BLE001 - never break a solve
            _LOGGER.debug("Notice %s not written: %s", found.issue_id, err)


def note_plan_breaches(hass: Any, entry: HeatPumpOptimizerConfigEntry, data: Any) -> None:
    """Raise or clear this entry's notices that its plan goes under a floor (D6-s6-01).

    ``data`` is the published payload, the plan sensors' own source; that of a
    mode that does not solve clears both (``plan_breach.breach_of``).
    """
    for kind, issue in plan_breach.ISSUES.items():
        breach = plan_breach.breach_of(data, kind)
        key = plan_breach.notice(breach, kind)
        set_issue(
            hass, issue, key is not None, translation_key=key, entry_id=entry.entry_id,
            placeholders={"name": entry.title, "shortfall": f"{breach['floor_breach_c'] if breach else 0.0:.1f}"},
        )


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


def standing(hass: Any, entry_id: str) -> dict[str, tuple[str, dict[str, str]]]:
    """``entry_id``'s notices up now and not ignored: issue id -> its text's key and placeholders. Read from the registry."""
    suffix = notice_id("", entry_id)
    return {
        issue_id.removesuffix(suffix): (found.translation_key or issue_id, found.translation_placeholders or {})
        for (domain, issue_id), found in ir.async_get(hass).issues.items()
        if domain == DOMAIN and issue_id.endswith(suffix) and found.active and found.dismissed_version is None
    }


def known(hass: Any, entry_id: str) -> set[str]:
    """Every notice id the registry holds that may be ``entry_id``'s, up or remembered from before a restart.

    Home Assistant keeps the id of a notice that was up when it stopped; up to v12.0.1 some carried no entry id.
    """
    return {issue_id.removesuffix(notice_id("", entry_id)) for domain, issue_id in ir.async_get(hass).issues if domain == DOMAIN}


def release(hass: Any, entry_id: str) -> None:
    """At an entry's release, its notices stay up, for :func:`clear_unraised` of the next load to judge.

    A reload changes no cause, and a deleted notice forgets that the user ignored it.
    """
    standing = _standing(hass, entry_id)
    standing.left |= standing.raised
    standing.raised.clear()


def clear_unraised(hass: Any, entry_id: str) -> None:
    """Clear what the load before left up and this one, a whole cycle in, has not raised again.

    A notice raised on a change is cleared by the instance that remembers
    raising it, and after a reload none does (D6-s6-03). A persistent notice
    stays: its fact is in a store or the configuration, whose reader clears it.
    """
    for issue_id in tuple(_standing(hass, entry_id).left):
        clear_issue(hass, issue_id, entry_id)


def withdraw(hass: Any, entry_id: str) -> None:
    """Clear every notice of an entry being deleted, one restored from before a restart too."""
    suffix = notice_id("", entry_id)
    for domain, issue_id in tuple(ir.async_get(hass).issues):
        if domain == DOMAIN and issue_id.endswith(suffix):
            clear_issue(hass, issue_id)
    _STANDING.get(hass, {}).pop(entry_id, None)


#: Persistent notices of an entry that carried no entry id up to v12.0.1, the lost switches by prefix.
_UNSCOPED = (
    "accuracy_drift", "comfort_band_contradiction", "cop_degradation", "dhw_legionella_unreachable",
    "dhw_legionella_unverified", "freq_watchdog", "grid_fee_magnitude", "grid_fee_sign", "lower_floor_modelled",
    "solve_failures", "solve_worker_fallback", "valve_target_above_comfort",
)
_UNSCOPED_PREFIX = "dhw_disinfection_switch_lost_"


def adopt(hass: Any, entry_ids: Iterable[str]) -> None:
    """Give a notice an earlier version left without an entry to each of ``entry_ids``.

    Nothing raises some of them again (a tank that never got hot), and which
    of two entries raised it was not kept, so neither loses it.
    """
    ids = tuple(entry_ids)
    for (domain, issue_id), old in tuple(ir.async_get(hass).issues.items()):
        lost = issue_id.startswith(_UNSCOPED_PREFIX) and not issue_id.endswith(tuple(notice_id("", i) for i in ids))
        if domain != DOMAIN or not (lost or issue_id in _UNSCOPED):
            continue
        for entry_id in ids:
            create_issue(
                hass, DOMAIN, issue_id, entry_id, is_fixable=False, is_persistent=True, severity=old.severity,
                translation_key=old.translation_key, translation_placeholders=old.translation_placeholders)
        clear_issue(hass, issue_id)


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
