"""The pump arbiter's held record, per coordinator, and its store.

What the arbiter wrote (:class:`ArbiterState`), the power-feedback loop's
live run (:class:`FeedbackRun`), and the one persisted mapping a restart
reloads (:func:`persist_record`, :func:`load_record`). The record's readers and writers are
``pump_arbiter``'s; this module holds no decision and writes no entity.
"""

from __future__ import annotations

import asyncio
from collections import deque
from collections.abc import Awaitable, Callable, Iterable
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, cast
from weakref import WeakKeyDictionary

from homeassistant.util import dt as dt_util

from . import draw_range, duty_ledger, flow_anchor, issues, pump_mode
from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    DOMAIN,
)
from .drift import not_ahead, stored_instant, utc_elapsed_seconds, utc_shift
from .inputs import state_age
from .plan_step import PLAN_STEP_MINUTES
from .store import QuarantiningStore, load_mapping, save_held
from .tank_memory import probe_readings
from .write_record import Standing

if TYPE_CHECKING:
    from .inputs import InputReader
    from .pump_arbiter import SupplyWiring
    from .thermal_model import ThermalState


#: The v6.6.12 stand-down repair, cleared wherever a record from then loads.
ISSUE_MANUAL = "pump_manual_change"
_STORE_VERSION = 1
#: 2: the duty ledger's closed rows (``log``), which an older release ignores.
_STORE_MINOR_VERSION = 2


def log_steps() -> int:
    """One day of plan steps, the decision log's length (width owned by plan_step)."""
    return 24 * 60 // PLAN_STEP_MINUTES


#: The sensors :func:`live_state` lays over the cycle's state.
LIVE_KEYS = (CONF_BUFFER_TANK_TEMP_ENTITY, CONF_DHW_TEMP_ENTITY, CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY)


def live_state(state: "ThermalState", reader: "InputReader", one_store: bool, read_lower: bool) -> "ThermalState":
    """``state`` with each of :data:`LIVE_KEYS` that reads well now, the tanks by the cycle's own rule (:func:`tank_memory.probe_readings`)."""
    buffer, dhw, room, outdoor = [reader.read(key) for key in LIVE_KEYS]
    dhw, buffer = probe_readings(one_store, dhw, buffer, read_lower)
    live: dict[str, Any] = {"buffer_tank_temperature": buffer.ok_value, "dhw_temperature": dhw.ok_value, "room_temperature": room.ok_value, "outdoor_temperature": outdoor.ok_value}
    return replace(state, **{name: value for name, value in live.items() if value is not None})


