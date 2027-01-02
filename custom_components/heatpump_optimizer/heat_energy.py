"""The heat a delivered-heat counter measured, and which duty it served (#2261).

A ``total_increasing`` kWh counter of the heat the pump delivered answers
what a point reading cannot: the heat over a span, compressor cycling
included. This module owns that span (:class:`HeatEnergyMeter`), the time the
pump spent in each duty (:class:`ModeDwell`), and the one rule that splits an
interval between space heating and hot water (:func:`attribution`) with its
three consumers. Pure, with no Home Assistant import: the coordinator reads
the entities and calls in, and holds one meter per coordinator in a weak map
(:func:`meter_of`, ``boost.py``'s pattern), so its class grows no attribute.

**The span closes on elapsed time** between read instants, never on a cycle
count, at the first read past :func:`close_after_h`, and one past the
learners' own sample bound is refused, so an accepted span always lands
inside the bounds the interval learners check. Both counters are read in the
same cycle, so their deltas share instants; a counter not read at both ends
leaves its delta out. A span is accepted on a figure independent of its own
quantised delta (:func:`resolution_refusal`), never on the delta itself: a
selection on the quantised value biases the mean (a 0.6 kW load on an
integer-kWh counter read 2.0).

**The mode is the selector, not the duty.** A single-duty mode (``heat`` or
``DHW``) read live is observed; a combination mode, an unrecognised one and a
last-good fallback (whose ``last_changed`` is the stale state's own) are not,
and an interval touching one splits by the plan, which is the whole-unit rule
the tree had before the dwell (#2753). A point reading is never time-split:
it says what the pump delivered at one instant, not over the interval.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, NamedTuple
from weakref import WeakKeyDictionary

from .const import HEAT_LOSS_BASES, WATER_SPECIFIC_HEAT
from .drift import utc_elapsed_seconds
from .pump_mode import MODE_DHW, MODE_HEAT

_LOGGER = logging.getLogger(__name__)

SPACE = "space"
DHW = "dhw"
#: A duty that makes no heat (the actual-duty role's ``idle`` or ``defrost``):
#: observed, and weighted by neither share.
NO_HEAT = "no_heat"
#: The stretch of an unseen excursion (:meth:`ModeDwell.observe`): unobserved
#: like ``None``, but known to have left the duty read at both its ends.
UNSEEN = "unseen"
#: ``Attribution.by``
SEEN, TANK, ASKED, MISSED = "seen", "tank", "asked", "missed"
#: A duty reading that saw no whole interval for this long cannot see: the plan's word is all there is.
MISSED_MAX_H = 3.0

#: Refresh drift tolerated in the close: Home Assistant schedules a refresh
#: after the previous one ends, so the cadence is the interval plus the
#: solve time, and an event-driven refresh lands at any time (3 min).
SPAN_CLOSE_ALLOWANCE_H = 0.05
#: The largest counter step a span may carry against the heat it should
#: show. At 1.0 a span must expect at least one step: an integer-kWh counter
#: is refused at 0.6 kW over the one-hour span a 30 min cadence closes, and
#: read at 1.5 kW. The quantisation stays in the sample as noise of at most
#: one step, unbiased because the span is fixed in time.
HEAT_RESOLUTION_EPS = 1.0
#: Headroom over the thermal nameplate before a delta reads as a rollover.
HEAT_COUNTER_SLACK = 1.5

SPAN_REFUSED_RESET = "counter_reset"
SPAN_REFUSED_ROLLOVER = "counter_rollover"
SPAN_REFUSED_RESOLUTION = "counter_resolution"
SPAN_REFUSED_LONG = "span_too_long"
#: An interval's tank rise past which a space-only, unobserved interval was a
#: charge the plan did not ask for (#3760, D12-s3-03). Over a tank probe's
#: quantisation and stratification wobble (a few tenths), under one charging
#: cycle's rise (a 6 kW pump into 200 L lifts it about 6 K in 15 minutes).
UNPLANNED_CHARGE_RISE_K = 1.0
#: Minimum tank rise (K) above probe quantisation and stratification wobble
#: before an energy-scaled threshold triggers on large combi stores (#4647).
UNPLANNED_CHARGE_MIN_RISE_K = 0.3
#: Energy equivalent of ``UNPLANNED_CHARGE_RISE_K`` on the 200 L reference tank (kWh).
UNPLANNED_CHARGE_ENERGY_KWH = UNPLANNED_CHARGE_RISE_K * 200.0 * WATER_SPECIFIC_HEAT


def _after(newer: datetime, older: datetime) -> bool:
    return utc_elapsed_seconds(newer, older) > 0.0


def _hours(newer: datetime, older: datetime) -> float:
    return utc_elapsed_seconds(newer, older) / 3600.0


def _set_back(previous: datetime | None, at: datetime) -> bool:
    """Whether ``at`` reads before ``previous``: the clock was set back between them."""
    return previous is not None and _after(previous, at)


@dataclass
class CounterDelta:
    """One counter over the open span: where it opened, its latest read, its step.

    ``quantum`` is the smallest positive step seen between two consecutive
    reads, kept across spans: it is the counter's resolution, not a span's.
    """

    start: float | None = None
    start_at: datetime | None = None
    last: float | None = None
    last_at: datetime | None = None
    quantum: float | None = None
    #: The instant of the last positive step (the first read before any).
    stepped_at: datetime | None = None
    #: This cycle's step from the read before it, kWh; ``None`` unread, first or backwards.
    step: float | None = None
    #: The last cycle's instant, read or not.
    seen_at: datetime | None = None

    def observe(self, kwh: float | None, at: datetime) -> None:
        """Fold one read; ``None`` (unread this cycle) leaves the counter as it was.

        A cycle before the last one (the clock was set back) drops the open
        span, which would mix two clocks; the next read opens one.
        """
        seen, self.seen_at = self.seen_at, at
        if _set_back(seen, at):
            self.start = self.start_at = self.stepped_at = None
        self.step = None if kwh is None or self.last is None or kwh < self.last else kwh - self.last
        if kwh is None:
            return
        if self.last is not None and kwh > self.last:
            step = kwh - self.last
            self.quantum = step if self.quantum is None else min(self.quantum, step)
        if self.last is None or self.stepped_at is None or kwh != self.last:
            self.stepped_at = at
        self.last, self.last_at = kwh, at
        if self.start is None:
            self.rebase()

    def delta_over(self, start_at: datetime | None, end_at: datetime) -> float | None:
        """The delta between exactly these read instants, else ``None`` (unaligned)."""
        aligned = self.start_at == start_at and self.last_at == end_at
        if not aligned or self.start is None or self.last is None:
            return None
        return self.last - self.start

    def rebase(self) -> None:
        """Open the next span on the latest read."""
        self.start, self.start_at = self.last, self.last_at


class SpanEnergy(NamedTuple):
    """A closed span: its read instants, its length and both counters' deltas."""

    start: datetime
    end: datetime
    hours: float
    heat_kwh: float
    #: ``None`` with no electric counter, or one not read at both instants.
    elec_kwh: float | None
    #: The heat counter's resolution (:attr:`CounterDelta.quantum`).
    quantum: float | None
    #: The heat the dwell put on hot water, cycle by cycle: each read's step
    #: split by that cycle's own dwell. ``None`` once a step fell in a cycle
    #: the dwell did not observe, or for a span built without the dwell.
    dhw_kwh: float | None = None
    #: Whether the dwell saw hot water in any of the span's steps: the span
    #: then reads its space heat by subtracting ``dhw_kwh``, observed or not.
    dhw_seen: bool = False
    #: Whether the counter stepped inside an unseen excursion
    #: (:meth:`ModeDwell.unseen_within`): the span's duty mix is unknown (#4587).
    unseen: bool = False


