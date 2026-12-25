"""How fast the tank climbs near its disinfection temperature, and what its sensor can show.

A pump slows down as the tank nears the pump's own top temperature, so the
last degrees of an anti-legionella cycle take longer than the full charge
rate says. This module learns the rate over :data:`TOP_BAND_K` below the
target from the tank's own readings, answers it cautiously before anything is
learned, and finds the step the readings move in. The guard
(``legionella.py``) feeds and stores it; the planner reads the rate as
``ThermalParameters.dhw_top_climb_c_per_h``. No Home Assistant import.
"""
from __future__ import annotations

import math
from datetime import datetime

import numpy as np

from .drift import utc_elapsed_seconds

#: How far under the target the slow last stretch reaches, K.
TOP_BAND_K = 10.0
#: With nothing learned: this share of the full rate, and never faster than
#: the ceiling (6 minutes a degree).
UNLEARNED_SHARE = 0.5
UNLEARNED_MAX_C_PER_H = 10.0
#: A rate is taken over at least this rise, so a sensor of whole degrees
#: misstates it by a third at most, and over no longer than this time.
SEGMENT_RISE_K = 3.0
SEGMENT_MAX_H = 2.0
#: Weight of a new rate against the learned one.
LEARN_WEIGHT = 0.3
#: Distinct readings that must agree on a step before it is believed.
STEP_READINGS = 3


def climb_rate(full_c_per_h: float, learned_c_per_h: float | None) -> float:
    """The climb rate to plan near the top, never above the full rate."""
    if learned_c_per_h is None:
        return min(full_c_per_h * UNLEARNED_SHARE, UNLEARNED_MAX_C_PER_H)
    return min(full_c_per_h, learned_c_per_h)


def reach_step_at_top(
    ramp: np.ndarray, target: float, dt: float, learned: float | None,
    reach_step: int, off: np.ndarray | None,
) -> int:
    """``reach_step`` with the climb near the target at the slower top rate.

    ``ramp`` is the flat-out tank trajectory. Unchanged when the top rate is
    not under the full rate; the horizon's length when the climb does not fit.
    """
    n_steps = len(ramp) - 1
    if reach_step >= n_steps:
        return reach_step
    lo = target - TOP_BAND_K
    full = float(np.max(np.diff(ramp[: reach_step + 2]))) / dt
    rate = climb_rate(full, learned)
    if full <= 0.0 or rate >= full:
        return reach_step
    first = 0 if ramp[0] >= lo else int(np.argmax(ramp[1:] >= lo)) + 1
    temp = max(float(ramp[0]), lo)
    for i in range(first, n_steps):
        if off is None or not off[i]:
            temp += rate * dt
        if temp >= target - 1e-6:
            return max(reach_step, i)
    return n_steps


class TopClimb:
    """The learned climb rate near the top, °C per hour, or None."""

    def __init__(self) -> None:
        self.rate: float | None = None
        #: Where the running stretch began: its reading and its time.
        self._start: tuple[float, datetime] | None = None

    def restore(self, rate: float | None) -> None:
        """Take a stored rate; None keeps what is held."""
        if rate is not None:
            self.rate = float(rate)

    def observe(self, tank_c: float, target_c: float, now: datetime, charging: bool) -> bool:
        """Take one reading; True when it moved the learned rate."""
        if not charging or tank_c < target_c - TOP_BAND_K:
            self._start = None
            return False
        start = self._start
        if start is None or tank_c < start[0]:
            self._start = (tank_c, now)
            return False
        hours = utc_elapsed_seconds(now, start[1]) / 3600.0
        rise = tank_c - start[0]
        if hours <= 0.0 or hours > SEGMENT_MAX_H:
            self._start = (tank_c, now)
            return False
        if rise < SEGMENT_RISE_K:
            return False
        self._start = (tank_c, now)
        rate = rise / hours
        self.rate = rate if self.rate is None else self.rate + LEARN_WEIGHT * (rate - self.rate)
        return True


class SensorStep:
    """Whether the tank sensor shows whole degrees only."""

    def __init__(self) -> None:
        self._seen: set[float] = set()
        self._decimals = False

    def observe(self, tank_c: float) -> None:
        """Take one reading."""
        if math.isclose(tank_c, round(tank_c), abs_tol=1e-6):
            if len(self._seen) < STEP_READINGS:
                self._seen.add(round(tank_c))
        else:
            self._decimals = True

    @property
    def step_c(self) -> float:
        """1.0 once enough readings were all whole degrees, else 0.0."""
        return 1.0 if len(self._seen) >= STEP_READINGS and not self._decimals else 0.0
