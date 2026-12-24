"""The pump arbiter's held record, per coordinator, and its store.

What the arbiter wrote (:class:`ArbiterState`), the power-feedback loop's
live run (:class:`FeedbackRun`), and the one persisted mapping a restart
reloads (:func:`persist_record`, :func:`load_record`). The record's readers and writers are
``pump_arbiter``'s; this module holds no decision and writes no entity.
"""

from __future__ import annotations

import asyncio
import math
from collections import deque
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.util import dt as dt_util

from . import draw_range, duty_ledger, flow_anchor, issues, pump_mode
from .const import DOMAIN
from .drift import stored_instant, utc_elapsed_seconds
from .entry_config import EntryConfig
from .inputs import source_polls, state_stamp
from .plan_step import PLAN_STEP_MINUTES
from .store import QuarantiningStore, load_mapping, save_held

if TYPE_CHECKING:
    from .pump_arbiter import SupplyWiring


#: The v6.6.12 stand-down repair, cleared wherever a record from then loads.
ISSUE_MANUAL = "pump_manual_change"
_STORE_VERSION = 1
#: 2: the duty ledger's closed rows (``log``), which an older release ignores.
_STORE_MINOR_VERSION = 2


def log_steps() -> int:
    """One day of plan steps, the decision log's length (width owned by plan_step)."""
    return 24 * 60 // PLAN_STEP_MINUTES


#: The power-feedback loop on a water set-point (R10-WATER-SETPOINT-FEEDBACK,
#: outside report #3380; R12-SEAM-actuation-feedback): a controller that
#: integrates on target minus its controlled temperature holds its draw where
#: the two are equal, so the target is that temperature plus a gain on the
#: draw error. Passes further apart than this end a run.
FEEDBACK_WINDOW = timedelta(minutes=3)
#: How long the start target is held with no draw, and how long a run's start
#: programme (about 3 minutes at a fixed speed, measured on the reporting
#: install) teaches the trim nothing.
FEEDBACK_START_HOLD = timedelta(minutes=5)
#: After a stop the loop caused, how much closer to the inlet than the gap
#: that stopped the compressor the target is held for the rest of this
#: arbiter state's life, K: two 0.1 K entity steps.
FEEDBACK_STOP_MARGIN_K = 0.2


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
    #: The controlled temperature at the last running pass.
    cv_c: float = 0.0
    running: bool = False
    #: The last value the loop sent that differs from today's target, and
    #: the record it replaced: the bracket ``hold`` reads a clamp cut in.
    sent_c: float | None = None
    prev_c: float | None = None
    #: Where the controller cut a loop write: the target never passes it.
    cut_lo_c: float | None = None
    cut_hi_c: float | None = None


@dataclass
class SampledRun(FeedbackRun):
    """A run the loop cannot serve (:func:`sampled_run`); ``cv_c`` is its inlet at the last pass."""

    #: (when, measured kW) over :data:`FEEDBACK_WINDOW`.
    samples: deque[tuple[datetime, float]] = field(default_factory=deque)
    #: When the compressor stopped under this run (:func:`_kept`).
    stopped: datetime | None = None