def close_after_h(cadence_h: float, bounds_h: tuple[float, float]) -> float:
    """The elapsed hours a span closes at: the last cadence that still fits the bound."""
    return max(bounds_h[0], bounds_h[1] - cadence_h - SPAN_CLOSE_ALLOWANCE_H)


def resolution_refusal(span: SpanEnergy, expected_kwh: float) -> str | None:
    """Why the span's heat is too coarse to read, or ``None``.

    ``expected_kwh`` is the heat the span should show by a figure the counter
    did not produce (the electric delta, or the commanded energy, at the
    modelled COP). Refused until the counter has shown a step at all.
    """
    q = span.quantum
    if q is None or not expected_kwh > 0.0 or q / expected_kwh > HEAT_RESOLUTION_EPS:
        return SPAN_REFUSED_RESOLUTION
    return None


class Segment(NamedTuple):
    """One stretch of the pump's mode: from ``start`` until the next segment."""

    start: datetime
    #: :data:`SPACE`, :data:`DHW` or :data:`NO_HEAT` when observed, :data:`UNSEEN`
    #: over an unseen excursion, else ``None``.
    duty: str | None
    #: Words told of it and no read fell in it.
    unread: bool = False


@dataclass
class ModeDwell:
    """The pump's duty over time, from the mode entity's reads and their ``last_changed``.

    A change lands at the state's own ``last_changed``; one between two reads
    that returned to the same duty is an unseen excursion, unobserved from the
    earlier read (:data:`UNSEEN`). Without a known change time a new segment starts at the
    previous read, the conservative end.
    """

    segments: list[Segment] = field(default_factory=list)
    seen_at: datetime | None = None
    #: The last cycle's read; words heard since may be later.
    read_at: datetime | None = None

    def observe(self, at: datetime, duty: str | None, changed_at: datetime | None) -> None:
        """Fold one cycle's mode read; ``changed_at`` ahead of the read is the read.
        A read before the last one drops the history. A word heard while the cycle
        was reading is later than its read, which then stands from there. Only a read
        shows a gap: its word is the last one known, and entered since."""
        previous, self.read_at = self.read_at, at
        if _set_back(previous, at):
            self.segments.clear()
        elif (seen := self.seen_at) is not None:
            at = seen if _after(seen, at) else at
            if duty is not None and self.segments[-1].duty == duty and changed_at is not None and _after(changed_at, seen):
                self.segments.append(Segment(seen, UNSEEN))
        self.hear(at, duty, changed_at)
        self.segments[:-1] = [seg._replace(unread=True) if previous is not None and _after(seg.start, previous) else seg for seg in self.segments[:-1]]

    def hear(self, at: datetime, duty: str | None, changed_at: datetime | None) -> None:
        """Fold one word, a read's or a state change's (``pump_signals.watch_plant``), standing since ``changed_at``."""
        seen, self.seen_at = self.seen_at, at
        if changed_at is not None and _after(changed_at, at):
            changed_at = at
        if not self.segments or seen is None:
            self.segments.append(Segment(changed_at or at, duty))
        elif self.segments[-1].duty != duty:
            self.segments.append(Segment(changed_at if changed_at is not None and _after(changed_at, seen) else seen, duty))

    def shares(self, since: datetime | None, until: datetime | None) -> tuple[float, float] | None:
        """``(space hours, hot-water hours)`` over the window, ``None`` if any of it is unobserved."""
        if since is None or until is None or not _after(until, since):
            return None
        if not self.segments or _after(self.segments[0].start, since):
            return None
        space = dhw = 0.0
        for i, seg in enumerate(self.segments):
            end = self.segments[i + 1].start if i + 1 < len(self.segments) else until
            lo = since if _after(since, seg.start) else seg.start
            hi = end if _after(until, end) else until
            if not _after(hi, lo):
                continue
            if seg.duty in (None, UNSEEN):
                return None
            if seg.duty == SPACE:
                space += _hours(hi, lo)
            elif seg.duty == DHW:
                dhw += _hours(hi, lo)
        return (space, dhw) if space + dhw > 0.0 else None

    def unseen_within(self, since: datetime, until: datetime, metered: bool = False) -> bool:
        """Whether an unseen excursion's stretch overlaps the window; ``metered``, or a charge no read fell in, whose
        minutes do not say what part of a counter's step it took."""
        for i, seg in enumerate(self.segments):
            end = self.segments[i + 1].start if i + 1 < len(self.segments) else until
            if (seg.duty == UNSEEN or metered and seg.duty == DHW and seg.unread) and _after(until, seg.start) and _after(end, since):
                return True
        return False

    def prune(self, before: datetime) -> None:
        """Drop the segments that end before ``before``; the one covering it stays."""
        keep = 0
        for i, seg in enumerate(self.segments):
            if not _after(seg.start, before):
                keep = i
        del self.segments[:keep]


