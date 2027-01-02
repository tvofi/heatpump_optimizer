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

THE SLOW MACHINE. One measured rule: a machine is slow while a what-if of the
last ``MEASURED_FOR_S`` took the whole interval, or while ``TURN_SOLVES`` times
the last main solve would, which paces it before a first what-if is cut. Else
each runs whole, as often as ever. On a slow one a what-if is cut into its single solves, at most one per
interval: a ``Turn`` pins the inputs at its start and keeps each finished solve,
so its parts always speak of the same moment. A changed key (the prices' last
day, the mode, the comfort asked for) starts it over. The turn is in memory: a
restart drops at most the finished parts of one what-if, and the tiles' figures
are in the ledger store. A what-if of which one solve alone took the interval
is not started again while that measurement counts. One a refresh request ended
is only tried again: that says nothing about its length.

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
import copy
import logging
import time
from collections import deque
from collections.abc import AsyncIterator, Awaitable, Callable, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass, replace, field
from datetime import UTC, datetime, timedelta
from statistics import median_low
from typing import Any
from weakref import WeakKeyDictionary

from . import work
from .const import DOMAIN, SOLVING_MODES
from .payload import Payload
from .worker_pipe import SolveDeadline

_LOGGER = logging.getLogger(__name__)

#: How many solve times :func:`expected_s` looks back on.
LATELY_SOLVES = 3
#: A solve shorter than this, seconds, loses too little of a step to plan for: 1/15 of one.
SLOW_SOLVE_S = 60.0

#: ``hass.data`` key, set when Home Assistant stops: a solve the reap breaks is
#: neither a worker fault nor a solve failure (D1-s1-01).
WORKER_STOPPING = f"{DOMAIN}_worker_stopping"


#: How long a what-if's measured time counts: a day, whose prices and weather it was measured over.
MEASURED_FOR_S = 24.0 * 3600.0

#: The solves of a whole what-if: the ask and its steady pair.
TURN_SOLVES = 3

#: Fenced steps: what each runs and its log line if skipped.
type Steps = tuple[tuple[Callable[[], Any], str], ...]


class PartOwed(Exception):
    """This interval's one solve is spent; the turn's next one waits for the next interval."""


@dataclass(eq=False)
class Turn:
    """One what-if from its first solve to its answer. A ``paced`` one runs a solve per interval."""

    name: str = ""
    #: What it is asked under; another key starts it over.
    key: Any = None
    paced: bool = False
    #: A solve of it is left for a later interval, so its answer is no answer yet.
    owed: bool = False
    #: Its finished solves, in the order they are asked for, and the seconds they took.
    done: list[Any] = field(default_factory=list)
    seconds: float = 0.0
    _pins: dict[str, Any] = field(default_factory=dict)
    _asked: int = 0
    _spent: bool = False

    def resume(self) -> None:
        """Open an interval's share."""
        self.owed, self._asked, self._spent = False, 0, False

    def pin[T](self, name: str, make: Callable[[], T]) -> T:
        """The input ``name`` as it stood when the turn first read it, private to a turn that outlives its cycle."""
        if name not in self._pins:
            self._pins[name] = copy.deepcopy(make()) if self.paced else make()
        value: T = self._pins[name]
        return value

    def pinned(self, name: str) -> Any:
        """The input ``name`` where it has been read, else None."""
        return self._pins.get(name)

    async def announce(self, tell: Callable[[], Awaitable[Any]]) -> None:
        """Publish what the cycle knows, whose end now waits for this turn; a fault costs the turn nothing, since that end publishes too."""
        try:
            await tell()
        except Exception as err:  # noqa: BLE001 - the cycle's end publishes it all
            _LOGGER.debug("Publishing ahead of a what-if skipped: %s", err)

    async def solved(self, solve: Callable[[], Awaitable[Any]]) -> Any:
        """The next solve's result: kept, or solved now; ``PartOwed`` where this interval has had its one."""
        self._asked += 1
        if self._asked <= len(self.done):
            return self.done[self._asked - 1]
        if self.paced and self._spent:
            self.owed = True
            raise PartOwed
        self._spent, began = True, time.monotonic()
        out = await solve()
        self.seconds += time.monotonic() - began
        if self.paced:
            self.done.append(out)
        return out


