"""Documented events for what an owner wants to be told about (R9-UX-4, #1795).

The coordinator already publishes every signal an owner would want a message
for. This module listens to each update, reads the typed ``Payload`` and fires
one Home Assistant event per occurrence, so an automation (the shipped
``notifications`` blueprint, or the owner's own) picks the target, the events
and the quiet hours. There is no option field and no coordinator line: the
module subscribes with ``async_add_listener`` where the entry stores its
coordinator.

An occurrence is a rising edge. Each detector names the occurrences present in
a payload, each with a key; the event fires when the key differs from the one
last sent, and a detector that sees its signal gone forgets the key so the next
occurrence fires. A payload that does not carry a detector's signal at all
leaves its state alone, so a light payload neither fires nor re-arms. What was
sent is written to a store after each change and read back at setup, so a
restart does not announce a standing condition again. A receipt already held
when the store is first created is adopted silently: an upgrade must not
announce last month's receipt as news.

What the owner is told of all this, and of the notices in Repairs, goes out as
one more event, ``heatpump_optimizer_message``, in the owner's language: which,
how urgent and how grouped is the table in ``messages``. :class:`Outbox` keeps
what was told until the occurrence has ended, so nothing is told twice and the
end of quiet hours can ask for what still stands.

The cold alarm is raised here too: ``cold_watch`` holds its rule, this module
its state, in the same store.
"""
from __future__ import annotations

import math
import time
from collections.abc import Callable, Container, Coroutine, Iterable, Mapping
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple, TypedDict

from homeassistant.core import CoreState, Event, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.translation import async_get_cached_translations, async_get_translations
from homeassistant.util import dt as dt_util

from .const import DOMAIN, ECONOMY_MIN_TEMP_WIDENING, INPUT_MAX_AGE_MINUTES, MODE_ECONOMY, SOLVING_MODES
from .drift import stored_instant, utc_elapsed_seconds
from .entry_config import EntryConfig, two_zone_from_config
from . import cold_watch, issues, messages, plan_breach, plan_rows, quiet_windows, rooms, tank_memory
from .payload import InputProblem, Payload
from .issues import set_issue
from .thermal_model import ThermalParameters, dhw_enabled_from_config
from .wood_fuel import saving_includes_wood
from .zone_groups import sensor_tells, unheated_rooms
from .zone_solver import widened_floor
from .store import QuarantiningStore, load_mapping, save_held

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

NOTIFIER_STORE_VERSION = 1
EVENT_MONTHLY_RECEIPT = f"{DOMAIN}_monthly_receipt"
EVENT_COMFORT_AT_RISK = f"{DOMAIN}_comfort_at_risk"
EVENT_INPUT_STALE = f"{DOMAIN}_input_stale"
EVENT_PLAN_STALE = f"{DOMAIN}_plan_stale"
EVENT_MANUAL_PLAN_RELEASED = f"{DOMAIN}_manual_plan_released"

#: The data each event carries, in the order ``docs/automations.md`` lists it.
#: What an event fires is exactly these keys, filled from its occurrence, but
#: an ``OPTIONAL_EVENT_DATA`` key the occurrence leaves out is absent.
EVENT_DATA: dict[str, tuple[str, ...]] = {
    EVENT_MONTHLY_RECEIPT: (
        "entry_id", "month", "total_sek", "saving_sek", "saving_pct", "currency",
        "saving_old_basis", "saving_includes_wood", "saving_below_meter_floor",
        "saving_wood_cost",
    ),
    EVENT_COMFORT_AT_RISK: (
        "entry_id", "predicted_min_c", "at", "floor_c",
        "peak_guard_suppressing", "cause",
    ),
    EVENT_INPUT_STALE: ("entry_id", "input", "age_minutes", "max_age_minutes"),
    EVENT_PLAN_STALE: ("entry_id", "age_minutes"),
    EVENT_MANUAL_PLAN_RELEASED: (
        "entry_id", "channel", "steps", "reason", "expires_at",
    ),
}

#: Event keys fired only where the occurrence sets them: absent, never null,
#: on a house the key does not describe (no wood).
OPTIONAL_EVENT_DATA = frozenset({"saving_wood_cost"})


def _event_data(event: str, fields: Mapping[str, Any]) -> dict[str, Any]:
    """What ``event`` fires: its ``EVENT_DATA`` keys from ``fields``, an
    ``OPTIONAL_EVENT_DATA`` key only where ``fields`` sets it."""
    return {k: fields.get(k) for k in EVENT_DATA[event] if k in fields or k not in OPTIONAL_EVENT_DATA}


#: One sentence of a message: its text's key under ``exceptions`` and the text's placeholders.
Sentence = tuple[str, dict[str, str]]


class Occurrence(NamedTuple):
    """One thing worth an event: its type, the key naming this occurrence, its data, and the sentences that tell it."""

    event: str
    key: str
    data: dict[str, Any]
    told: tuple[Sentence, ...] = ()
    #: too little to start a message with: the plan rides its floor, trading tenths of a degree
    slight: bool = False
    #: nothing to tell: the plan holds the floor in force then, though it goes under the payload's
    kept: bool = False