def observed_duty(mode_key: str | None, live: bool, served: str | None = None) -> str | None:
    """The single duty this cycle's reads name, else ``None`` (unobserved).

    The actual-duty role's reading (``served``, ``pump_signals.read_duty``)
    decides first, as ``duty_ledger.dhw_evidence`` reads it (#4243): the
    pump's own report, where a mode select may show the optimizer's write;
    ``idle`` and ``defrost`` are :data:`NO_HEAT`. Unread, a live mode read.
    """
    if served is not None:
        return {"space": SPACE, "dhw": DHW}.get(served, NO_HEAT)
    return {MODE_HEAT: SPACE, MODE_DHW: DHW}.get(mode_key or "") if live else None


class Attribution(NamedTuple):
    """One interval's split between the two duties, by weight.

    Observed: the dwell's hours in each duty. Otherwise the caller's plan
    split, as the site read it before the dwell existed, so every consumer
    below reproduces that site's own rule on it.
    """

    space: float
    dhw: float
    observed: bool
    #: What says so: :data:`SEEN` the dwell, :data:`TANK` the tank's own rise, :data:`ASKED` the plan
    #: alone, :data:`MISSED` nobody, in a house whose duty reading sees other intervals.
    by: str = ASKED


def attribution(shares: tuple[float, float] | None, plan_split: tuple[float, float]) -> Attribution:
    """The dwell's shares when observed, else the plan's split: the one owner of the choice."""
    if shares is not None:
        return Attribution(shares[0], shares[1], True, SEEN)
    return Attribution(float(plan_split[0]), float(plan_split[1]), False)


def space_heat_kw(heat_kw: float | None, a: Attribution, integrated: bool) -> float | None:
    """The space circuit's share of a heat reading, or ``None`` when there is none.

    ``integrated``: a counter span's mean over the dwell's own window, which
    the observed split divides by time. A point reading, and any unobserved
    interval, is the whole-unit rule: the reading where the interval served
    space alone, else nothing.
    """
    if heat_kw is None:
        return None
    total = a.space + a.dhw
    if a.observed and integrated:
        return heat_kw * a.space / total if total > 0.0 else None
    return heat_kw if a.dhw <= 0.0 < a.space else None


def store_heat_kw(heat_kw: float | None, a: Attribution) -> float | None:
    """What a point reading put into the space store, or ``None`` where nobody can say.

    Nothing from a pump that gave nothing, or that was seen on hot water alone;
    else :func:`space_heat_kw`'s whole-unit rule. Hot water the plan alone names
    was observed by nobody: its reading may have been space heat, so it is no zero.
    """
    if heat_kw is None or heat_kw <= 0.0:
        return heat_kw
    return 0.0 if ran_hot_water(a) and a.space <= 0.0 else space_heat_kw(heat_kw, a, integrated=False)


def ran_hot_water(a: Attribution) -> bool:
    """Whether the dwell saw the pump on hot water within the interval.

    A meter reading taken at the close is then not the interval's space
    figure, whatever the plan asked. An unobserved interval says nothing
    here: the caller's own plan rule stands.
    """
    return a.observed and a.dhw > 0.0


def cop_duty(a: Attribution, share_limit: float) -> str | None:
    """The curve a COP sample is judged against: one duty, or ``None`` for a blend."""
    total = a.space + a.dhw
    if total <= 1e-6:
        return SPACE
    share = a.dhw / total
    if share <= share_limit:
        return SPACE
    return DHW if share >= 1.0 - share_limit else None


def dhw_share(a: Attribution) -> float:
    """Hot water's share of one metered sum; a split with no weight is all space."""
    total = a.space + a.dhw
    return a.dhw / total if total > 1e-6 else 0.0


