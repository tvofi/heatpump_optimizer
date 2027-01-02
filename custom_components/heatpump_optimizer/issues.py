"""The repair-notice writer: the one place a notice is raised or cleared.

It imports only ``const``, ``drift``, ``log_latch``, ``messages``, ``plan_breach`` and ``solve_gate``, all pure. So a module that raises a notice -- the
store boundary, the legionella guard, the notifier, the pump-duty arbiter --
does not inherit the set-point consistency check's own imports (the quiet
windows and, through them, the solver).
"""
from __future__ import annotations

import logging
from collections.abc import Callable, Iterable, Mapping
from functools import partial
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from . import messages, plan_breach
from .const import (
    COMBI_STORE_UNASKED,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    DOMAIN,
    ISSUE_COMBI_STORE_LAYERED,
    MODE_AUTO,
    MODE_ECONOMY,
)
from .drift import not_ahead, utc_elapsed_seconds
from .log_latch import log_held
from .solve_gate import SolveGate

if TYPE_CHECKING:
    from datetime import datetime

    from .coordinator import HeatPumpOptimizerConfigEntry
    from .payload import InputProblem, Payload
    from .setpoint_check import Finding

# Manifest ``documentation`` — the URL every repair notice links to (#558 F2).
DOCUMENTATION_URL = "https://github.com/tvofi/heatpump_optimizer"

_LOGGER = logging.getLogger(__name__)

#: The repair raised where no plan is out two intervals after a start.
ISSUE_UNPLANNED = "no_plan_after_start"


#: Per Home Assistant, the notices a restart would drop, by entry and notice: whether this load of the entry
#: raised it, or the load before left it up.
_STANDING: WeakKeyDictionary[Any, dict[str | None, dict[str, bool]]] = WeakKeyDictionary()
#: Per Home Assistant, the registry ids :func:`adopt` gave an entry without knowing it raised them.
_HANDED: WeakKeyDictionary[Any, set[str]] = WeakKeyDictionary()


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
        standing = _STANDING.setdefault(hass, {}).setdefault(entry_id, {})
        standing.pop(issue_id, None)
        if not kwargs.get("is_persistent"):
            standing[issue_id] = True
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
    would splice untranslated). Its row in ``messages`` gives the severity: an
    error where the owner must act now, else a warning. A log row raises no
    repair, but one line in the log when its cause begins and one when it ends.
    It is called each cycle, since creating an existing issue updates it and
    deleting an absent one does nothing.
    """
    row = messages.row_of(issue_id)
    if row.urgency == "log" and raise_it:
        log_held(hass, _log_key(issue_id, entry_id), True, row.line.format(**(placeholders or {})))
        return
    if not raise_it:
        clear_issue(hass, issue_id, entry_id)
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


def _log_key(issue_id: str, entry_id: str | None) -> str:
    """A log row's key in ``log_latch``; the entry's id in it lets ``forget_entry`` end it with the entry."""
    return f"{issue_id}:{entry_id}"


def clear_issue(hass: Any, issue_id: str, entry_id: str | None = None) -> bool:
    """Clear one repair, best-effort: a failed clear is logged, never raised, and answers False."""
    if messages.row_of(issue_id).urgency == "log":
        log_held(hass, _log_key(issue_id, entry_id), False)
    try:
        ir.async_delete_issue(hass, DOMAIN, notice_id(issue_id, entry_id))
    except Exception as err:  # noqa: BLE001 - clearing is best-effort
        _LOGGER.debug("Could not clear %s: %s", issue_id, err)
        return False
    _STANDING.get(hass, {}).get(entry_id, {}).pop(issue_id, None)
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
      empty. A delete gated on that memory would never run, and the persistent
      notice would stay up for good (the fee audit's defect until v5.1.7).
      The memory only ever suppresses a repeated create; deleting an absent
      issue is a no-op.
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
    """Raise or clear each of a check's notices for the entry it read."""
    for found in findings:
        set_issue(hass, found.issue_id, found.stands, fixable=found.fixable,
                  placeholders=found.placeholders, data=found.data, entry_id=entry_id)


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