#: Occurrences by id, or ``None`` when the payload does not carry the signal.
Detected = dict[str, Occurrence] | None


def _monthly_receipt(data: Payload) -> Detected:
    insight = data.get("insight")
    if insight is None:
        return None
    report = insight.get("monthly_report")
    if not report or not isinstance(month := report.get("month"), str):
        return None
    saving = next(
        (m for m in data.get("savings_months", []) if m.get("month") == month), None
    )
    fields = {
        "month": month,
        "total_sek": report.get("total_sek"),
        "saving_sek": saving.get("savings_sek") if saving else None,
        "saving_pct": saving.get("savings_pct") if saving else None,
        "currency": data.get("currency"),
        # What the card states beside the figure: a month on a retired reference
        # has no saving, and with wood configured the saving includes its heat
        # and not its cost.
        "saving_old_basis": bool(saving and saving.get("old_basis")),
        "saving_includes_wood": saving_includes_wood(data),
        # The reference booked under the meter floor: no saving, and why.
        "saving_below_meter_floor": bool(saving and saving.get("below_meter_floor")),
        # With wood configured, whether firewood's estimated cost is subtracted:
        # the month row's own label (``ledger.MonthlyLedger._fuel_columns``), never
        # the price in force now, which may postdate the month.
        **({} if (wood_cost := (saving or {}).get("saving_wood_cost")) is None
           else {"saving_wood_cost": wood_cost}),
    }
    return {"receipt": Occurrence(EVENT_MONTHLY_RECEIPT, month, fields, _receipt_told(fields))}


def _receipt_told(fields: Mapping[str, Any]) -> tuple[Sentence, ...]:
    """The receipt's sentences: the cost with the saving where one is stated, then what the saving does not count."""
    saving, share, wood = fields["saving_sek"], fields["saving_pct"], fields.get("saving_wood_cost")
    amounts = {"month": fields["month"], "total": f"{fields['total_sek'] or 0.0:.0f}", "currency": str(fields["currency"] or "")}
    if saving is None:
        told = [("message_receipt_cost", amounts)]
    else:
        amounts["saving"] = f"{abs(saving):.0f} {amounts['currency']}" + ("" if share is None else f" ({abs(share):.0f} %)")
        told = [("message_receipt_saving" if saving >= 0.0 else "message_receipt_dearer", amounts)]
    if saving is not None and wood == "estimated":
        told.append(("message_receipt_wood_estimated", {}))
    elif fields["saving_includes_wood"] and wood == "not_counted":
        told.append(("message_receipt_wood_not_counted", {}))
    if fields["saving_below_meter_floor"]:
        told.append(("message_receipt_below_meter", {}))
    return tuple(told)


#: The comfort floors in force at an instant, °C (``coordinator.comfort_floors_c``).
FloorsAt = Callable[[datetime], tuple[float, ...]]


def _held_floor(data: Payload, floors_at: FloorsAt | None, at: str, floor: float) -> float:
    """The floor the plan keeps at ``at``, never above the payload's ``floor``: away's or a holiday date's there, Economy's
    widening of it in that mode; ``floor`` itself where nothing lowers it."""
    if floors_at is None or (when := dt_util.parse_datetime(at)) is None:
        return floor
    held = min(floor, floors_at(dt_util.as_local(when))[0])
    return widened_floor(held, (ECONOMY_MIN_TEMP_WIDENING,)) if data.get("mode") == MODE_ECONOMY else held


def _comfort(data: Payload, floors_at: FloorsAt | None = None) -> Detected:
    """The event by the payload's floor; what is said of it by the floor ``floors_at`` says the plan keeps then."""
    floor, horizon = data.get("min_temperature"), plan_rows.horizon_of(data)
    if floor is None or "horizon" not in data:
        return None
    cold = [
        (float(room), at, why)
        for at, room, why in zip(horizon.get("t", ()), horizon.get("room", ()), horizon.get("space_reason", ()))
        if isinstance(room, (int, float))
    ]
    if not cold:
        return {}
    low, when, cause = min(cold, key=lambda step: step[0])
    if low >= floor:
        return {}
    held = _held_floor(data, floors_at, when, floor)
    return {"comfort": Occurrence(EVENT_COMFORT_AT_RISK, "at_risk", {
        "predicted_min_c": round(low, 1),
        "at": when,
        "floor_c": floor,
        "peak_guard_suppressing": bool(data.get("peak_guard_suppressing")),
        "cause": cause or None,
    }, (("message_comfort", {"low": f"{low:.1f}", "floor": f"{held:.1f}", "time": _clock(when)}),),
        held - low < plan_breach.NOTICE_ABOVE_K, low >= held)}