def unplanned_charge_rise_k(capacity_kwh_per_c: float | None = None) -> float:
    """Kelvin threshold for an unplanned charge, scaled by store capacity (#4647).

    Matches :data:`UNPLANNED_CHARGE_RISE_K` on the 200 L reference tank, smaller
    stores and callers passing no capacity; lowers on larger combi stores to
    keep the energy threshold fixed, floored at
    :data:`UNPLANNED_CHARGE_MIN_RISE_K` above probe wobble.
    """
    if capacity_kwh_per_c is None or capacity_kwh_per_c <= 0.0:
        return UNPLANNED_CHARGE_RISE_K
    return max(
        UNPLANNED_CHARGE_MIN_RISE_K,
        min(UNPLANNED_CHARGE_RISE_K, UNPLANNED_CHARGE_ENERGY_KWH / capacity_kwh_per_c),
    )


def unplanned_charge(
    a: Attribution, tank_rise_k: float | None, capacity_kwh_per_c: float | None = None, ran: bool | None = None
) -> bool:
    """Whether an interval was a hot-water charge its plan split never asked for.

    Unobserved (no dwell saw the duty), planned as space alone -- the
    whole-unit rule :func:`space_heat_kw` applies -- and the tank thermometer
    rose past :func:`unplanned_charge_rise_k` over it. No reading, or no
    tank thermometer, reads ``False``: the plan split stands, as before.
    """
    return (
        not a.observed and a.dhw <= 0.0 and (a.space > 0.0 if ran is None else ran)
        and tank_rise_k is not None and tank_rise_k > unplanned_charge_rise_k(capacity_kwh_per_c)
    )


class HeatStep(NamedTuple):
    """One cycle's hot-water heat (:meth:`HeatEnergyMeter.dhw_heat_step`), in kWh."""

    #: The step at :meth:`HeatEnergyMeter.booked_dhw_share`: positive is a charge's evidence.
    dhw_kwh: float
    #: The most of the step hot water can have taken: the dwell's share where
    #: observed, else the whole step, so a space heat it holds over-counts.
    dhw_max_kwh: float
    hours: float
    #: The heat counter's resolution (:attr:`CounterDelta.quantum`), ``None`` before its first step.
    quantum: float | None


class SpanEvidence(NamedTuple):
    """What a span hands its learners at its close: its energy, or why it was refused."""

    energy: SpanEnergy | None
    refusal: str | None
    #: The learners' baseline state at the span's opening cycle, and its time.
    state: Any
    state_at: datetime
    #: Each learner's per-cycle gates, ANDed over the span.
    clean: dict[str, bool]
    #: The plan's ``(space, hot water)`` commanded kWh over the span.
    plan_kwh: tuple[float, float]
    attribution: Attribution
    #: The tank's rise from the span's opening read to its close, or ``None``.
    tank_rise_k: float | None = None
    #: The store capacity (kWh/K) observed on the span, or ``None``.
    store_cap: float | None = None


class SpanHeat(NamedTuple):
    """A closed span read: its mean heat, space share, ask and draw, in kW."""

    #: ``None`` when the span or its resolution was refused.
    heat_kw: float | None
    space_kw: float | None
    asked_kw: float
    #: ``None`` without an electric delta at both of the span's instants.
    elec_kw: float | None
    #: Why the span was refused, or its heat too coarse, or ``None``.
    refusal: str | None


def span_heat(ev: SpanEvidence, modelled_cop: float) -> SpanHeat:
    """Read a span's evidence: refused, too coarse, or its heat and its split.

    The heat the span should show is the electric delta at ``modelled_cop``,
    or the commanded energy at it without an electric counter, a figure the
    counter did not produce (:func:`resolution_refusal`). The house replay
    reads the heat without an electric counter; the COP cannot.
    """
    e = ev.energy
    if e is None:
        return SpanHeat(None, None, 0.0, None, ev.refusal)
    asked_kwh = ev.plan_kwh[0] + ev.plan_kwh[1]
    refusal = resolution_refusal(e, modelled_cop * (asked_kwh if e.elec_kwh is None else e.elec_kwh))
    heat_kw = None if refusal else e.heat_kwh / e.hours
    elec_kw = None if e.elec_kwh is None else e.elec_kwh / e.hours
    space_kw = space_heat_kw(heat_kw, ev.attribution, integrated=True)
    if e.unseen:
        # The pump left its duty and came back between two reads while the
        # counter stepped: a charge there is in the heat, and the plan's
        # whole-unit rule would read it as space heat (#4587). No figure.
        space_kw = None
    elif space_kw is not None and (e.dhw_seen or ran_hot_water(ev.attribution)):
        # The hot water's own steps, not its share of the span's hours: a
        # charge runs at its own rate, so a time split misreads the space heat.
        # A charge the dwell saw is subtracted even where another step went
        # unobserved, whose attribution is the plan's whole-unit rule: that
        # rule would read the charge as space heat. Unaccounted steps, or
        # more hot water than heat, read no space figure.
        rest = None if e.dhw_kwh is None else e.heat_kwh - e.dhw_kwh
        space_kw = rest / e.hours if rest is not None and rest >= 0.0 else None
    return SpanHeat(heat_kw, space_kw, asked_kwh / e.hours, elec_kw, refusal)