@dataclass
class SolveGate:
    """One coordinator's answer to "may this solve start now"."""

    #: A main solve is in flight.
    solving: bool = False
    #: When the current main solve started, and the seconds the last one took.
    solve_began: float = 0.0
    plan_s: float = 0.0
    #: The seconds of the last few, this one's first guess at its own.
    lately_s: deque[float] = field(default_factory=lambda: deque(maxlen=LATELY_SOLVES))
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
    #: Takes the no-plan repair down; None while it is not up (``issues.async_warn_unplanned``).
    unplanned: Callable[[], Any] | None = None
    #: The time the last cycle gave its what-if.
    limit_s: float = 0.0
    #: What-ifs run one solve per interval here (THE SLOW MACHINE).
    slow: bool = False
    #: What this cycle's what-if is asked under; a paced one begun under another is started over.
    asked: Any = None
    #: A running solve that gives way to any other ask (``until_asked``).
    yielding: asyncio.Future[Any] | None = None
    #: The admitted what-if; a paced one stays until its last solve.
    turn: Turn | None = None
    #: Each what-if's measured seconds (the interval, for one it ended), when, and whether they were one solve's alone.
    took: dict[str, tuple[float, float, bool]] = field(default_factory=dict)
    #: The current main solve's one background what-if has been spent.
    background_taken: bool = False
    #: The last refresh's answer: None solved, else its reason code; the coordinator names a price failure's as it raises it.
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
    #: The pace this entry's store holds (``boost.keep_pace``).
    pace_saved: work.Pace = work.Pace()
    #: Why the shortened solve now due is withheld, or "" (``work.refusal``).
    refused: str = ""
    #: A plan landed after the last main solve that failed.
    recovered: bool = False
    #: Shortened plans in a row.
    shortened: int = 0
    #: An immediate retry was requested after a killed first solve.
    rerun: bool = False
    #: The record of the main solve in flight, as it was sent, and the minutes between two of them.
    record: Any = None
    minutes: float = 0.0
    #: The last finished main solve's work figures (``work_budget``, ``work_spent``, ``work_dropped``).
    work_budget: float | None = None
    work_spent: float = 0.0
    work_dropped: dict[str, int] = field(default_factory=dict)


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


def peek(owner: Any) -> SolveGate | None:
    """``owner``'s gate where one exists, else ``None`` (never allocates or raises on unweakrefable doubles)."""
    try:
        return _GATES.get(owner)
    except TypeError:
        return None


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
    give_way()
    gate.solve_began = time.monotonic()
    gate.entry_mode = mode
    gate.background_taken = False
    gate.extras = ()
    CURRENT.set(gate)
    return True


def mode_superseded(gate: SolveGate, mode: str) -> bool:
    """Whether a fixed ``mode`` replaced the optimizer mode the main solve started in (D1-s1-02)."""
    return gate.entry_mode in SOLVING_MODES and mode not in SOLVING_MODES


def worker_stopping(hass: Any) -> bool:
    """Whether ``hass`` is stopping, as the worker reap marked it (``WORKER_STOPPING``)."""
    data = getattr(hass, "data", None)
    return isinstance(data, dict) and bool(data.get(WORKER_STOPPING))


def end_solve(gate: SolveGate, mode: str) -> None:
    """End the main solve; clear a trailing request if a fixed mode superseded it."""
    gate.solving, gate.record = False, None
    gate.plan_s = time.monotonic() - gate.solve_began
    gate.lately_s.append(gate.plan_s)
    if mode_superseded(gate, mode):
        gate.trailing = False


def expected_s(gate: SolveGate) -> float:
    """Seconds until the solve now starting lands: the middle one of the last few; 0 with none yet, or where they take seconds.

    A guess too short loses a step's heat and one too long delays it a step, so neither one slow solve on a
    quick machine nor one that failed at once on a slow machine may set it. Of two, the shorter.
    """
    middle = median_low(gate.lately_s or [0.0])
    return middle if middle >= SLOW_SOLVE_S else 0.0


def take_rerun(gate: SolveGate) -> bool:
    """Consume and return whether an immediate retry was recorded during the solve."""
    rerun, gate.rerun = gate.rerun, False
    return rerun