ISSUE_FLOOR_RETURN_SILENT = "floor_return_silent"
#: How long a configured floor-return sensor may give nothing before the
#: repair: past a restart's or a brief outage's gap, short of a day of slab
#: estimate the owner never heard about.
FLOOR_RETURN_SILENT_MINUTES = 60.0


def floor_return_silence(
    problems: list[InputProblem], since: datetime | None, now: datetime
) -> tuple[datetime | None, dict[str, str] | None]:
    """When the silence began, and the repair's placeholders once it has lasted.

    ``problems`` lists only configured inputs that gave no usable value, so
    an unconfigured slot and a live sensor both read as no silence, and any
    usable reading restarts the period.
    """
    problem = next(
        (p for p in problems if p.get("input") == CONF_FLOOR_RETURN_TEMP_ENTITY),
        None,
    )
    if problem is None:
        return None, None
    since = not_ahead(since, now) or now
    if utc_elapsed_seconds(now, since) < FLOOR_RETURN_SILENT_MINUTES * 60.0:
        return since, None
    return since, {
        "entity_id": str(problem.get("entity_id") or ""),
        "minutes": f"{FLOOR_RETURN_SILENT_MINUTES:.0f}",
    }


class FloorReturnWatch:
    """Keeps :func:`floor_return_silence`'s clock and writes its repair."""

    def __init__(self, hass: Any, entry_id: str | None = None) -> None:
        self._hass = hass
        self._entry_id = entry_id
        self._since: datetime | None = None
        self._silent: str | None = None

    def handle(self, data: Payload, now: datetime | None = None) -> None:
        """One payload, read at ``now`` (the wall clock unless a test passes one)."""
        problems = data.get("input_problems")
        if problems is None:
            return
        silent = next((str(p.get("entity_id")) for p in problems if p.get("input") == CONF_FLOOR_RETURN_TEMP_ENTITY), None)
        self._silent, self._since = silent, self._since if silent == self._silent else None
        self._since, found = floor_return_silence(
            problems, self._since, now or dt_util.utcnow()
        )
        set_issue(
            self._hass, ISSUE_FLOOR_RETURN_SILENT, found is not None,
            placeholders=found, entry_id=self._entry_id,
        )


#: Per entry, its silence watch, whose clock a reload does not start anew.
_WATCHES: WeakKeyDictionary[Any, FloorReturnWatch] = WeakKeyDictionary()


def settle(hass: Any, entry: HeatPumpOptimizerConfigEntry, data: Payload, latched: Callable[[], dict[str, bool]]) -> Payload:
    """At the end of a whole cycle, read ``data``, returned, for a silent sensor and clear what no one says again.

    ``latched`` tells, of the notices a stored latch answers for, whether it
    stands: one :func:`adopt` handed the entry, at whichever start, goes where it does not.
    """
    watch: FloorReturnWatch = _WATCHES.get(entry) or _WATCHES.setdefault(entry, FloorReturnWatch(hass, entry.entry_id))
    watch.handle(data)
    for issue_id, stands in latched().items():
        if not stands:
            clear_issue(hass, issue_id, entry.entry_id)
    clear_unraised(hass, entry.entry_id)
    return data


def put_down(hass: Any, entry: HeatPumpOptimizerConfigEntry) -> None:
    """An entry switched off: no later cycle will judge what it said."""
    _WATCHES.pop(entry, None)
    clear_unraised(hass, entry.entry_id)


async def async_warn_unplanned(hass: Any, gate: SolveGate, title: str, minutes: float, mode_of: Callable[[], str], _now: Any) -> None:
    """Say so, in the log and as a repair, where no plan is out ``minutes`` after a start: a long first solve is silent otherwise.

    The first plan published, or a mode without plans, takes it down (``solve_gate.async_publish_solved``).
    """
    if gate.landed or mode_of() not in (MODE_AUTO, MODE_ECONOMY):
        return
    _LOGGER.warning("No heating plan %g minutes after the start; the first optimization %s", minutes,
                    "is still running" if gate.solving else "has not finished")
    set_issue(hass, ISSUE_UNPLANNED, True, entry_id=gate.entry_id, placeholders={"name": title, "minutes": f"{minutes:g}"})
    _clear_when_planned(hass, gate)