class SpanClose(NamedTuple):
    """What a cycle's span close hands the learners (:func:`close_span`).

    ``lower``, ``house`` and ``cop`` name the learners it reaches.
    """

    #: The fabric interval the span replays, as ``interval_of`` built it from
    #: its opening state and time, its end, its hours and the plan's asked
    #: kW; ``None`` when it replays none.
    interval: Any
    space_kw: float | None
    asked_kw: float
    heat_kw: float | None
    #: The span's mean draw. Read only when ``refusal`` is ``None``, which a
    #: span without an electric delta at both instants never is; 0.0 there.
    elec_kw: float
    #: The COP learner's refusal, or ``None`` when the span's draw folds.
    refusal: str | None
    #: The ``(heat kW, attribution)`` the COP reference curve is chosen on.
    reference: tuple[float | None, Attribution]
    lower: bool
    house: bool
    cop: bool
    #: The span was a charge its plan never asked for (:func:`unplanned_charge`).
    unplanned_charge: bool = False


#: No span closed or was refused this cycle: no learner is reached.
NO_SPAN = SpanClose(None, None, 0.0, None, 0.0, None, (None, Attribution(0.0, 0.0, False)), False, False, False)


class SlabSplit(NamedTuple):
    """Interval space/DHW split and whether space heating was served."""

    space: float
    dhw: float
    served: bool


