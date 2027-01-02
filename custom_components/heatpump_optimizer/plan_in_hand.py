"""The plan in hand: what a solve is told of the plan that runs.

:class:`PlanInHand` is ``SolveInputs.plan``. The caller hands the plan over as it was made; only the solver cuts it to
its own first step (:meth:`PlanInHand.at`). The steps past its end hold what it does a day before, as prices and weather repeat by
the day, and nothing where it has no such step. A plan that covers no more than half of the new horizon is no plan in hand.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

import numpy as np

_DAY_S = 86400.0


@dataclass(frozen=True)
class PlanInHand:
    """A plan per step of ``step_s`` seconds from the instant ``start_s``, as epoch seconds."""

    start_s: float
    step_s: float
    #: Heating, kW electrical.
    heating: np.ndarray

    @classmethod
    def of(cls, result: Any) -> PlanInHand | None:
        """The plan ``result`` ships; ``None`` without one of two steps."""
        if result is None or len(result.timestamps) < 2:
            return None
        first, second = (stamp.timestamp() for stamp in result.timestamps[:2])
        return cls(first, second - first, np.array(result.power_schedule, dtype=float))

    def at(self, start: datetime, n_steps: int, dt_hours: float) -> PlanInHand | None:
        """This plan on the grid of ``n_steps`` of ``dt_hours`` from ``start``."""
        step_s, size = dt_hours * 3600.0, len(self.heating)
        gone = (start.timestamp() - self.start_s) / self.step_s
        where = np.floor(gone + np.arange(n_steps) * step_s / self.step_s + 1e-6).astype(int)
        covered = int(np.count_nonzero(where < size))
        if where[0] < 0 or 2 * covered <= n_steps:
            return None
        day = round(_DAY_S / self.step_s)
        past = np.maximum(where - size + 1, 0)
        where = where - day * -(-past // day)
        return PlanInHand(start.timestamp(), step_s, np.where(where >= 0, self.heating[np.maximum(where, 0)], 0.0))