@dataclass
class ArbiterState:
    """Per-coordinator record: what was written, and what did not hold."""

    #: slot -> (value written, when); the ownership record, persisted.
    written: dict[str, tuple[Any, datetime]] = field(default_factory=dict)
    #: slot -> the last write a loop move dropped from ``written`` to resend
    #: (:func:`note_sent`), read while that record is missing, until a
    #: restore or release ends it; persisted with it. A loop run's reset
    #: keeps it. A write lands only once the off restore is armed, which
    #: :func:`_arm_space` no longer refuses, so no write needs to end it.
    dropped: dict[str, Any] = field(default_factory=dict)
    #: slot -> differing readings in a row; slot -> when a value the pump
    #: did not hold is sent again.
    misses: dict[str, int] = field(default_factory=dict)
    retry: dict[str, datetime] = field(default_factory=dict)
    step: dict[str, Any] | None = None
    log: deque[dict[str, Any]] = field(default_factory=lambda: deque(maxlen=log_steps()))
    #: The supply and mode writes that landed, as (when, slot, value, reason),
    #: which a closed row departing from its plan carries; never persisted.
    writes: deque[tuple[datetime, str, Any, str]] = field(default_factory=lambda: deque(maxlen=32))
    dhw_since: datetime | None = None
    last_duty: str | None = None
    loaded: bool = False
    unsubs: list[Any] = field(default_factory=list)
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    #: (step start, the supply the plan commanded for that step): written by
    #: the cycle's switch write and moved by :func:`supply_tick` (#2492).
    supply: tuple[datetime, bool] | None = None
    #: The step tick's listener and wiring; dropped only at unload, never by duty mode.
    supply_unsub: Callable[[], None] | None = None
    wiring: "SupplyWiring | None" = None
    #: The space set-point's reading when the arbiter last armed a write to
    #: it; ``None`` unknown (a restart, or the power switch read off since).
    #: A later reading that is neither this nor the write is a person's edit.
    space_before: float | None = None
    #: The space set-point read while the power switch last read off: the pump's number while off, which the
    #: entity may still show as it wakes (:func:`_arm_space`). Never persisted.
    space_off: float | None = None
    #: The last space write went out before the pump settled, so ``space_before`` is unknown until the settled
    #: entity shows it (``pump_arbiter.hold``). Never persisted.
    space_waking: bool = False
    #: The power-feedback loop's live run, and the inlet-to-target gap at
    #: which a loop-lowered target stopped the compressor (:func:`_feedback`).
    feedback: FeedbackRun | None = None
    stop_gap_k: float | None = None
    #: The same bound as a :class:`SampledRun` learns it, for that rule alone.
    sampled_gap_k: float | None = None
    #: The loop's learned sensor offset, K; memory only.
    trim_k: float = 0.0
    #: How often the power meter reports, and whether that is too seldom for the loop; memory only.
    meter: MeterRate = field(default_factory=lambda: MeterRate())
    #: A supply write ``supply_hold`` held back; the step tick retries it.
    supply_held: bool = False
    #: Until when (UTC) the learners freeze after ``supply_hold`` held a write.
    held_until: datetime | None = None
    #: A switch-on was refused in this cooling episode (the step tick retries
    #: it); ``supply_hold.ISSUE_COOLING`` is raised for it with the return off.
    cooling_asked: bool = False
    #: When ``supply_hold.return_heating`` last wrote in this cooling episode,
    #: and whether its ``ISSUE_RETURN`` is raised; never persisted.
    cooling_returned: datetime | None = None
    return_unheld: bool = False
    #: The last Control pass on a flow set-point (:func:`_pass_record`); never persisted.
    last_pass: draw_range.PassRecord | None = None
    #: The floor set-point a sweep's levels are mapped on, read at its first
    #: pass (:func:`_hold_sweep`); ``None`` outside a sweep. Never persisted.
    sweep_floor_c: float | None = None
    #: ``frost_hold``'s, never persisted: whether an OFF is held (read here), and its own record (``frost_hold.FrostRecord``).
    frost_holding: bool = False
    frost: Any = None
    #: The duty last served, the swap it read (:func:`flow_anchor.note`), the passes it settled; never persisted.
    served: flow_anchor.Served | None = None
    swaps: flow_anchor.SwapLog = field(default_factory=flow_anchor.SwapLog)
    #: The step the action was last cut or refused for, and whether its tail
    #: still owes a write (:meth:`run_tail`).
    step_cut: datetime | None = None
    step_pending: bool = False
    #: Held around one re-cut and its tail, by cycle and tick alike.
    tail_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    #: GCHV night register -> its reading before the first write; persisted.
    night_before: dict[str, int] = field(default_factory=dict)

    async def run_tail(self, tail: Callable[..., Awaitable[bool]] | None, **kwargs: Any) -> None:
        """Under ``tail_lock``: run the step tail (``None``: refused, nothing owed) and
        keep its own answer, whether a frequency or valve write is still owed (#4409)."""
        self.step_pending = tail is not None and await tail(**kwargs)


STATES: WeakKeyDictionary[Any, ArbiterState] = WeakKeyDictionary()
OWN_MODES = frozenset((pump_mode.MODE_HEAT, pump_mode.MODE_DHW, pump_mode.MODE_HEAT_DHW))
SLOTS = ("mode", "dhw_setpoint", "space_setpoint", "silent")


