"""When a solve runs: the cycle's one in-flight guard and its budgets.

The coordinator keeps the solve paths; this module owns the questions every
one of them asks before it starts, in a per-coordinator side table
(``boost.py``'s and ``whatif.py``'s discipline), so the coordinator class
holds no state it never computes with.

THE MAIN SOLVE. One in flight. A request that lands while it runs, or while
its refresh fetches or actuates, is recorded as ONE trailing refresh,
scheduled when that refresh ends (#1754): Home Assistant's debouncer drops a
call made while it executes, which left a write made then unplanned until the
next interval (D1-s1-03). It never solves again inside the running refresh: a
finished plan then waited, unpublished, for as long as requests kept coming.

THE BACKGROUND BUDGET. One background what-if (the fuse advisor, a price
tile) per main solve, so a cycle never stacks them (D9-s1-02). It runs after
the plan is published and actuated, not in the first cycle that lands a plan
and not where a refresh is waiting, and it stops when the next cycle is due or
a refresh is asked for. The debug collection's finalize self-test is exempt:
it runs once per finalize, never per cycle, and exists to answer.

WHAT DOES NOT FIT. A what-if still running when the next cycle is due is
remembered by how many solves it takes, and it and any dearer one wait
``RETRY_PAUSE_S``: started again every cycle it used the whole interval for
nothing. One the last main solve's own time says cannot fit is not started at
all. ``why_not`` names which, for the price tiles to publish. One a refresh
request ended says nothing about its length and is tried after the next solve.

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
import contextvars
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any
from weakref import WeakKeyDictionary

from . import issues
from .const import DOMAIN, MODE_AUTO, MODE_ECONOMY
from .payload import Payload

_LOGGER = logging.getLogger(__name__)

#: ``hass.data`` key, set when Home Assistant stops: a solve the reap breaks is
#: neither a worker fault nor a solve failure (D1-s1-01).
WORKER_STOPPING = f"{DOMAIN}_worker_stopping"


#: The wait before a what-if that did not finish within one interval is tried again: a day, so
#: a machine too slow for it spends at most one interval a day on each size of what-if.
RETRY_PAUSE_S = 24.0 * 3600.0

#: The least share of the main solve's time one solve of a what-if takes. Measured 0.79 to 3.8
#: over one and two zones, with and without hot water (dev/audit/harnesses/r12_whatif_fit.py).
SOLVE_SHARE = 0.75

#: The repair raised where no plan is out two intervals after a start.
ISSUE_UNPLANNED = "no_plan_after_start"

#: Fenced steps: what each runs and its log line if skipped.
type Steps = tuple[tuple[Callable[[], Any], str], ...]


@dataclass
class SolveGate:
    """One coordinator's answer to "may this solve start now"."""

    #: A main solve is in flight.
    solving: bool = False
    #: The mode the current main solve started in.
    entry_mode: str = ""
    #: A request landed during a solve or the refresh around it; one refresh follows, once that has published.
    trailing: bool = False
    #: The finished solve's what-if steps, for after its plan is published.
    extras: Steps = ()
    #: The running extra solve's time limit; a refresh request ends it.
    what_if: asyncio.Timeout | None = None
    #: A plan has been published since this start.
    landed: bool = False
    #: The no-plan repair is up.
    unplanned: bool = False
    #: When the main solve in flight began, and how long the last one that landed a plan took (monotonic seconds).
    began: float = 0.0
    solve_s: float = 0.0
    #: The time the last cycle gave its what-if; 0 before the first.
    limit_s: float = 0.0
    #: How many solves the admitted what-if takes; 0 once a refresh request ends it.
    trying: int = 0
    #: What-ifs that ran out of time, by how many solves they take: when, and the time they had.
    unfinished: dict[int, tuple[float, float]] = field(default_factory=dict)
    #: Publishes what the cycle knows, before an admitted what-if holds it.
    ahead: Callable[[], Awaitable[None]] | None = field(default=None, repr=False)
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
    #: The owner's config entry; None for an owner without one.
    entry_id: Any = None
    #: Consecutive solves the worker did not carry (#783).
    worker_fallbacks: int = 0


_GATES: WeakKeyDictionary[Any, SolveGate] = WeakKeyDictionary()