@dataclass
class HeatEnergyMeter:
    """One coordinator's heat and electric counters, its mode dwell and the open span."""

    heat: CounterDelta = field(default_factory=CounterDelta)
    elec: CounterDelta = field(default_factory=CounterDelta)
    dwell: ModeDwell = field(default_factory=ModeDwell)
    #: Whether a heat counter is configured; the span folds are its alone.
    counter: bool = False
    #: The heat-loss learners' basis is ``measured_heat``: earned at the
    #: first fold that replayed a measured heat, restored from the store.
    earned: bool = False
    #: This cycle's closed span, or why its close was refused.
    closed: SpanEnergy | None = None
    refusal: str | None = None
    #: The read instants of the previous and this cycle: the window every
    #: per-cycle attribution splits.
    cycle: tuple[datetime | None, datetime | None] = (None, None)
    _opened: bool = False
    #: Whether a power reading showed the pump running in this cycle's interval; ``None`` with no reading.
    ran: bool | None = None
    _longest_h: float = 0.0
    #: The last cycle whose whole interval the dwell saw.
    _saw_at: datetime | None = None
    _anchor: tuple[Any, datetime] | None = None
    _dhw_kwh: float | None = 0.0
    _dhw_seen: bool = False
    _unseen: bool = False
    _store_cap: float | None = None
    _clean: dict[str, bool] = field(default_factory=dict)
    _plan: tuple[float, float] = (0.0, 0.0)
    #: The tank thermometer at the previous and this cycle's reads, and at the
    #: open span's opening read: runtime only, the evidence of
    #: :func:`unplanned_charge`.
    tank_c: tuple[float | None, float | None] = (None, None)
    _span_tank_c: float | None = None
    #: This cycle's counter step, kWh, and its hours, when the counter read at
    #: both cycles and is declared to see the hot water with no heater on.
    _step: tuple[float, float] | None = None

    def observe_mode(
        self, at: datetime, mode_key: str | None, live: bool, changed_at: datetime | None,
        served: str | None = None, served_since: datetime | None = None,
    ) -> None:
        """Fold this cycle's duty into the dwell (:func:`observed_duty`): the actual-duty role's
        ``served`` since ``served_since`` where it read, else the mode's key, read live or not, since ``changed_at``."""
        self.dwell.observe(at, observed_duty(mode_key, live, served), changed_at if served is None else served_since)

    def observe_cycle(
        self, at: datetime, signals: Any, heat: Any, elec_kwh: float | None, cadence_min: float,
        bounds_h: tuple[float, float], params: Any, tank_c: float | None = None, sees_dhw: bool = False, ran: bool | None = None,
    ) -> None:
        """This cycle's mode and counter reads (#2261), as the coordinator holds them.

        ``signals`` is the pump's ``PumpSignals`` (its actual-duty role's
        ``duty`` where it read, else a mode read live, ``mode_live``, is observed), ``heat`` the heat counter's reading (its
        value only when it read, configured when it names an entity),
        ``cadence_min`` the optimization interval in minutes, ``bounds_h`` the
        interval learners' sample bounds and ``params`` the thermal parameters
        whose nameplate heat bounds a rollover; ``tank_c`` the tank
        thermometer's usable reading, or ``None``; ``sees_dhw`` whether the
        counter is declared to see the hot-water circuit with no immersion
        element or pump heater on, the heat :meth:`dhw_heat_step` reads.
        """
        self.tank_c, self.ran = (self.tank_c[1], tank_c), ran
        self._store_cap = getattr(getattr(params, "dhw_store", None), "capacity_kwh_per_c", None)
        self.observe_mode(at, signals.mode.key, signals.mode_live, signals.mode_changed_at, signals.duty, signals.duty_since)
        last, last_at, heat_kwh = self.heat.last, self.heat.last_at, heat.value if heat.ok else None
        self.observe_counters(
            at, heat_kwh, elec_kwh, configured=bool(heat.entity_id),
            cadence_h=cadence_min / 60.0, bounds_h=bounds_h,
            max_heat_kw=params.max_electrical_power * params.cop_nominal_floored,
        )
        self._step = None
        if sees_dhw and heat_kwh is not None and last is not None and last_at is not None:
            if last_at == self.cycle[0] and heat_kwh >= last:
                self._step = (heat_kwh - last, _hours(at, last_at))

    def dhw_heat_step(self, plan_split: tuple[float, float]) -> HeatStep | None:
        """This cycle's hot-water heat: the counter's step split on ``plan_split``.

        ``None`` without a step read at both of the cycle's instants, for a
        counter that went back, and where :meth:`observe_cycle` was told the
        counter does not see the hot water or a heater ran. The tank's draw
        learner (#3769) then books as it did without the counter.
        """
        if self._step is None:
            return None
        (kwh, hours), a = self._step, self.attribution(plan_split)
        return HeatStep(kwh * self.booked_dhw_share(plan_split), kwh * dhw_share(a) if a.observed else kwh,
                        hours, self.heat.quantum)

    @property
    def span_turned(self) -> bool:
        """A span (re)opened at this cycle's read: the one before it, if any, closed or was refused."""
        return self._opened

    def cycle_elec_kwh(self, power_kw: float | None) -> float | None:
        """This cycle's electricity, kWh: the power reading over the cycle's
        window, else the electric counter's step; ``None`` with neither."""
        prev, now = self.cycle
        if power_kw is not None and prev is not None and now is not None:
            return power_kw * _hours(now, prev)
        return self.elec.step

    def unplanned_charge(
        self, plan_split: tuple[float, float], capacity_kwh_per_c: float | None = None
    ) -> bool:
        """This cycle's interval, on ``plan_split``, was a charge the plan never asked for."""
        return self.attribution(plan_split, capacity_kwh_per_c).by == TANK

    def booked_dhw_share(
        self, plan_split: tuple[float, float], capacity_kwh_per_c: float | None = None
    ) -> float:
        """Hot water's share of this cycle's metered energy: all of it on an unplanned charge."""
        if self.unplanned_charge(plan_split, capacity_kwh_per_c):
            return 1.0
        return dhw_share(self.attribution(plan_split))

    def served_space_alone(
        self, plan_split: tuple[float, float] | None, capacity_kwh_per_c: float | None = None
    ) -> bool:
        """This cycle's interval heated the house alone: the whole-unit rule, never an unplanned charge.

        Its attribution on ``plan_split`` (the dwell's where observed); no split is no answer, ``False``.
        """
        if plan_split is None:
            return False
        a = self.attribution(plan_split)
        return a.dhw <= 0.0 < a.space and not self.unplanned_charge(plan_split, capacity_kwh_per_c)

    def interval_space_heat_kw(
        self, heat_kw: float | None, plan_split: tuple[float, float],
        capacity_kwh_per_c: float | None = None,
    ) -> float | None:
        """Interval space-heating heat output: whole-unit rule, never an unplanned charge."""
        if self.unplanned_charge(plan_split, capacity_kwh_per_c):
            return None
        return space_heat_kw(heat_kw, self.attribution(plan_split), integrated=False)

    def slab_space_split(
        self, plan_split: tuple[float, float], space_heat: bool, mode_observed: bool,
        capacity_kwh_per_c: float | None = None,
    ) -> SlabSplit:
        """Attribution split and whether space was served (never on an unplanned charge)."""
        a = self.attribution(plan_split)
        return SlabSplit(
            a.space,
            a.dhw,
            not self.unplanned_charge(plan_split, capacity_kwh_per_c)
            and (a.observed or space_heat or not mode_observed),
        )

    def attribution(self, plan_split: tuple[float, float], capacity_kwh_per_c: float | None = None) -> Attribution:
        """This cycle's interval, split by the dwell where observed, else by ``plan_split``."""
        a = attribution(self.dwell.shares(*self.cycle), plan_split)
        prev, now = self.tank_c
        if unplanned_charge(a, None if prev is None or now is None else now - prev, self._store_cap if capacity_kwh_per_c is None else capacity_kwh_per_c, self.ran):
            return Attribution(0.0, 1.0, False, TANK)
        since, at = self.cycle
        # A reading that saw no interval for hours (an entity that flaps at every read) cannot see: the plan's word stands.
        sees = at is not None and self._saw_at is not None and _hours(at, self._saw_at) <= MISSED_MAX_H
        missed = sees and since is not None and at is not None and self.dwell.unseen_within(since, at)
        return a._replace(by=MISSED) if missed else a

    def observe_counters(
        self,
        at: datetime,
        heat_kwh: float | None,
        elec_kwh: float | None,
        *,
        configured: bool,
        cadence_h: float,
        bounds_h: tuple[float, float],
        max_heat_kw: float,
    ) -> None:
        """Fold this cycle's counter reads; close the span when its time has come.

        ``bounds_h`` is the interval learners' ``(min, max)`` sample length,
        ``max_heat_kw`` the thermal nameplate the rollover bound scales.

        After a set-back the cycle has no previous instant and the open span,
        its length unknowable, is refused. A set-back shorter than the cycle
        leaves the instants in order and cannot be seen from them.
        """
        self.closed = self.refusal = None
        self._longest_h = bounds_h[1]
        previous = self.cycle[1]
        set_back = _set_back(previous, at)
        self.counter, self.cycle = configured, (None if set_back else previous, at)
        start, start_at = self.heat.start, self.heat.start_at
        if set_back and start is not None:
            self.refusal, start, start_at = SPAN_REFUSED_LONG, None, None
        self._fold_dhw_step(heat_kwh, at, start is not None)
        self.heat.observe(heat_kwh, at)
        self.elec.observe(elec_kwh, at)
        self._opened = start is None and self.heat.start is not None
        if heat_kwh is not None and start is not None and start_at is not None:
            self._close(at, start_at, heat_kwh - start, cadence_h, bounds_h, max_heat_kw)
        if self._opened:
            self._dhw_kwh, self._dhw_seen, self._unseen = 0.0, False, False
        if self.dwell.shares(*self.cycle) is not None:
            self._saw_at = at
        elif set_back:
            self._saw_at = None
        self._prune_dwell(at, start_at)

    def _late_from(self, at: datetime) -> datetime | None:
        """The heat counter's last step where its next one may still hold heat made from there on (#5132), or ``None``."""
        stepped = self.heat.stepped_at
        return stepped if stepped is not None and _hours(at, stepped) <= self._longest_h else None

    def _prune_dwell(self, at: datetime, closed_from: datetime | None) -> None:
        """Forget the duty no reader can ask for any more: before this cycle, the open span (``closed_from``: the one
        closed this cycle, which ``settle`` reads after this) and :meth:`_late_from`."""
        keep = self.cycle[0]
        for asked in (self.heat.start_at if closed_from is None else closed_from, self._late_from(at)):
            if asked is not None and (keep is None or _after(keep, asked)):
                keep = asked
        if keep is not None:
            self.dwell.prune(keep)

    def _close(
        self, at: datetime, start_at: datetime, heat_kwh: float, cadence_h: float,
        bounds_h: tuple[float, float], max_heat_kw: float,
    ) -> None:
        """Close, refuse or keep open the span that opened at ``start_at``."""
        hours = _hours(at, start_at)
        if hours > bounds_h[1]:
            self.refusal = SPAN_REFUSED_LONG
        elif hours < close_after_h(cadence_h, bounds_h):
            return
        elif heat_kwh < 0.0:
            self.refusal = SPAN_REFUSED_RESET
        elif heat_kwh > max_heat_kw * hours * HEAT_COUNTER_SLACK:
            self.refusal = SPAN_REFUSED_ROLLOVER
        else:
            elec = self.elec.delta_over(start_at, at)
            self.closed = SpanEnergy(
                start_at, at, hours, heat_kwh, elec, self.heat.quantum, self._dhw_kwh, self._dhw_seen,
                self._unseen)
        self.heat.rebase()
        self.elec.rebase()
        self._opened = True

    def _fold_dhw_step(self, heat_kwh: float | None, at: datetime, open_span: bool) -> None:
        """Add this read's step, at its cycle's hot-water share, to the open span's hot water."""
        last, last_at = self.heat.last, self.heat.last_at
        if heat_kwh is None or last is None or last_at is None or not open_span:
            return
        if heat_kwh > last:
            # A counter that reports late shows in one step the heat made since its last one. The share below keeps to
            # this read's own window: a counter stands still over a pump at rest too, which made no heat to split.
            self._unseen |= self.dwell.unseen_within(self._late_from(at) or last_at, at, metered=True)
        shares = self.dwell.shares(last_at, at)  # observed over a window of positive length
        if shares is None:
            self._dhw_kwh = None
            return
        self._dhw_seen |= shares[1] > 0.0
        if self._dhw_kwh is not None:
            self._dhw_kwh += max(0.0, heat_kwh - last) * shares[1] / (shares[0] + shares[1])

    def settle(
        self, clean: dict[str, bool], plan_kw: tuple[float, float], anchor: tuple[Any, datetime | None]
    ) -> SpanEvidence | None:
        """This cycle's gates and plan into the span; its evidence when it closed or was refused.

        Called once per cycle after the learners' per-cycle runs, with each
        learner's gate outcome and the plan split that governed the elapsed
        interval. A span (re)opened at this cycle's reads starts from
        ``anchor``, the learners' baseline state taken this cycle.
        """
        prev, now = self.cycle
        dt_h = _hours(now, prev) if prev is not None and now is not None else 0.0
        self._clean = {k: self._clean.get(k, True) and v for k, v in clean.items()}
        self._plan = (self._plan[0] + plan_kw[0] * dt_h, self._plan[1] + plan_kw[1] * dt_h)
        out = None
        if (self.closed is not None or self.refusal is not None) and self._anchor is not None:
            e = self.closed
            shares = self.dwell.shares(e.start, e.end) if e is not None else None
            now_c = self.tank_c[1]
            out = SpanEvidence(
                e, self.refusal, *self._anchor, self._clean, self._plan, attribution(shares, self._plan),
                None if now_c is None or self._span_tank_c is None else now_c - self._span_tank_c,
                self._store_cap,
            )
        if self._opened:
            self._span_tank_c = self.tank_c[1]
        if self._opened and anchor[1] is not None:
            self._anchor, self._clean, self._plan = (anchor[0], anchor[1]), {}, (0.0, 0.0)
        elif self._opened:
            self._anchor = None
        return out

    def earns_basis(self, measured_heat: bool) -> bool:
        """Whether a replay of a measured heat earns the ``measured_heat`` basis now:
        the first, on an install whose heat figure is measured."""
        return not self.earned and measured_heat

    def earn_basis(self) -> None:
        """The ``measured_heat`` basis is earned (after the void path took its prior anchors)."""
        self.earned = True

    def restore_basis(self, stored: Any) -> None:
        """A stored ``measured_heat`` basis restores the earned flag; nothing here clears it."""
        self.earned |= stored == HEAT_LOSS_BASES[-1]

    def bridges_hot_water(self, plan_split: tuple[float, float], sees_dhw: bool, heater_on: bool) -> bool:
        """Whether this cycle's hot water leaves the open span clean though it has no space interval.

        The span reads the counter, and its hot water is the dwell's own steps
        (:meth:`_fold_dhw_step`), subtracted at the close, so a charge inside
        it is no reason to throw the span away. Only where the counter is
        declared to see the hot water (``sees_dhw``), with no immersion
        element or pump heater on (``heater_on``), and the dwell saw the
        charge; otherwise the cycle gates the span as before.
        """
        return self.counter and sees_dhw and not heater_on and ran_hot_water(self.attribution(plan_split))

    @property
    def spans_own_scale(self) -> bool:
        """Whether the heat-loss scale folds at span close alone (point B)."""
        return self.counter and self.earned


