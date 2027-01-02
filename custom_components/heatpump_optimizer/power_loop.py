"""The power loop: a water set-point that follows the planned power on the measured draw.

One pass in, one target out (:func:`step`). The arbiter reads the entities into a :class:`LoopPass` and writes the
answer; this module keeps the loop's own record (:class:`LoopState`) and imports nothing of Home Assistant.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, cast

from .const import SETPOINT_TOLERANCE
from .drift import utc_elapsed_seconds

if TYPE_CHECKING:
    from .inputs import SetpointGrid

#: The longest gap between two passes of one power-feedback run on a water set-point (:func:`step`).
FEEDBACK_WINDOW = timedelta(minutes=3)
#: How long a stopped pump is asked only for its start lift, and over which the offset moves by :data:`FEEDBACK_DOWN_K`.
FEEDBACK_START_HOLD = timedelta(minutes=5)
#: The target over the controlled temperature for each kW the draw is under the level, K.
FEEDBACK_K_PER_KW = 1.0
#: How far over its floor the loop aims a pump booked at or under it: at the floor it stops once the target is
#: under its water.
FEEDBACK_DEADBAND_SHARE = 0.1
#: How far below the controlled temperature the loop asks, K. A controller stops at target plus its heating hysteresis, at
#: least 0.5 K on the reporting firmware (3.92.3, #3372 comment 6756915104): 0.3 K, one 0.1 K step and a 0.1 K rise between
#: passes stay inside it. A coarser step can pass it: :meth:`LoopState.coarse_gap_k`.
FEEDBACK_DOWN_K = 0.3
#: A compressor's start programme, measured on the reporting install: the water warms whatever the target.
FEEDBACK_START_RUN = timedelta(minutes=3)
#: The most a sensor and the pump's own reading are taken to differ, K.
FEEDBACK_OFFSET_K = 1.5
#: How far over its aim a draw counts as held, and how far it may move and be the same level: the share the metered range
#: calls agreement (``draw_range.AGREE_TOLERANCE``). A draw moving further in one plan step is still on its way.
HELD_SHARE, HELD_AFTER = 0.15, timedelta(minutes=15)
#: The coarsest supply sensor taken into account, K: whole degrees. A reading does not tell its own resolution.
SENSOR_STEP_K = 1.0
#: How long a stop on a value the loop kept gives the plain rounding up back: a pump that stops on such a value may stop on each.
LOW_STOP_FOR = timedelta(days=1)
#: How far apart a power entity's reports may be for a value to be kept, and how long they must have been so (:meth:`FeedbackRun.heard`).
METER_EVERY = timedelta(minutes=2)
#: A higher value on a coarse step is wanted this long before it is written, unless the draw is so far under the plan, kW. A
#: draw that wavers about its plan asks for a whole step and back each minute, and each write goes to the pump.
RAISE_AFTER, RAISE_KW = timedelta(minutes=8), 0.3


@dataclass
class FeedbackRun:
    """One compressor run under the power-feedback loop; never persisted.

    A restart re-enters the start-hold, which writes today's target. The
    target ``w_c`` is kept unrounded, so a move smaller than the entity's
    step accumulates instead of rounding away.
    """

    start: datetime
    w_c: float
    seen: datetime
    #: The draw at the last pass, kW, and how far under or over the controlled temperature its target asked, K.
    draw_kw: float = 0.0
    ask_k: float | None = None
    #: What the loop itself wrote at the last pass the pump ran on; ``None`` on a run's first and after a stop. Only this is held.
    loop_c: float | None = None
    #: That value is one the loop kept though the target, rounded up, is higher (:meth:`placed`).
    low: bool = False
    #: When the power entity last reported, as the passes saw it, and the first of the reports that came close together up to it.
    reported: datetime | None = None
    often_from: datetime | None = None
    #: Since when a pump not over its plan has wanted a higher value than the one kept (:meth:`placed`).
    raise_at: datetime | None = None
    running: bool = False
    #: The last value the loop sent that differs from today's target, and
    #: the record it replaced: the bracket ``hold`` reads a clamp cut in.
    sent_c: float | None = None
    prev_c: float | None = None
    #: The loop's target of this pass where it is to be sent whatever the tolerance, and today's target beside it.
    due: float | None = None
    base_c: float | None = None
    #: The level the draw has kept within :data:`HELD_SHARE` while over the plan, and since when.
    near_kw: float = 0.0
    near_at: datetime | None = None
    #: That draw, kW, once it has stood for :data:`HELD_AFTER` (:func:`_note_level`). A plan that takes it up asks for no
    #: less, so it stands until the pump stops or moves off it.
    level_kw: float | None = None
    #: Where the controller cut a loop write: the target never passes it.
    cut_lo_c: float | None = None
    cut_hi_c: float | None = None

    def heard(self, age: timedelta | None, now: datetime) -> bool:
        """Whether the power entity reports often enough to keep a value on (#5064): no two of its reports, nor the last one and
        now, over :data:`METER_EVERY` apart for that long. An older one may hide a stop, and a value kept after each report of
        a slow meter and let go in between swings the set-point. An entity without an instant counts as often."""
        if age is None:
            return True
        at = now - age
        if self.reported is None or self.often_from is None or abs(at - self.reported) > METER_EVERY:
            self.often_from = at
        self.reported = at
        return at - self.often_from >= METER_EVERY and abs(age) <= METER_EVERY

    def placed(self, out: float, floor: float, level: float, gap_k: float, short_kw: float, now: datetime) -> float:
        """The value to write for ``out``, the target rounded up on a coarse step. That follows the water up whatever the draw
        (#5064), so the loop's last value is kept while the water is at most ``gap_k`` over it and the draw is over the plan. A
        draw that is not waits :data:`RAISE_AFTER` for the higher value, or none where it is :data:`RAISE_KW` under the plan. The
        loop takes no step under the water of its own, and the hard limits' ``floor`` outranks the last value."""
        last = cast(float, self.loop_c)
        since = now if short_kw < 0.0 else self.raise_at or now
        self.low = max(floor, level - gap_k) <= last < out and short_kw <= RAISE_KW and now - since < RAISE_AFTER
        self.raise_at = since if self.low and short_kw >= 0.0 else None
        return last if self.low else out


@dataclass
class LoopState:
    """What the loop remembers beside its live run: the run, the sensor's offset, and a stop on a value it kept."""

    run: FeedbackRun | None = None
    #: What the sensor and the pump's own reading differ by, K: it belongs to the sensors, so it outlives the run.
    offset_k: float = 0.0
    #: When the pump stopped on a :attr:`FeedbackRun.low` value; persisted.
    low_stop: datetime | None = None

    def run_level_kw(self, now: datetime) -> float | None:
        """The level this run keeps until it stops, kW, or ``None``, as of the last pass: the entity's step has no value
        under the water, and a pump over its plan stays at what it draws."""
        rec = self.run
        return None if rec is None or utc_elapsed_seconds(now, rec.seen) > FEEDBACK_WINDOW.total_seconds() else rec.level_kw

    def coarse_gap_k(self, hyst_k: float | None, step_k: float, now: datetime) -> float:
        """How far the water may rise over a value the loop keeps on a coarse step, K (#5064); 0 keeps none.

        Half a sensor step short of the start hysteresis read, which the pump is taken to stop at too, and 0 where step and
        sensor cannot resolve it. 0 where it is not read, since the pump may then stop on each value kept, and for a day after
        it stopped on one all the same (:attr:`low_stop`): it stops nearer its set-point than it starts, and would again."""
        if hyst_k is None or self.low_stop is not None and timedelta(0) <= now - self.low_stop < LOW_STOP_FOR:
            return 0.0
        return hyst_k - SENSOR_STEP_K / 2 if hyst_k > max(step_k, SENSOR_STEP_K) else 0.0


@dataclass(frozen=True)
class LoopLimits:
    """What no loop target passes, °C: the gate with its clearance, that on the step (the lowest heating write), the
    controller's lower limit, and the upper ones, each of which leaves a heating value."""

    clear_c: float
    lowest_c: float
    least_c: float | None
    highs_c: tuple[float | None, ...]

    def of(self, rec: FeedbackRun, level_c: float) -> tuple[float, float, float]:
        """``(floor, least, hi)`` of this run: these limits and a cut of the controller's, an upper one only where it leaves a
        heating value; ``least`` is no more than :data:`FEEDBACK_DOWN_K` under the controlled temperature ``level_c``."""
        cut_hi = rec.cut_hi_c if (rec.cut_hi_c or 0.0) >= self.lowest_c else None
        floor = max(v for v in (rec.cut_lo_c, self.clear_c, self.least_c) if v is not None)
        return floor, max(level_c - FEEDBACK_DOWN_K, floor), min(v for v in (*self.highs_c, cut_hi) if v is not None)


@dataclass(frozen=True)
class LoopPass:
    """One pass's readings, °C and kW, as the arbiter took them."""

    now: datetime
    #: Today's open-loop target, and the lift that starts a stopped pump.
    base_c: float
    start_c: float | None
    #: The temperature the pump holds at its target, the planned level, the band's lowest, and the draw (0: it stands).
    water_c: float
    plan_kw: float
    low_kw: float
    draw_kw: float
    limits: LoopLimits
    grid: SetpointGrid
    #: The entity takes a write; the start hysteresis read, K; how long ago the meter reported.
    delivers: bool
    hyst_k: float | None
    meter_age: timedelta | None
    #: The slot's record: what stands on the entity as far as the arbiter knows.
    written_c: float | None

    @property
    def aim_kw(self) -> float:
        """The planned level, and never the pump's floor itself: there it stops once the target is under its water."""
        return max(self.plan_kw, (1 + FEEDBACK_DEADBAND_SHARE) * self.low_kw)


def step(state: LoopState, p: LoopPass) -> float:
    """The space water target under the loop.

    The pump speeds up while the target is over the temperature it controls and slows down while it is under it. So
    the target is that temperature plus :data:`FEEDBACK_K_PER_KW` for each kW the draw is under the level. A pump
    that does not run is asked for the lift that starts it, and for ``base_c`` after :data:`FEEDBACK_START_HOLD`."""
    rec = state.run
    if rec is not None and utc_elapsed_seconds(p.now, rec.seen) > FEEDBACK_WINDOW.total_seconds():
        rec = None  # passes that skipped the loop: a cooling or frost-held pump
    rec = state.run = rec or FeedbackRun(p.now, p.base_c, p.now)
    if not p.delivers:
        rec.ask_k = None  # the pump gets no target, so its draw says nothing on the offset
    return _running(state, rec, p) if p.draw_kw else _stopped(state, rec, p)


def _stopped(state: LoopState, rec: FeedbackRun, p: LoopPass) -> float:
    was_running = rec.running
    if not was_running and utc_elapsed_seconds(p.now, rec.start) >= FEEDBACK_START_HOLD.total_seconds():
        rec.ask_k = None
    _learn_offset(state, rec, p.now, 0.0)
    if was_running:
        rec.start = p.now
    if rec.low:
        state.low_stop, rec.low = p.now, False
    rec.sent_c = rec.loop_c = rec.due = rec.level_kw = rec.near_at = None  # a start is an ordinary write: a cut of it is no limit of the loop's
    if p.start_c is None or utc_elapsed_seconds(p.now, rec.start) >= FEEDBACK_START_HOLD.total_seconds():
        return p.base_c
    return min(p.base_c, p.start_c if p.limits.least_c is None else max(p.start_c, p.limits.least_c))


def _running(state: LoopState, rec: FeedbackRun, p: LoopPass) -> float:
    was_running = rec.running
    _learn_offset(state, rec, p.now, p.draw_kw)
    level, short_kw = p.water_c + state.offset_k, p.aim_kw - p.draw_kw
    if not was_running:
        rec.start = p.now
    floor, least, hi = p.limits.of(rec, level)
    rec.w_c = min(max(level + FEEDBACK_K_PER_KW * short_kw, least), hi)
    out = rec.loop_c = _on_step(state, rec, p, level, floor, hi, short_kw)
    wanted = rec.w_c - level
    _note_level(rec, p, level <= min(out, p.grid.bounded(least, lo=least, hi=hi)))
    rec.ask_k = wanted if wanted * (out - level) > 0 and level >= p.limits.clear_c else 0.0
    rec.due, rec.base_c = None if p.written_c == out else out, p.base_c
    return out


def _note_level(rec: FeedbackRun, p: LoopPass, stuck: bool) -> None:
    """Hold the level a draw keeps for :data:`HELD_AFTER` over the plan with ``stuck``: no value asks the pump for less.

    The time runs to the meter's last report, not to the pass: one report of a slow meter, read at each pass, is no level.
    One stamped over :data:`METER_EVERY` ahead of the clock counts for nothing (:meth:`FeedbackRun.heard`)."""
    age = p.meter_age or timedelta(0)
    over, moved = stuck and p.draw_kw > (1 + HELD_SHARE) * p.aim_kw, abs(p.draw_kw - rec.near_kw) > HELD_SHARE * rec.near_kw
    if rec.near_at is None or moved or not (over or rec.level_kw):
        rec.near_kw, rec.near_at, rec.level_kw = p.draw_kw, p.now if over else None, None
    if over and rec.near_at is not None and age >= -METER_EVERY and p.now - max(age, timedelta(0)) - rec.near_at >= HELD_AFTER:
        rec.level_kw = p.draw_kw


def _on_step(state: LoopState, rec: FeedbackRun, p: LoopPass, level: float, floor: float, hi: float, short_kw: float) -> float:
    """The run's target on the entity's step, rounded up, or the last value where a coarse step keeps it (:meth:`FeedbackRun.placed`): only on a meter that reports often (:meth:`FeedbackRun.heard`)."""
    heard = rec.heard(p.meter_age, p.now)
    out, rec.low = p.grid.bounded(rec.w_c, lo=rec.w_c, hi=hi), False
    if rec.loop_c is None or p.now - rec.start < FEEDBACK_START_RUN:
        return out
    gap = state.coarse_gap_k(p.hyst_k, p.grid.step, p.now) if p.grid.step > FEEDBACK_DOWN_K and heard else 0.0
    return rec.placed(out, p.grid.bounded(floor, lo=floor, hi=hi), level, gap, short_kw, p.now) if gap else out


def _learn_offset(state: LoopState, rec: FeedbackRun, now: datetime, draw: float) -> None:
    """Move the offset between the reading and the pump's own by what a pump did not follow.

    A draw that went the way the last target asked says the reading is right. One that did not, or a pump that
    stopped, moves the offset the way it was asked, at most :data:`FEEDBACK_DOWN_K` in each start hold."""
    minutes = min(max(0.0, utc_elapsed_seconds(now, rec.seen)), FEEDBACK_WINDOW.total_seconds())
    ask = rec.ask_k if draw or rec.ask_k is None else FEEDBACK_DOWN_K
    if ask is not None and (not draw or ask * (draw - rec.draw_kw) <= 0):
        moved = min(max(ask, -FEEDBACK_DOWN_K), FEEDBACK_DOWN_K) * minutes / FEEDBACK_START_HOLD.total_seconds()
        state.offset_k = min(max(state.offset_k + moved, -FEEDBACK_OFFSET_K), FEEDBACK_OFFSET_K)
    rec.seen, rec.draw_kw, rec.running = now, draw, bool(draw)


def wants(state: LoopState, value: Any) -> bool:
    """Whether ``value`` is the loop's target of this pass, due however small its move."""
    return state.run is not None and state.run.due is not None and state.run.due == value


def landed(state: LoopState, value: float, replaced_c: float | None) -> bool:
    """``value`` landed: whether it was the loop's, whose run then remembers it and the record it replaces."""
    if not wants(state, value):
        return False
    rec = cast(FeedbackRun, state.run)
    if replaced_c is not None:
        rec.prev_c = replaced_c
    rec.sent_c, rec.due = value if value != rec.base_c else None, None
    return True


def cut_of(rec: FeedbackRun | None, value: Any, observed: Any) -> bool:
    """Whether ``observed`` is the controller cutting the loop write ``value``:
    a reading between the record the write replaced and the write, each end
    widened by :data:`SETPOINT_TOLERANCE`.
    """
    if rec is None or rec.sent_c is None or rec.prev_c is None or value != rec.sent_c:
        return False
    low, high = sorted((rec.prev_c, value))
    return bool(low - SETPOINT_TOLERANCE <= observed <= high + SETPOINT_TOLERANCE)


def adopt_cut(state: LoopState, value: Any, observed: Any) -> bool:
    """Whether a differing reading is the controller clamping a loop write, which the run then never passes.

    Any other reading (a person, a revert to the controller's default, a cut of today's target) ends the run. The
    limits are interface inputs 10104 (parameter 979) and 10103 (parameter 87) on the reporting install, clamping
    register 10001 (#3372 comment 6756915104); with their sensors configured the loop stays inside them."""
    rec, state.run = state.run, None
    if not cut_of(rec, value, observed):
        return False
    rec = state.run = cast(FeedbackRun, rec)
    if value > cast(float, rec.prev_c):
        rec.cut_hi_c = observed
    else:
        rec.cut_lo_c = observed
    rec.w_c, rec.sent_c = observed, None
    return True