def _clear_when_planned(hass: Any, gate: SolveGate) -> None:
    gate.unplanned = lambda: clear_issue(hass, ISSUE_UNPLANNED, gate.entry_id)


def up_now(hass: Any, entry_id: str) -> dict[str, tuple[str, dict[str, str]]]:
    """``entry_id``'s notices that are up and not ignored: issue id -> its text's key and placeholders, as the registry has them.

    Those of no entry too, but for the one of a store of another entry's, which has that entry's id within its own.
    """
    suffix = notice_id("", entry_id)
    return {
        issue_id.removesuffix(suffix): (found.translation_key or issue_id, found.translation_placeholders or {})
        for (domain, issue_id), found in ir.async_get(hass).issues.items()
        if domain == DOMAIN and found.active and found.dismissed_version is None and (
            issue_id.endswith(suffix) or issue_id in _OF_NO_ENTRY or issue_id.startswith("store_version_") and entry_id in issue_id)
    }


def known_ids(hass: Any, entry_id: str) -> set[str]:
    """Every notice id the registry holds that may be ``entry_id``'s, up or remembered from before a restart.

    Home Assistant keeps the id of a notice that was up when it stopped; up to v12.0.1 some carried no entry id.
    """
    suffix = notice_id("", entry_id)
    return {issue_id.removesuffix(suffix) for domain, issue_id in ir.async_get(hass).issues if domain == DOMAIN}


def await_first_plan(hass: Any, entry: HeatPumpOptimizerConfigEntry, gate: SolveGate, minutes: float, mode_of: Callable[[], str]) -> None:
    """No plan is out: what the load before said of that stands until the first one, and it is said where none is ``minutes`` from now."""
    if keep(hass, ISSUE_UNPLANNED, gate.entry_id):
        _clear_when_planned(hass, gate)
    late = partial(async_warn_unplanned, hass, gate, entry.title, minutes, mode_of)
    entry.async_on_unload(async_call_later(hass, 60.0 * minutes, late))


def release(hass: Any, entry_id: str) -> None:
    """At an entry's release, its notices stay up, for :func:`clear_unraised` of the next load to judge.

    A reload changes no cause, and a deleted notice forgets that the user ignored it.
    """
    standing = _STANDING.get(hass, {}).get(entry_id, {})
    standing.update(dict.fromkeys(standing, False))


def keep(hass: Any, issue_id: str, entry_id: str | None, entity_id: str | None = None) -> bool:
    """Answer for a notice the load before left up, where the evidence takes longer than a cycle: True where one was.

    Its caller then clears it, on a reading that says the cause is gone; until then it stands, and the user's
    answer with it. :func:`clear_unraised` leaves it alone. One that names another entity than ``entity_id``,
    the one now configured, is not kept.
    """
    standing = _STANDING.get(hass, {}).get(entry_id, {})
    if standing.get(issue_id) is not False:
        return False
    if entity_id is not None and placeholder(hass, issue_id, entry_id, "entity_id") not in (None, entity_id):
        return False
    standing[issue_id] = True
    return True


def row(hass: Any, issue_id: str, entry_id: str | None) -> Any:
    """The registry's entry of a standing notice, ``None`` where there is none."""
    return ir.async_get(hass).issues.get((DOMAIN, notice_id(issue_id, entry_id)))


def placeholder(hass: Any, issue_id: str, entry_id: str | None, name: str) -> str | None:
    """What a standing notice says for ``name`` in its text."""
    return (getattr(row(hass, issue_id, entry_id), "translation_placeholders", None) or {}).get(name)


