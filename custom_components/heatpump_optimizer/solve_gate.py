"""When a solve runs: the cycle's one in-flight guard and its budgets.

The coordinator keeps the solve paths; this module owns the questions every
one of them asks before it starts, in a per-coordinator side table
(``boost.py``'s and ``whatif.py``'s discipline), so the coordinator class
holds no state it never computes with.

THE MAIN SOLVE. One in flight. A request that lands while it runs is recorded
as ONE re-run the in-flight solve's ``finally`` honours (#1754), so an input
changed mid-solve is actuated in the cycle that is running, not dropped until
the next. A request that lands while a refresh is fetching or actuating but
not solving is recorded as ONE trailing refresh, scheduled when that refresh
ends: Home Assistant's debouncer drops a call made while it executes, which
left a write made then unplanned until the next interval (D1-s1-03).

THE BACKGROUND BUDGET. One background what-if (the fuse advisor, a price
tile) per main solve, so a cycle never stacks them (D9-s1-02). The debug
collection's finalize self-test is exempt: it runs once per finalize, never
per cycle, and exists to answer.

THE USER'S SLOT. One user what-if solving and the newest one waiting: an ask
overtaken by a newer one while it waits is answered from the held answer,
unsolved (D9-s1-03), so a burst of K asks solves at most two.

THE DUTY TOGGLE. A timed boost or block is no solve input: the overlay is laid
on the plan the last cycle adopted. A toggle with a plan base and nothing in
flight actuates and publishes that plan, unsolved and unfetched; else it is an
ordinary request, which trails what runs (N-solve-recompute).

THE RUN-NOW PATH. The Optimize Now button and the ``run_optimization``
action are one refresh, fetch to publish (D17-s3-01): ``async_optimize_now``.

THE FIRST SOLVE. The setup-time refresh publishes without solving; its payload
says so, with the instant and the bound past which the card stops reading it
as "calculating the first plan". A full cycle builds a fresh payload without
it, so nothing latches.

THE READS AHEAD. A solve can take many minutes on the target hardware, and the
entities gated on a reading (the climate on the indoor thermometer) follow the
reading, not the plan: a cycle whose reads change which readings stand
publishes them before it solves, the marker kept, since no plan has landed.
"""
from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any
from weakref import WeakKeyDictionary

from homeassistant.exceptions import HomeAssistantError

from .const import DOMAIN, MODE_AUTO, MODE_ECONOMY
from .payload import Payload

#: ``hass.data`` key, set when Home Assistant stops: a solve the reap breaks is
#: neither a worker fault nor a solve failure (D1-s1-01).
WORKER_STOPPING = f"{DOMAIN}_worker_stopping"


@dataclass
class SolveGate:
    """One coordinator's answer to "may this solve start now"."""

    #: A main solve is in flight.
    solving: bool = False
    #: The mode the current main solve started in.
    entry_mode: str = ""
    #: A request landed during that solve; it re-runs once (#1754).
    rerun: bool = False
    #: A request landed during a refresh that was not solving; one refresh follows it.
    trailing: bool = False
    #: The current main solve's one background what-if has been spent.
    background_taken: bool = False
    #: The last refresh's solve answer: None ran, else its reason code.
    reason: str | None = None
    #: A user what-if is solving.
    user_running: bool = False
    #: The newest waiting user ask's ticket; a waiter holding an older one is superseded.
    user_waiting: int = 0
    #: Set when the user what-if in flight ends.
    user_freed: asyncio.Event = field(default_factory=asyncio.Event, repr=False)


_GATES: WeakKeyDictionary[Any, SolveGate] = WeakKeyDictionary()

#: The two payload keys :func:`mark_first_solve_pending` adds, read by the plan sensors.
FIRST_SOLVE_PENDING_KEYS = ("first_solve_pending_since", "first_solve_pending_bound_s")


def mark_first_solve_pending(payload: Payload, bound: timedelta | None) -> Payload:
    """``payload`` plus the first-solve marker: due since now, for at most ``bound`` (none: a zero bound, which holds for nothing)."""
    return {**payload, "first_solve_pending_since": datetime.now(UTC), "first_solve_pending_bound_s": bound.total_seconds() if bound else 0.0}


def reads_ahead(published: Mapping[str, Any] | None, reading_ok: Mapping[str, bool]) -> bool:
    """Whether a cycle's fresh reads publish before its solve: they change the published ``reading_ok``."""
    return published is not None and published.get("reading_ok") != reading_ok


def keep_first_solve_marker(published: Mapping[str, Any], payload: Payload) -> Payload:
    """``payload`` plus the first-solve marker ``published`` carries, unchanged."""
    if "first_solve_pending_since" not in published:
        return payload
    return {**payload, "first_solve_pending_since": published["first_solve_pending_since"],
            "first_solve_pending_bound_s": published["first_solve_pending_bound_s"]}


def gate_for(owner: Any) -> SolveGate:
    """``owner``'s gate, created on first use."""
    return _GATES.setdefault(owner, SolveGate())


def absorb_request(gate: SolveGate, refreshing: bool) -> bool:
    """Whether a refresh request is absorbed by work already running.

    Solving: the in-flight solve re-runs once. Refreshing without a solve:
    one refresh trails it. Otherwise False, and the caller requests as usual.
    """
    if gate.solving:
        gate.rerun = True
        return True
    if refreshing:
        gate.trailing = True
        return True
    return False


