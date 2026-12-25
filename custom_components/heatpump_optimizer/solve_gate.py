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

THE PACE (``work``). A main solve the worker's deadline killed gives the next one a
budget of counted work, set here from the entry's :class:`work.Pace` and carried as a solve
input. No budget is asked for before a first kill, so an install that never had one solves
as it always did. A house ``work.refusal`` names is solved in full every cycle. Where no plan
stands yet the shortened solve follows the killed one at once.

THE BACKGROUND'S ROOM. Behind a main solve of a minute or more a background job must
fit before the next cycle of any entry, as they share one worker: whole, or, for the three
solves of a steady figure, each under the same budget. Its reply is waited for that long
only. What it does never reaches the pace.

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
import math
import time
from collections.abc import AsyncIterator, Iterator, Mapping
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime, timedelta
from typing import Any, NamedTuple
from weakref import WeakKeyDictionary

from .const import DOMAIN, MODE_AUTO, MODE_ECONOMY
from . import work
from .payload import Payload
from .worker_pipe import SolveDeadline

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
    #: The owner's config entry; None for an owner without one.
    entry_id: Any = None
    #: Consecutive solves the worker did not carry (#783).
    worker_fallbacks: int = 0
    #: What this entry's solves took, and how many were killed (``work``).
    pace: work.Pace = work.Pace()
    #: Why the shortened solve now due is withheld, or "" (``work.refusal``).
    refused: str = ""
    #: A plan landed after the last main solve that failed.
    recovered: bool = False
    #: Shortened plans in a row.
    shortened: int = 0
    #: The record of the main solve in flight, as it was sent.
    record: Any = None
    #: When this entry's next cycle is due, on the monotonic clock; None before its first solve.
    due: float | None = None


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
    CURRENT.set(gate)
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
    gate.solving, gate.record = False, None
    rerun, gate.rerun = gate.rerun, False
    return rerun


def take_trailing(gate: SolveGate) -> bool:
    """Whether a refresh was requested during the one ending (taken)."""
    trailing, gate.trailing = gate.trailing, False
    return trailing


def paced(gate: SolveGate, record: Any, minutes: float) -> Any:
    """The main solve's ``record`` under the budget its entry's pace asks for, a cycle every ``minutes``.

    ``record`` itself where none is due or the house is refused. The refusal is judged only where one is due.
    """
    gate.due = time.monotonic() + minutes * 60.0
    due = work.budget(gate.pace, minutes, "")
    gate.refused = "" if due is None else work.refusal(record.params, record.config, record.inputs)
    gate.record = record if due is None or gate.refused else _under(record, due)
    return gate.record


def _under(record: Any, budget: float) -> Any:
    return replace(record, inputs=replace(record.inputs, limits=replace(record.inputs.limits, work_budget=budget)))


def solve_finished(gate: SolveGate, result: Any) -> None:
    """The main solve ended with ``result``: what it spent sets the pace of the next."""
    gate.pace = work.after_solve(gate.pace, result.work_budget, result.work_spent, result.solve_time_ms / 1000.0)
    gate.shortened, gate.recovered = gate.shortened + 1 if result.work_dropped else 0, True


def solve_failed(gate: SolveGate, error: BaseException, has_plan: bool) -> None:
    """The main solve raised ``error``. Only the worker's own deadline counts as a kill.

    With no plan to stand on, the shortened solve is due at once and not at the next cycle: once, as a
    killed shortened one waits its turn, and in no house that is refused.
    """
    gate.recovered = False
    if gate.record is None or not isinstance(error.__cause__, SolveDeadline):
        return
    was = gate.record.inputs.limits.work_budget
    gate.pace = work.after_timeout(gate.pace, was)
    if not has_plan and was is None and not work.refusal(gate.record.params, gate.record.config, gate.record.inputs):
        gate.rerun = True


class Room(NamedTuple):
    """What a background job may take behind this main solve."""

    #: The budget of each of its solves; None for whole ones.
    budget: float | None = None
    #: How long its replies may take together, seconds; None for the worker's own deadline.
    seconds: float | None = None


#: A main solve under this many seconds leaves the background as free as it always was.
_QUICK_SOLVE_S = 60.0
#: The share of the time left that a shortened background job is planned into.
_BACKGROUND_SHARE = 0.8


def _worker_free_until(gate: SolveGate) -> float:
    """When a main solve next needs the worker, on the monotonic clock: this entry's cycle, or another's that comes before it.
    One solving now waits for the worker already; one whose cycle has passed solves no more (a fixed mode, an entry let go)."""
    now = time.monotonic()
    others = [now if other.solving else other.due for other in list(_GATES.values()) if other is not gate]
    return min([gate.due or now, *(due for due in others if due is not None and due >= now)])


def background_room(gate: SolveGate, solves: int) -> Room | None:
    """The room for a background job of ``solves`` solves, or None where it may not start now."""
    if gate.background_taken:
        return None
    pace = gate.pace
    whole_s = pace.need / pace.speed if pace.need > 0.0 and pace.speed > 0.0 else 0.0 if pace == work.Pace() else math.inf
    if whole_s < _QUICK_SOLVE_S:
        return Room()
    left_s = _worker_free_until(gate) - time.monotonic()
    if solves * whole_s <= left_s:
        return Room(None, left_s)
    units = pace.speed * _BACKGROUND_SHARE * left_s / solves
    return Room(units, left_s) if solves > 1 and units >= work.LEAST_UNITS else None


def admit_background(gate: SolveGate, solves: int = 1) -> Room | None:
    """:func:`background_room`, taken: once per main solve.

    Asked before the caller chooses its work, so a denied price tile moves no rotation.
    """
    room = background_room(gate, solves)
    gate.background_taken = gate.background_taken or room is not None
    return room


#: The room of the background job this task runs, and when it ends on the monotonic clock; None for any other job.
_ROOM: contextvars.ContextVar[tuple[Room, float] | None] = contextvars.ContextVar("hpo_background_room", default=None)


@contextmanager
def answering_within(room: Room) -> Iterator[None]:
    """The solves inside share ``room``: each gets its budget, and they its seconds together."""
    token = _ROOM.set((room, time.monotonic() + (math.inf if room.seconds is None else room.seconds)))
    try:
        yield
    finally:
        _ROOM.reset(token)


def background_budget() -> float | None:
    """What a what-if solve built in this task may spend; None for a whole one, as every user's is."""
    held = _ROOM.get()
    return None if held is None else held[0].budget


def answer_by() -> float:
    """When the job this task submits now must have answered, on the monotonic clock; any other job's has no such end."""
    held = _ROOM.get()
    return math.inf if held is None else held[1]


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
    if coord.last_update_success:  # a failed solve another one followed at once left a plan
        return None if gate.recovered and gate.reason == "solve_failed" else gate.reason
    return _fetch_failure(coord.last_exception) or gate.reason or "refresh_failed"


def _fetch_failure(error: Any) -> str | None:
    """The price source's failure in a refresh that raised ``error``: it ended before its solve (D6-s8-01)."""
    key = str(getattr(error, "translation_key", None))
    if key == "tibber_auth_failed":
        return "sign_in_refused"
    # Every price-failure class keys under tibber_fetch_failed (#3798).
    return "no_prices" if key.startswith("tibber_fetch_failed") else None
