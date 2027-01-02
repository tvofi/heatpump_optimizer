"""The comfort floor one solve holds, and the steps the room lift holds.

Both are the bound build's own arithmetic: ``optimizer.py``'s
``_build_comfort_bounds`` calls them (``solve_floor``). T5 (#16 #54) raises the configured floor
by the model's margins and the mold guard, under the ceiling. #3616 names the
steps that the room lift's share of that floor holds, and #5066 what raised it.
"""
from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from datetime import datetime
from typing import TYPE_CHECKING, Any, NamedTuple

import numpy as np

from .batchmath import padded_nonneg
from .payload import (
    RAISED_BY_FORECAST_MARGIN, RAISED_BY_MOLD_GUARD, RAISED_BY_NOTHING, RAISED_BY_ROOM_LIFT, RAISED_BY_WISH,
    REASON_COMFORT_FLOOR, REASON_ROOM_FLOOR,
)

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig

#: How far under its ceiling a floor is held, °C, so that a band never closes.
BAND_GAP_C = 0.5
#: Whose wish it is when it names no zone group.
HOUSE = "house"


class Asked(NamedTuple):
    """What a person asked a room to be, °C, the instant it ends (None: when it is taken back), and how far
    they turned it from the schedule of that moment. A turn down warms no hour, a turn up cools none."""

    value: float
    until: datetime | None
    turned: float = 0.0

    def moved_as(self, own: tuple[float, float], house: tuple[float, float]) -> float:
        """What a wish for the house asks of a group; each of the two is (the step's scheduled figure, the day's).
        The group moves as far as the house does in that step: upwards to no more than its own day, moved alike."""
        there, by_day = (mine + self.value - its for mine, its in zip(own, house))
        return there if self.turned < 0.0 else min(there, by_day)

    def over(self, scheduled: float) -> float:
        """The target of a step whose schedule says ``scheduled``."""
        return min(scheduled, self.value) if self.turned < 0.0 else max(scheduled, self.value)

    def floor(self, low: float, gap: float) -> float:
        """The floor of a step: just under what was asked, else ``low``, the lowest temperature a person set."""
        return low if self.turned < 0.0 else max(low, self.value - gap)


class LoopTops(NamedTuple):
    """How warm the one water loop makes each room by the end of one stretch, °C, where its heat stops as the first room is at its
    own warmest (``zone_solver.with_loop``). A stretch runs to the next end of a wish: what a room may have later is no figure for now."""

    top_c: tuple[float, ...]
    first: int = 0  # whose warmest it is
    until: datetime | None = None  # None: nothing that stands then has an end

    def of(self, rows: Sequence[int] | None) -> float:
        """Of one room, or of a figure that stands for all: the one the heat reaches least."""
        return min((self.top_c[k] for k in (range(len(self.top_c)) if rows is None else rows)), default=math.inf)


def stretch_at(loop: Sequence[LoopTops], when: datetime | None) -> LoopTops | None:
    """The stretch ``when`` is in, or the lasting one; None where the loop bounds nothing then."""
    return next((s for s in loop if s.until is None or (when is not None and when.timestamp() < s.until.timestamp())), None)


def wanted(own: OptimizationConfig, when: datetime | None, says: Callable[[Any], tuple[float, float]]) -> Asked | None:
    """What was asked of the room ``own`` at ``when``, inside its band: its own wish, else the house's moved to it (``Asked.moved_as``)."""
    wish = next((w for name in own.asked_as if (w := own.asked.get(name)) is not None), None)
    if wish is None or (wish.until is not None and (when is None or when.timestamp() >= wish.until.timestamp())):
        return None
    value = wish.value
    if own.house is not None and own.asked_as[0] not in own.asked:
        value = wish.moved_as(says(own), says(own.house.in_force_at(when)))
    return wish._replace(value=min(max(value, own.min_temp), own.max_temp))


def asked_of_step(own: OptimizationConfig, when: datetime | None, says: Callable[[Any], tuple[float, float]]) -> Asked | None:
    """What a plan aims at of it: no more than the valve lets through, and than keeps every other room under its own warmest."""
    wish = wanted(own, when, says)
    if wish is None or wish.turned < 0.0:
        return wish
    stretch = stretch_at(own.asked_loop, when)
    return wish._replace(value=min(wish.value, own.asked_top_c, math.inf if stretch is None else stretch.of(own.asked_row)))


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
    unasked: np.ndarray  # °C, the floor the same solve would hold without a wish: what judges its plan reads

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
    floors: np.ndarray | None, n_steps: int, scheduled: np.ndarray,
) -> tuple[np.ndarray, FloorRaise]:
    """:func:`raised_floor`'s floor and the record of its raise. ``unlifted`` is
    ``margins`` less the room lift they carry, None without a lift; ``scheduled`` is ``low`` less a wish."""
    held, comfort, mold = raised_floor(low, high, margins, floors, n_steps)
    lifts = None
    if unlifted is not None:  # >= 0: each step is monotone in the margins
        lifts = held - raised_floor(low, high, unlifted, floors, n_steps)[0]
    by = raised_by(low, held, comfort, mold, margins if unlifted is None else unlifted)
    by = np.where((low > scheduled) & (by != RAISED_BY_MOLD_GUARD), RAISED_BY_WISH, by)
    return held, FloorRaise(scheduled, by, lifts, raised_floor(scheduled, high, margins, floors, n_steps)[0])


def comfort_bounds(
    config: OptimizationConfig, steps: list[tuple[float, datetime | None]], min_temp_margins: np.ndarray | None,
    min_temp_floors: np.ndarray | None, room_lifts: np.ndarray | None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, FloorRaise]:
    """The target, the floor, the ceiling and the floor's raise of one room per step; ``steps`` are (hour of day, instant)."""
    n_steps = len(steps)
    held = [(config.in_force_at(when), hour, when) for hour, when in steps]
    comfort_targets = np.array([own.get_comfort_temp(hour, when) for own, hour, when in held])
    low, temp_max_bounds = np.array([own.get_temp_bounds(hour, when) for own, hour, when in held]).T
    margins = None if min_temp_margins is None else padded_nonneg(min_temp_margins, n_steps)
    unlifted = None if room_lifts is None else padded_nonneg(  # the margins less the lift, clipped at 0
        (0.0 if margins is None else margins) - padded_nonneg(room_lifts, n_steps), n_steps)
    scheduled = np.array([own.scheduled_bounds(hour, when)[0] for own, hour, when in held])
    temp_min_bounds, floor_raise = solve_floor(low, temp_max_bounds, margins, unlifted, min_temp_floors, n_steps, scheduled)
    return comfort_targets, temp_min_bounds, temp_max_bounds, floor_raise


def stacked_raises(raises: Sequence[FloorRaise]) -> FloorRaise:
    """The zone groups' raises as one, a row per group; all have a lift or none has."""
    configured, by, lifts, unasked = zip(*raises)
    return FloorRaise(np.array(configured), np.array(by), None if lifts[0] is None else np.array(lifts), np.array(unasked))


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
