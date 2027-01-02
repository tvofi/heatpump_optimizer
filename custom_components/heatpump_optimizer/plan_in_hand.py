"""The plan in hand: what a solve is told of the plan that runs.

:class:`PlanInHand` is ``SolveInputs.plan``. The caller hands the plan over as it was made.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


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

    def start_for(self, n_steps: int, top_kw: float) -> tuple[np.ndarray, ...] | None:
        """This plan's heating as an extra start of a solve of ``n_steps``, under ``top_kw``, which a narrowed band lowers
        (R10-COP-GATE part D, item D6); ``None`` where it was made for another horizon."""
        return (np.clip(self.heating, 0.0, top_kw),) if len(self.heating) == n_steps else None
