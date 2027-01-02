"""One running disinfection cycle, and what a close without credit amounts to.

:class:`RunningCycle` holds what is known of the cycle being followed and
changes only itself; :class:`SensorStep` finds the step the tank's readings
move in. :func:`judge` reads values and returns a :class:`Verdict`
that the guard carries out.
"""
from __future__ import annotations

import math
from datetime import datetime
from typing import Any, NamedTuple

from .drift import not_ahead, utc_elapsed_seconds

#: A held cycle that climbs slower than a degree in this time is stalled and
#: over, minutes: at a slower pace the twelve hours of a cycle would add less
#: than twelve degrees. A sensor that moves in steps must show one step more,
#: which a reading wavering between two of them never does, and gets the time
#: that step takes at the same pace.
STALL_MINUTES = 60
CLIMB_K = 1.0
#: Distinct readings that must agree on a sensor's step before it is believed.
STEP_READINGS = 3


class SensorStep:
    """The step the tank sensor's readings move in: whole or half degrees, or finer (0.0)."""

    def __init__(self) -> None:
        self._seen: set[float] = set()
        #: The coarsest step every reading so far fits.
        self.coarsest_c = 1.0

    def observe(self, tank_c: float) -> None:
        """Take one reading."""
        while self.coarsest_c and not math.isclose(
                tank_c / self.coarsest_c, round(tank_c / self.coarsest_c), abs_tol=1e-6):
            self.coarsest_c = 0.5 if self.coarsest_c == 1.0 else 0.0
        if self.coarsest_c:  # so at most the whole and half degrees of a tank
            self._seen.add(tank_c)

    @property
    def step_c(self) -> float:
        """The step once enough distinct readings agree on it, else 0.0."""
        return self.coarsest_c if len(self._seen) >= STEP_READINGS else 0.0


class RunningCycle:
    """A boost followed from its start: its peak and the programme switch."""

    def __init__(self, started: datetime | None, now: datetime | None = None, programme_on: bool = False,
                 programme_off: bool = False, shown: bool = False) -> None:
        self.started = started
        #: Where the boost's upper bound counts from, once it has been counted.
        self.bound_from: datetime | None = None
        #: The plan has shown the tank reaching the temperature and holding it:
        #: only such a cycle is held, any other ends as the plan moves on.
        self.shown = shown
        self.peak: float | None = None
        #: The lowest reading since the tank last climbed, and when it did.
        self._low = 0.0
        self.climbed_at = now
        #: When the tank was last read, and the step its sensor moves in.
        self.read_at: datetime | None = None
        self._step_c = 0.0
        #: The configured programme switch read ON, and then OFF by itself.
        self.programme_was_on = programme_on
        self.programme_went_off = programme_off

    def bound(self, now: datetime, started: datetime) -> datetime:
        """Where the boost's upper bound counts from: ``started``, or now where the clock was set back past it.
        Its own stamp, since ``started`` also orders the credit and the interrupts."""
        since = self.bound_from or started
        if not_ahead(since, now) is not since:
            self.bound_from = since = now
        return since

    def note_peak(self, tank_c: float | None, now: datetime, step_c: float = 0.0) -> None:
        """Keep the highest reading and when the tank last climbed.

        A climb counts from the lowest reading, so a tank coming back from a
        draw climbs. After a silence as long as the stall, the count starts over.
        """
        if tank_c is None:
            return
        tank_c, self._step_c = float(tank_c), step_c
        if self._silent(now) or round(tank_c - self._low, 6) >= CLIMB_K + step_c:
            self._low, self.climbed_at = tank_c, now
        self._low = min(self._low, tank_c)
        self.read_at = now
        self.peak = tank_c if self.peak is None else max(self.peak, tank_c)

    def _silent(self, now: datetime) -> bool:
        """No reading within the last ``STALL_MINUTES``."""
        return self.read_at is None or utc_elapsed_seconds(now, self.read_at) > STALL_MINUTES * 60.0

    def note_programme(self, observed: bool | None) -> None:
        """The programme switch as read this cycle."""
        self.programme_was_on = self.programme_was_on or observed is True
        self.programme_went_off = self.programme_went_off or (self.programme_was_on and observed is False)

    def stalled(self, now: datetime) -> bool:
        """No climb for the time one takes at a degree in ``STALL_MINUTES``: the cycle is over, read or not."""
        allowed_s = STALL_MINUTES * 60.0 * (CLIMB_K + self._step_c)
        return self.climbed_at is not None and utc_elapsed_seconds(now, self.climbed_at) >= allowed_s

    def given_up(self, now: datetime) -> bool:
        """A held cycle is over once stalled: more hours add nothing to the tank."""
        return self.shown and self.stalled(now)

    def cause(self, why: str | None, over: bool, now: datetime) -> str | None:
        """What ended an uncredited boost: the notice's text is chosen by it; None when no reading tells."""
        if why is not None:
            return "hand" if why == "hand" else "moved"
        if self.programme_went_off:
            return "programme_off"
        if not self.shown:
            return "unshown"
        if not over:
            return "moved"
        if self._silent(now):
            return None
        if not self.stalled(now):
            return "bound"
        return "stopped"


