"""The comfort floor one solve holds, and the steps the room lift holds.

Both are the bound build's own arithmetic: ``optimizer.py``'s
``_build_comfort_bounds`` calls them (``solve_floor``). T5 (#16 #54) raises the configured floor
by the model's margins and the mold guard, under the ceiling. #3616 names the
steps that the room lift's share of that floor holds, and #5066 what raised it.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import NamedTuple

import numpy as np

from .payload import (
    RAISED_BY_FORECAST_MARGIN, RAISED_BY_MOLD_GUARD, RAISED_BY_NOTHING, RAISED_BY_ROOM_LIFT,
    REASON_COMFORT_FLOOR, REASON_ROOM_FLOOR,
)

#: How far under its ceiling a floor is held, °C, so that a band never closes.
BAND_GAP_C = 0.5


def raised_floor(
    low: np.ndarray, high: np.ndarray, margins: np.ndarray | None,
    floors: np.ndarray | None, n_steps: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray | None]:
    """The floor one solve holds, the comfort floor before the mold guard and
    the padded mold floor, from the configured band ``low``..``high``.

    T5 (#16 #54): the comfort floor's two adjustments, both optional and both
    applied here, the single site the bounds are built, so every consumer
    (objectives, safety releases, pin repair) sees the same effective floor.
    ``margins`` is a per-step raise, padded to the horizon and non-negative
    (the model's own expected error at that lead, plus any room lift);
    ``floors`` an absolute per-step floor (the mold guard). None for both is
    byte-for-byte the previous bounds.
    """
    comfort, mold = low, None
    if margins is None and floors is None:
        return low, comfort, mold
    if margins is not None:
        low = comfort = low + margins
    if floors is not None:
        f = np.asarray(floors, dtype=float)[:n_steps]
        mold = np.full(n_steps, -np.inf)
        mold[:f.size] = f
        low = np.maximum(low, mold)
    # Whatever raised the floor, the band never squeezes shut: a floor at or
    # above the ceiling makes the solve infeasible and the comfort penalty
    # unbounded.
    held: np.ndarray = np.minimum(low, high - BAND_GAP_C)
    return held, comfort, mold


class FloorRaise(NamedTuple):
    """What one solve's floor was raised from, and by what, per step; ``[K, n]`` with zone groups."""

    configured: np.ndarray  # °C, the band's own floor before any raise
    raised_by: np.ndarray  # ``payload.RAISED_BY_*``
    room_lifts: np.ndarray | None  # °C of the floor the room lift alone raised (#3616); None without a lift

    def at(self, row: int, step: int) -> tuple[float, str]:
        """The configured floor and its raise at ``step``, of group ``row`` where each has its own."""
        where = (row, step) if self.configured.ndim > 1 else step
        return float(self.configured[where]), str(self.raised_by[where])


def raised_by(
    low: np.ndarray, held: np.ndarray, comfort: np.ndarray, mold: np.ndarray | None, margins: np.ndarray | None,
) -> np.ndarray:
    """What set each step of the ``held`` floor, from :func:`raised_floor`'s own
    arrays and the ``margins`` less the room lift. The mold guard sets it where
    its floor is the higher one; the margin and the lift add up, so the larger
    of the two is named (#5066)."""
    raised = comfort - low
    margin = np.zeros_like(low) if margins is None else margins
    by = np.where(raised - margin > margin, RAISED_BY_ROOM_LIFT, RAISED_BY_FORECAST_MARGIN)
    if mold is not None:
        by = np.where(mold > comfort, RAISED_BY_MOLD_GUARD, by)
    return np.where(held > low, by, RAISED_BY_NOTHING)


def solve_floor(
    low: np.ndarray, high: np.ndarray, margins: np.ndarray | None, unlifted: np.ndarray | None,
    floors: np.ndarray | None, n_steps: int,
) -> tuple[np.ndarray, FloorRaise]:
    """:func:`raised_floor`'s floor and the record of its raise. ``unlifted`` is
    ``margins`` less the room lift they carry, None without a lift."""
    held, comfort, mold = raised_floor(low, high, margins, floors, n_steps)
    lifts = None
    if unlifted is not None:  # >= 0: each step is monotone in the margins
        lifts = held - raised_floor(low, high, unlifted, floors, n_steps)[0]
    return held, FloorRaise(low, raised_by(low, held, comfort, mold, margins if unlifted is None else unlifted), lifts)


def stacked_raises(raises: Sequence[FloorRaise]) -> FloorRaise:
    """The zone groups' raises as one, a row per group; all have a lift or none has."""
    configured, by, lifts = zip(*raises)
    return FloorRaise(np.array(configured), np.array(by), None if lifts[0] is None else np.array(lifts))


def mark_room_floor(
    reasons: list[str], room_temps: np.ndarray, temp_min_bounds: np.ndarray,
    floor_raise: FloorRaise | None,
) -> list[str]:
    """Relabel a ``comfort_floor`` step ``room_floor`` where the floor less
    ``floor_raise.room_lifts`` would not hold it (#3616).

    The same 0.15 K test ``classify_space_steps`` puts a step at the floor
    with, against the floor the solve held without the room lift: the step
    keeps its rank, and only the lift's share of the floor is named apart.
    None for either leaves every label as classified.
    """
    if floor_raise is None or (room_lifts := floor_raise.room_lifts) is None:
        return reasons
    last = len(room_temps) - 1
    return [
        REASON_ROOM_FLOOR if reason == REASON_COMFORT_FLOOR
        and room_temps[min(i + 1, last)] > temp_min_bounds[i] - room_lifts[i] + 0.15 else reason
        for i, reason in enumerate(reasons)
    ]