def close_span(
    meter: HeatEnergyMeter, clean: dict[str, bool], plan_kw: tuple[float, float], anchor_state: Any,
    anchor_at: datetime | None, modelled_cop: float, unaligned: str, interval_of: Any, blended: str,
) -> SpanClose:
    """Settle this cycle (:meth:`HeatEnergyMeter.settle`) and read a closed span for its learners.

    A span whose space share was read replays, as ``interval_of(state,
    state_at, end, hours, asked_kw)``, into each fabric learner whose gates
    held over it; the COP learner takes the span when its gates held, or the
    refusal of a span that closed on none. It folds the two counters'
    deltas, or refuses with ``unaligned`` (the COP evidence's own code)
    without an electric delta at both instants, and with ``blended`` (its
    code for a duty mix) where the counter stepped in an unseen excursion.
    """
    ev = meter.settle(clean, plan_kw, (anchor_state, anchor_at))
    if ev is None:
        if _LOGGER.isEnabledFor(logging.DEBUG) and meter.refusal is not None:
            _LOGGER.debug("Heat counter span refused: %s", meter.refusal)
        return NO_SPAN
    got, e = span_heat(ev, modelled_cop), ev.energy
    interval = None
    if got.space_kw is not None and e is not None:
        interval = interval_of(ev.state, ev.state_at, e.end, e.hours, got.asked_kw)
    close = SpanClose(
        interval, got.space_kw, got.asked_kw, got.heat_kw, 0.0 if got.elec_kw is None else got.elec_kw,
        got.refusal or (unaligned if got.elec_kw is None else blended if e is not None and e.unseen else None),
        (got.heat_kw, ev.attribution),
        interval is not None and bool(ev.clean.get("lower")), interval is not None and bool(ev.clean.get("house")),
        bool(ev.clean.get("cop")) or e is None, unplanned_charge(ev.attribution, ev.tank_rise_k, ev.store_cap),
    )
    log_close(ev, close)
    return close


