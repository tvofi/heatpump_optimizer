"""One solve, from its horizon to the action it leaves, and the state it leaves behind.

:class:`HubWriteBuffer` is the only writer of what a solve changes on the hub: the plan, its
instant, the failure count, the next run and the running action. :class:`SolvePipeline`
is the only caller that commits a plan and the only one that cuts an action from it. It is
handed what it reads and what it causes as callables and never holds the coordinator.
"""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import TYPE_CHECKING, Any, TypeVar

import numpy as np

from . import issued_forecasts, solve_gate, solve_lead
from .ledger import pct_text
from .payload import CurrentAction
from .plan_step import plan_step_start

if TYPE_CHECKING:
    from .draw_range import SolveBand
    from .optimizer import HeatPumpOptimizer, OptimizationResult
    from .solve_record import SolveRecord

_LOGGER = logging.getLogger(__name__)
_T = TypeVar("_T")


class _Overtaken(Exception):
    """The entry was let go (``reason`` says so), or a fixed mode commanded, during an await of the solve."""

    def __init__(self, reason: str | None) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass
class HubWriteBuffer:
    """What the last solve left, written whole by the method that names the event."""

    result: OptimizationResult | None = None
    solved_at: datetime | None = None
    failures: int = 0
    next_at: datetime | None = None
    action: CurrentAction = field(default_factory=lambda: CurrentAction())

    def commit(self, result: OptimizationResult, band: SolveBand, at: datetime) -> None:
        """A solve landed: its plan, stamped with the band it was solved in, replaces the last."""
        self.result, self.solved_at, self.failures = replace(result, solve_band=band.as_dict()), at, 0

    def fail(self) -> int:
        """A solve failed: the plan stays, the count says so."""
        self.failures += 1
        return self.failures

    def hand_over(self, solved_at: datetime) -> None:
        """A reload republishes the old entry's plan: only its age carries."""
        self.solved_at = solved_at

    def run_action(self, action: CurrentAction) -> None:
        self.action = action

    def schedule_next(self, at: datetime) -> None:
        self.next_at = at


@dataclass(frozen=True)
class SolveReads:
    """What a solve asks the hub for, each read when the pipeline calls it."""

    clock: Callable[[], datetime]
    gate: Callable[[], Any]
    mode: Callable[[], str]
    released: Callable[[], bool]
    stopping: Callable[[], bool]
    horizon: Callable[[datetime], Any]
    provenance: Callable[[], Any]
    pinned: Callable[[], Any]
    build_record: Callable[[datetime, Any], SolveRecord]
    optimizer: Callable[[SolveRecord], HeatPumpOptimizer]
    cutter: Callable[[], HeatPumpOptimizer]


@dataclass(frozen=True)
class SolveEffects:
    """What a solve causes on the hub, in the order :meth:`SolvePipeline.run_solve` calls them."""

    announce: Callable[[], None]
    prepare: Callable[[], Awaitable[None]]
    planning: Callable[[Any], None]
    run_solver: Callable[[HeatPumpOptimizer, Any], Awaitable[OptimizationResult]]
    fixed_mode: Callable[[], None]
    note_release: Callable[[OptimizationResult, Any], None]
    issued: Callable[[datetime, Any, Any], None]
    landed: Callable[[OptimizationResult, datetime], None]
    adopt: Callable[[CurrentAction, datetime], None]
    stamp: Callable[[datetime], None]
    overlay: Callable[[], None]
    experiment: Callable[[np.ndarray], Awaitable[None]]
    tail: Callable[[SolveRecord], Awaitable[None]]
    failed: Callable[[Exception], None]
    keep_pace: Callable[[], Awaitable[None]] | None = None