#: The longest usual gap between two power reports the loop runs on, s: on a return target, on a flow one, and on
#: either where the meter goes unread between its reports. The loop corrects on the last draw read, and
#: ``dev/audit/harnesses/m4_rate.py`` counts what an old one costs in compressor starts. On a return target a
#: three-minute meter costs up to five in one planned run, against two at most for a one-minute one. On a flow target
#: up to three minutes every replay starts the pump less often than :func:`sampled_run`, or on the small pump of
#: ``tests/plants.py`` as often as on a one-minute meter; a four-minute meter costs a third start there. Past either
#: limit :func:`sampled_run` serves the pump. A meter unread between its reports as a rule, past one pass a minute,
#: gets the open-loop target; one missed report and one outage change nothing.
METER_GAP_RETURN_S, METER_GAP_FLOW_S, METER_GAP_UNREAD_S = 120.0, 180.0, 60.0
#: A gap up to this much of the limit is fast, and one past the limit slow; a meter in between stays where it is.
METER_FAST_SHARE = 0.9
#: After two slow gaps in a row, how long every gap has to be fast before the loop runs again.
METER_PROOF = timedelta(hours=2)


@dataclass
class MeterRate:
    """How often the power meter reports: whether that is too seldom for the loop, and whether it goes unread in between."""

    at: datetime | None = None
    unread: bool = False
    #: The last eight gaps, s, each 0 unless the meter was unread in it; more than one too long: it goes unread as a rule.
    lost: deque[float] = field(default_factory=lambda: deque(maxlen=8))
    gone: bool = False
    #: The reports come too seldom. So until two gaps in a row were fast: a restart must not put a slow meter on the loop.
    late: bool = True
    #: The last gap, s; how many in a row were fast; the last one that was not, since two in a row were slow.
    gap: float = 0.0
    fast: int = 0
    slow_at: datetime | None = None

    def note(self, at: datetime | None, flow: bool, held: bool = False) -> None:
        """Fold a pass, the meter's last report ``at`` (``None`` unread). ``held``: ``late`` stands (:func:`note_meter`)."""
        if at is None or self.at is None or at <= self.at:
            self.unread, self.at = at is None, self.at or at
            return
        last, self.gap = self.gap, utc_elapsed_seconds(at, self.at)
        self.lost.append(self.gap if self.unread else 0.0)
        self.gone = sum(gap > METER_GAP_UNREAD_S for gap in self.lost) > 1
        self.at, self.unread = at, False
        self._prove(at, last, METER_GAP_FLOW_S if flow else METER_GAP_RETURN_S)
        if not held:
            self.late = self.slow_at is not None or self.late and self.fast < 2

    def _prove(self, at: datetime, last: float, limit: float) -> None:
        """Count the fast gaps, and date the last that was not once two in a row, ``last`` and this one, were slow."""
        self.fast = self.fast + 1 if self.gap <= METER_FAST_SHARE * limit else 0
        if min(last, self.gap) > limit or self.slow_at is not None and not self.fast:
            self.slow_at = at
        elif self.slow_at is not None and utc_elapsed_seconds(at, self.slow_at) >= METER_PROOF.total_seconds():
            self.slow_at = None


#: The rule for a :class:`SampledRun`: how far its target moves per minute outside the deadband, K, and the deadband on
#: the draw error, this share of the planned level or of the band's floor where the plan asks less.
SAMPLED_RATE_K_PER_MIN = 0.2
SAMPLED_DEADBAND_SHARE = 0.1


def sampled_pace(held: ArbiterState) -> bool:
    """Whether a pass is :func:`sampled_run`'s, by :func:`note_meter`. A run does not outlive a change of rule."""
    sampled = held.meter.late and not held.meter.gone
    if held.meter.gone or isinstance(held.feedback, SampledRun) is not sampled:
        held.feedback = None
    return sampled