def paced(gate: SolveGate, record: Any, minutes: float) -> Any:
    """The main solve's ``record`` under the budget its entry's pace asks for, a cycle every ``minutes``.

    ``record`` itself where none is due or the house is refused. The refusal is judged only where one is due.
    """
    due = work.budget(gate.pace, minutes, "")
    gate.minutes = minutes
    gate.refused = "" if due is None else _refusal(gate, record)
    gate.record = record if due is None or gate.refused else replace(record, inputs=work.shortened(record.params, record.inputs, due, minutes))
    return gate.record


def _refusal(gate: SolveGate, record: Any) -> str:
    """Why ``record``'s house gets no shortened plan (``work.refusal``), at the interval this gate solves at."""
    return work.refusal(record.params, record.config, record.inputs, gate.minutes)


def solve_finished(gate: SolveGate, result: Any) -> None:
    """The main solve ended with ``result``: what it spent sets the pace of the next."""
    gate.pace = work.after_solve(gate.pace, result.work_budget, result.work_spent, result.solve_time_ms / 1000.0)
    gate.shortened, gate.recovered = gate.shortened + 1 if result.work_dropped else 0, True
    gate.work_budget = result.work_budget
    gate.work_spent = float(result.work_spent or 0.0)
    gate.work_dropped = dict(result.work_dropped or {})


def solve_failed(gate: SolveGate, error: BaseException, plan: Any) -> None:
    """The main solve raised ``error``. Only the worker's own deadline counts as a kill.

    With no ``plan`` to stand on, the shortened solve is due at once and not at the next cycle: once, as a
    killed shortened one waits its turn, and in no house that is refused.
    """
    gate.recovered = False
    if gate.record is None or not isinstance(error.__cause__, SolveDeadline):
        return
    was = gate.record.inputs.limits.work_budget
    gate.pace = work.after_timeout(gate.pace, was)
    if plan is None and was is None and not _refusal(gate, gate.record):
        gate.rerun = True


async def async_publish_solved(
    gate: SolveGate, published: Mapping[str, Any] | None, mode: str, available: bool, build: Callable[[], Payload],
    publish: Callable[..., Awaitable[None]], step: Callable[..., Awaitable[Any]],
) -> Steps:
    """Publish the plan this cycle solved, before a write or another solve can hold it; the what-if steps that may follow.

    Empty where nothing was solved, in the first cycle that lands a plan after a
    start, and while the entities still read unavailable: that cycle ends first.
    A publication that raises is logged by ``step`` and never keeps the pump from its write.
    """
    extras, gate.extras = gate.extras, ()
    if gate.unplanned is not None and (extras or mode not in SOLVING_MODES):
        gate.unplanned()
        gate.unplanned = None
    if not extras:
        return ()
    first, gate.landed = not gate.landed, True
    seen = (published or {}).get("sensor_advisor")  # ranked again at the cycle's end
    await step(lambda: publish({**build(), **({"sensor_advisor": seen} if seen else {})}),
               "Publishing the solved plan ahead of the pump's write skipped: %s")
    return extras if available and not first else ()


@asynccontextmanager
async def what_if_time(gate: SolveGate, interval_min: float) -> AsyncIterator[Callable[[], float]]:
    """The time for the one background what-if a cycle may add; yields the seconds it has taken off the wait for the next cycle.

    One that solves publishes what the cycle knows first (``async_simulate``).
    It ends unfinished, its job stopped, when the next cycle is due or a
    refresh is asked for; only the first says anything about its length. The
    limit starts with the what-if (``admit_background``): most cycles run none,
    and each timer the loop holds would stand until its time.
    """
    began, gate.background_taken = time.monotonic(), False
    gate.limit_s = 60.0 * interval_min
    gate.slow = TURN_SOLVES * gate.plan_s >= gate.limit_s or any(_took_interval(gate, name) for name in gate.took)
    try:
        async with asyncio.timeout(None) as gate.what_if:
            yield lambda: time.monotonic() - began if gate.background_taken else 0.0
        _note_ran(gate)
    except TimeoutError:
        if gate.background_taken and not gate.trailing:
            _note_cut(gate)
        _LOGGER.debug("The background what-if gave way to the next cycle")
    finally:
        gate.what_if = None


def _took_interval(gate: SolveGate, name: str) -> bool:
    """Whether the what-if ``name``, by a measurement that still counts, takes the interval in force or more."""
    seconds, at, _single = gate.took[name]
    return seconds >= gate.limit_s and time.monotonic() - at < MEASURED_FOR_S