def _clock(at: Any) -> str:
    """The wall time of a payload's instant, or the instant as it stands where it is none."""
    when = dt_util.parse_datetime(at) if isinstance(at, str) else None
    return str(at) if when is None else dt_util.as_local(when).strftime("%H:%M")


def _inputs(data: Payload) -> Detected:
    problems = data.get("input_problems")
    if problems is None:
        return None
    return {
        f"input_stale:{p.get('input')}": Occurrence(EVENT_INPUT_STALE, "stale", {
            "input": p.get("input"),
            "age_minutes": p.get("age_minutes"),
            "max_age_minutes": p.get("max_age_minutes"),
        }, (_input_told(p),))
        for p in problems if p.get("problem") == "stale"
    }


def _entity_of(problem: InputProblem) -> dict[str, str]:
    return {"entity": str(problem.get("entity_id") or problem.get("input"))}


def _input_told(problem: InputProblem) -> Sentence:
    """A stale input's sentence; an age no clock can tell (a stamp ahead of it) has one of its own."""
    age, entity = problem.get("age_minutes"), _entity_of(problem)
    if age is None:
        return "message_input_ahead", entity
    return "message_input_stale", {**entity, "age": f"{age:.0f}"}


def _still_silent(data: Payload, told: Container[str]) -> dict[str, Occurrence]:
    """The inputs the owner was told of as stale that have another problem now: a restart reads a dead sensor as unavailable."""
    return {oid: Occurrence(EVENT_INPUT_STALE, "stale", {}, (("message_input_silent", _entity_of(p)),))
            for p in data.get("input_problems") or () if (oid := f"input_stale:{p.get('input')}") in told}


def _plan(data: Payload) -> Detected:
    stale = data.get("plan_stale")
    if stale is None:
        return None
    if not stale:
        return {}
    return {"plan_stale": Occurrence(EVENT_PLAN_STALE, "stale", {
        "age_minutes": data.get("plan_age_minutes"),
    }, (("message_plan_stale", {"age": f"{data.get('plan_age_minutes') or 0.0:.0f}"}),))}


def _manual(data: Payload) -> Detected:
    plan = data.get("manual_plan")
    if plan is None:  # in force it is published by every solving mode, and by no other
        return {} if data.get("mode") in SOLVING_MODES else None
    found: dict[str, Occurrence] = {}
    for channel, rows in (
        ("space", plan.get("released_space")), ("dhw", plan.get("released_dhw")),
    ):
        steps = [r["step"] for r in rows or [] if isinstance(r.get("step"), int)]
        if steps:
            expires = plan.get("expires_at")
            found[f"manual_plan:{channel}"] = Occurrence(
                EVENT_MANUAL_PLAN_RELEASED, str(expires), {
                    "channel": channel,
                    "steps": steps,
                    "reason": rows[0].get("reason") if rows else None,
                    "expires_at": expires,
                }, ((f"message_manual_{channel}", {"steps": str(len(steps))}),))
    return found


#: Each detector with the id prefix its occurrences carry.
_DETECTORS: tuple[tuple[str, Callable[[Payload], Detected]], ...] = (
    ("receipt", _monthly_receipt),
    ("comfort", _comfort),
    ("input_stale", _inputs),
    ("plan_stale", _plan),
    ("manual_plan", _manual),
)


def _seen_by(detect: Callable[[Payload], Detected], data: Payload, floors_at: FloorsAt | None) -> Detected:
    """What ``detect`` sees in ``data``; the plan's warning also asks the floor in force."""
    return _comfort(data, floors_at) if detect is _comfort else detect(data)


ISSUE_HOUSE_COLD = "house_cold"
ISSUE_COLD_UNWATCHED = "cold_unwatched"
#: The same notice's text where Off windows are the reason.
ISSUE_COLD_UNWATCHED_WINDOWS = "cold_unwatched_windows"
ISSUE_COLD_UNREAD = "cold_unread"
ISSUE_DHW_COLD = "dhw_cold"
ISSUE_DHW_COLD_UNWATCHED = "dhw_cold_unwatched"
ISSUE_DHW_COLD_UNREAD = "dhw_cold_unread"


def _two_floors(config: EntryConfig) -> bool:
    """``ThermalParameters.two_floors``, from the configuration alone."""
    return two_zone_from_config(config) and not config.zone_groups


def cold_gap(config: EntryConfig) -> str | None:
    """Why the cold alarm can never find a cold house here, as its notice's text key; None where it can."""
    groups = config.zone_groups
    listed = set(config.room_temperature_entities) - unheated_rooms(groups) and not _two_floors(config)
    if not (config.indoor_temp_entity and sensor_tells(groups) or listed):
        return ISSUE_COLD_UNWATCHED
    open_h = quiet_windows.longest_open_h(config.quiet_off_windows)
    return None if open_h >= needed_h(config) else ISSUE_COLD_UNWATCHED_WINDOWS