def clear_unraised(hass: Any, entry_id: str) -> None:
    """Clear what the load before left up and this one, a whole cycle in, has not raised again.

    A notice raised on a change is cleared by the instance that remembers
    raising it, and after a reload none does (D6-s6-03). A persistent notice
    stays: its fact is in a store or the configuration, whose reader clears it.
    """
    for issue_id, raised in tuple(_STANDING.get(hass, {}).get(entry_id, {}).items()):
        if not raised:
            clear_issue(hass, issue_id, entry_id)


def withdraw(hass: Any, entry_id: str) -> None:
    """Clear every notice of an entry being deleted, one restored from before a restart too."""
    for domain, issue_id in tuple(ir.async_get(hass).issues):
        if domain == DOMAIN and f"_{entry_id}_" in f"{issue_id}_":  # a store's notice names its entry midway
            clear_issue(hass, issue_id)
    _STANDING.get(hass, {}).pop(entry_id, None)


#: Persistent notices of an entry that carried no entry id up to v12.0.1, the lost switches by :data:`LOST_SWITCH`.
_UNSCOPED = (
    "accuracy_drift", "comfort_band_contradiction", "cop_degradation", "dhw_legionella_unreachable",
    "dhw_legionella_unverified", "freq_watchdog", "grid_fee_magnitude", "grid_fee_sign", "lower_floor_modelled",
    "solve_failures", "solve_worker_fallback", "valve_target_above_comfort",
)
#: A lost disinfection switch's notice, less the switch.
LOST_SWITCH = "dhw_disinfection_switch_lost_"
#: The notices of no entry, the unreadable stores by prefix.
_OF_NO_ENTRY = ("scenario_external_offer", "store_version_")


def adopt(hass: Any) -> None:
    """Give a notice an earlier version left without an entry to each enabled entry, ignored where it was.

    Which of two entries raised it was not kept, so neither loses it. One whose
    own stores do not bear it out takes it down when it has read them.
    """
    entries = hass.config_entries.async_entries(DOMAIN)
    scoped = tuple(notice_id("", entry.entry_id) for entry in entries)
    for (domain, issue_id), old in tuple(ir.async_get(hass).issues.items()):
        if domain != DOMAIN or issue_id.endswith(scoped) or issue_id.startswith(_OF_NO_ENTRY):
            continue
        # Of a notice a restart drops only the user's answer is left, on an inactive row.
        kept = issue_id.startswith(LOST_SWITCH) or issue_id in _UNSCOPED
        if not kept and (old.active or old.dismissed_version is None):
            continue
        if messages.row_of(issue_id).urgency != "log":  # one that is a line in the log now only leaves Repairs
            for entry in entries:
                if entry.disabled_by is None:
                    _hand_over(hass, issue_id, old, entry.entry_id, kept)
        clear_issue(hass, issue_id)


def _hand_over(hass: Any, issue_id: str, old: Any, entry_id: str, kept: bool) -> None:
    """Raise ``old``'s notice for one entry; not ``kept``, the first whole cycle clears it or says it again."""
    create_issue(
        hass, DOMAIN, issue_id, entry_id, is_fixable=False, is_persistent=kept,
        severity=old.severity or ir.IssueSeverity.WARNING,
        translation_key=old.translation_key or issue_id, translation_placeholders=old.translation_placeholders)
    if old.dismissed_version is not None:
        try:
            ir.async_ignore_issue(hass, DOMAIN, notice_id(issue_id, entry_id), True)
        except AttributeError:  # not checked at the oldest supported release: there the notice is shown again
            _LOGGER.debug("Could not ignore %s again", issue_id)
    _HANDED.setdefault(hass, set()).add(notice_id(issue_id, entry_id))
    if not kept:
        _STANDING[hass][entry_id][issue_id] = False  # no load has raised it yet


def handed(hass: Any, issue_id: str, entry_id: str) -> bool:
    """Whether the entry has the notice from :func:`adopt`, so its own stores must bear it out."""
    return notice_id(issue_id, entry_id) in _HANDED.get(hass, ())