def _note_ran(gate: SolveGate) -> None:
    """Book the admitted what-if's time once its last solve is in; a turn no step went on with is dropped."""
    turn = gate.turn
    if turn is None or gate.trailing or (gate.background_taken and turn.owed):
        return
    gate.turn = None
    if gate.background_taken and turn.seconds:  # a degree's reference solved nothing: no measurement
        gate.took[turn.name] = turn.seconds, time.monotonic(), False


def _note_cut(gate: SolveGate) -> None:
    """Book the admitted what-if as taking the interval; a paced one had it all for a single solve."""
    if (turn := gate.turn) is not None:
        gate.took[turn.name], gate.turn = (gate.limit_s, time.monotonic(), turn.paced), None


def too_slow(gate: SolveGate, name: str) -> bool:
    """Whether one solve of the what-if ``name`` alone took the interval."""
    return name in gate.took and gate.took[name][2] and _took_interval(gate, name)


def under_way(gate: SolveGate) -> str | None:
    """The name of the paced what-if begun under what is asked now and not finished."""
    return gate.turn.name if gate.slow and gate.turn is not None and gate.turn.paced and gate.turn.key == gate.asked else None


def turn_for(gate: SolveGate, base: Any) -> Turn:
    """The admitted what-if's turn, for the solves against the record it pinned as ``base``; any other ask's own, unpaced."""
    turn = gate.turn
    return turn if turn is not None and base is not None and turn.pinned("base") is base else Turn()


def tile_status(gate: SolveGate, enabled: bool, name: str) -> str | None:
    """What an ``enabled`` price tile says beside its figure on a slow machine: ``"paced"``, or ``"too_slow"`` where none will come."""
    if not (enabled and gate.slow):
        return None
    return "too_slow" if too_slow(gate, name) else "paced"


def take_trailing(gate: SolveGate) -> bool:
    """Whether a refresh was requested during the one ending (taken)."""
    trailing, gate.trailing = gate.trailing, False
    return trailing


def _take_background(gate: SolveGate) -> None:
    """Spend the cycle's background budget, whose time limit starts now."""
    gate.background_taken = True
    if gate.what_if is not None:
        gate.what_if.reschedule(asyncio.get_running_loop().time() + gate.limit_s)


def admit_background(gate: SolveGate, name: str) -> Turn | None:
    """The turn in which the background what-if ``name`` may solve now, or None: once per main solve.

    None too where it is too slow, or another one is under way: the budget is
    then left to that one.
    """
    going = under_way(gate)
    if gate.background_taken or too_slow(gate, name) or going not in (None, name):
        return None
    _take_background(gate)
    if gate.turn is None or going is None:
        gate.turn = Turn(name, gate.asked, gate.slow)
    turn = gate.turn
    turn.resume()
    return turn


def admit_yielding(gate: SolveGate) -> bool:
    """Whether a solve that gives way may take this cycle's background budget. It has no ``Turn``, so its time never
    makes the machine slow for the what-ifs; one of those under way goes first."""
    if gate.background_taken or under_way(gate) is not None:
        return False
    _take_background(gate)
    return True


def give_way() -> None:
    """End every entry's yielding solve: all of them share one worker, and an ask that someone waits for now needs it."""
    for gate in list(_GATES.values()):
        if gate.yielding is not None:
            gate.yielding.cancel()


async def until_asked[T](gate: SolveGate, solve: Awaitable[T]) -> T | None:
    """``solve``'s result, or None where another ask ended it (``give_way``) or it failed: it is no one's plan, so a fault of
    its worker counts towards no failure of the live solve. The caller's own cancel is raised."""
    job = gate.yielding = asyncio.ensure_future(solve)
    try:
        return await job
    except asyncio.CancelledError:
        if (task := asyncio.current_task()) is not None and task.cancelling():
            raise
        return None
    except Exception as err:  # noqa: BLE001 - whatever failed, there is no plan
        _LOGGER.debug("A background solve that gives way failed: %s", err)
        return None
    finally:
        gate.yielding = None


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
    give_way()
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
    if coord.mode not in SOLVING_MODES:
        gate.reason = await coord.async_run_optimization()
    await coord.async_refresh()
    if coord.last_update_success:
        return gate.reason
    return gate.reason or "refresh_failed"