#: The gate this task solves under (``begin_solve``, ``user_slot``), so the worker-fallback
#: streak and cause are per entry (#1755). Task-scoped: two entries solving
#: concurrently run in separate tasks, and the test doubles that replace
#: ``_await_optimize`` keep its signature. A solve under no gate has no streak.
CURRENT: contextvars.ContextVar[SolveGate | None] = contextvars.ContextVar("hpo_solving_gate", default=None)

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
    return _GATES.setdefault(owner, SolveGate(entry_id=getattr(getattr(owner, "entry", None), "entry_id", None)))


def absorb_request(gate: SolveGate, refreshing: bool) -> bool:
    """Whether a refresh request is absorbed by work already running.

    One refresh trails it, never a solve inside it: the plan in hand is
    published first, and an extra solve gives way. Otherwise False, and the
    caller requests as usual.
    """
    if gate.solving or refreshing:
        if gate.what_if is not None and not gate.what_if.expired():  # true from the moment it runs out
            gate.what_if.reschedule(0.0)
            gate.trying = 0
        gate.trailing = True
        return True
    return False


def begin_solve(gate: SolveGate, mode: str = "") -> bool:
    """Start a main solve in ``mode``; False, with a trailing refresh recorded, when one is in flight.

    A started solve opens a fresh background budget.
    """
    if absorb_request(gate, False):
        return False
    gate.solving = True
    gate.began = time.monotonic()
    gate.entry_mode = mode
    gate.background_taken = False
    gate.extras = ()
    CURRENT.set(gate)
    return True


def mode_superseded(gate: SolveGate, mode: str) -> bool:
    """Whether a fixed ``mode`` replaced the optimizer mode the main solve started in (D1-s1-02)."""
    return gate.entry_mode in (MODE_AUTO, MODE_ECONOMY) and mode not in (MODE_AUTO, MODE_ECONOMY)


def worker_stopping(hass: Any) -> bool:
    """Whether ``hass`` is stopping, as the worker reap marked it (``WORKER_STOPPING``)."""
    data = getattr(hass, "data", None)
    return isinstance(data, dict) and bool(data.get(WORKER_STOPPING))


def end_solve(gate: SolveGate, mode: str) -> None:
    """End the main solve; a request made during it is dropped where a fixed ``mode`` superseded it (D1-s1-02)."""
    gate.solving = False
    if gate.extras:  # it landed a plan
        gate.solve_s = time.monotonic() - gate.began
    if mode_superseded(gate, mode):
        gate.trailing = False


async def async_publish_solved(
    coord: Any, build: Callable[[], Payload], publish: Callable[..., Awaitable[None]], step: Callable[..., Awaitable[Any]],
) -> Steps:
    """Publish the plan this cycle solved, before a write or another solve can hold it; the what-if steps that may follow.

    Empty where nothing was solved, in the first cycle that lands a plan after a
    start, and while the entities still read unavailable: that cycle ends first.
    A publication that raises is logged by ``step`` and never keeps the pump from its write.
    """
    gate = gate_for(coord)
    extras, gate.extras = gate.extras, ()
    if gate.unplanned and (extras or coord.mode not in (MODE_AUTO, MODE_ECONOMY)):
        gate.unplanned = not issues.clear_issue(coord.hass, ISSUE_UNPLANNED, gate.entry_id)
    if not extras:
        return ()
    seen = (coord.data or {}).get("sensor_advisor")  # ranked again at the cycle's end
    await step(lambda: publish({**build(), **({"sensor_advisor": seen} if seen else {})}),
               "Publishing the solved plan ahead of the pump's write skipped: %s")
    first, gate.landed = not gate.landed, True
    return extras if coord.last_update_success and not first else ()


async def async_what_if(
    gate: SolveGate, extras: Steps, publish: Callable[[], Awaitable[None]], step: Callable[..., Awaitable[Any]], interval_min: float,
) -> float:
    """Run the one background what-if a cycle may add, among ``extras``; the seconds it took off the wait for the next cycle.

    An admitted one publishes what the cycle knows first (``admit_background``).
    It ends unfinished, its job stopped, when the next cycle is due or a
    refresh is asked for; only the first says that it does not fit.
    """
    if not extras or gate.trailing:
        return 0.0
    began = time.monotonic()
    gate.limit_s, gate.trying, gate.ahead = 60.0 * interval_min, 0, publish
    try:
        async with asyncio.timeout(gate.limit_s) as gate.what_if:
            for run, skipped in extras:
                await step(run, skipped)
        for solves in [n for n in gate.unfinished if n <= gate.trying]:
            del gate.unfinished[solves]
    except TimeoutError:
        if gate.trying:
            gate.unfinished[gate.trying] = (time.monotonic(), gate.limit_s)
        _LOGGER.debug("The background what-if gave way to the next cycle")
    finally:
        gate.what_if = gate.ahead = None
    return time.monotonic() - began if gate.background_taken else 0.0