class Verdict(NamedTuple):
    """What an uncredited close records and says."""

    #: An attempt is stamped now.
    stamp: bool = False
    #: The tank stopped climbing: the next attempt waits the ordinary interval.
    stalled: bool = False
    #: The tank's peak; ``set_peak`` records it as the attempt's.
    peak: float | None = None
    set_peak: bool = False
    #: A person ended the cycle.
    refused: bool = False
    #: The held minutes are dropped.
    drop_hold: bool = False
    #: ``unverified``, or the cause of an unreachable notice.
    notice: str | None = None
    #: A warning's message and arguments.
    log: tuple[Any, ...] = ()


def _limit_cause(
    outlet_limit_c: float | None, store_max_c: float | None, threshold_c: float, cause: str | None,
) -> tuple[str, float] | None:
    """Which configured ceiling prevents reaching ``threshold_c``, if any (lower limit wins)."""
    caps = [
        (limit_c, name)
        for limit_c, name in ((outlet_limit_c, "max_outlet"), (store_max_c, "store_max"))
        if cause != "programme_off" and limit_c is not None and limit_c < threshold_c
    ]
    return (min(caps)[1], min(caps)[0]) if caps else None


def judge(
    *, peak: float | None, target: float, why: str | None, cause: str | None,
    unhonoured: bool, probe: bool, pending: bool, attempt_peak: float | None,
    margin_k: float, limits_c: tuple[float | None, float | None] = (None, None),
) -> Verdict:
    """An uncredited boost: an attempt at most, never a completion.

    ``margin_k`` is the credit margin in force (hold margin with free
    disinfection, instant margin without). ``limits_c`` is
    ``legionella._cycle_limits_c``: ``heat_pump_max_outlet_temp`` when set and a
    combi store's ``buffer_max_temperature``; either below the credit threshold
    makes a completion impossible, so the attempt waits the ordinary interval
    and names the lower of the two limits. ``pending`` is an attempt still
    inside its retry, whose peak is ``attempt_peak``.
    """
    threshold = target - margin_k
    short = peak is not None and peak < threshold
    if why == "cut_off":
        # No attempt: the cycle stays due and starts again after the cut-off.
        notice = "moved" if short and probe and not unhonoured else None
        return Verdict(peak=peak, notice=notice)
    if why == "hand":
        return Verdict(stamp=True, peak=peak, set_peak=True, refused=True)
    if pending:
        # Reopened inside its retry (the cycle step flaps between steps 0
        # and 1): the same attempt, or a re-stamp per solve never expires.
        if peak is None:
            return Verdict()
        return Verdict(peak=max(peak, attempt_peak or peak), set_peak=True)
    if not probe:
        # No way to verify, ever: an ATTEMPT, never a completion. It spaces
        # ``hours_since`` exactly as a completion would.
        return Verdict(stamp=True, set_peak=True, drop_hold=True, notice="unverified", log=(
            "DHW anti-legionella cycle commanded but cannot be verified: "
            "no tank temperature sensor is configured, so nothing confirms "
            "the tank reached %.0f °C", target))
    if peak is None:
        # A silent probe: nothing claimed, the retry still spaced.
        return Verdict(stamp=True, set_peak=True, log=(
            "DHW anti-legionella cycle ran with no usable tank reading; "
            "it cannot be confirmed and will be retried within a day",))
    made = Verdict(stamp=True, peak=float(peak), set_peak=True)
    if not short:
        # At temperature but never credited (under free disinfection, a
        # hold too short): retried, and no unreachable notice.
        return made._replace(log=(
            "DHW anti-legionella cycle reached %.1f °C but the completion "
            "could not be confirmed; it will be retried within a day", peak))
    if unhonoured:
        return made._replace(log=(
            "DHW anti-legionella cycle reached only %.1f °C with its "
            "disinfection switch not on; retried within a day", peak))
    capped = _limit_cause(*limits_c, threshold, cause)
    if capped is not None:
        limit_notice, limit_c = capped
        setting = {"store_max": "buffer_max_temperature", "max_outlet": "heat_pump_max_outlet_temp"}[limit_notice]
        return made._replace(notice=limit_notice, stalled=True, log=(
            "DHW anti-legionella cycle reached only %.1f °C against a "
            "%.0f °C target with %s set to %g °C; "
            "the next try waits a whole interval", peak, target, setting, limit_c))
    return made._replace(notice=cause, stalled=cause == "stopped", log=(
        "DHW anti-legionella cycle reached only %.1f °C against a "
        "%.0f °C target; the completion was not confirmed", peak, target))
