"""The monthly fuse right-sizing what-if (#3): its verdict and the instant it was reached."""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any

from .drift import utc_elapsed_seconds
from .ledger import month_key
from .payload import FuseAdvisor

_LOGGER = logging.getLogger(__name__)

RETRY = timedelta(days=6)
EVERY_S = 7 * 24 * 3600.0


@dataclass(frozen=True)
class FuseQuestion:
    """Would this house run under the next fuse down, asked of the solve just made."""

    now: datetime
    amps: float
    smaller: float
    candidate_kw: float
    stored: Callable[[], Awaitable[tuple[FuseAdvisor, datetime | None] | None]]
    may_solve: Callable[[], bool]
    baseline_kw: Callable[[], float]
    simulate: Callable[[float], Awaitable[Mapping[str, Any]]]
    steady_key: str


@dataclass
class FuseWatch:
    """The last verdict; at most weekly, and only this object replaces it."""

    verdict: FuseAdvisor = field(default_factory=lambda: FuseAdvisor())
    at: datetime | None = None

    async def review(self, ask: FuseQuestion, *, blocked: str | None) -> bool:
        loaded = False
        if self.at is None and (saved := await ask.stored()) is not None:
            self.verdict, self.at, loaded = saved[0], saved[1], True
        if blocked is not None:  # a suppressed channel is not evidence about the house's demand
            _LOGGER.debug("Skipping the fuse advisor: the heat pump's mode (%s) is suppressing a channel, so this "
                          "horizon is not evidence about the house's demand", blocked)
            return loaded
        month = month_key(ask.now)
        fresh = (self.at is not None and utc_elapsed_seconds(ask.now, self.at) < EVERY_S
                 and self.verdict.get("month") == month)
        if fresh or not ask.may_solve():  # D9-s1-02
            return loaded
        cap_kw = max(0.0, ask.candidate_kw - ask.baseline_kw())
        answer = await ask.simulate(cap_kw)
        if "error" in answer or (answer.get("overrides") or {}).get("power_cap_kw") != cap_kw:
            # A failed what-if retries tomorrow and keeps the last verdict (#1753).
            self.at = ask.now - RETRY
            if "candidate_kw" not in self.verdict:
                self.verdict = {"month": month, "candidate_fuse_a": int(ask.smaller), "error": answer.get("error", "rate_limited")}
            return True
        self.at = ask.now
        breach = float(answer.get("power_cap_breach_c") or 0.0)
        base_cold, sim_cold = answer.get("baseline_min_room_temperature"), answer.get("min_room_temperature")
        if breach > 0.0 and base_cold is not None and sim_cold is not None:
            breach = max(0.0, min(breach, float(base_cold) - float(sim_cold)))  # only the extra cold is the cap's
        self.verdict = {
            "month": month,
            "current_fuse_a": int(ask.amps),
            "candidate_fuse_a": int(ask.smaller),
            "candidate_kw": round(ask.candidate_kw, 2),
            "feasible": breach <= 0.05,
            "comfort_shortfall_c": round(breach, 2),
            "worst_margin_kw": round(ask.candidate_kw - float(answer.get("projected_peak_kw") or 0.0), 2),
            "cost_delta_sek_month": answer.get(ask.steady_key),
        }
        return True
