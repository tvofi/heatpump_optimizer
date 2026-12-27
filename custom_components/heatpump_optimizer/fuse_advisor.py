"""The monthly fuse right-sizing what-if (#3): its verdict and the instant it was reached."""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

from .drift import utc_elapsed_seconds, utc_instant
from .ledger import month_key
from .payload import FuseAdvisor

if TYPE_CHECKING:
    from .solve_gate import Turn

_LOGGER = logging.getLogger(__name__)


def advice_stands(advice: Mapping[str, Any], at: datetime | None, now: datetime) -> bool:
    """Whether what the advisor was told ``at`` still stands: asked this month and this week, or within a day where the ask failed."""
    if at is None:
        return False
    failed = "error" in advice
    days, local, month = (1 if failed else 7), utc_instant(at).astimezone(now.tzinfo or timezone.utc), month_key(now)
    elapsed = utc_elapsed_seconds(now, at)
    return month_key(local) == month and (failed or advice.get("month", month) == month) and 0.0 <= elapsed < days * 24 * 3600.0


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


@dataclass
class FuseWatch:
    """The last verdict; at most weekly, and only this object replaces it."""

    verdict: FuseAdvisor = field(default_factory=lambda: FuseAdvisor())
    at: datetime | None = None

    async def review(self, ask: FuseQuestion, *, blocked: str | None) -> None:
        if self.at is None and (loaded := await ask.stored()) is not None:
            self.verdict, self.at = loaded
        if blocked is not None:  # a suppressed channel is not evidence about the house's demand
            _LOGGER.debug("Skipping the fuse advisor: the heat pump's mode (%s) is suppressing a channel, so this "
                          "horizon is not evidence about the house's demand", blocked)
            return
        if advice_stands(self.verdict, self.at, ask.now) or (turn := ask.take_turn()) is None:  # D9-s1-02
            return
        cap_kw = turn.pin("cap_kw", lambda: max(0.0, ask.candidate_kw - ask.baseline_kw()))
        answer = await ask.simulate(cap_kw, turn)
        if turn.owed:  # a solve of it waits for the next interval, and the last verdict stands meanwhile
            return
        month = month_key(ask.now)
        if "error" in answer or (answer.get("overrides") or {}).get("power_cap_kw") != cap_kw:
            # A failed what-if is asked again tomorrow and keeps the last verdict (#1753).
            held = self.verdict if "candidate_kw" in self.verdict else {"month": month, "candidate_fuse_a": int(ask.smaller)}
            self.verdict, self.at = {**held, "error": answer.get("error", "rate_limited")}, ask.now
            return
        self.verdict, self.at = fuse_advice(answer, month, ask.amps, ask.smaller, ask.candidate_kw, ask.steady_key), ask.now