def sampled_run(
    held: ArbiterState, now: datetime, base: float, inlet: float | None, power: float | None, stopped: bool,
) -> tuple[SampledRun, float] | None:
    """A pass of the rule for an install the loop cannot serve (:func:`sampled_pace`), the one the loop replaced: the
    run and the minutes since its last pass, or ``None`` where today's target ``base`` is written.

    The target is not re-anchored to the inlet at each pass, so an old reading cannot jump it: it moves by
    :data:`SAMPLED_RATE_K_PER_MIN` against the error between the draw averaged over :data:`FEEDBACK_WINDOW` and the
    planned level (:func:`sampled_nudge`). A run's first :data:`FEEDBACK_START_HOLD` writes ``base``. A stop keeps the
    run for one window; a longer one, a gap in the passes, an unread meter or inlet ends it. The inlet is the return's
    first fresh rung on a flow target too, not the supply its controller holds (#4402, open there).
    """
    if inlet is None:
        held.feedback = None
        return None
    rec = held.feedback if isinstance(held.feedback, SampledRun) else None
    if rec is not None and utc_elapsed_seconds(now, rec.seen) > FEEDBACK_WINDOW.total_seconds():
        rec = None  # passes that skipped the loop: a cooling or switched-off pump
    if power is None or (stopped and not _kept(rec, now)):
        if rec is not None and rec.running:
            _sampled_stop(held, rec, inlet, base)
        held.feedback = SampledRun(now, base, now)
        return None
    rec = held.feedback = rec or SampledRun(now, base, now)
    rec.cv_c, minutes = inlet, _sampled(held, rec, now, None if stopped else power, inlet, base)
    if utc_elapsed_seconds(now, rec.start) < FEEDBACK_START_HOLD.total_seconds():
        rec.w_c, rec.sent_c = base, None
        return None
    return rec, minutes


def _sampled(held: ArbiterState, rec: SampledRun, now: datetime, power: float | None, inlet: float, base: float) -> float:
    """Fold one pass into ``rec``'s window, a stopped one (``power`` None) as zero
    draw, noting the stop once; the minutes since the last pass."""
    if power is None and rec.running:
        _sampled_stop(held, rec, inlet, base)
        rec.stopped = now
    elif power is not None:
        rec.stopped = None
    rec.samples.append((now, power or 0.0))
    while utc_elapsed_seconds(now, rec.samples[0][0]) > FEEDBACK_WINDOW.total_seconds():
        rec.samples.popleft()
    minutes = max(0.0, utc_elapsed_seconds(now, rec.seen)) / 60.0
    rec.running, rec.seen = power is not None, now
    return minutes


def _kept(rec: SampledRun | None, now: datetime) -> bool:
    """A stop keeps ``rec`` and its target for one window (D16-s2-04)."""
    return rec is not None and (rec.running or rec.stopped is not None and (
        utc_elapsed_seconds(now, rec.stopped) <= FEEDBACK_WINDOW.total_seconds()))


def sampled_nudge(rec: SampledRun, planned: float, floor: float, minutes: float) -> float:
    """``rec.w_c`` moved against the draw error, or held inside the deadband."""
    error = sum(kw for _at, kw in rec.samples) / len(rec.samples) - planned
    if abs(error) <= SAMPLED_DEADBAND_SHARE * max(planned, floor):
        return rec.w_c
    return rec.w_c - math.copysign(SAMPLED_RATE_K_PER_MIN * minutes, error)


def _sampled_stop(held: ArbiterState, rec: SampledRun, inlet: float, base: float) -> None:
    """A run stopped under a loop target below today's: the gap it stopped at bounds the target from then on.

    ``inlet`` is the one read after the stop, so the gap can come out too small, and the target then stays too high
    (#4403, open for :func:`sampled_run`)."""
    if rec.sent_c is None or rec.sent_c >= base:
        return
    gap = inlet - rec.sent_c
    held.sampled_gap_k = gap if held.sampled_gap_k is None else min(held.sampled_gap_k, gap)


def bound_terms(held: ArbiterState, rec: FeedbackRun, cv: float) -> tuple[float, float | None]:
    """What each rule adds to its lower bound at ``cv``, K, and the stop gap it learned. The loop's: the rise since the
    last pass (a falling draw raises a return) and a negative trim; a :class:`SampledRun`'s: nothing."""
    if isinstance(rec, SampledRun):
        return 0.0, held.sampled_gap_k
    return max(0.0, cv - rec.cv_c) + min(held.trim_k, 0.0), held.stop_gap_k


