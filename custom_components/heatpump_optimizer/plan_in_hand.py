"""The plan in hand: what a solve is told of the plan that runs, where it starts from, and whether a quick answer is sure.

:class:`PlanInHand` is ``SolveInputs.plan``. The caller hands the plan over as it was made; only the solver cuts it to
its own first step (:meth:`PlanInHand.at`). The steps past its end hold what it does a day before, as prices and weather
repeat by the day, and nothing where it has no such step. A plan that covers no more than half of the new horizon is
no plan in hand.

A QUICK SOLVE (``SolveInputs.quick``) takes two starts (:func:`starts`): the plan in hand, and of the usual ones the one
that scores best under the new ask. It takes about half the time of a whole solve, and may stay where it began.

SURE (:func:`sure`). So a quick answer says whether it can be shown. It is not sure where the rooms' plan did not move
(nothing tells an ask that changes nothing from a search that got stuck), where two descents end at nearly the same score with
plans that buy different amounts, and where a room stays under the floor asked for. The solver adds the ones it alone knows.
A whole solve follows either way.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any

import numpy as np

_DAY_S = 86400.0
#: The rooms' plan stood still: heat bought within this share of the plan in hand, and the coldest room within so many K.
STILL_SHARE, STILL_K = 0.02, 0.1
#: Two descents end at nearly the same score within this share of it, and buy different amounts beyond this one.
NEAR_SCORE, APART_SHARE = 0.03, 0.025
#: How far under the floor asked for a room may stay, K.
MET_K = 0.1


def room_tracks(result: Any, params: Any) -> list[Sequence[float]]:
    """The temperature tracks a plan's rooms are judged on: each zone group's that an emitter heats, else both floors' and the room's."""
    heated = [result.zone_temps.get(group.group_id) for group in params.zone_groups if group.emitter_share > 0.0]
    tracks = heated if heated else (result.upper_temp_trajectory, result.lower_temp_trajectory, result.room_temp_trajectory)
    return [track for track in tracks if track]


@dataclass(frozen=True)
class PlanInHand:
    """A plan per step of ``step_s`` seconds from the instant ``start_s``, as epoch seconds."""

    start_s: float
    step_s: float
    #: Heating, kW electrical.
    heating: np.ndarray
    #: The coldest room at each step's end, °C.
    coldest: np.ndarray
    #: The plan sets the valve's target by the step.
    sets_valve: bool = False

    @classmethod
    def of(cls, result: Any, params: Any) -> PlanInHand | None:
        """The plan ``result`` ships for the house of ``params``; ``None`` without one of two steps, or for other rooms than these."""
        if result is None or len(result.timestamps) < 2 or not (tracks := room_tracks(result, params)):
            return None
        first, second = (stamp.timestamp() for stamp in result.timestamps[:2])
        return cls(first, second - first, np.array(result.power_schedule, dtype=float),
                   np.min(tracks, axis=0)[1:], bool(result.valve_target_schedule))

    def at(self, start: datetime, n_steps: int, dt_hours: float) -> PlanInHand | None:
        """This plan on the grid of ``n_steps`` of ``dt_hours`` from ``start``, its coldest rooms only as far as it reaches."""
        step_s, size = dt_hours * 3600.0, len(self.heating)
        gone = (start.timestamp() - self.start_s) / self.step_s
        where = np.floor(gone + np.arange(n_steps) * step_s / self.step_s + 1e-6).astype(int)
        covered = int(np.count_nonzero(where < size))
        if where[0] < 0 or 2 * covered <= n_steps:
            return None
        day = round(_DAY_S / self.step_s)
        past = np.maximum(where - size + 1, 0)
        where = where - day * -(-past // day)
        heating = np.where(where >= 0, self.heating[np.maximum(where, 0)], 0.0)
        return PlanInHand(start.timestamp(), step_s, heating, self.coldest[where[:covered]], self.sets_valve)


def starts(extra: Iterable[np.ndarray] | None, usual: list[np.ndarray], bounds: Any, score: Callable[[np.ndarray], Any], few: bool) -> list[np.ndarray]:
    """Where a solve starts: from its ``extra`` starts and every ``usual`` one, or, for a solve of ``few``, the one of the
    usual and the lowest schedule in the ``bounds`` that ``score``, a batch of rows, puts lowest."""
    first = [*(extra or ())]
    if not few:
        return [*first, *usual]
    low, high = np.asarray(bounds, dtype=float).T
    rows = np.clip(np.stack([*usual, low]), low, high)
    return [*first, rows[int(np.argmin(score(rows)))]]


def apart(ends: Sequence[tuple[float, float]]) -> bool:
    """Whether descents of one search, each its score and what it buys, end at nearly the lowest score with plans that differ."""
    lowest = min(score for score, _bought in ends)
    near = [bought for score, bought in ends if score <= lowest + NEAR_SCORE * abs(lowest)]
    return max(near) - min(near) > APART_SHARE * max(near)


def sure(plan: PlanInHand, heating: np.ndarray, coldest: np.ndarray, short_k: float, searches: Iterable[Sequence[tuple[float, float]]]) -> bool:
    """Whether a quick answer's ``heating`` can be shown: it moved from ``plan``, its ``searches`` agree, and no room
    stays ``short_k`` under the floor asked for. Judged as far as ``plan`` reaches."""
    steps = len(plan.coldest)
    was, now = float(np.sum(plan.heating[:steps])), float(np.sum(heating[:steps]))
    still = abs(now - was) <= STILL_SHARE * was and abs(float(np.min(coldest[:steps]) - np.min(plan.coldest))) <= STILL_K
    return not still and short_k <= MET_K and not any(apart(ends) for ends in searches)
