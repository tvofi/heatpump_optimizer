"""The monthly fuse right-sizing what-if (#3): its verdict and the instant it is due again."""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from .drift import utc_elapsed_seconds, utc_shift
from .ledger import month_key
from .log_latch import log_held
from .payload import FuseAdvisor

if TYPE_CHECKING:
    from .solve_gate import Turn

_LOGGER = logging.getLogger(__name__)

EVERY = timedelta(days=7)


def advice_stands(advice: Mapping[str, Any], due: datetime | None, now: datetime, failed_in: str | None = None) -> bool:
    """Whether the verdict in hand still stands: ``due`` is still ahead, and it is of (or failed in) this month."""
    if due is None:
        return False
    month = month_key(now)
    return utc_elapsed_seconds(due, now) > 0 and (advice.get("month") == month or failed_in == month)


def fuse_advice(answer: Mapping[str, Any], month: str, fuse_a: float, candidate_a: float, candidate_kw: float, steady_key: str) -> FuseAdvisor:
    """The verdict on ``candidate_a``, from the what-if solved under its cap."""
    breach = float(answer.get("power_cap_breach_c") or 0.0)
    base_cold, sim_cold = answer.get("baseline_min_room_temperature"), answer.get("min_room_temperature")
    if base_cold is not None and sim_cold is not None:
        breach = max(0.0, min(breach, float(base_cold) - float(sim_cold)))  # only the extra cold is the cap's
    return {
        "month": month,
        "current_fuse_a": int(fuse_a),
        "candidate_fuse_a": int(candidate_a),
        "candidate_kw": round(candidate_kw, 2),
        "feasible": breach <= 0.05,
        "comfort_shortfall_c": round(breach, 2),
        "worst_margin_kw": round(candidate_kw - float(answer.get("projected_peak_kw") or 0.0), 2),
        "cost_delta_sek_month": answer.get(steady_key),
    }


@dataclass(frozen=True)
class FuseQuestion:
    """Would this house run under the next fuse down, asked of the solve just made."""

    now: datetime
    amps: float
    smaller: float
    candidate_kw: float
    stored: Callable[[], Awaitable[tuple[FuseAdvisor, datetime | None] | None]]
    take_turn: Callable[[], Turn | None]
    baseline_kw: Callable[[], float]
    simulate: Callable[[float, Turn], Awaitable[Mapping[str, Any]]]
    steady_key: str
    #: Whether Home Assistant is stopping: a what-if the stop cut short is no fault.
    stopping: Callable[[], bool] = lambda: False


@dataclass(eq=False)  # hashable: ``log_held`` keys its latch on the object
class FuseWatch:
    """The last verdict, and the instant the question is next due; only this object replaces them."""

    verdict: FuseAdvisor = field(default_factory=lambda: FuseAdvisor())
    due: datetime | None = None

    failed_in: str | None = None

    async def review(self, ask: FuseQuestion, *, blocked: str | None) -> None:
        if self.due is None and (loaded := await ask.stored()) is not None:
            self.verdict, self.due = loaded
        if blocked is not None:  # a suppressed channel is not evidence about the house's demand
            _LOGGER.debug("Skipping the fuse advisor: the heat pump's mode (%s) is suppressing a channel, so this "
                          "horizon is not evidence about the house's demand", blocked)
            return
        if advice_stands(self.verdict, self.due, ask.now, self.failed_in) or (turn := ask.take_turn()) is None:  # D9-s1-02
            return
        cap_kw = turn.pin("cap_kw", lambda: max(0.0, ask.candidate_kw - ask.baseline_kw()))
        answer = await ask.simulate(cap_kw, turn)
        if turn.owed or ask.stopping():  # a solve of it waits for the next interval, or the stop cut it short
            return
        month = month_key(ask.now)
        failed = "error" in answer or (answer.get("overrides") or {}).get("power_cap_kw") != cap_kw
        # A failed what-if is asked again tomorrow and keeps the last verdict (#1753).
        self.due = utc_shift(ask.now, timedelta(days=1) if failed else EVERY)
        if failed:
            self.failed_in = month
            log_held(self, "fuse_advisor_failed", True, "Fuse advisor: the what-if for a %d A fuse failed (%s); "
                     "asking again tomorrow", ask.smaller, answer.get("error", "the cap was not applied"))
            if "candidate_kw" not in self.verdict:
                self.verdict = {"month": month, "candidate_fuse_a": int(ask.smaller), "error": answer.get("error", "rate_limited")}
            return
        self.failed_in = None
        log_held(self, "fuse_advisor_failed", False)
        self.verdict = fuse_advice(answer, month, ask.amps, ask.smaller, ask.candidate_kw, ask.steady_key)