@dataclass
class LiveRead:
    """The last :func:`live_state`, kept while its ``key`` (minute, the cycle state's values, the probe rule, sensor states) stays equal.

    One cycle asks for the arbiter's inputs some two dozen times. A sensor's change is a new state object and
    a reading's age is judged by the minute, so nothing kept here is older than the watchdog's own step.
    """

    key: Any = None
    state: Any = None

    def at(self, key: Any, build: "Callable[[], ThermalState]") -> "ThermalState":
        """The kept state, built anew when ``key`` moved."""
        if key != self.key:
            self.key, self.state = key, build()
        return cast("ThermalState", self.state)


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
    #: Where the controller cut a loop write: the target never passes it.
    cut_lo_c: float | None = None
    cut_hi_c: float | None = None

    def heard(self, meter: Any, now: datetime) -> bool:
        """Whether the power entity reports often enough to keep a value on (#5064): no two of its reports, nor the last one and
        now, over :data:`METER_EVERY` apart for that long. An older one may hide a stop, and a value kept after each report of
        a slow meter and let go in between swings the set-point. An entity without an instant counts as often."""
        age = state_age(meter, now)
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
class ArbiterState:
    """Per-coordinator record: what was written, and what did not hold."""

    #: slot -> (value written, when); the ownership record, persisted.
    written: dict[str, tuple[Any, datetime]] = field(default_factory=dict)
    #: slot -> the last write a loop move replaced in ``written``
    #: (:func:`_note_sent`), read while that record is missing, until a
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
    #: The wiring is the coordinator's bound methods and :data:`STATES` is weak-keyed
    #: by it: until ``pump_arbiter.release`` drops it the record pins its key (#4462).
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
    #: The power-feedback loop's live run, and what the sensor and the pump's own reading differ by, K
    #: (``pump_arbiter._learn_offset``): it belongs to the sensors, so it outlives the run; never persisted.
    feedback: FeedbackRun | None = None
    offset_k: float = 0.0
    #: The set-point the last heating pass with a planned level worked out, °C; never persisted.
    fitted_c: float | None = None
    #: When the pump stopped on a :attr:`FeedbackRun.low` value; persisted.
    low_stop: datetime | None = None
    #: A supply write ``supply_hold`` held back; the step tick retries it.
    supply_held: bool = False
    #: The last supply write, asked for until it arrived; the step tick sends it again (D16-s2-02).
    supply_told: Standing = field(default_factory=Standing)
    held_at: datetime | None = None  # the last instant (UTC) a write was held (:meth:`end_hold`); never persisted
    #: Where the interval the fabric learners last closed opened (``coordinator._learning_frozen``); never persisted.
    interval_from: datetime | None = None
    #: A switch-on was refused in this cooling episode (the step tick retries
    #: it); ``supply_hold.ISSUE_COOLING`` is raised for it with the return off.
    cooling_asked: bool = False
    #: When ``supply_hold.return_heating`` last wrote in this cooling episode,
    #: and whether its ``ISSUE_RETURN`` is raised; never persisted.
    cooling_returned: datetime | None = None
    return_unheld: bool = False
    #: The entity whose writes the load before this one said the pump ignores, until a pass judges it; never persisted.
    ignored: str | None = None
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
    live: LiveRead = field(default_factory=LiveRead)
    #: The step the action was last cut or refused for, and whether its tail
    #: still owes a write (:meth:`run_tail`).
    step_cut: datetime | None = None
    step_pending: bool = False
    #: The places of the tail's writers that owe, and whether the run about to start is that step's again
    #: (``pump_arbiter.run_writers``).
    owing: set[int] = field(default_factory=set)
    again: bool = False
    #: Held around one re-cut and its tail, by cycle and tick alike.
    tail_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    #: :data:`OWN_VALUE_SLOTS` slot -> its reading before the first write; persisted.
    night_before: dict[str, Any] = field(default_factory=dict)

    def coarse_gap_k(self, hyst_k: float | None, step_k: float, now: datetime) -> float:
        """How far the water may rise over a value the loop keeps on a coarse step, K (#5064); 0 keeps none.

        Half a sensor step short of the start hysteresis read, which the pump is taken to stop at too, and 0 where step and
        sensor cannot resolve it. 0 where it is not read, since the pump may then stop on each value kept, and for a day after
        it stopped on one all the same (:attr:`low_stop`): it stops nearer its set-point than it starts, and would again."""
        if hyst_k is None or self.low_stop is not None and timedelta(0) <= now - self.low_stop < LOW_STOP_FOR:
            return 0.0
        return hyst_k - SENSOR_STEP_K / 2 if hyst_k > max(step_k, SENSOR_STEP_K) else 0.0

    @property
    def supply_owed(self) -> bool:
        """Whether the last supply write is still to arrive."""
        return self.supply_told.asked is not None and not self.supply_told.under_way

    def end_hold(self, now: datetime | None = None) -> None:
        """No supply write is held any more, landed or dead: one that was, was held until ``now``."""
        if self.supply_held:
            self.held_at, self.supply_held = dt_util.as_utc(now or dt_util.now()), False

    def departed(self) -> datetime | None:
        """The last instant a write was held: now while one is."""
        return dt_util.utcnow() if self.supply_held else self.held_at

    def keep_own(self, slot: str, reading: Any) -> None:
        """Before the first write to one of :data:`OWN_VALUE_SLOTS`: keep what it reads, for the release to return
        (D16-s3-01, D16-s3-05). An unread silent switch is kept as not silent, an unread register not at all."""
        if slot in OWN_VALUE_SLOTS and slot not in self.written and slot not in self.night_before:
            reading = False if reading is None and slot == "silent" else reading
            if reading is not None:
                self.night_before[slot] = reading

    def returned(self, slot: str) -> None:
        """``slot`` has its own value back: nothing is owed there and nothing held."""
        del self.night_before[slot]
        self.drop((slot,))

    def drop(self, slots: Iterable[str]) -> None:
        """Stop holding ``slots``: their write records go."""
        for slot in slots:
            self.written.pop(slot, None)

    def waiting(self, slot: str, now: datetime, wait: timedelta) -> bool:
        """Whether ``slot``'s retry is not due. One further off than ``wait``, its length, is counted from now:
        the clock was set back since it was stamped."""
        due = self.retry.get(slot)
        if due is None:
            return False
        due = self.retry[slot] = utc_shift(cast(datetime, not_ahead(utc_shift(due, -wait), now)), wait)
        return utc_elapsed_seconds(now, due) < 0

    def miss(self, slot: str) -> int:
        """The pump does not hold ``slot``: its record goes, to be written again; the misses in a row."""
        del self.written[slot]
        self.misses[slot] = self.misses.get(slot, 0) + 1
        return self.misses[slot]

    def own_space_write(self) -> Any:
        """The arbiter's own last space write, or ``None``: its record, else the one a loop move replaced
        (``pump_arbiter._note_sent``), which ``dropped`` keeps across the run's end and an Off (:meth:`forget`)."""
        record = self.written.get("space_setpoint")
        return record[0] if record is not None else self.dropped.get("space_setpoint")

    def forget(self) -> None:
        """Let go of the pump: every record goes, the hot-water lease too, but the arbiter's own last space write.

        That value stays on ``dropped`` until a restore replaces it on the
        entity (``pump_arbiter._space_restored``). With no baseline armed, Off
        writes nothing there, so the entity still reads the optimizer's number.
        The arm after On must not take it as the person's (``pump_arbiter._arm_space``).
        """
        own = self.own_space_write()
        self.written, self.misses, self.retry, self.space_before, self.dhw_since = {}, {}, {}, None, None
        self.dropped = {} if own is None else {"space_setpoint": own}

    async def run_tail(self, tail: Callable[..., Awaitable[bool]] | None, **kwargs: Any) -> None:
        """Under ``tail_lock``: run the step tail (``None``: refused, nothing owed) and
        keep its own answer, whether a frequency or valve write is still owed (#4409)."""
        self.step_pending = tail is not None and await tail(**kwargs)