def begin_solve(gate: SolveGate, mode: str = "") -> bool:
    """Start a main solve in ``mode``; False, with a re-run recorded, when one is in flight.

    A started solve opens a fresh background budget.
    """
    if absorb_request(gate, False):
        return False
    gate.solving = True
    gate.entry_mode = mode
    gate.background_taken = False
    return True


def mode_superseded(gate: SolveGate, mode: str) -> bool:
    """Whether a fixed ``mode`` replaced the optimizer mode the main solve started in (D1-s1-02)."""
    return gate.entry_mode in (MODE_AUTO, MODE_ECONOMY) and mode not in (MODE_AUTO, MODE_ECONOMY)


def worker_stopping(hass: Any) -> bool:
    """Whether ``hass`` is stopping, as the worker reap marked it (``WORKER_STOPPING``)."""
    data = getattr(hass, "data", None)
    return isinstance(data, dict) and bool(data.get(WORKER_STOPPING))


def end_solve(gate: SolveGate) -> bool:
    """End the main solve; whether a re-run was recorded during it (taken)."""
    gate.solving = False
    rerun, gate.rerun = gate.rerun, False
    return rerun


def take_trailing(gate: SolveGate) -> bool:
    """Whether a refresh was requested during the one ending (taken)."""
    trailing, gate.trailing = gate.trailing, False
    return trailing


def admit_background(gate: SolveGate) -> bool:
    """Whether a background what-if may run: once per main solve.

    Asked before the caller chooses its work, so a denied price tile moves no rotation.
    """
    if gate.background_taken:
        return False
    gate.background_taken = True
    return True


@asynccontextmanager
async def user_slot(gate: SolveGate, user: bool = True) -> AsyncIterator[bool]:
    """Wait for the user what-if in flight; yield whether this ask may solve.

    False when a newer ask arrived while this one waited: the newest supersedes.
    The slot is held while the body runs and freed on any exit. A background
    caller (``user`` False) neither waits nor holds it (#1753): yields True.
    """
    if not user:
        yield True
        return
    freed = gate.user_freed
    gate.user_waiting += 1
    ticket = gate.user_waiting
    while gate.user_running:
        freed.clear()
        await freed.wait()
    if ticket != gate.user_waiting:
        yield False
        return
    gate.user_running = True
    try:
        yield True
    finally:
        gate.user_running = False
        freed.set()


def overlay_only(gate: SolveGate, refreshing: bool, base: Mapping[str, Any] | None) -> bool:
    """Whether a duty toggle is laid on the plan in hand rather than requesting a refresh.

    Only on a non-empty plan base, and with no refresh or solve in flight: one running
    may have laid its overlay before the toggle, and its trailing refresh lays it after.
    """
    return bool(base) and not refreshing and not gate.solving


async def async_optimize_now(coord: Any) -> str | None:
    """Optimize Now and ``run_optimization``: one fetch-solve-actuate-publish refresh (D17-s3-01).

    A fixed mode's refresh solves nothing, so its private plan is solved first.
    None when the solve ran, else why not: the solve's reason, or a failed
    refresh's (``"no_prices"`` when no published price covers now).
    """
    gate = gate_for(coord)
    gate.reason = None
    if coord.mode not in (MODE_AUTO, MODE_ECONOMY):
        gate.reason = await coord.async_run_optimization()
    await coord.async_refresh()
    if coord.last_update_success:
        return gate.reason
    return _refresh_failure(coord.last_exception)


def _refresh_failure(error: Any) -> str:
    """Why a refresh that raised ``error`` ended before its solve (D6-s8-01)."""
    key = str(getattr(error, "translation_key", None))
    if key == "tibber_auth_failed":
        return "sign_in_refused"
    # Every price-failure class keys under tibber_fetch_failed (#3798).
    return "no_prices" if key.startswith("tibber_fetch_failed") else "refresh_failed"


#: Why a run did not happen, as :func:`async_optimize_now` answers it, in the
#: catalogue's English; each has its ``run_optimization_<reason>`` translation.
_NOT_RUN = {
    "no_prices": "The optimization did not run for {entry_ids}: fewer than four electricity price steps were available",
    "sign_in_refused": "The optimization did not run for {entry_ids}: Tibber refused the configured token; "
                       "reauthenticate the integration",
    "solve_failed": "The optimization did not run for {entry_ids}: the solve failed; "
                    "the error is in the integration's log",
    "refresh_failed": "The optimization did not run for {entry_ids}; the error is in the integration's log",
}


def not_run_error(not_run: Mapping[str, str]) -> HomeAssistantError:
    """The refusal for entries whose run did not happen, by entry id and reason.

    The one wording of the button and the action. A cause is named only when
    it is every listed entry's; entries that differ get the text naming none.
    """
    reasons = set(not_run.values())
    reason = reasons.pop() if len(reasons) == 1 else "refresh_failed"
    reason = reason if reason in _NOT_RUN else "refresh_failed"
    entry_ids = ", ".join(not_run)
    return HomeAssistantError(
        _NOT_RUN[reason].format(entry_ids=entry_ids),
        translation_domain=DOMAIN,
        translation_key=f"run_optimization_{reason}",
        translation_placeholders={"entry_ids": entry_ids},
    )
