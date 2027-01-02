"""Monthly capacity (peak power) tariff awareness.

Swedish and increasingly Nordic DSOs bill a monthly *effekttariff*: typically
the mean of the three highest hourly consumption peaks in the month, priced per
kW. Nothing in the optimizer modelled this, so it would happily stack hot water
and space heating into the same cheap hour. A single new monthly peak can
easily cost more than the energy that stacking saved — the tariff is often
30-90 SEK/kW, against an energy saving measured in öre.

Three design points:

**The peak is whole-house.** Metering happens at the connection point, so the
heat pump's own draw is not the quantity being billed. A baseline load entity
is therefore part of the configuration; without one the model still works but
only sees the heat pump, and will under-estimate the peak.

**The penalty is soft, not a cap.** A hard constraint would fight the comfort
band and could make the problem infeasible on a cold morning. What is wanted is
a price signal: exceeding the running peak costs the tariff rate, so the
optimizer trades it off against energy cost the same way it trades everything
else.

**Only exceeding the *running* peak costs anything.** If the month already has
a 9 kW peak, an 8 kW hour is free — the bill is already set. That asymmetry is
the whole point, and modelling it as "keep power low" instead would give away
savings for nothing.
"""
from __future__ import annotations

import functools
import logging
import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

import numpy as np

from .batchmath import row_sums
from .const import HISTORY_LENGTH
from .dhw_schedule import DHWWindowError, Window, hour_in_windows, parse_windows
from .drift import stored_instant, utc_elapsed_seconds
from .grid_fee import GridFeeError, parse_month_range
from .payload import PeakTariff

_LOGGER = logging.getLogger(__name__)


@functools.lru_cache(maxsize=8)
def peak_tariff_months(spec: str) -> frozenset[int]:
    """The #13 month mask parsed from the option text; empty when unset or broken.

    Cached per text, so a malformed option warns once (#2226: it warned on
    each of the four ``_capacity_tariff`` reads of every cycle) and the
    text is parsed once rather than four times a cycle.
    """
    months: set[int] = set()
    try:
        for chunk in spec.replace(";", ",").split(","):
            if chunk.strip():
                months |= parse_month_range(chunk.strip())
    except GridFeeError as err:
        _LOGGER.warning("Invalid peak tariff months %r (%s); applying the "
                        "tariff in every month", spec.strip(), err)
        return frozenset()
    return frozenset(months)


@functools.lru_cache(maxsize=8)
def peak_tariff_hours(spec: str) -> tuple[Any, ...]:
    """The #13 peak-hour windows parsed from the option text, cached as above."""
    if not spec.strip():
        return ()
    try:
        return tuple(parse_windows(spec.strip()))
    except DHWWindowError as err:
        _LOGGER.warning("Invalid peak tariff hours %r (%s); treating every "
                        "hour as peak", spec.strip(), err)
        return ()