def clear_found_switches(hass: Any, entry_id: str, lost: Iterable[str]) -> None:
    """Take down the lost-switch notices the entry was handed but those of ``lost``, its own record as it was read."""
    suffix, standing = notice_id("", entry_id), {notice_id(LOST_SWITCH + switch, entry_id) for switch in lost}
    for issue_id in _HANDED.get(hass, set()) - standing:
        if issue_id.startswith(LOST_SWITCH) and issue_id.endswith(suffix):
            clear_issue(hass, issue_id)


def note_price_outage(
    hass: Any, reason: str, cycles: int, exc_info: bool, covering: list[float] | bool,
    stale: tuple[str, dict[str, str]] | None = None, entry_id: str | None = None,
) -> bool:
    """Log one failed price fetch, raise its repair, and say whether planning goes on.

    ``covering``: the last published prices still covering now (empty when none
    do, False for a refused token, whose repair says that Home Assistant asks for no more updates). While they do, planning goes on and the failure
    is a warning plus the ``price_feed_stale`` repair; otherwise the update fails
    and it is an error. ``cycles`` counts this one: only an outage's first cycle
    logs above DEBUG (D10-09). ``stale`` is the repair's translation key and
    placeholders for the failure's class (#3798); without it, the marked
    ``price_feed_stale`` text shows ``reason``.
    """
    bridged = bool(covering)
    if cycles > 1:
        _LOGGER.debug("Prices still failing (%s)", reason)
    elif bridged:
        _LOGGER.warning("%s; planning on the last published prices", reason)
    else:
        # Unbridged failures raise UpdateFailed / ConfigEntryAuthFailed right after (#4468).
        _LOGGER.debug("%s", reason, exc_info=exc_info)
    if bridged or covering is False:  # once raised it stays through the failed update; recovery clears it
        key, placeholders = ("price_token_refused", {}) if not bridged else stale or ("price_feed_stale", {"error": reason})
        set_issue(hass, "price_feed_stale", True, placeholders=placeholders, translation_key=key, entry_id=entry_id)
    return bridged


def log_price_recovered(cycles: int | None, bridged: bool) -> None:
    """Log price recovery at INFO only when Home Assistant will not (#4468)."""
    if not cycles:
        return
    if bridged:
        _LOGGER.info("Prices recovered after %d failed cycle(s)", cycles)
    else:
        _LOGGER.debug("Prices recovered after %d failed cycle(s)", cycles)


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


def sync_setting_faults(hass: Any, entry_id: str, standing: Mapping[str, bool]) -> None:
    """Raise or clear the notice of each fault the stored settings hold (``setting_rules.standing``).

    Each id carries the entry and names no holder: every saved option reloads the entry, and :func:`release` would
    drop the id and with it the user's "ignored". A start clears what was mended, a removal all of them.
    """
    for fault, held in standing.items():
        set_issue(hass, f"setting_{fault}_{entry_id}", held, translation_key=f"setting_{fault}")


#: Shortened plans in a row before the notice: a day of them at the default interval.
SHORTENED_NOTICE_AFTER = 48


def note_worker_fallback(hass: Any, err: BaseException, entry_id: str | None) -> None:
    """Say in the log that the plan came from the slow route, and why (#511): once per cause while it lasts."""
    set_issue(hass, "solve_worker_fallback", True, placeholders={"cause": f"{type(err).__name__}: {err}"}, entry_id=entry_id)


def note_shortened(hass: Any, entry_id: str, in_a_row: int) -> None:
    """The notice that this computer is too slow for a full plan: raised once, cleared by the first plan that is not
    shortened. Not kept over a restart, which counts anew: nothing in it asks for an answer."""
    if in_a_row == SHORTENED_NOTICE_AFTER:
        set_issue(hass, "solve_shortened", True, entry_id=entry_id)
    elif not in_a_row:
        clear_issue(hass, "solve_shortened", entry_id)