STATES: WeakKeyDictionary[Any, ArbiterState] = WeakKeyDictionary()
OWN_MODES = frozenset((pump_mode.MODE_HEAT, pump_mode.MODE_DHW, pump_mode.MODE_HEAT_DHW))
SLOTS = ("mode", "dhw_setpoint", "space_setpoint", "silent")


#: GCHV night-mode registers 518/519 as hour then minute per register (#1913).
NIGHT_KEYS = {
    "night_start_hour": "start_hour",
    "night_start_minute": "start_minute",
    "night_end_hour": "end_hour",
    "night_end_minute": "end_minute",
}
#: The slots a release returns to what each read before the first write (``ArbiterState.night_before``).
OWN_VALUE_SLOTS = ("silent", *NIGHT_KEYS)


ISSUE_IGNORED = "pump_write_ignored"


def keep_ignored(held: ArbiterState, hass: Any, entry_id: str | None, controls: bool) -> None:
    """Under control, what the load before said of an ignored write stands until :func:`judge_ignored`, over a pass that writes nothing too."""
    if controls and issues.keep(hass, ISSUE_IGNORED, entry_id):
        held.ignored = issues.placeholder(hass, ISSUE_IGNORED, entry_id, "entity") or ""


def judge_ignored(held: ArbiterState, hass: Any, entry_id: str | None, taken: set[Any], written: list[Any]) -> None:
    """Take the kept notice down once its entity is ``taken``, or none the settings have ``written``."""
    if held.ignored is not None and not held.retry and (held.ignored in taken or held.ignored not in written):
        held.ignored = None
        issues.clear_issue(hass, ISSUE_IGNORED, entry_id)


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
    await save_held(owner, "the pump duty record", lambda: store.async_save(lambda: {
        "written": {k: [v, at.isoformat()] for k, (v, at) in held.written.items()},
        "dropped": dict(held.dropped),
        "night_before": dict(held.night_before),
        "low_stop": held.low_stop and held.low_stop.isoformat(),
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
    held.night_before = _restored_slots(raw.get("night_before"), OWN_VALUE_SLOTS)
    held.low_stop = stored_instant(raw.get("low_stop"), dt_util.DEFAULT_TIME_ZONE)
    if "silent" in held.written:  # an earlier release wrote it and kept no own value: returned not silent
        held.night_before.setdefault("silent", False)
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