def meter_report(hass: Any, config: Any, now: datetime) -> datetime | None:
    """When the readable power meter last reported: its own stamp for a source that polls, this pass for
    one that reports on change, whose unchanged value is a reading (``inputs.source_polls``)."""
    entity = str(EntryConfig.from_mapping(config).heat_pump_power_entity)
    state = hass.states.get(entity)
    return state_stamp(state) if source_polls(hass, entity, state) else now


def note_meter(
    held: ArbiterState, hass: Any, config: Any, now: datetime, power: float | None, floor: float, flow: bool, cv: float | None,
) -> bool | None:
    """Fold the power meter's last report into its pace; whether the compressor runs, ``None`` where the meter is unread.

    A change of rule under a running compressor can stop it, so the pace moves only on a pass that reads the compressor
    standing: a run a restart fell into keeps :func:`sampled_run` to its end. Two things end the loop at once, and it
    comes back the same way: a last report older than :data:`FEEDBACK_WINDOW`, kept or gone, which is no draw to correct
    on, and a return target whose controlled temperature ``cv`` is not read."""
    running = None if power is None else power >= floor
    held.meter.note(None if power is None else meter_report(hass, config, now), flow, running is not False)
    stale = held.meter.at is not None and utc_elapsed_seconds(now, held.meter.at) > FEEDBACK_WINDOW.total_seconds()
    if stale or cv is None and not flow:
        held.meter.late = True
    return running


def loop_run(held: ArbiterState, now: datetime, base: float, read: bool) -> FeedbackRun | None:
    """The loop's run on a pass whose power meter was ``read`` or not; ``None`` where none is known, or on a meter unread as a rule.

    A run stands while its last reading is at most :data:`FEEDBACK_WINDOW` old. An unread meter proves
    neither a draw nor a stop, so it keeps that run and starts none: past the window,
    and before the first reading, the caller writes today's target.
    """
    rec = held.feedback
    if rec is None or not 0.0 <= utc_elapsed_seconds(now, rec.seen) <= FEEDBACK_WINDOW.total_seconds():
        rec = held.feedback = FeedbackRun(now, base, now) if read and not held.meter.gone else None
    return rec


def note_reading(held: ArbiterState, rec: FeedbackRun, now: datetime, running: bool | None, cv: float, base: float) -> float:
    """Fold a pass's meter into the run, ``running`` ``None`` unread; the minutes since the last reading."""
    minutes = utc_elapsed_seconds(now, rec.seen) / 60.0
    if running is None:
        return minutes
    rec.seen = now
    if running != rec.running:
        if rec.running:
            note_stop(held, rec, base)
        rec.running, rec.start, rec.cv_c = running, now, cv
    return minutes


def note_sent(held: ArbiterState, rec: FeedbackRun, out: float | None, base: float | None) -> None:
    """Send a loop target whenever it moves; remember it and what it replaces.

    ``_write`` skips a value within :data:`SETPOINT_TOLERANCE` of its record,
    which keeps a held target silent. A loop move is smaller than that, and
    skipped it would leave the controller on a value up to the tolerance
    from the loop's: enough past the inlet to stop a running compressor
    (``pump_arbiter.FEEDBACK_DOWN_K``), or to stall the wind-down. So a target that
    moves at all drops the record, and an equal one is still not sent. The
    dropped record is the run's ``prev_c``, the bracket ``pump_arbiter._cut_of``
    reads. It is also ``held.dropped`` until a restore ends it: still the
    arbiter's last write, which the off restore's own-write check reads
    (``pump_arbiter._arm_space``) after the run that dropped it has ended.
    """
    recorded = held.written.get("space_setpoint")
    if out is None or (recorded is not None and recorded[0] == out):
        return
    if recorded is not None:
        rec.prev_c = held.dropped["space_setpoint"] = recorded[0]
    rec.sent_c = out if out != base else None
    held.written.pop("space_setpoint", None)