def dhw_cold_gap(config: EntryConfig) -> str | None:
    """Why the cold alarm can never find a cold hot-water tank here, as its notice's text key; None where it can."""
    if not dhw_enabled_from_config(config):
        return None
    if tank_memory.direct_dhw_reading(ThermalParameters.from_config(config), config, None)[0] is None:
        return ISSUE_DHW_COLD_UNWATCHED
    open_h = quiet_windows.longest_open_h(config.quiet_off_windows)
    return None if open_h >= needed_h(config) else ISSUE_COLD_UNWATCHED_WINDOWS


def needed_h(config: EntryConfig) -> float:
    """``cold_watch.needed`` at ``config``'s cycle, hours."""
    return cold_watch.needed(timedelta(minutes=config.optimization_interval)) / timedelta(hours=1)


def note_unmeasured(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig) -> None:
    """Say at the set-up what this configuration leaves unmeasured: a lower floor whose temperature the room sensor stands in
    for, and a house whose cold alarm cannot work."""
    hours = f"{needed_h(config):.1f}".removesuffix(".0")
    set_issue(hass, "lower_floor_modelled", _two_floors(config) and not config.lower_floor_temp_entity, entry_id=entry.entry_id)
    gap = cold_gap(config)
    set_issue(hass, ISSUE_COLD_UNWATCHED, gap is not None, entry_id=entry.entry_id,
              translation_key=ISSUE_COLD_UNWATCHED_WINDOWS if gap == ISSUE_COLD_UNWATCHED_WINDOWS else ISSUE_COLD_UNWATCHED,
              placeholders={"name": entry.title, "hours": hours})
    dhw_gap = dhw_cold_gap(config)
    # Do not raise a second Off-windows notice when cold_unwatched already says so.
    show_dhw_gap = dhw_gap == ISSUE_DHW_COLD_UNWATCHED or (
        dhw_gap == ISSUE_COLD_UNWATCHED_WINDOWS and gap != ISSUE_COLD_UNWATCHED_WINDOWS
    )
    set_issue(hass, ISSUE_DHW_COLD_UNWATCHED, show_dhw_gap, entry_id=entry.entry_id,
              translation_key=ISSUE_COLD_UNWATCHED_WINDOWS if dhw_gap == ISSUE_COLD_UNWATCHED_WINDOWS else ISSUE_DHW_COLD_UNWATCHED,
              placeholders={"name": entry.title, "hours": hours})


EVENT_MESSAGE = f"{DOMAIN}_message"
#: After Home Assistant has started, s: older versions arm the automations only on the event that says so.
ARMED_S = 60.0
#: How long a run may take to find again what stood before it, s: past the longest cycle (120 min) and a check's own
#: clock (a fault latches after 10 min, a silent floor return or room after 60). Until then "not up" is no proof that it ended.
SETTLE_S = 3 * 3600.0
#: How long no room is read before that is said, s: over a battery's change and a restart of its radio.
UNREAD_S = 3600.0
#: The page each of the table's buttons opens.
_PAGES: dict[str, str] = {"repairs": "/config/repairs", "integration": f"/config/integrations/integration/{DOMAIN}"}


class Message(TypedDict):
    """``EVENT_MESSAGE``'s data, as ``docs/automations.md`` lists it."""

    entry_id: str
    id: str
    urgency: str
    group: str
    title: str
    message: str
    url: str
    button: str


def once_heard(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, tell: Callable[[], None]) -> None:
    """Call ``tell`` when an automation can hear it: now where Home Assistant runs, else ``ARMED_S`` after it has started."""
    if hass.state is CoreState.running:  # ``is_running`` is true while it still starts
        tell()
        return

    @callback
    def _started(_hass: HomeAssistant) -> None:
        entry.async_on_unload(async_call_later(hass, ARMED_S, callback(lambda _now: tell())))

    entry.async_on_unload(async_at_started(hass, _started))


class Told(NamedTuple):
    """One occurrence the owner was told of: its key, when last (None: known from before an update), and how often."""

    key: str
    at: datetime | None = None
    times: int = 1

    def as_record(self) -> dict[str, Any]:
        """As the store holds it."""
        return {"key": self.key, "at": self.at and self.at.isoformat(), "times": self.times}

    @classmethod
    def load(cls, raw: Any) -> Told | None:
        """What :meth:`as_record` wrote; None for anything else, which costs a repeat."""
        try:
            key, times = raw["key"], max(1, int(raw["times"]))
            return cls(key, stored_instant(raw["at"]), times) if isinstance(key, str) else None
        except (KeyError, TypeError, ValueError):
            return None


#: The key of a telling nobody got: no occurrence has it.
_OWED = ""


