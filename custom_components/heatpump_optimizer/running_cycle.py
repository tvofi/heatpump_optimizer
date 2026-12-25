"""One running disinfection cycle, and what a close without credit amounts to.

:class:`RunningCycle` holds what is known of the cycle being followed and
changes only itself. :func:`judge` reads values and returns a :class:`Verdict`
that the guard carries out.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, NamedTuple

from .drift import utc_elapsed_seconds

#: A held cycle whose tank has made no new peak this long is stalled, minutes;
#: a peak is new when it is this much above the last.
STALL_MINUTES = 60
STALL_RISE_K = 0.1
#: A drop below the last high, or a climb out of it, this large is a draw and
#: its recovery, kelvin: above the flicker of a sensor that shows whole degrees.
STALL_DRAW_K = 1.5


class RunningCycle:
    """A boost followed from its start: its peak and the programme switch."""

    def __init__(self, started: datetime | None, now: datetime | None = None, programme_on: bool = False,
                 programme_off: bool = False) -> None:
        self.started = started
        self.peak: float | None = None
        #: The newest new peak, and when it was made.
        self._mark: float | None = None
        self.peak_at = now
        #: The lowest reading since the last high, that high and its time, and
        #: the seconds since the peak the tank spent climbing back.
        self._low = self._high = 0.0
        self._high_at = now
        self._climbed_s = 0.0
        #: When the tank was last read.
        self.read_at: datetime | None = None
        #: The configured programme switch read ON, and then OFF by itself.
        self.programme_was_on = programme_on
        self.programme_went_off = programme_off

    def note_peak(self, tank_c: float | None, now: datetime) -> None:
        """Keep the highest reading and when it last climbed.

        A climb out of a draw is no stall, though it stays below the old peak:
        its time is not counted. Nor is a silence as long as the stall itself.
        """
        if tank_c is None:
            return
        tank_c = float(tank_c)
        if self.read_at is not None and utc_elapsed_seconds(now, self.read_at) > STALL_MINUTES * 60.0:
            self.peak_at, self._climbed_s = now, 0.0
        self.read_at = now
        self.peak = tank_c if self.peak is None else max(self.peak, tank_c)
        if self._mark is None or tank_c >= self._mark + STALL_RISE_K - 1e-9:
            self._mark = self._low = self._high = tank_c
            self.peak_at = self._high_at = now
            self._climbed_s = 0.0
        elif tank_c < self._low or tank_c <= self._high - STALL_DRAW_K + 1e-9:
            self._low = self._high = tank_c
            self._high_at = now
        elif tank_c >= max(self._low + STALL_DRAW_K, self._high + STALL_RISE_K) - 1e-9:
            self._climbed_s += utc_elapsed_seconds(now, self._high_at or now)
            self._high, self._high_at = tank_c, now

    def note_programme(self, observed: bool | None) -> None:
        """The programme switch as read this cycle."""
        self.programme_was_on = self.programme_was_on or observed is True
        self.programme_went_off = self.programme_went_off or (self.programme_was_on and observed is False)

    def flat(self, now: datetime) -> bool:
        """No new peak for ``STALL_MINUTES``, a climb back towards it left out."""
        return (self.peak_at is not None
                and utc_elapsed_seconds(now, self.peak_at) - self._climbed_s >= STALL_MINUTES * 60.0)

    def stalled(self) -> bool:
        """The readings show the stall; a silent probe says nothing of the store."""
        return self.read_at is not None and self.flat(self.read_at)

    def given_up(self, unvalved: bool) -> bool:
        """With the slab unvalved on the store a stalled cycle is over: more hours only heat the floor."""
        return unvalved and self.stalled()

    def cause(self, why: str | None, over: bool, now: datetime, unvalved: bool) -> str | None:
        """What ended an uncredited boost: the notice's text is chosen by it; None when no reading tells."""
        if why is not None:
            return "hand" if why == "hand" else "moved"
        if self.programme_went_off:
            return "programme_off"
        if not over:
            return "moved"
        if not self.stalled():
            silent = self.read_at is None or utc_elapsed_seconds(now, self.read_at) > STALL_MINUTES * 60.0
            return None if silent else "bound"
        return "slab" if unvalved else "stopped"


class Verdict(NamedTuple):
    """What an uncredited close records and says."""

    #: An attempt is stamped now.
    stamp: bool = False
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


def judge(
    *, peak: float | None, target: float, why: str | None, cause: str | None,
    unhonoured: bool, probe: bool, pending: bool, attempt_peak: float | None,
) -> Verdict:
    """An uncredited boost: an attempt at most, never a completion.

    ``pending`` is an attempt still inside its retry, whose peak is
    ``attempt_peak``.
    """
    short = peak is not None and peak < target - 1.0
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
    return made._replace(notice=cause, log=(
        "DHW anti-legionella cycle reached only %.1f °C against a "
        "%.0f °C target; the completion was not confirmed", peak, target))