@dataclass
class SolvePipeline:
    """Cut, solve, record and commit for one step."""

    reads: SolveReads
    effects: SolveEffects
    hub: HubWriteBuffer = field(default_factory=HubWriteBuffer)

    def cut(self, by: HeatPumpOptimizer | None = None) -> None:
        """The one cut of the live plan, stamping its step; a re-cut (no ``by``) re-lays a boost."""
        now = self.reads.clock()
        if self.hub.result is not None:
            self.effects.adopt((by or self.reads.cutter()).get_current_action(self.hub.result, now), now)
        self.effects.stamp(now)
        if by is None:
            self.effects.overlay()

    def _optimizer(self, record: SolveRecord) -> Any:
        """The record's optimizer, warm-started from the plan in hand (#1295)."""
        optimizer: Any = self.reads.optimizer(record)
        if self.hub.result is not None:
            optimizer._prev_shipped_plan = np.asarray(self.hub.result.power_schedule, dtype=float).copy()
        return optimizer

    async def _still(self, step: Awaitable[_T]) -> _T:
        """``step``'s result, if the entry still lives and its mode still plans: the one way this solve awaits.

        An await is up to minutes wide. An options save inside it unloads the entry (#237), and a fixed
        mode set inside it outranks the plan (D1-s1-02), which then commands nothing more.
        """
        result = await step
        if self.reads.released():
            _LOGGER.debug("Solve overtaken by the shutdown; discarding it")
            raise _Overtaken("shutdown")
        if solve_gate.mode_superseded(self.reads.gate(), self.reads.mode()):
            self.effects.fixed_mode()
            raise _Overtaken(None)
        return result

    async def run_solve(self) -> str | None:
        """Solve once; ``None`` when it completed or was recorded behind a running one, else why not (#294)."""
        _LOGGER.info("Running heat pump optimization (predictive MPC)")
        if not solve_gate.begin_solve(self.reads.gate(), self.reads.mode()):
            _LOGGER.debug("An optimization is already in flight; one refresh follows it")  # #1754
            return None
        reason: str | None = None
        fixed = False
        try:
            self.effects.announce()  # inside the try: a raising listener must still free the gate (#4360)
            reason = await self._plan_and_commit()
        except _Overtaken as end:
            reason, fixed = end.reason, end.reason is None
        except Exception as err:
            if self.reads.stopping():
                reason = "shutdown"  # the stop killed the worker; not a solve failure
            else:
                solve_gate.solve_failed(self.reads.gate(), err, self.hub.result)
                self.effects.failed(err)
                reason = "solve_failed"
        finally:
            gate = self.reads.gate()
            solve_gate.end_solve(gate, fixed)
            rerun = solve_gate.take_rerun(gate)
            if not self.reads.released():
                self.effects.announce()
        if not self.reads.released():
            if rerun and not solve_gate.mode_superseded(gate, self.reads.mode()):
                reason = await self.run_solve()
            if self.effects.keep_pace is not None:
                await self.effects.keep_pace()
        return reason

    async def _plan_and_commit(self) -> str | None:
        # One clock reading: the anchor and the forecast grid derive from the same instant.
        now = self.reads.clock()
        solve_now, horizon, provenance = plan_step_start(now), self.reads.horizon(now), self.reads.provenance()
        if not horizon.has_min_prices():
            _LOGGER.debug("Not enough published price data for optimization (got %d steps, %d published)",
                          len(horizon.prices), int(np.sum(horizon.price_known)))
            return "no_prices"
        _LOGGER.debug("%s", issued_forecasts.format_horizon_log(
            len(horizon.prices), int(np.sum(horizon.price_known)), horizon.wind_speeds, horizon.precipitation,
            horizon.solar_radiation))
        await self._still(self.effects.prepare())  # away resolves before the record reads it
        pinned = self.reads.pinned()  # #1754: the override the pins come from, by identity
        # #5065: nothing is booked in what is over of a step when this plan lands, but what runs there already.
        record = solve_lead.held_record(self.reads.build_record(solve_now, horizon), self.hub.result, now,
                                        solve_gate.expected_s(self.reads.gate()))
        self.effects.planning(record.inputs.limits)
        optimizer = self._optimizer(record)
        result = await self._still(self.effects.run_solver(optimizer, record.inputs))
        if str(result.status).startswith("failed"):  # #1644: a blown solve comes back as a plan
            raise RuntimeError(f"solver returned a failed plan: {result.status}")
        result = solve_lead.landed(result, record.inputs.limits, optimizer)
        self.effects.note_release(result, pinned)  # before the commit: if it raises, the old plan stands
        solve_gate.solve_finished(self.reads.gate(), result)
        self.hub.commit(result, record.band, self.reads.clock())
        self.effects.issued(solve_now, horizon, provenance)
        self.effects.landed(result, solve_now)
        self.cut(optimizer)
        await self._still(self.effects.experiment(horizon.prices))  # a step-response experiment overrides the plan while it runs
        await self._still(self.effects.tail(record))
        _LOGGER.info(
            "Optimization complete: savings=%s%%, cost=%.2f, status=%s, dhw_enabled=%s, starts=%d, peak=%.1f kW",
            pct_text(result.savings_percentage), result.predicted_cost, result.status, record.params.dhw_enabled,
            result.compressor_starts, result.projected_peak_kw)
        return None