class Outbox:
    """What the owner has been told: each occurrence once, kept until it has ended."""

    def __init__(self, told: Mapping[str, Told] | None = None) -> None:
        self.told: dict[str, Told] = dict(told or {})
        self._up: set[str] = set()
        #: each occurrence up now that was not told before: its key, and the run's age when it was first seen, s
        self._first: dict[str, tuple[str, float]] = {}

    def sync(
        self, standing: Mapping[str, str], now: datetime, age_s: float, answered: Container[str], urging: Iterable[str] = (),
        measured: bool = False,
    ) -> tuple[list[list[str]], bool]:
        """What to tell now, a list of ids a message, and whether the kept state changed.

        ``urging`` are the ids whose cause is measured now: those the table tells again once their wait is over. An event's
        wait ends only where the detectors have just ``measured``; a notice says itself whether its cause still stands.
        """
        self._up |= set(standing)
        ended = [oid for oid in self.told if oid not in standing and self._over(oid, age_s, answered)]
        for oid in ended:
            del self.told[oid]
        late = {k for k in urging if k in self.told and self._wait_over(k, now)}
        new = messages.due(standing, {k: told.key for k, told in self.told.items()}, late, self._fresh(standing, age_s, measured))
        for oid in (o for message in new for o in message):
            self.told[oid] = Told(standing[oid], now, self.told[oid].times + 1 if oid in late else 1)
        return new, bool(new or ended)

    def _fresh(self, standing: Mapping[str, str], age_s: float, measured: bool) -> set[str]:
        """The ids up now and never told whose occurrence has not stood for its ``messages.stands_for`` in this run."""
        self._first = {k: was if (was := self._first.get(k)) and was[0] == key else (key, age_s)
                       for k, key in standing.items() if k not in self.told}
        return {k for k, left_s in self._left(age_s).items()
                if left_s > 0 or not measured and messages.row_of(k).kind == "event" and messages.stands_for(k)}

    def _left(self, age_s: float) -> dict[str, float]:
        """How much longer each id not told yet has to stand, s."""
        return {k: messages.stands_for(k).total_seconds() - (age_s - since_s) for k, (_key, since_s) in self._first.items()}

    def next_s(self, age_s: float) -> float | None:
        """In how many seconds the next notice has stood long enough, None where none waits."""
        return min((s for k, s in self._left(age_s).items() if s > 0 and messages.row_of(k).kind == "notice"), default=None)

    def _over(self, oid: str, age_s: float, answered: Container[str]) -> bool:
        """Whether an occurrence that is not up has ended: it was up in this run, or was not found again ``SETTLE_S`` into
        it. An event's only once its detector, one of ``answered``, has spoken."""
        prefix, _, which = oid.partition(":")
        found = messages.row_of(oid).kind == "notice" or prefix in answered
        # A start writes a restored reading anew: a silent sensor is found again past its own limit.
        limit_s = 60.0 * INPUT_MAX_AGE_MINUTES.get(which, 0.0) if prefix == "input_stale" else 0.0
        return found and (oid in self._up or age_s >= SETTLE_S + limit_s)

    def _wait_over(self, oid: str, now: datetime) -> bool:
        """Whether ``oid`` is to be told again; a telling stamped ahead of the clock has no age, and is over."""
        told = self.told[oid]
        wait = messages.again_after(oid, told.times)
        return wait is not None and told.at is not None and not timedelta(0) <= now - told.at < wait

    def held_back(
        self, since: datetime, until: datetime, groups: Container[str] | None, answered: datetime | None = None,
    ) -> list[str]:
        """The ids told from ``since`` to ``until`` that have not ended and were not urgent: what quiet hours held back.

        To a reader ``answered`` before, what came after that answer: in this span, or at the same hours of a day it missed.
        """
        def asked(at: datetime) -> bool:
            missed = max(0, math.ceil((since - at) / timedelta(days=1)))
            waited = utc_elapsed_seconds(until, at) > missed * 86400.0
            return waited and (missed == 0 if answered is None else utc_elapsed_seconds(at, answered) >= 0.0)
        return [oid for oid, told in self.told.items() if told.at is not None and asked(told.at)
                and messages.urgency_of(oid, told.times) != "act_now" and (groups is None or messages.row_of(oid).group in groups)]

    def owe(self, oid: str) -> None:
        """Count ``oid`` as not told: it was asked for before this run found it again, and is told once it is."""
        self.told[oid] = self.told[oid]._replace(key=_OWED)


def told_before(sent: Mapping[str, str], known: Iterable[str]) -> dict[str, Told]:
    """What a home that updates counts as told: the events the old version fired, and the notices it had up when it stopped.

    ``cold_unwatched`` and ``dhw_cold_unwatched`` with them: new notices about a house that did not change.
    """
    return {oid: Told(key) for oid, key in (
        dict.fromkeys((*known, ISSUE_COLD_UNWATCHED, ISSUE_DHW_COLD_UNWATCHED), "up") | dict(sent)).items()}


#: The running notifier of each entry, by its id until its unload, for the action that asks it (:func:`waiting`).
_NOTIFIERS: dict[str, Notifier] = {}


def waiting(
    entry: HeatPumpOptimizerConfigEntry, since: datetime, until: datetime, groups: Container[str] | None, reader: str | None,
) -> list[Message]:
    """What ``entry`` told from ``since`` to ``until``, still stands and was not urgent, a message each; ``reader`` gets it once."""
    notifier = _NOTIFIERS.get(entry.entry_id)
    return [] if notifier is None else notifier.messages_held(since, until, groups, reader)