def note_stop(held: ArbiterState, rec: FeedbackRun, base: float) -> None:
    """A run stopped under a loop target below today's: the loop caused it.

    The gap from the last running pass's controlled temperature to the target
    bounds the target from then on, :data:`FEEDBACK_STOP_MARGIN_K`
    closer to it, so a controller whose
    stop hysteresis is smaller than assumed restarts at most once.
    """
    if rec.sent_c is None or rec.sent_c >= base:
        return
    gap = rec.cv_c - rec.sent_c
    held.stop_gap_k = gap if held.stop_gap_k is None else min(held.stop_gap_k, gap)


#: GCHV night-mode registers 518/519 as hour then minute per register (#1913).
NIGHT_KEYS = {
    "night_start_hour": "start_hour",
    "night_start_minute": "start_minute",
    "night_end_hour": "end_hour",
    "night_end_minute": "end_minute",
}


def state_for(coord: Any) -> ArbiterState:
    held = STATES.get(coord)
    if held is None:
        held = ArbiterState()
        STATES[coord] = held
    return held


def store_of(hass: Any, entry_id: str) -> QuarantiningStore[dict[str, Any]]:
    """The record's store for one config entry."""
    return QuarantiningStore(
        hass,
        _STORE_VERSION,
        f"{DOMAIN}_{entry_id}_pump_duty",
        minor_version=_STORE_MINOR_VERSION,
        naive_zone=dt_util.DEFAULT_TIME_ZONE,  # load's zone
    )


async def persist_record(held: ArbiterState, store: QuarantiningStore[dict[str, Any]], owner: Any) -> None:
    """Save ``held``'s persisted slots to ``store``; a failure is held per
    ``owner`` (the config entry) by :func:`store.save_held`, never raised."""
    await save_held(owner, "the pump duty record", lambda: store.async_save({
        "written": {k: [v, at.isoformat()] for k, (v, at) in held.written.items()},
        "dropped": dict(held.dropped),
        "night_before": dict(held.night_before),
        "log": list(held.log),
    }))


async def load_record(
    held: ArbiterState, open_store: Callable[[], QuarantiningStore[dict[str, Any]]], hass: Any,
) -> None:
    """Restore the ownership record and the duty ledger's closed rows once, so
    a restart keeps what it wrote; ``open_store`` is called only on that first load."""
    if held.loaded:
        return
    held.loaded = True
    store = open_store()
    raw = await load_mapping(store, "the pump duty record")
    if raw is None:
        return
    if raw.get("manual"):
        issues.clear_issue(hass, ISSUE_MANUAL)
    written = raw.get("written")
    for slot, pair in written.items() if isinstance(written, dict) else ():
        try:
            value, at = pair[0], stored_instant(pair[1], dt_util.DEFAULT_TIME_ZONE)
        except (TypeError, KeyError, IndexError):
            continue
        if at is not None and writable(slot, value):
            held.written[slot] = (value, at)
    held.dropped = _restored_slots(raw.get("dropped"), (*SLOTS, *NIGHT_KEYS))
    held.night_before = _restored_slots(raw.get("night_before"), NIGHT_KEYS)
    log = raw.get("log")
    rows = (duty_ledger.restored_row(r, f"log/{i}", store.bounded, dt_util.DEFAULT_TIME_ZONE)
            for i, r in enumerate(log if isinstance(log, list) else ()))
    held.log.extend(r for r in rows if r is not None)


def _restored_slots(raw: Any, slots: Any) -> dict[str, Any]:
    """A stored slot map, each entry one the arbiter could have written to a slot of ``slots``."""
    return {k: v for k, v in raw.items() if k in slots and writable(k, v)} if isinstance(raw, dict) else {}


def writable(slot: str, value: Any) -> bool:
    """Whether ``value`` is one the arbiter could have written to ``slot``.

    A restored record is compared and rewritten on every pass, so one of any
    other shape raised there on every cycle (D1-s3-03). A night register
    holds a clock field: an hour past 23 or a minute past 59 was never written.
    """
    if slot == "mode":
        return isinstance(value, str) and value in OWN_MODES
    if slot == "silent":
        return value is True or value is False
    if slot in NIGHT_KEYS:
        top = 23 if slot.endswith("_hour") else 59
        return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= top
    return slot in SLOTS and isinstance(value, (int, float)) and not isinstance(value, bool)
