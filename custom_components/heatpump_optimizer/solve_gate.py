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

THE SLOW MACHINE. Slow is measured: a whole what-if ran out of the interval, or
the last main solve's time says one must. Where every what-if fits, each runs
whole, as often as ever. Else one is cut into its single solves, at most one
per interval: a ``Turn`` pins the inputs at its start and keeps each finished
solve, so the parts always speak of the same moment. A changed key (the
prices' last day, the mode, the comfort asked for) starts it over. The turn is
in memory: a restart drops at most the finished parts of one what-if, and the
tiles' figures are in the ledger store. A single solve that itself runs out of
the interval waits ``RETRY_PAUSE_S``; one a refresh request ended is only tried
again, since that says nothing about its length.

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
from collections.abc import AsyncIterator, Awaitable, Callable, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any, cast
from weakref import WeakKeyDictionary

from . import issues
from .const import DOMAIN, MODE_AUTO, MODE_ECONOMY
from .payload import Payload

_LOGGER = logging.getLogger(__name__)

#: ``hass.data`` key, set when Home Assistant stops: a solve the reap breaks is
#: neither a worker fault nor a solve failure (D1-s1-01).
WORKER_STOPPING = f"{DOMAIN}_worker_stopping"


#: The solves of the longest what-if, one with a steady figure: its own and the held pair (``whatif.steady_pair``).
STEADY_SOLVES = 3

#: The least share of the main solve's time that one solve of a what-if takes: under every ratio
#: ``dev/audit/harnesses/r12_whatif_fit.py`` measures, so a what-if is called too long only where it is.
SOLVE_SHARE = 0.6

#: A slow machine is no longer slow once every what-if takes under this share of the interval, so one near the limit does not flap.
FITS_AGAIN = 0.75

#: The wait before a single solve that ran out of the interval is tried again.
RETRY_PAUSE_S = 24.0 * 3600.0

#: The repair raised where no plan is out two intervals after a start.
ISSUE_UNPLANNED = "no_plan_after_start"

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
    #: What-ifs run one solve per interval here (THE SLOW MACHINE).
    slow: bool = False
    #: What this cycle's what-if is asked under; a paced one begun under another is started over.
    asked: Any = None
    #: The admitted what-if; a paced one stays until its last solve.
    turn: Turn | None = None
    #: Each what-if's measured seconds, the whole limit for one that ran out of it.
    took: dict[str, float] = field(default_factory=dict)
    #: The what-ifs with a single solve that ran out of the interval: when, and the time it had.
    cut: dict[str, tuple[float, float]] = field(default_factory=dict)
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


#: Keys a landed plan ends or that are only sometimes published: never carried into the publication of the next plan.
_LANDING_DROPS = (*FIRST_SOLVE_PENDING_KEYS, "why_now", "manual_plan")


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
    coord: Any, build: Callable[[Payload], Payload], publish: Callable[..., Awaitable[None]], step: Callable[..., Awaitable[Any]],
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
    # What the plan does not change stands as last published; the cycle's end, after the write, rebuilds it all.
    kept = cast(Payload, {k: v for k, v in (coord.data or {}).items() if k not in _LANDING_DROPS})
    await step(lambda: publish(build(kept)),
               "Publishing the solved plan ahead of the pump's write skipped: %s")
    first, gate.landed = not gate.landed, True
    return extras if coord.last_update_success and not first else ()


@asynccontextmanager
async def what_if_time(gate: SolveGate, interval_min: float) -> AsyncIterator[Callable[[], float]]:
    """The time for the one background what-if a cycle may add; yields the seconds it has taken off the wait for the next cycle.

    One that solves publishes what the cycle knows first (``async_simulate``).
    It ends unfinished, its job stopped, when the next cycle is due or a
    refresh is asked for; only the first says anything about its length.
    """
    began = time.monotonic()
    gate.limit_s = 60.0 * interval_min
    gate.slow = _slow(gate)
    try:
        async with asyncio.timeout(gate.limit_s) as gate.what_if:
            yield lambda: time.monotonic() - began
        _note_ran(gate)
    except TimeoutError:
        if gate.background_taken and not gate.trailing:
            _note_cut(gate)
        _LOGGER.debug("The background what-if gave way to the next cycle")
    finally:
        gate.what_if = None


def _slow(gate: SolveGate) -> bool:
    """Whether a whole what-if does not fit the interval, by the last main solve's time or by the what-ifs' own."""
    longest = max(gate.took.values(), default=0.0)
    return (SOLVE_SHARE * STEADY_SOLVES * gate.solve_s >= gate.limit_s
            or longest >= (FITS_AGAIN if gate.slow else 1.0) * gate.limit_s)


def _note_ran(gate: SolveGate) -> None:
    """Book the admitted what-if's time once its last solve is in."""
    turn = gate.turn
    if turn is None or not gate.background_taken or turn.owed:
        return
    gate.turn = None
    if turn.seconds > 0.0:
        gate.took[turn.name] = turn.seconds
        gate.cut.pop(turn.name, None)


def _note_cut(gate: SolveGate) -> None:
    """Book the admitted what-if as longer than the interval; a paced one had it all for one solve, which waits."""
    if (turn := gate.turn) is None:
        return
    gate.took[turn.name] = gate.limit_s
    if turn.paced:
        gate.cut[turn.name], gate.turn = (time.monotonic(), gate.limit_s), None


def why_not(gate: SolveGate, name: str, solves: int = STEADY_SOLVES) -> str | None:
    """Why the what-if ``name`` gives no new figure on this machine; None where nothing says it cannot.

    ``"solve_too_long"``: by the last main solve's time no single one of its ``solves`` fits the interval.
    ``"unfinished"``: one of them ran out of it, which stands until the what-if finishes.
    """
    if solves and SOLVE_SHARE * gate.solve_s >= gate.limit_s > 0.0:
        return "solve_too_long"
    return "unfinished" if gate.cut.get(name, (0.0, 0.0))[1] >= gate.limit_s > 0.0 else None


def held_back(gate: SolveGate, name: str, solves: int = STEADY_SOLVES) -> bool:
    """Whether ``name`` is not to be started now: it cannot fit, or it waits out its pause."""
    why = why_not(gate, name, solves)
    return why == "solve_too_long" or (
        why == "unfinished" and time.monotonic() - gate.cut[name][0] < RETRY_PAUSE_S)


def under_way(gate: SolveGate) -> str | None:
    """The name of the paced what-if begun under what is asked now and not finished."""
    return gate.turn.name if gate.slow and gate.turn is not None and gate.turn.paced and gate.turn.key == gate.asked else None


def turn_for(gate: SolveGate, base: Any) -> Turn:
    """The admitted what-if's turn, for the solves against the record it pinned as ``base``; any other ask's own, unpaced."""
    turn = gate.turn
    return turn if turn is not None and base is not None and turn.pinned("base") is base else Turn()


def tile_status(gate: SolveGate, enabled: bool, name: str, solves: int) -> str | None:
    """What an ``enabled`` price tile says beside its figure: None where every what-if fits, else why it gets none, or ``"paced"``."""
    return (why_not(gate, name, solves) or "paced") if enabled and gate.slow else None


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


def admit_background(gate: SolveGate, name: str, solves: int = STEADY_SOLVES) -> Turn | None:
    """The turn in which the background what-if ``name`` may solve now, or None: once per main solve.

    None too where it is held back, or another one is under way: the budget is
    then left to that one.
    """
    going = under_way(gate)
    if gate.background_taken or held_back(gate, name, solves) or going not in (None, name):
        return None
    gate.background_taken = True
    if gate.turn is None or going is None:
        gate.turn = Turn(name, gate.asked, gate.slow)
    turn = gate.turn
    turn.resume()
    return turn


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