class Notifier:
    """Fires the events and the messages, remembering what it has sent and told."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        spawn: Callable[[Coroutine[Any, Any, None]], object],
        title: str = "",
    ) -> None:
        self._hass = hass
        self._entry_id = entry_id
        self._title = title
        self._spawn = spawn
        self._store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass, NOTIFIER_STORE_VERSION, f"{DOMAIN}_{entry_id}_notifier",
            # A manual plan's expiry is the owner's instant, ahead of the clock
            # by design, and it is this store's key: bounding it would rewrite
            # the key and announce the same override again after a restart.
            lead=None,
        )
        self._sent: dict[str, str] = {}
        self._baseline = True
        self._outbox, self._born = Outbox(), time.monotonic()
        self._cold = cold_watch.Cold()
        self._cold_dhw = cold_watch.Cold()
        self._read_s = self._born  #: when a room was last read, on the run's clock
        self._read_dhw_s = self._born  #: when the tank was last read, on the run's clock
        #: up to when each reader of :meth:`messages_held` has been answered
        self._read: dict[str, datetime] = {}
        #: what each detector that has answered in this run sees now
        self._seen: dict[str, dict[str, Occurrence]] = {}
        #: whether an automation can hear a message yet (:func:`once_heard`)
        self.heard = False
        self._last: Payload | None = None
        #: ends the wait of :meth:`_wake_later`
        self._unwake: Callable[[], None] | None = None

    async def async_load(self) -> None:
        # A bad store only costs a repeat; one that is not a mapping is a bad store.
        raw = await load_mapping(self._store, "notifier state")
        sent = raw.get("sent") if raw else None
        if raw:
            told = raw.get("told")
            self._outbox = Outbox(
                {oid: kept for oid, one in told.items() if (kept := Told.load(one)) is not None} if isinstance(told, dict)
                else told_before(sent if isinstance(sent, dict) else {}, issues.known_ids(self._hass, self._entry_id)))
            read = raw.get("read")
            self._read = {who: at for who, one in (read if isinstance(read, dict) else {}).items() if (at := stored_instant(one))}
            self._revive_cold(raw)
        if isinstance(sent, dict):
            self._sent = {
                k: v for k, v in sent.items()
                if isinstance(k, str) and isinstance(v, str)
            }
            self._baseline = False

    def _revive_cold(self, raw: Mapping[str, Any]) -> None:
        now = dt_util.utcnow()
        self._cold = cold_watch.revive(raw.get("cold"), now)
        self._cold_dhw = cold_watch.revive(raw.get("cold_dhw"), now)
        for cold, field in ((self._cold, "room"), (self._cold_dhw, "tank")):
            if cold.standing:  # before a reading: a silent sensor does not end it
                self._show_cold(cold, field)

    def _saved_document(self) -> dict[str, Any]:
        doc: dict[str, Any] = {
            "sent": dict(self._sent), "told": {oid: told.as_record() for oid, told in self._outbox.told.items()},
            "read": {who: at.isoformat() for who, at in self._read.items()}, "cold": cold_watch.dump(self._cold),
        }
        if self._cold_dhw.floors or self._cold_dhw.readings or self._cold_dhw.standing:
            doc["cold_dhw"] = cold_watch.dump(self._cold_dhw)
        return doc

    async def _async_save(self) -> None:
        await save_held(self._store, "notifier state", lambda: self._store.async_save(self._saved_document))

    def take_payload(self, data: Payload | None, floors_at: FloorsAt | None = None) -> None:
        """The coordinator tells its listeners: with a payload of its own after a cycle that succeeded, with the last one else."""
        measured, self._last = data is not None and data is not self._last, data
        if data is not None:
            self.handle(data, floors_at)
        self.tell(measured)

    def handle(self, data: Payload, floors_at: FloorsAt | None = None) -> None:
        """Fire what is new in ``data`` and forget what has cleared."""
        # The first payload that carries the receipt signal is the baseline.
        adopt = self._baseline and "insight" in data
        changed = adopt
        self._baseline = self._baseline and not adopt
        for prefix, detect in _DETECTORS:
            seen = _seen_by(detect, data, floors_at)
            if seen is None:
                continue
            self._seen[prefix] = seen if prefix != "input_stale" else {**_still_silent(data, self._outbox.told), **seen}
            for oid, occurrence in seen.items():
                if self._sent.get(oid) == occurrence.key:
                    continue
                self._sent[oid] = occurrence.key
                changed = True
                if adopt and prefix == "receipt":  # a month that closed before the install is no news
                    self._outbox.told[oid] = Told(occurrence.key)
                else:
                    fields = {"entry_id": self._entry_id, **occurrence.data}
                    self._hass.bus.async_fire(
                        occurrence.event,
                        _event_data(occurrence.event, fields),
                    )
            for oid in [o for o in self._sent if o.startswith(prefix) and o not in seen]:
                del self._sent[oid]
                changed = True
        if changed:
            self._spawn(self._async_save())

    def watch_cold(
        self,
        config: EntryConfig,
        beside: tuple[float | None, float] | None,
        tank: tuple[float | None, float, bool] | None = None,
    ) -> None:
        """One cycle of the cold alarm for rooms and, where watched, the hot-water tank."""
        now_utc, open_now = dt_util.utcnow(), not quiet_windows.off_now(config, dt_util.now())
        room_c, floor_c = beside or (None, None)
        self._watch_reading(config, beside is None or room_c is not None)
        was, self._cold = self._cold, cold_watch.step(self._cold, now_utc, room_c, floor_c, open_now)
        tank_c, tank_floor_c, tank_allowed = tank or (None, None, True)
        self._watch_dhw_reading(config, tank is None or tank_c is not None)
        was_dhw, self._cold_dhw = self._cold_dhw, cold_watch.step(
            self._cold_dhw, now_utc, tank_c, tank_floor_c, open_now and tank_allowed)
        if cold_watch.worth_keeping(was, self._cold) or cold_watch.worth_keeping(was_dhw, self._cold_dhw):
            self._spawn(self._async_save())
        self._show_cold(self._cold, "room")
        self._show_cold(self._cold_dhw, "tank")
        self.tell()

    def _watch_sensor(self, read_s: float, read: bool) -> float | None:
        now_s = time.monotonic()
        if read:
            return now_s
        return read_s if now_s - read_s >= UNREAD_S else None

    def _watch_reading(self, config: EntryConfig, read: bool) -> None:
        """Say when a house whose thermometers can tell the cold has had none that ``read`` for ``UNREAD_S``."""
        if (kept := self._watch_sensor(self._read_s, read)) is None:
            issues.keep(self._hass, ISSUE_COLD_UNREAD, self._entry_id)
        else:
            self._read_s = kept
            issues.set_issue(self._hass, ISSUE_COLD_UNREAD, not read and cold_gap(config) is None,
                             entry_id=self._entry_id, placeholders={"name": self._title})

    def _watch_dhw_reading(self, config: EntryConfig, read: bool) -> None:
        """Say when a watched hot-water tank sensor has had no usable reading for ``UNREAD_S``."""
        if (kept := self._watch_sensor(self._read_dhw_s, read)) is None:
            issues.keep(self._hass, ISSUE_DHW_COLD_UNREAD, self._entry_id)
        else:
            self._read_dhw_s = kept
            issues.set_issue(self._hass, ISSUE_DHW_COLD_UNREAD, not read and dhw_cold_gap(config) is None,
                             entry_id=self._entry_id, placeholders={"name": self._title})

    def _show_cold(self, cold: cold_watch.Cold, field: str) -> None:
        """Raise or clear a cold alarm notice, with the last reading (and limit/clear for the tank)."""
        temp = cold.readings[-1][1] if cold.readings else 0.0
        show = cold.standing and bool(cold.readings)
        placeholders = {"name": self._title, field: f"{temp:.1f}"}
        if field == "room":
            issues.set_issue(self._hass, ISSUE_HOUSE_COLD, show, entry_id=self._entry_id, placeholders=placeholders)
        else:
            if cold.floors:
                floor = min(c for _, c in cold.floors)
                placeholders["limit"] = f"{floor - cold_watch.BELOW_K:.1f}".removesuffix(".0")
                placeholders["clear"] = f"{floor - cold_watch.CLEAR_K:.1f}".removesuffix(".0")
            issues.set_issue(self._hass, ISSUE_DHW_COLD, show, entry_id=self._entry_id, placeholders=placeholders)

    def tell(self, measured: bool = False) -> None:
        """Fire what the table says is due now; until an automation can hear it, nothing is fired and nothing marked told.

        ``measured``: the detectors have just read a new payload.
        """
        if not self.heard:
            return
        now, age_s = dt_util.utcnow(), time.monotonic() - self._born
        urging = tuple(iid for iid, cold in ((ISSUE_HOUSE_COLD, self._cold), (ISSUE_DHW_COLD, self._cold_dhw))
                       if cold_watch.measured(cold, now))
        new, changed = self._outbox.sync(self._standing(), now, age_s, self._seen, urging, measured)
        for message in new:
            self._hass.bus.async_fire(EVENT_MESSAGE, dict(self._message(message)))
        if changed:
            self._spawn(self._async_save())
        self._wake_later(self._outbox.next_s(age_s))

    def _wake_later(self, wait_s: float | None) -> None:
        """Look again when the next notice is due: no listener is called while one update after another fails."""
        self.rest()
        if wait_s is not None:
            self._unwake = async_call_later(self._hass, wait_s, callback(lambda _now: self.tell()))

    def rest(self) -> None:
        """Wait for nothing any more."""
        if self._unwake is not None:
            self._unwake()
            self._unwake = None

    def end(self) -> None:
        """The entry is unloaded."""
        self.rest()
        _NOTIFIERS.pop(self._entry_id, None)

    async def async_begin(self, entry: HeatPumpOptimizerConfigEntry) -> None:
        """Load the texts, listen to Repairs, and tell from when an automation can hear it; all of it ends with ``entry``."""
        for category in ("issues", "exceptions"):
            await async_get_translations(self._hass, self._hass.config.language, category, {DOMAIN})
        _NOTIFIERS[entry.entry_id] = self
        entry.async_on_unload(self.end)  # the last to end: what the others do can still start a wait
        entry.async_on_unload(self._hass.bus.async_listen(ir.EVENT_REPAIRS_ISSUE_REGISTRY_UPDATED, self.on_registry))
        once_heard(self._hass, entry, self.start_telling)

    def start_telling(self) -> None:
        """An automation can hear a message from now on."""
        self.heard = True
        self.tell()

    @callback
    def on_registry(self, event: Event[Any]) -> None:
        """A notice of ours went up or down, between two cycles too."""
        if event.data["domain"] == DOMAIN:
            self.tell()

    def messages_held(self, since: datetime, until: datetime, groups: Container[str] | None, reader: str | None) -> list[Message]:
        """What quiet hours held back, a message each, in today's words.

        A named ``reader`` takes delivery: it is not given the same span twice, and what this run has not found again yet,
        nor had the time to (``SETTLE_S``), is told when it is.
        """
        standing = self._standing()
        held = self._outbox.held_back(since, until, groups, self._read.get(reader or ""))
        if reader:
            self._read[reader] = until
            for oid in held:
                if oid not in standing:
                    self._outbox.owe(oid)
            self._spawn(self._async_save())
        return [self._message([oid]) for oid in held if oid in standing]

    def _standing(self) -> dict[str, str]:
        """Every message that could be told now, by id: the notices up, and what the detectors see, each with its key."""
        notices = dict.fromkeys(issues.up_now(self._hass, self._entry_id), "up")
        return notices | {oid: occurrence.key for seen in self._seen.values() for oid, occurrence in seen.items()
                          if not occurrence.kept and (not occurrence.slight or oid in self._outbox.told)}

    def _message(self, ids: list[str]) -> Message:
        """What ``ids``, of one group, say, a line each."""
        row, up = messages.row_of(ids[0]), issues.up_now(self._hass, self._entry_id)
        events = {oid: occurrence for seen in self._seen.values() for oid, occurrence in seen.items()}
        lines = [self._text("issues", up[oid][0], "title", up[oid][1]) if oid in up
                 else " ".join(self._text("exceptions", key, "message", self._named(filled)) for key, filled in events[oid].told)
                 for oid in ids]
        page = row.button or "repairs"
        return {
            "entry_id": self._entry_id, "id": ids[0], "urgency": messages.urgency_of(ids[0], self._outbox.told[ids[0]].times), "group": row.group, "title": self._title,
            "message": "\n".join(lines), "url": _PAGES[page],
            "button": self._text("exceptions", f"message_button_{page}", "message", {})}

    def _named(self, placeholders: dict[str, str]) -> dict[str, str]:
        """``placeholders`` with an entity by the name its owner sees, where it has one."""
        entity = placeholders.get("entity")
        state = self._hass.states.get(entity) if entity and "." in entity else None
        name = state.attributes.get("friendly_name") if state is not None else None
        return {**placeholders, "entity": str(name)} if name else placeholders

    def _text(self, category: str, key: str, part: str, placeholders: Mapping[str, str]) -> str:
        """A text of ``strings.json`` in Home Assistant's language, filled; its key where no text is loaded."""
        texts = async_get_cached_translations(self._hass, self._hass.config.language, category, DOMAIN)
        text = texts.get(f"component.{DOMAIN}.{category}.{key}.{part}", key)
        for name, value in placeholders.items():
            text = text.replace(f"{{{name}}}", value)
        return text


async def async_setup_notifier(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, coordinator: Any
) -> None:
    """Start the entry's notifier and drop it with the entry."""
    notifier = Notifier(
        hass,
        entry.entry_id,
        lambda coro: entry.async_create_background_task(
            hass, coro, name="heatpump_optimizer_notifier_save"
        ),
        entry.title,
    )
    await notifier.async_load()
    note_unmeasured(hass, entry, coordinator.effective_config)

    entry.async_on_unload(coordinator.async_add_listener(lambda: notifier.take_payload(coordinator.data, coordinator.comfort_floors_c)))
    # Read before the prices, whose lack fails a cycle: the alarm matters most where no plan can be made.
    entry.async_on_unload(rooms.on_read(coordinator, lambda: notifier.watch_cold(
        coordinator.effective_config, coordinator.measured_beside_floor(dt_util.now()),
        coordinator.measured_dhw_beside_floor())))
    await notifier.async_begin(entry)