def _window_slot(when: datetime, window_minutes: int) -> datetime:
    """The start of the metering window containing ``when``.

    Anchored at local midnight and stepped by ``timedelta``, matching the
    optimizer's ``_window_offset_steps`` phase arithmetic — the DSO's grid
    runs from midnight, not from each wall-clock hour. The previous
    ``minute``-modulo snap could only move the minute field, so for windows
    longer than an hour the hour never advanced and a 90/120-minute tariff
    silently degenerated to hourly metering: less burst dilution, inflated
    recorded peaks and thresholds, and factor masks sampled one window off.
    For any window that divides the hour (15/30/60 — every common DSO
    config) this is bit-identical to the old snap, isoformat key included,
    so persisted ``window_key`` accumulators survive the upgrade untouched.
    """
    window = max(1, int(window_minutes))
    midnight = when.replace(hour=0, minute=0, second=0, microsecond=0)
    minutes = ((when.hour * 60 + when.minute) // window) * window
    slot = midnight + timedelta(minutes=minutes)
    if window <= 60:
        # ``timedelta`` arithmetic resets ``fold``, and the window key is the
        # slot's isoformat: without the flag, both real passes of the autumn
        # transition's repeated hour render the same key, one accumulator
        # swallows two metered hours, and a burst peak is diluted by their
        # average — under-recording exactly the threshold the live guard
        # protects. Sub-hour slots share ``when``'s wall hour, so the flag
        # transfers exactly (and is inert outside the ambiguous hour).
        # Windows longer than an hour stay wall-anchored at fold 0: the
        # repeated hour extends that window's real duration, which matches
        # wall-clock billing, while splitting on the flag would fabricate a
        # one-hour "window" no DSO meters.
        slot = slot.replace(fold=when.fold)
    return slot


@dataclass
class CapacityTariff:
    """Configuration of a monthly capacity tariff.

    The masks (#13) are how most real Swedish effekttariffs deviate from the
    flat model: many count only weekday daytime peaks, bill night peaks at a
    reduced rate, or apply only November–March. Every mask's default means
    "no mask": empty month set, empty hour windows and ``weekdays_only``
    False with ``offpeak_factor`` 1.0 reproduce the flat model bit for bit.
    """

    enabled: bool = False
    #: Currency per kW per month.
    price_per_kw: float = 0.0
    #: How many of the month's highest peaks are averaged for the bill.
    peaks_averaged: int = 3
    #: Metering window in minutes. Most Swedish DSOs meter hourly; some newer
    #: tariffs use 15 minutes, which is much harder to hide a defrost in.
    window_minutes: int = 60
    #: Months the tariff applies in at all; empty = every month. Outside
    #: them a window contributes *nothing* — not a discounted peak.
    months: frozenset[int] = frozenset()
    #: Peak hours; empty = all hours are peak. Outside them (or on a
    #: weekend, with ``weekdays_only``) the off-peak factor applies.
    peak_hours: tuple[Window, ...] = ()
    #: Weekends are off-peak when set.
    weekdays_only: bool = False
    #: What an off-peak window's kW counts at, 0..1. 1.0 = no distinction
    #: (the flat model); 0.5 = the common half-rate night peak; 0.0 =
    #: off-peak hours are free.
    offpeak_factor: float = 1.0
    #: The k billed peaks fall on k different days (#1512): a day
    #: contributes only its highest window, so one cold morning is one peak,
    #: not three. Both catalog DSOs bill this way ("de tre högsta topparna
    #: fördelat på tre olika dygn"). Inert at ``peaks_averaged`` 1, where the
    #: highest window is the highest day's.
    distinct_days: bool = True

    @property
    def marginal_price_per_kw(self) -> float:
        """Cost of raising the billed peak by 1 kW.

        Raising *one* peak by 1 kW raises the average of ``peaks_averaged``
        peaks by ``1/peaks_averaged`` kW, so the marginal cost is the tariff
        divided by the number averaged. Charging the full tariff would
        over-price the constraint by a factor of three on a typical tariff and
        make the optimizer far too timid.
        """
        if not self.enabled or self.peaks_averaged <= 0:
            return 0.0
        return self.price_per_kw / float(self.peaks_averaged)

    def sample_factor(self, when: datetime) -> float:
        """What a metered kW at ``when`` counts at towards the billed peak.

        1.0 in peak hours (or with no masks at all), the off-peak factor in
        off-peak hours, and 0.0 in months where the tariff does not apply.
        """
        if self.months and when.month not in self.months:
            return 0.0
        offpeak = False
        if self.weekdays_only and when.weekday() >= 5:
            offpeak = True
        elif self.peak_hours:
            hour = when.hour + when.minute / 60.0
            offpeak = not hour_in_windows(hour, list(self.peak_hours))
        if not offpeak:
            return 1.0
        return float(min(1.0, max(0.0, self.offpeak_factor)))

    def billing_summary(self) -> PeakTariff:
        """The three figures the peak term is priced with (#1460).

        What the sensor-gap advisor reads to price a missing house meter:
        a payload that publishes these lets the row use the user's own
        tariff instead of the documented default.
        """
        return {
            "price_per_kw": self.price_per_kw,
            "window_minutes": self.window_minutes,
            "peaks_averaged": self.peaks_averaged,
        }


def _dated_by(peaks: list[float], days: list[str], when: datetime) -> tuple[list[float], list[str]]:
    """The peaks of a month that comes back, dated up to ``when``: a later one was a wrong clock's."""
    kept = [(kw, day) for kw, day in zip(peaks, days) if day <= f"{when:%Y-%m-%d}"]
    return [kw for kw, _ in kept], [day for _, day in kept]


@dataclass
class PeakTracker:
    """The realised peaks so far this month.

    With the masks (#13) the peaks kept here are *billed-equivalent* kW:
    each closed window's average scaled by what its hour counts at. A window
    in a month the tariff skips is not recorded at all — recording a zero
    would poison ``threshold_kw``'s early-month "lowest peak seen" answer.
    With no masks configured the factor is always 1.0 and nothing changes.
    """

    month: str = ""
    #: Highest billed-equivalent window averages seen this month, descending.
    peaks: list[float] = field(default_factory=list)
    #: The local date of each entry in ``peaks``, index for index (#1512).
    #: ``""`` is a peak whose day is unknown -- a store written before the
    #: field -- and is never merged with another, which bills it exactly as
    #: the per-window tracker did until the month rolls over.
    peak_days: list[str] = field(default_factory=list)
    #: The month the last rollover closed, and its billed-equivalent peaks
    #: descending, its final window included (#2230). The settlement that
    #: books the closed month runs after the rollover that wiped ``peaks``,
    #: so the closed month's statement is kept -- and persisted, so a
    #: restart between the two does not lose it -- until the next rollover.
    closed_month: str = ""
    closed_peaks: list[float] = field(default_factory=list)
    closed_days: list[str] = field(default_factory=list)
    #: The measured whole-house readings behind ``peaks``, newest last, one
    #: per CYCLE and bounded at `const.HISTORY_LENGTH` like the pump's own
    #: window -- the payload's ``house_power_series`` (#1460). A live
    #: fingerprint, not persisted state: a restart carries none of it.
    #: The meter-event path (#7) samples at 10-second spacing, where a
    #: windowed power series would be a different quantity, so a sample is
    #: recorded only when the caller says its value was measured. Not
    #: persisted -- it is rebuilt from the cycles after a restart.
    house_samples: list[float] = field(default_factory=list)
    #: Accumulator for the window currently being metered.
    _window_key: str = ""
    _window_sum: float = 0.0
    _window_samples: int = 0
    #: What the open window's kW counts at, captured when it opens.
    _window_factor: float = 1.0
    #: Time-weighted accumulator (#7): kW·h and hours. Fed only when a
    #: caller supplies ``dt_hours`` — the live meter listener, which knows
    #: real spacing. The 30-minute tick path never does, and with both
    #: accumulators empty of weighted samples the unweighted average is used
    #: bit for bit, which is what keeps every pre-T2 install identical.
    _window_wsum: float = 0.0
    _window_weight: float = 0.0

    # -- accumulation -------------------------------------------------------

    def observe(
        self,
        when: datetime,
        house_power_kw: float,
        tariff: CapacityTariff,
        dt_hours: float | None = None,
        measured_house_kw: float | None = None,
    ) -> None:
        """Fold one power sample into the current metering window.

        With ``dt_hours`` the sample is weighted by the time it actually
        stood for; a window holding any weighted sample closes on the
        weighted average. Without it (every pre-T2 caller) the unweighted
        sample mean is used, unchanged.

        ``measured_house_kw`` is the whole-house meter's own reading, for the
        per-cycle caller only: the payload's ``house_power_series`` is the
        readings that were MEASURED, so a cycle the integration could only
        estimate from the plan contributes to the peak and not to the series.
        """
        if not np.isfinite(house_power_kw) or house_power_kw < 0:
            return
        if measured_house_kw is not None and np.isfinite(measured_house_kw):
            self.house_samples.append(float(measured_house_kw))
            del self.house_samples[:-HISTORY_LENGTH]
        month = when.strftime("%Y-%m")
        if month != self.month:
            # The window open at the change belongs to the month ending: it
            # closes into that month's peaks before the reset (#2230), and
            # those peaks are kept as the closed month's statement. The new
            # month starts with a clean slate; last month's peaks constrain
            # nothing in it.
            self._close_window(tariff)
            self._clear_window()
            held = ([], []) if month != self.closed_month else (self.closed_peaks, self.closed_days) if month < self.month else _dated_by(self.closed_peaks, self.closed_days, when)
            if self.month:
                self.closed_month, self.closed_peaks, self.closed_days = self.month, self.peaks, self.peak_days
            self.month, (self.peaks, self.peak_days) = month, held

        window = max(1, int(tariff.window_minutes))
        slot = _window_slot(when, window)
        key = f"{slot.isoformat()}|{window}"

        if key != self._window_key:
            self._close_window(tariff)
            self._clear_window()
            self._window_key = key
            # The whole window bills at one rate, so the factor is the
            # window's, not each sample's: a window straddling the 19:00
            # peak-hour boundary is billed by where it starts, exactly as
            # the DSO's meter attributes it.
            self._window_factor = tariff.sample_factor(slot)

        self._window_sum += float(house_power_kw)
        self._window_samples += 1
        if dt_hours is not None and np.isfinite(dt_hours) and dt_hours > 0:
            self._window_wsum += float(house_power_kw) * float(dt_hours)
            self._window_weight += float(dt_hours)

    def _clear_window(self) -> None:
        self._window_key, self._window_factor, self._window_samples = "", 1.0, 0
        self._window_sum = self._window_wsum = self._window_weight = 0.0

    def _window_mean(self) -> float | None:
        """The open window's running average, weighted where possible."""
        if self._window_weight > 0:
            return self._window_wsum / self._window_weight
        if self._window_samples > 0:
            return self._window_sum / self._window_samples
        return None

    def window_snapshot(
        self, when: datetime, tariff: CapacityTariff
    ) -> tuple[str, float | None, float, float]:
        """(window key, running mean or None, elapsed minutes, billing
        factor) at ``when``.

        The guard's projection input (#7). Read-only: a snapshot for a
        window other than the open one reports no accumulated mean, which
        the projection treats as "assume the current draw throughout". The
        factor is what this window's kW counts at under the #13 masks —
        the guard must compare billed-equivalent kW against the
        billed-equivalent threshold, or it would defend hours the tariff
        does not bill.
        """
        window = max(1, int(tariff.window_minutes))
        slot = _window_slot(when, window)
        key = f"{slot.isoformat()}|{window}"
        elapsed = utc_elapsed_seconds(when, slot) / 60.0
        mean = self._window_mean() if key == self._window_key else None
        return key, mean, elapsed, tariff.sample_factor(slot)

    def _close_window(self, tariff: CapacityTariff) -> None:
        average = self._window_mean()
        if average is None:
            return
        if self._window_factor <= 0.0:
            # The tariff does not bill this window at all (masked month, or
            # off-peak hours that are free). Contributing nothing is the
            # point; contributing zero would be a discount.
            return
        days = self.peak_days[: len(self.peaks)]
        ranked = list(zip(self.peaks, days + [""] * (len(self.peaks) - len(days))))
        # The window key opens with the slot's local date, and a slot never
        # crosses midnight: ``_window_slot`` anchors every window there.
        ranked.append((average * self._window_factor, self._window_key[:10]))
        if tariff.distinct_days:
            ranked = _one_per_day(ranked)
        ranked.sort(key=lambda entry: entry[0], reverse=True)
        # Keep a little more than the billed count so that a later correction
        # (a retracted sample) does not lose the runner-up.
        del ranked[max(tariff.peaks_averaged * 2, 6):]
        self._keep_ranked(ranked)

    def _keep_ranked(self, ranked: list[tuple[float, str]]) -> None:
        """Store a ranked (kW, day) record as the parallel peak lists."""
        self.peaks = [kw for kw, _ in ranked]
        self.peak_days = [day for _, day in ranked]

    # -- reporting ----------------------------------------------------------

    def billed_peak_kw(self, tariff: CapacityTariff) -> float:
        """The peak level the bill is currently based on, in kW."""
        return _billed_peak_kw(self.peaks, tariff)

    def close_ended(self, tariff: CapacityTariff, when: datetime) -> None:
        """Close the open window if it ended by ``when``, so that a settlement
        bills it whether or not a later reading has come."""
        opened = stored_instant(self._window_key.partition("|")[0], when.tzinfo)
        slot = _window_slot(when, tariff.window_minutes)
        if opened is not None and utc_elapsed_seconds(slot, opened) > 0:
            self._close_window(tariff)
            self._clear_window()

    def billing_statements(self, tariff: CapacityTariff) -> list[tuple[str, float]]:
        """(month, billed peak kW) for the closed month, if any, then this one.

        What a settlement books (#2230): the closed month's final figure,
        last window included, and the open month's running one.
        """
        statements = [(self.month, self.billed_peak_kw(tariff))]
        if self.closed_month:
            statements.insert(
                0, (self.closed_month, _billed_peak_kw(self.closed_peaks, tariff))
            )
        return statements

    def threshold_kw(self, tariff: CapacityTariff, when: datetime | None = None) -> float:
        """Above what level a new hour would raise the bill, in kW.

        Once the month has ``peaks_averaged`` peaks recorded, this is the
        lowest of them: anything under it displaces nothing and is free.
        Under ``distinct_days`` (#1512) it is the k-th highest DAY. With
        ``when`` passed it is raised to that day's billed peak (#4663);
        cross-midnight planners omit ``when`` and pass :meth:`today_peak`.

        With fewer peaks than ``peaks_averaged`` it is the lowest peak seen;
        with none it returns ``+inf`` rather than zero (treating every kW as
        a new peak dwarfs energy cost ~9x on a 6 kW day). That ``+inf`` is a
        solver sentinel, never a figure to publish: ``entity._finite`` maps
        non-finite to ``None`` and ``_power_headroom`` treats it as 0 free kW.
        """
        if not self.peaks:
            return float("inf")
        n = max(1, tariff.peaks_averaged)
        base = float(self.peaks[min(n, len(self.peaks)) - 1])
        today = self.today_peak(tariff, when) if when is not None else None
        return max(base, today[1]) if today is not None else base

    def today_peak(self, tariff: CapacityTariff, when: datetime) -> tuple[int, float] | None:
        """``(when.toordinal(), kw)`` under ``distinct_days``, 0 kW on a day with no billed peak yet (#4663)."""
        if not tariff.distinct_days:
            return None
        day_key = when.date().isoformat()
        best = max((kw for kw, d in zip(self.peaks, self.peak_days) if d == day_key), default=0.0)
        return when.toordinal(), float(best)

    def as_dict(self) -> dict[str, Any]:
        return {
            "month": self.month,
            "peaks": [round(p, 3) for p in self.peaks],
            "peak_days": list(self.peak_days),
            "closed_month": self.closed_month,
            "closed_peaks": [round(p, 3) for p in self.closed_peaks],
            "closed_days": list(self.closed_days),
            "window_key": self._window_key,
            "window_sum": self._window_sum,
            "window_samples": self._window_samples,
            "window_factor": self._window_factor,
            "window_wsum": self._window_wsum,
            "window_weight": self._window_weight,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "PeakTracker":
        tracker = cls()
        if not isinstance(data, dict):
            return tracker
        tracker.month = str(data.get("month", ""))
        tracker._keep_ranked(_stored_peaks(data.get("peaks"), data.get("peak_days")))
        tracker.closed_month = str(data.get("closed_month", ""))
        closed = _stored_peaks(data.get("closed_peaks"), data.get("closed_days"))
        tracker.closed_peaks, tracker.closed_days = [kw for kw, _ in closed], [day for _, day in closed]
        tracker._window_key = str(data.get("window_key", ""))
        try:
            tracker._window_sum = float(data.get("window_sum", 0.0))
            tracker._window_samples = int(data.get("window_samples", 0))
        except (TypeError, ValueError, OverflowError):
            tracker._window_sum = 0.0
            tracker._window_samples = 0
        if not math.isfinite(tracker._window_sum):
            # An inf window sum closes into an inf recorded peak; reset to
            # the absent-data default.
            tracker._window_sum = 0.0
        try:
            # Absent from pre-v4 payloads; 1.0 is the unmasked behaviour.
            tracker._window_factor = float(data.get("window_factor", 1.0))
        except (TypeError, ValueError, OverflowError):
            tracker._window_factor = 1.0
        if not math.isfinite(tracker._window_factor):
            tracker._window_factor = 1.0
        try:
            # A restart mid-window must not close that window on the
            # unweighted mean — that would readmit exactly the phantom
            # chatty-meter peak the weighted fold exists to prevent.
            tracker._window_wsum = float(data.get("window_wsum", 0.0))
            tracker._window_weight = float(data.get("window_weight", 0.0))
        except (TypeError, ValueError, OverflowError):
            tracker._window_wsum = 0.0
            tracker._window_weight = 0.0
        if not (
            math.isfinite(tracker._window_wsum)
            and math.isfinite(tracker._window_weight)
        ):
            # Either accumulator non-finite makes the weighted mean it
            # feeds non-finite; both reset together, as the except above
            # already does for unparseable values.
            tracker._window_wsum = 0.0
            tracker._window_weight = 0.0
        if (
            min(
                tracker._window_sum,
                tracker._window_samples,
                tracker._window_wsum,
                tracker._window_weight,
            )
            < 0
            or not 0.0 <= tracker._window_factor <= 1.0
        ):
            # observe() folds only non-negative samples and positive spans,
            # and sample_factor is in [0, 1]: a window outside that domain
            # closes into a negative or inflated peak, so it restarts empty
            # (D1-s5-02). The next sample reopens it at the tariff's factor.
            _LOGGER.warning(
                "Persisted capacity-tariff window is outside what the tracker "
                "writes; restarting that window empty"
            )
            tracker._clear_window()
        return tracker


def _one_per_day(ranked: list[tuple[float, str]]) -> list[tuple[float, str]]:
    """Each dated day's highest entry, plus every undated one (#1512)."""
    best: dict[str, tuple[float, str]] = {}
    undated: list[tuple[float, str]] = []
    for kw, day in ranked:
        if not day:
            undated.append((kw, day))
        elif day not in best or kw > best[day][0]:
            best[day] = (kw, day)
    return undated + list(best.values())


def _billed_peak_kw(peaks: list[float], tariff: CapacityTariff) -> float:
    """The mean of the top ``peaks_averaged`` of descending ``peaks``, in kW."""
    if not peaks:
        return 0.0
    top = peaks[: max(1, tariff.peaks_averaged)]
    return float(sum(top) / len(top))


def _stored_peaks(peaks: Any, days: Any) -> list[tuple[float, str]]:
    """A persisted peak list and its day labels, descending, finite and
    non-negative only.

    R5-D1-05 (#1296): a non-finite peak survives ``float()`` and poisons the
    billed-peak average and ``threshold_kw`` (an inf peak disarms the
    capacity term), so it is dropped per entry with its label; the finite
    ones are real evidence and stay. A store written before ``peak_days``
    (#1512), or one whose labels are not a list of strings, loads every
    unlabelled peak as undated: billed as the per-window tracker did.
    """
    if not isinstance(peaks, list):
        return []
    labels = days if isinstance(days, list) else []
    ranked: list[tuple[float, str]] = []
    for index, p in enumerate(peaks):
        if not isinstance(p, (int, float)):
            continue
        try:
            value = float(p)
        except OverflowError:  # a huge JSON int
            continue
        # observe() never folds a negative sample and a window counts at a
        # factor in [0, 1], so no recorded peak is negative (D1-s5-02).
        if not math.isfinite(value) or value < 0.0:
            continue
        day = labels[index] if index < len(labels) else ""
        ranked.append((value, day if isinstance(day, str) else ""))
    ranked.sort(key=lambda entry: entry[0], reverse=True)
    return ranked


def _window_partition(
    window_minutes: int, dt_hours: float, offset_steps: int
) -> tuple[int, int]:
    """The metering-window partition of a step grid: (steps per window, head steps).

    The clocks' property, never a row's, so the scalar ``metering_windows`` and
    its batch twin ``_window_means_batch`` cannot partition a plan differently.
    ``head_steps`` is how many steps the leading partial window holds.
    """
    per_window = max(1, int(round(window_minutes / max(dt_hours * 60.0, 1e-6))))
    return per_window, int(offset_steps) % per_window


def metering_windows(
    house_power_kw: np.ndarray,
    window_minutes: int,
    dt_hours: float,
    offset_steps: int = 0,
) -> np.ndarray:
    """Box-average a per-step series into the tariff's metering windows.

    A 15-minute burst inside an hourly-metered tariff only raises the hourly
    average by a quarter of its excess, so penalising the instantaneous step
    would give away real savings to avoid a peak that is never billed.

    ``offset_steps`` is how many steps remain until the DSO's next window
    boundary. The plan rarely starts on one — a solve at 12:15 folded windows
    [12:15, 13:15) while the meter bills [12:00, 13:00) — and on the shifted
    grid a burst that really sits inside one billed window is split across
    two, halving its priced excess. The leading partial window is averaged
    over the steps it has; its already-elapsed consumption is unknowable here
    and is what the peak tracker's threshold accounts for.
    """
    house = np.asarray(house_power_kw, dtype=float)
    if house.size == 0:
        return house
    per_window, head_steps = _window_partition(window_minutes, dt_hours, offset_steps)
    if per_window <= 1:
        return house

    head = house[:head_steps]
    rest = house[head_steps:]

    pieces: list[np.ndarray] = []
    if head.size:
        pieces.append(np.array([head.mean()]))
    full = rest.size // per_window
    if full:
        pieces.append(rest[: full * per_window].reshape(full, per_window).mean(axis=1))
    tail = rest[full * per_window :]
    if tail.size:
        pieces.append(np.array([tail.mean()]))
    if not pieces:
        return np.array([house.mean()])
    return np.concatenate(pieces)


def mask_active(tariff: CapacityTariff) -> bool:
    """Whether any #13 mask can change what a window counts at."""
    return bool(tariff.months) or (
        (bool(tariff.peak_hours) or tariff.weekdays_only)
        and tariff.offpeak_factor < 1.0
    )


def _window_starts(
    start_time: datetime, window: int, n_windows: int
) -> list[datetime]:
    """Each metering window's real local start, from the slot of ``start_time``.

    The one walk ``window_factors`` (billing factors) and ``plan_window_days``
    (distinct-day labels) both date windows by, so a window's factor and its
    day are read at the same real instant (#1512).
    """
    slot0 = _window_slot(start_time, window)
    # Walk the windows in UTC and convert back — ``drift.utc_step_starts``'
    # rule, and for its reason (#243, #777). ``timedelta`` on an aware datetime
    # is wall-clock arithmetic: across the autumn fold it emits the repeated
    # hour once and across the spring gap the hour that never happens, so every
    # window after a transition was labelled an hour away from the instant the
    # step grid puts it at and ``PeakTracker.observe`` keys it at — the
    # disagreement the docstring above says cannot occur. ``slot0`` carries
    # ``_window_slot``'s ``fold``, which is what picks the real pass to start
    # from, and ``astimezone`` honours it.
    #
    # WHY ``window_factors`` SAYS "divides the hour" — the condition is DIVISIBILITY,
    # not size. A DST transition shifts the wall-clock offset by 60 minutes, so
    # a window length that divides 60 falls on the same ``_window_slot`` wall
    # grid on both sides of the shift and the walk reconciles the two ends
    # exactly. A length that does not divide 60 lands off that grid afterwards,
    # and 45 and 7 minutes are under the hour and still off it, so "above an
    # hour" names a subset and not the rule. What the walk cannot repair there
    # is that the two sides are different PARTITIONS of a transition day: the
    # power array this labels is bucketed by STEP INDEX (``metering_windows``),
    # so bucket i holds ``window`` minutes of REAL time, while ``_window_slot``
    # deliberately keeps a window longer than an hour wall-anchored, which lets
    # the autumn fold's repeated hour stretch one metered window to three real
    # hours. No per-window label reconciles two partitions.
    #
    # So for an off-grid length this walk REDISTRIBUTES the disagreement rather
    # than leaving a residual, and not only downwards. Both ends are driven at
    # both transitions by ``dev/audit/rounds/round3/D2/window_size_sweep.py``, which
    # prints a pre/post pair per day and size: summed over the two transition
    # days, 90 minutes is one window WORSE after this change than before it (its
    # spring arm alone accounts for two of sixteen), and 120 is unchanged. The
    # #791 review measured the same both-ways shape past that sweep's set — one
    # worse at 180, one better at 240. Labelling bucket i by its real start is
    # what every divides-the-hour length needs and is still the half that
    # matches the power the bucket holds; off the grid it is a trade, and the
    # sweep is where its price is read rather than argued. No shipped install
    # reaches it: the four catalog rows set 15 and the options selector offers
    # 15 and 60, which is also the pair ``tests/dst_checks.py`` drives across
    # both transitions.
    tz = slot0.tzinfo
    base = slot0 if tz is None else slot0.astimezone(timezone.utc)
    starts = [base + timedelta(minutes=window * i) for i in range(int(n_windows))]
    return [s if tz is None else s.astimezone(tz) for s in starts]


def window_factors(
    tariff: CapacityTariff,
    start_time: datetime | None,
    n_windows: int,
) -> np.ndarray | None:
    """Billing factor per metering window over the horizon, or None.

    None when no mask is configured — the fast path, and the proof of
    inertness: ``peak_cost`` with ``None`` runs the exact pre-#13 arithmetic.
    Windows are keyed by the aligned start instant the horizon's *real* clock
    reaches, matching how ``PeakTracker.observe`` attributes a live window, so
    for every ``window_minutes`` that DIVIDES the hour the plan's cost term and
    the realised tracker cannot disagree about which hour a window bills under.
    Sharing ``sample_factor`` is not what buys that — until #777 this walked the
    wall clock instead, and on the two DST days a year it disagreed from the
    transition onwards. The walk below is the load-bearing part, and the
    divides-the-hour qualifier on it is not decoration; see there.
    """
    if start_time is None or n_windows <= 0 or not mask_active(tariff):
        return None
    window = max(1, int(tariff.window_minutes))
    return np.asarray(
        [tariff.sample_factor(s) for s in _window_starts(start_time, window, n_windows)],
        dtype=float,
    )


def plan_window_days(
    n_windows: int, window_minutes: int, start_time: datetime
) -> np.ndarray:
    """The local day of each metering window of a plan, as ordinals (#1512).

    Walked exactly as ``window_factors`` walks the windows -- from the slot
    ``start_time`` falls in, in UTC, converted back -- so a window is dated by
    the real start the meter dates it by, across both DST transitions.
    """
    return np.asarray(
        [s.toordinal() for s in _window_starts(start_time, int(window_minutes), n_windows)],
        dtype=np.int64,
    )


def _day_peaks(
    excess: np.ndarray,
    window_days: np.ndarray | None,
    window_minutes: int,
    top_sum_of: Callable[[np.ndarray, int], float],
) -> np.ndarray:
    """Each plan day's excess: one value per day, in plan order (#1512).

    Under a distinct-days tariff a day contributes one peak, so k high
    windows on one morning are one billed excess, not k. Windows are
    chronological, so each day is one contiguous run of labels. A plan with
    no labels (no clock) is taken to start at local midnight on the metering
    grid: the anchor ``metering_windows``' ``offset_steps=0`` already
    assumes. Windows past the labels join the last labelled day's run.
    A day's peak is its top-1 under the charge's own top-k rule, so the exact
    charge takes the hard max and the solver's surrogate the plateau-aware
    one, and the two rules cannot be paired wrongly.
    """
    if window_days is None:
        window_days = np.arange(excess.size) * int(window_minutes) // (24 * 60)
    edges = np.flatnonzero(np.diff(np.asarray(window_days)[: excess.size])) + 1
    return np.asarray(
        [top_sum_of(run, 1) for run in np.split(excess, edges)], dtype=float
    )


# Soft top-k temperature as a fraction of the largest excess. Small enough
# that separated peaks still match the billed sum; large enough that tied
# windows all carry gradient (#232).
_PEAK_SMOOTH_TAU = 0.05
# Wider than L-BFGS-B's 2-point abs_step (1e-4 kW) so a plateau still
# looks tied under a one-window probe; tighter than a 0.1 kW separated
# peak so those stay on the exact hard sum.
_PEAK_TIE_BAND = 1e-3
# The softplus width (kW of billed window mean) at which the solver's
# descent prices the capacity threshold (``threshold_excess``), the
# design's width; 0.0005 backtracks on the hinge again under some BLAS
# kernels (R11-HOTFIX-SOLVE-COST).
DESCENT_HINGE_KW = 0.002


def _logistic_weights(
    x: np.ndarray, mid: float | np.ndarray, scale: float | np.ndarray
) -> np.ndarray:
    """Soft top-k weight of each value at threshold ``mid`` (#4692).

    Shared by the scalar bisection and its batch twin: scalar passes floats,
    batch passes per-row columns, so elementwise ops agree to the bit. One
    array holds every step of ``1 / (1 + exp(-clip(z)))``: a bisection calls
    this some twenty times a charge.
    """
    w: np.ndarray = x - mid
    w /= scale
    np.maximum(w, -60.0, out=w)
    np.minimum(w, 60.0, out=w)
    np.negative(w, out=w)
    np.exp(w, out=w)
    w += 1.0
    np.divide(1.0, w, out=w)
    return w


def _rows_with_positive(matrix: np.ndarray) -> np.ndarray:
    """Indices of rows holding any value above zero (#4692)."""
    return np.flatnonzero(np.any(matrix > 0, axis=1))


def _tie_blend(gap: Any, largest: Callable[..., Any] = max, smallest: Callable[..., Any] = min) -> Any:
    """C^1 smoothstep weight in [0, 1] across ``[_PEAK_TIE_BAND / 2, _PEAK_TIE_BAND]`` (#4659).

    0.0 at or above ``_PEAK_TIE_BAND`` (exact top-k untouched), 1.0 at or below
    half the band (pure smooth top-k, keeping a 1e-4 kW downward FD probe on a
    bound-pinned tie inside the smooth arm). A row of gaps passes numpy's
    ``maximum`` and ``minimum``; one gap keeps the builtins, since the solver's
    scalar objective calls this once per day.
    """
    half = 0.5 * _PEAK_TIE_BAND
    t = smallest(largest((_PEAK_TIE_BAND - gap) / half, 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def _smooth_topk_sum(values: np.ndarray, k: int, tau: float) -> float:
    """Differentiable approximation to ``sum(sort(values)[-k:])``.

    A hard top-k has zero gradient on every tied window beyond the kth, which
    leaves gradient-based solvers blind on the peak plateau that capacity
    tariffs create. Here a logistic threshold is chosen so the soft weights
    sum to *k*; when many windows tie, each gets weight ``k/n`` and the
    approximate sum stays ``k × tie_level``.
    """
    x = np.asarray(values, dtype=float)
    if x.size == 0 or k <= 0:
        return 0.0
    k = max(1, min(int(k), x.size))
    if not np.any(x > 0):
        return 0.0
    peak = float(np.max(x))
    scale = max(tau * peak, 1e-9)
    # Pad bracket by 40*scale so the tie root peak + scale*ln((n-k)/k) stays inside (#925).
    pad = 40.0 * scale
    lo, hi = float(np.min(x)) - 1.0 - pad, peak + 1.0 + pad
    mid = 0.5 * (lo + hi)
    for _ in range(64):
        w = _logistic_weights(x, mid, scale)
        count = float(np.sum(w))
        if abs(count - k) < 1e-6:
            break
        if count > k:
            lo = mid
        else:
            hi = mid
        mid = 0.5 * (lo + hi)
    w = _logistic_weights(x, mid, scale)
    return float(np.sum(w * x))


def _checked_bracket(
    first: np.ndarray, k: int, scale: np.ndarray, lo: float, hi: float,
    surplus: Callable[[np.ndarray], np.ndarray],
) -> tuple[np.ndarray, np.ndarray]:
    """Two levels per row between which its bisection has to read the weight sum.

    The sum falls as the level rises, so where an end reads clear of the
    bisection's stop, every midpoint past it takes the same side unread. The
    rows of a gradient have their roots beside the first row's, which a grid
    finds roughly; an end that does not read clear is no end (infinite). At
    ``k`` equal to the row's width the bisection stops within a few rounds.
    """
    if k == first.shape[1]:
        return np.full(scale.size, -np.inf), np.full(scale.size, np.inf)
    root, step = float(lo), float(hi - lo) / 64.0
    for _ in range(3):
        levels = root + step * np.arange(65.0)
        sums = row_sums(_logistic_weights(first, levels[:, None], scale[0])) - k
        cell = min(max(int(np.count_nonzero(sums > 0)) - 1, 0), 63)
        root, step = float(levels[cell]), step / 64.0
    root += 64.0 * step * float(sums[cell]) / max(float(sums[cell] - sums[cell + 1]), 1e-12)
    below, above = root - 2e-4 * scale, root + 2e-4 * scale
    return (np.where(surplus(below) > 2e-6, below, -np.inf),
            np.where(surplus(above) < -2e-6, above, np.inf))


def _smooth_topk_sum_batch(values: np.ndarray, k: int, tau: float) -> np.ndarray:
    """Differentiable approximation to ``sum(sort(row)[-k:])``, per row of a [B, m] matrix.

    A hard top-k has zero gradient on every tied window beyond the kth, which
    leaves gradient-based solvers blind on the peak plateau that capacity
    tariffs create. Here a logistic threshold is chosen so the soft weights
    sum to *k*; when many windows tie, each gets weight ``k/n`` and the
    approximate sum stays ``k × tie_level``.

    The bisection is elementwise across the rows -- ``mid``, ``lo`` and
    ``hi`` are per-row vectors, ``z``/``w`` per-row matrices -- and both
    float reductions (``count`` and the final weighted sum) go through
    ``row_sums``, numpy's own scalar summation order, so a row is the
    scalar bisection (``_smooth_topk_sum``) on that row's values to the bit.
    A row whose root is found early is frozen (``np.where`` keeps its
    ``mid``), which is where the scalar ``break`` leaves it. Rows with
    nothing positive return 0.0, as the scalar guard does. A row equal to the
    first takes its answer: a gradient's probe moves one window of one day,
    so on every other day its row is the plan's own.
    """
    n_rows, m = values.shape
    out = np.zeros(n_rows)
    if m == 0 or k <= 0:
        return out
    k = max(1, min(int(k), m))
    positive = _rows_with_positive(values)
    if positive.size == 0:
        return out
    x = values[positive]
    own = np.any(x != x[0], axis=1)
    own[0] = True
    x = x[own]
    peak = np.max(x, axis=1)
    scale = np.maximum(tau * peak, 1e-9)
    pad = 40.0 * scale  # the scalar's bracket
    lo = np.min(x, axis=1) - 1.0 - pad
    hi = peak + 1.0 + pad
    mid = 0.5 * (lo + hi)

    def surplus(level: np.ndarray) -> np.ndarray:
        """Each row's weight sum at its ``level``, less ``k``."""
        return row_sums(_logistic_weights(x, level[:, None], scale[:, None])) - k

    below, above = _checked_bracket(x[:1], k, scale, lo[0], hi[0], surplus)
    done = np.zeros(x.shape[0], dtype=bool)
    for _ in range(64):
        if (mid <= below).all():
            lo = mid
        elif (mid >= above).all():
            hi = mid
        else:
            count = surplus(mid)
            done = done | (np.abs(count) < 1e-6)
            if done.all():
                break
            lo = np.where(done | ~(count > 0), lo, mid)
            hi = np.where(done | (count > 0), hi, mid)
        mid = np.where(done, mid, 0.5 * (lo + hi))
    w = _logistic_weights(x, mid[:, None], scale[:, None])
    sums = row_sums(w * x)
    out[positive] = sums[0]
    out[positive[own]] = sums
    return out


@dataclass(frozen=True, eq=False)
class PeakBilling:
    """How a plan's capacity charge is billed: one record for the whole family.

    The month's threshold and marginal price, the metering clock (window,
    step, the plan's offset into its first window), the billing factors of
    the #13 masks, each window's day and the distinct-days rule (#1512), and
    k. The exact charge, the solver's smooth surrogate and its batch twin all
    take this one value, so a caller building it once cannot price the
    published figure and the solved plan against two different tariffs.
    """

    threshold_kw: float
    price_per_kw: float
    window_minutes: int
    dt_hours: float
    peaks_averaged: int = 3
    offset_steps: int = 0
    window_factors: np.ndarray | None = None
    window_days: np.ndarray | None = None
    distinct_days: bool = True
    today_peak: tuple[int, float] | None = None


def _window_thresholds(bill: PeakBilling, n_windows: int) -> float | np.ndarray:
    """Per-window threshold: ``max(threshold_kw, today_kw)`` on today under ``distinct_days`` (#4663)."""
    if not bill.distinct_days or bill.today_peak is None or bill.window_days is None:
        return bill.threshold_kw
    day_ord, day_kw = bill.today_peak
    days = np.asarray(bill.window_days)
    # A window past the last recorded day belongs to that day.
    today = days[np.minimum(np.arange(n_windows), days.size - 1)] == day_ord
    return np.where(today, np.maximum(day_kw, bill.threshold_kw), bill.threshold_kw)


def billed_windows(
    windows: np.ndarray, window_factors: np.ndarray | None
) -> np.ndarray:
    """Window means at their billed-equivalent factor (#13).

    The factors align with the last axis, so a 1-D plan and a [B, n] batch
    share it; a window past the factors bills at 1, and no factors (or none
    at all) leaves the means unscaled. A masked-out window (factor 0) can
    never exceed any threshold, which is "contributes nothing" exactly. The
    optimizer's published ``peak_kw`` and both peak charges read this one
    answer, so they cannot disagree about a window past the factors.
    """
    if window_factors is None or not window_factors.size:
        return windows
    n = windows.shape[-1]
    factors = window_factors[:n]
    if factors.size < n:
        factors = np.concatenate([factors, np.ones(n - factors.size)])
    billed: np.ndarray = windows * factors
    return billed


def threshold_excess(
    windows: np.ndarray, threshold_kw: float | np.ndarray, hinge_kw: float | None = None
) -> np.ndarray:
    """Each window's excess over the threshold: the hard hinge, or its softplus.

    ``hinge_kw`` None is the billed ``max(0, w - threshold)``. A width
    prices ``hinge_kw * log(1 + exp((w - threshold) / hinge_kw))`` instead.
    That is above the hard hinge by at most ``hinge_kw * ln 2``, at the
    threshold, and differentiable there: a descent whose optimum sits on the
    threshold otherwise backtracks onto the hinge's one-sided slope
    (R11-HOTFIX-SOLVE-COST). Elementwise, so a [B, W] batch and each row's
    scalar call agree to the bit.
    """
    over = windows - threshold_kw
    if hinge_kw is None:
        return np.maximum(0.0, over)
    soft: np.ndarray = hinge_kw * np.logaddexp(0.0, over / hinge_kw)
    return soft


def _bills_nothing(bill: PeakBilling) -> bool:
    """A disabled tariff: no price, or no finite threshold."""
    return bool(bill.price_per_kw <= 0 or not np.isfinite(bill.threshold_kw))


def _billed_excess(
    windows: np.ndarray, bill: PeakBilling, hinge_kw: float | None
) -> np.ndarray:
    """Window means to excess: billed-equivalent kW (#13), over each window's threshold.

    Each window's average counts at its hour's factor, against a threshold the
    tracker keeps in the same terms. One plan or a [B, W] batch.
    """
    windows = billed_windows(windows, bill.window_factors)
    return threshold_excess(windows, _window_thresholds(bill, windows.shape[-1]), hinge_kw)


def _peak_excess(
    total_power_kw: np.ndarray,
    baseline_load_kw: np.ndarray,
    bill: PeakBilling,
    hinge_kw: float | None = None,
) -> np.ndarray | None:
    """The per-window excess above the threshold both peak charges share.

    One helper so the exact and the smooth charge cannot drift on the
    scaffolding: same guards, same window means, same order of operations.
    The guard and the billing of the window means are shared with the batch
    twin (``_bills_nothing``, ``_billed_excess``). ``None`` is the shared
    "nothing is chargeable" answer (disabled tariff, empty plan, no window
    above the threshold).
    """
    if _bills_nothing(bill):
        return None
    house = np.asarray(total_power_kw, dtype=float) + np.asarray(
        baseline_load_kw, dtype=float
    )
    if house.size == 0:
        return None
    windows = metering_windows(house, bill.window_minutes, bill.dt_hours, bill.offset_steps)
    excess = _billed_excess(windows, bill, hinge_kw)
    if not np.any(excess > 0):
        return None
    return excess


def _exact_topk_sum(excess: np.ndarray, k: int) -> float:
    """The billed top-k: sum of the k largest window excesses."""
    return float(np.sum(np.sort(excess)[-k:]))


def _plateau_aware_topk_sum_batch(x: np.ndarray, k: int) -> np.ndarray:
    """Each row's top-k sum: exact outside ``_PEAK_TIE_BAND``, smooth inside half of it, C^1 blended between (#4659).

    The solver's rule (#232): a hard top-k has no finite-difference gradient
    at a bound-pinned plateau -- the probe points downward and the top-k just
    swaps in another tied window -- so once the (k+1)-th window approaches the
    peak within ``_PEAK_TIE_BAND`` the smooth sum is blended in continuously.
    ``k`` is already clamped to ``1..m``. Rows with NaN keep the exact sum (NaN).
    """
    s = np.sort(x, axis=1)
    peak = s[:, -1]
    exact = peak if k == 1 else row_sums(s[:, -k:])
    if x.shape[1] <= k:
        return exact
    gap = peak - s[:, -k - 1]
    out = exact.copy()
    weight = _tie_blend(gap, np.maximum, np.minimum)
    need = np.flatnonzero(weight)
    if need.size:
        w = weight[need]
        smooth = _smooth_topk_sum_batch(x[need], k, _PEAK_SMOOTH_TAU)
        out[need] = (1.0 - w) * exact[need] + w * smooth
    return out


def _plateau_aware_topk_sum(excess: np.ndarray, k: int) -> float:
    """The solver's top-k on one plan, by ``_plateau_aware_topk_sum_batch``'s rule.

    Scalar arithmetic throughout, the bisection included: the solver's
    scalar objective calls this once per day, and a one-row batch costs
    several times the scalar's ufunc overhead there.
    """
    s = np.sort(excess)
    peak = float(s[-1])
    exact = peak if k == 1 else float(np.sum(s[-k:]))
    if s.size <= k:
        return exact
    w: float = _tie_blend(peak - float(s[-k - 1]))
    if w:
        return (1.0 - w) * exact + w * _smooth_topk_sum(excess, k, _PEAK_SMOOTH_TAU)
    return exact


_DESCENT_MAX_TAU = 0.03


def _descent_topk_sum(excess: np.ndarray, k: int) -> float:
    """The top-k a descent prices: closed-form LogSumExp for k = 1, smooth top-k above."""
    x = np.asarray(excess, dtype=float)
    return float(_descent_topk_sum_batch(x.reshape(1, -1), 1)[0]) if k == 1 else _smooth_topk_sum(x, k, _PEAK_SMOOTH_TAU)


def _descent_topk_sum_batch(x: np.ndarray, k: int) -> np.ndarray:
    """:func:`_descent_topk_sum` for each row: C^inf convex LogSumExp for k = 1, else smooth top-k."""
    if k != 1:
        return _smooth_topk_sum_batch(x, k, _PEAK_SMOOTH_TAU)
    n_rows, m = x.shape
    out = np.zeros(n_rows)
    if m == 0 or (pos := _rows_with_positive(x)).size == 0:
        return out
    px = x[pos]
    if m == 1:
        out[pos] = px[:, 0]
        return out
    peak = np.max(px, axis=1)
    scale = np.maximum(_DESCENT_MAX_TAU * peak, 1e-9)
    out[pos] = peak + scale * np.log(row_sums(np.exp(np.clip((px - peak[:, None]) / scale[:, None], -60.0, 0.0))))
    return out


def _peak_charge(
    total_power_kw: np.ndarray,
    baseline_load_kw: np.ndarray,
    bill: PeakBilling,
    top_sum_of: Callable[[np.ndarray, int], float],
    hinge_kw: float | None = None,
) -> float:
    """One scaffolding for both peak charges, parameterised by the top-k rule.

    The exact charge (``peak_cost``) and the solver's smooth surrogate
    (``peak_cost_smooth``) differ ONLY in how they sum the top-k excesses;
    everything else -- the guards, the window means, the billed-equivalent
    factors, the k clamp, the final multiply -- is shared here once, in one
    order of operations, so the two scalars stay bit-for-bit comparable on
    every input. The batch twin replicates this scaffolding columnwise
    (#948; batched at R9 F2.5) and does not go through this.
    """
    excess = _peak_excess(total_power_kw, baseline_load_kw, bill, hinge_kw)
    if excess is None:
        return 0.0
    if bill.distinct_days:
        excess = _day_peaks(excess, bill.window_days, bill.window_minutes, top_sum_of)
    k = max(1, min(int(bill.peaks_averaged), excess.size))
    return float(bill.price_per_kw * top_sum_of(excess, k))


def peak_cost(
    total_power_kw: np.ndarray,
    baseline_load_kw: np.ndarray,
    bill: PeakBilling,
) -> float:
    """What this plan would add to the monthly capacity charge.

    The bill is ``full_price × mean(top-k window peaks)``. Rearranged, that is
    ``(full_price / k) × sum(top-k)`` — and ``full_price / k`` is exactly
    ``marginal_price_per_kw``. So the cost of a plan is the marginal price
    times the sum of its top-k excesses above what the month already commits
    to, which is what this computes: the EXACT hard top-k sum, on every
    input (#1210). This is the figure published as ``projected_peak_cost``;
    the solver's objective uses the smooth surrogate ``peak_cost_smooth``
    instead, for the gradient reason its docstring states.

    Two things fall out of that algebra:

    * **Several high hours all count.** Charging only the single largest
      excess, as this previously did, under-states a plan with several high
      hours — precisely the plan a capacity tariff exists to discourage.
    * **The solver can see it.** ``max`` has zero gradient everywhere except at
      one window, so a gradient-based optimizer got a signal at 1 step in 96
      and the term was effectively inert; the measured result was that enabling
      the tariff *raised* the peak. Summing the top k gives every one of those
      k windows a gradient; when more than k windows tie, the smooth surrogate
      spreads that signal across all of them (#232).

    It is still an upper bound on the true marginal bill, not an exact figure:
    each of the plan's top-k windows is charged as if it displaced a billed
    peak, but only windows that end the *month* in the top k actually do.
    Early in a month that is usually true; late in a high-peak month it
    over-charges and the plan is more peak-shy than strictly necessary —
    the conservative side of the error.

    Under ``distinct_days`` (#1512) a plan day contributes one excess, its
    highest window's, before the top-k: k high windows on one morning are
    billed once, as the DSO bills them, not k times. ``window_days`` dates
    each window (``plan_window_days``); without it a plan is taken to start
    at local midnight. When ``today_peak`` is supplied (#4663), that day's
    windows are priced against ``max(threshold_kw, today_kw)`` while later
    days stay at the month's k-th day peak.

    Only the excess above the threshold is charged: if the month already has a
    9 kW peak recorded, an 8 kW hour changes nothing and costs nothing.
    """
    # The exact hard sum on every input: this function is the billed figure,
    # and the smooth surrogate that replaced it on wide plateaus under-charged
    # by up to 3.45% there (round 5 D2-01, #1210) -- its logistic weights sum
    # to k, so every unit of weight that leaks onto a window below the tie
    # level bills that unit at the lower level. The surrogate, and the reason
    # the solver still needs it, live in peak_cost_smooth.
    return _peak_charge(total_power_kw, baseline_load_kw, bill, _exact_topk_sum)


def peak_cost_smooth(
    total_power_kw: np.ndarray,
    baseline_load_kw: np.ndarray,
    bill: PeakBilling,
    hinge_kw: float | None = None,
) -> float:
    """The solver's capacity term: exact off plateaus, smooth on them.

    Same arithmetic as ``peak_cost`` (whose docstring carries the bill
    algebra) on every input with at most ``k`` windows at the peak. Only when
    MORE than ``k`` windows tie at the peak does this take the smooth top-k
    sum, because a gradient-based solver is otherwise blind on exactly that
    plateau (#232): the tied windows sit at the clip ceiling, so the
    finite-difference probe at each pinned step points DOWNWARD, a hard
    top-k just swaps in another tied window, and the term reads flat in
    every direction the solver can move — measured, enabling the tariff
    with the hard sum RAISED the peak it exists to lower.

    The price of that gradient is a bounded under-charge on the plateau arm:
    the logistic weights still sum to ``k``, so weight landing on windows
    below the tie level bills there, and the value is below the exact
    ``full_price/k × sum(top-k)`` by up to 3.45% of it on wide mixed
    plateaus (round 5, D2-01/#1210; pure plateaus, every window at the tie,
    are exact). That is why this is the SOLVER's term only: the descent
    signal is the product, the value is a bounded-surrogate means to it,
    and every billed or published figure goes through ``peak_cost``, which
    is exact everywhere.

    ``hinge_kw`` softens the threshold hinge (``threshold_excess``) and takes
    the top-k smooth throughout (:func:`_descent_topk_sum`); only a descent
    passes one, never the objective a plan is scored by.
    """
    top_sum_of = _plateau_aware_topk_sum if hinge_kw is None else _descent_topk_sum
    return _peak_charge(total_power_kw, baseline_load_kw, bill, top_sum_of, hinge_kw)


def _block_means_batch(block: np.ndarray) -> np.ndarray:
    """``np.mean`` of each row of a [B, m] block, numpy's own sum order.

    A row's mean is ``row_sums``' replication of that row's scalar
    ``np.sum`` followed by the same single division ``np.mean`` applies, so
    the two agree to the bit (validated beside the scalar twins at the
    widths either side of the pairwise block edges, R9 F2.5). A one-column
    block is its own mean: ``np.mean`` of one element never performs an
    addition, and ``row_sums``' signed-zero normalisation must not either.
    """
    m = block.shape[1]
    if m == 1:
        return block[:, 0]
    return row_sums(block) / float(m)


def _window_means_batch(
    houses: np.ndarray,
    window_minutes: int,
    dt_hours: float,
    offset_steps: int,
) -> np.ndarray:
    """``metering_windows`` for every row of a [B, n] matrix of plans.

    The window partition is a property of the clocks, not of the row, so
    every row shares it: the same head/tail partial windows, the same
    per-window element count. Each window's mean is ``_block_means_batch``
    on that window's columns -- bit for bit the per-row ``metering_windows``
    the scalar ``peak_cost_smooth`` runs, which is what the twin owes it
    (R9 F2.5, RC-rca1). The ``per_window <= 1`` fast path returns the per
    step series unwindowed, exactly as the scalar does.
    """
    n = houses.shape[1]
    if n == 0:
        return houses
    per_window, head_steps = _window_partition(window_minutes, dt_hours, offset_steps)
    if per_window <= 1:
        return houses
    pieces: list[np.ndarray] = []
    if head_steps:
        pieces.append(
            _block_means_batch(houses[:, :head_steps])[:, None]
        )
    rest = houses[:, head_steps:]
    full = rest.shape[1] // per_window
    if full:
        blocks = rest[:, : full * per_window].reshape(-1, per_window)
        pieces.append(
            _block_means_batch(blocks).reshape(-1, full)
        )
    tail = rest[:, full * per_window:]
    if tail.shape[1]:
        pieces.append(_block_means_batch(tail)[:, None])
    return np.concatenate(pieces, axis=1)


def _day_peaks_batch(
    excess: np.ndarray,
    window_days: np.ndarray | None,
    window_minutes: int,
    top_sum_of: Callable[[np.ndarray, int], np.ndarray],
) -> np.ndarray:
    """``_day_peaks`` for a [B, W] batch.

    A day's run is the same contiguous slice of windows for every row, so
    each day is one pass of ``top_sum_of``, the charge's own rule, at k = 1.
    """
    size = excess.shape[1]
    if window_days is None:
        days = np.arange(size) * int(window_minutes) // (24 * 60)
    else:
        days = np.asarray(window_days)[:size]
    edges = np.flatnonzero(np.diff(days)) + 1
    bounds = [0, *(edges.tolist()), size]
    out = np.empty((excess.shape[0], len(bounds) - 1))
    for d, (s, e) in enumerate(zip(bounds, bounds[1:])):
        out[:, d] = top_sum_of(excess[:, s:e], 1)
    return out


def peak_cost_batch(
    total_power_kw: np.ndarray,
    baseline_load_kw: np.ndarray,
    bill: PeakBilling,
    hinge_kw: float | None = None,
) -> np.ndarray:
    """``peak_cost_smooth`` for a [B, n] batch of plans, one entry per row (#948).

    The solver's batched objective used to CALL the scalar capacity term once
    per batch row; #985 replaced the re-entry with a per-row loop running the
    scalar body verbatim -- which met the recomputation count it was accepted
    on and left the work: 62 % of a winter capacity-tariff solve at the
    round-9 RCA's baseline, 74 % re-measured at R9 F2.5's merge base, because
    the metering windows, the day peaks and the smooth top-k bisection were
    re-entered as Python per row (RC-rca1). This twin now runs each stage as
    one pass over the batch: the elementwise stages as elementwise ufuncs,
    and every float reduction -- the window means, the top-k slice sum, the
    bisection's weight counts -- through ``batchmath.row_sums``, which is
    numpy's own scalar summation order reproduced as column arithmetic. A
    row is therefore ``peak_cost_smooth`` on that row's plan to the bit on
    every numpy backend, by construction rather than by measurement on one
    (``fixer.md`` step 15: batch only what is elementwise end to end, and
    replicate the order of anything that is not). The unit row-parity grid
    in tests/features.py (#948 and R9-F2.5 sections: offsets, window
    lengths, billing factors, plateaus, the k+1 tie and a NaN window, C-
    and Fortran-order batches, widths 8 to 192) holds the twin against the
    scalar it mirrors, because the twin no longer calls it. The twin's
    scalar is the SOLVER's smooth surrogate (the gradient pathway,
    #232/#1210); the billed figure ``peak_cost`` is exact everywhere and
    has no batch twin, because nothing batches it.
    """
    matrix = np.asarray(total_power_kw, dtype=float)
    n_rows = matrix.shape[0]
    if _bills_nothing(bill):
        return np.zeros(n_rows)
    baseline = np.asarray(baseline_load_kw, dtype=float)
    houses = matrix + baseline
    windows = _window_means_batch(
        houses, bill.window_minutes, bill.dt_hours, bill.offset_steps
    )
    excess = _billed_excess(windows, bill, hinge_kw)
    out = np.zeros(n_rows)
    above = _rows_with_positive(excess)
    if above.size == 0:
        return out
    chargeable = excess[above]
    top_sum_of = _plateau_aware_topk_sum_batch if hinge_kw is None else _descent_topk_sum_batch
    if bill.distinct_days:
        chargeable = _day_peaks_batch(
            chargeable, bill.window_days, bill.window_minutes, top_sum_of
        )
    k = max(1, min(int(bill.peaks_averaged), chargeable.shape[1]))
    out[above] = bill.price_per_kw * top_sum_of(chargeable, k)
    return out


def realised_peak(
    total_power_kw: np.ndarray,
    baseline_load_kw: np.ndarray,
    window_minutes: int,
    dt_hours: float,
    offset_steps: int = 0,
) -> float:
    """The peak a plan would actually be billed on, in kW.

    The highest metering-window average over the horizon — the quantity the
    DSO meters — not the per-step maximum, which would overstate the peak by
    however much of a burst the window average dilutes.
    """
    house = np.asarray(total_power_kw, dtype=float) + np.asarray(
        baseline_load_kw, dtype=float
    )
    if house.size == 0:
        return 0.0
    return float(np.max(metering_windows(house, window_minutes, dt_hours, offset_steps)))