def log_close(ev: SpanEvidence, close: SpanClose) -> None:
    """At DEBUG: a span that closed or was refused, and which fabric learner it reaches."""
    if not _LOGGER.isEnabledFor(logging.DEBUG):
        return  # nothing is formatted with DEBUG off
    e = ev.energy
    _LOGGER.debug(
        "Heat counter span %s: %s, space %s kW; house %s, lower %s",
        f"{e.hours:.2f} h" if e is not None else "refused", close.refusal or ev.refusal or "read",
        f"{close.space_kw:.2f}" if close.space_kw is not None else "none",
        "folds" if close.house else "refused", "folds" if close.lower else "refused",
    )


def replay_gate(
    span_heat_kw: float | None, interval: Any, unmeasured: str | None, frozen: str | None,
    heat_kw: float | None, meter: HeatEnergyMeter, plan_split: tuple[float, float], sees_dhw: bool,
    heater_on: bool,
) -> tuple[float | None, bool, str | None, bool]:
    """A fabric learner's ``(heat kW, span clean, freeze, folds)`` for one run (#2261).

    A span run (``span_heat_kw``) passed its gates on every cycle already
    and folds. Otherwise the run reads ``heat_kw``; it leaves the span clean
    when it had an interval and no freeze with no heat measured
    (``unmeasured``: the unmetered-power freeze is lifted, since the span
    replays measured heat); its freeze is ``frozen``, the one with
    ``heat_kw``; and it folds unless the span folds the scale alone
    (``meter.spans_own_scale``). A cycle with no interval whose hot water the
    open span carries (:meth:`HeatEnergyMeter.bridges_hot_water` on
    ``plan_split``, ``sees_dhw`` and ``heater_on``) leaves it clean too.
    """
    if span_heat_kw is not None:
        return span_heat_kw, False, None, True
    carried = interval is not None or meter.bridges_hot_water(plan_split, sees_dhw, heater_on)
    return heat_kw, carried and unmeasured is None, frozen, not meter.spans_own_scale


_METERS: WeakKeyDictionary[Any, HeatEnergyMeter] = WeakKeyDictionary()


def meter_of(owner: Any) -> HeatEnergyMeter:
    """``owner``'s meter, made on first use (a meter is always truthy)."""
    return _METERS.get(owner) or _METERS.setdefault(owner, HeatEnergyMeter())


def hear_duty(owner: Any, at: datetime, duty: str | None, changed_at: datetime | None) -> None:
    """A word of the slot that names the pump's duty, told between two reads (``pump_signals.watch_plant``)."""
    meter_of(owner).dwell.hear(at, duty, changed_at)