async def async_warn_unplanned(coord: Any, minutes: float, _now: Any) -> None:
    """Say so, in the log and as a repair, where no plan is out ``minutes`` after a start: a long first solve is silent otherwise."""
    gate = gate_for(coord)
    if not gate.landed and coord.mode in (MODE_AUTO, MODE_ECONOMY):
        _LOGGER.warning("No heating plan %g minutes after the start; the first optimization %s", minutes,
                        "is still running" if gate.solving else "has not finished")
        issues.set_issue(coord.hass, ISSUE_UNPLANNED, True, entry_id=gate.entry_id,
                         placeholders={"name": coord.entry.title, "minutes": f"{minutes:g}"})
        gate.unplanned = True


def take_trailing(gate: SolveGate) -> bool:
    """Whether a refresh was requested during the one ending (taken)."""
    trailing, gate.trailing = gate.trailing, False
    return trailing


def _cut_off(gate: SolveGate, solves: int) -> float | None:
    """When a what-if of ``solves`` solves, or a cheaper one, last ran out of at least the time there is now."""
    return max((at for n, (at, had) in gate.unfinished.items() if n <= solves and had >= gate.limit_s), default=None)


def why_not(gate: SolveGate, solves: int) -> str | None:
    """Why a what-if of ``solves`` solves gives no figure on this machine; None where nothing says it does not fit.

    ``"solve_too_long"``: the last main solve's time says it cannot.
    ``"unfinished"``: it ran out of time, and stands until one like it finishes.
    """
    if SOLVE_SHARE * solves * gate.solve_s >= gate.limit_s > 0.0:
        return "solve_too_long"
    return None if _cut_off(gate, solves) is None else "unfinished"


async def admit_background(gate: SolveGate, solves: int) -> bool:
    """Whether a background what-if of ``solves`` solves may run now: once per main solve, and only where it may fit.

    One that does not fit leaves the budget to a cheaper one. An admitted one
    first publishes what the cycle knows, since the cycle's end now waits for it.
    """
    if gate.background_taken or why_not(gate, solves) == "solve_too_long":
        return False
    cut = _cut_off(gate, solves)
    if cut is not None and time.monotonic() - cut < RETRY_PAUSE_S:
        return False
    gate.background_taken, gate.trying = True, solves
    if gate.ahead is not None:
        await gate.ahead()
    return True


@asynccontextmanager
async def user_slot(gate: SolveGate, user: bool = True) -> AsyncIterator[bool]:
    """Wait for the user what-if in flight; yield whether this ask may solve.

    False when a newer ask arrived while this one waited: the newest supersedes.
    The slot is held while the body runs and freed on any exit. A background
    caller (``user`` False) neither waits nor holds it (#1753): yields True.
    """
    CURRENT.set(gate)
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
    None when the solve ran, else why not: a failed refresh's own cause
    (``"no_prices"`` when no published price covers now), then the solve's
    reason, then ``"refresh_failed"``.
    """
    gate = gate_for(coord)
    gate.reason = None
    if coord.mode not in (MODE_AUTO, MODE_ECONOMY):
        gate.reason = await coord.async_run_optimization()
    await coord.async_refresh()
    if coord.last_update_success:
        return gate.reason
    return _fetch_failure(coord.last_exception) or gate.reason or "refresh_failed"


def _fetch_failure(error: Any) -> str | None:
    """The price source's failure in a refresh that raised ``error``: it ended before its solve (D6-s8-01)."""
    key = str(getattr(error, "translation_key", None))
    if key == "tibber_auth_failed":
        return "sign_in_refused"
    # Every price-failure class keys under tibber_fetch_failed (#3798).
    return "no_prices" if key.startswith("tibber_fetch_failed") else None
