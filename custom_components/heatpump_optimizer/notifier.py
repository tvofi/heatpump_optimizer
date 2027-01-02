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

One payload signal is a repair rather than an event: a configured
floor-return sensor that has given no usable value for
``FLOOR_RETURN_SILENT_MINUTES``. Without it the slab is advanced open-loop
from the plan's own trajectory, which a live install ran on unannounced.
:func:`floor_return_silence` is the pure finding; :class:`FloorReturnWatch`
holds its clock and writes it through ``issues.set_issue``.
"""
from __future__ import annotations

import time
from collections.abc import Callable, Container, Coroutine, Iterable, Mapping
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple
from weakref import WeakKeyDictionary

from homeassistant.core import CoreState, Event, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.translation import async_get_cached_translations, async_get_translations
from homeassistant.util import dt as dt_util

from .const import CONF_FLOOR_RETURN_TEMP_ENTITY, DOMAIN, MODE_OFF
from .drift import stored_instant, utc_elapsed_seconds
from .entry_config import EntryConfig, two_zone_from_config
from . import cold_watch, issues, messages, plan_rows, quiet_windows
from .payload import InputProblem, Payload
from .issues import set_issue
from .wood_fuel import saving_includes_wood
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


def _comfort(data: Payload) -> Detected:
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
    return {"comfort": Occurrence(EVENT_COMFORT_AT_RISK, "at_risk", {
        "predicted_min_c": round(low, 1),
        "at": when,
        "floor_c": floor,
        "peak_guard_suppressing": bool(data.get("peak_guard_suppressing")),
        "cause": cause or None,
    }, (("message_comfort", {"low": f"{low:.1f}", "floor": f"{floor:.1f}", "time": _clock(when)}),))}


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


def _input_told(problem: InputProblem) -> Sentence:
    """A stale input's sentence; an age no clock can tell (a stamp ahead of it) has one of its own."""
    age, entity = problem.get("age_minutes"), {"entity": str(problem.get("entity_id") or problem.get("input"))}
    if age is None:
        return "message_input_ahead", entity
    return "message_input_stale", {**entity, "age": f"{age:.0f}"}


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
    if "manual_plan" not in data:  # published only while an override is active
        return None
    plan = data["manual_plan"] or {}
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


ISSUE_FLOOR_RETURN_SILENT = "floor_return_silent"
#: How long a configured floor-return sensor may give nothing before the
#: repair: past a restart's or a brief outage's gap, short of a day of slab
#: estimate the owner never heard about.
FLOOR_RETURN_SILENT_MINUTES = 60.0


def floor_return_silence(
    problems: list[InputProblem], since: datetime | None, now: datetime
) -> tuple[datetime | None, dict[str, str] | None]:
    """When the silence began, and the repair's placeholders once it has lasted.

    ``problems`` lists only configured inputs that gave no usable value, so
    an unconfigured slot and a live sensor both read as no silence, and any
    usable reading restarts the period.
    """
    problem = next(
        (p for p in problems if p.get("input") == CONF_FLOOR_RETURN_TEMP_ENTITY),
        None,
    )
    if problem is None:
        return None, None
    since = since or now
    if utc_elapsed_seconds(now, since) < FLOOR_RETURN_SILENT_MINUTES * 60.0:
        return since, None
    return since, {
        "entity_id": str(problem.get("entity_id") or ""),
        "minutes": f"{FLOOR_RETURN_SILENT_MINUTES:.0f}",
    }


class FloorReturnWatch:
    """Keeps :func:`floor_return_silence`'s clock and writes its repair."""

    def __init__(self, hass: HomeAssistant, entry_id: str | None = None) -> None:
        self._hass = hass
        self._entry_id = entry_id
        self._since: datetime | None = None

    def handle(self, data: Payload, now: datetime | None = None) -> None:
        """One payload, read at ``now`` (the wall clock unless a test passes one)."""
        problems = data.get("input_problems")
        if problems is None:
            return
        self._since, found = floor_return_silence(
            problems, self._since, now or dt_util.utcnow()
        )
        set_issue(
            self._hass, ISSUE_FLOOR_RETURN_SILENT, found is not None,
            placeholders=found, entry_id=self._entry_id,
        )


ISSUE_HOUSE_COLD = "house_cold"
ISSUE_COLD_UNWATCHED = "cold_unwatched"
#: The same notice's text where Off windows are the reason.
ISSUE_COLD_UNWATCHED_WINDOWS = "cold_unwatched_windows"


def _two_floors(config: EntryConfig) -> bool:
    """``ThermalParameters.two_floors``, from the configuration alone."""
    return two_zone_from_config(config) and not config.zone_groups


def cold_gap(config: EntryConfig) -> str | None:
    """Why the cold alarm can never find a cold house here, as its notice's text key; None where it can."""
    listed = config.room_temperature_entities and not _two_floors(config)
    if not (config.indoor_temp_entity or listed):
        return ISSUE_COLD_UNWATCHED
    open_h = quiet_windows.longest_open_h(config.quiet_off_windows)
    return None if open_h >= needed_h(config) else ISSUE_COLD_UNWATCHED_WINDOWS


def needed_h(config: EntryConfig) -> float:
    """``cold_watch.needed`` at ``config``'s cycle, hours."""
    return cold_watch.needed(timedelta(minutes=config.optimization_interval)) / timedelta(hours=1)


def note_unmeasured(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig) -> None:
    """Say at the set-up what this configuration leaves unmeasured: a lower floor whose temperature the room sensor stands in
    for, and a house whose cold alarm cannot work."""
    set_issue(hass, "lower_floor_modelled", _two_floors(config) and not config.lower_floor_temp_entity, entry_id=entry.entry_id)
    gap = cold_gap(config)
    set_issue(hass, ISSUE_COLD_UNWATCHED, gap is not None, entry_id=entry.entry_id,
              translation_key=ISSUE_COLD_UNWATCHED_WINDOWS if gap == ISSUE_COLD_UNWATCHED_WINDOWS else ISSUE_COLD_UNWATCHED,
              placeholders={"name": entry.title, "hours": f"{needed_h(config):.1f}".removesuffix(".0")})


EVENT_MESSAGE = f"{DOMAIN}_message"
#: ``EVENT_MESSAGE``'s data, as ``docs/automations.md`` lists it.
MESSAGE_DATA = ("entry_id", "id", "urgency", "group", "title", "message", "url", "button")
#: After Home Assistant has started, s: older versions arm the automations only on the event that says so.
ARMED_S = 60.0
#: A cycle raises its notices one after another; this long after the first, s, they are told together, a message a group.
GATHER_S = 10.0
#: How long a run may take to find again what stood before it, s: past the longest cycle (120 min) and a check's own
#: clock (a fault latches after 10 min, a silent floor return after 60). Until then "not up" is no proof that it ended.
SETTLE_S = 3 * 3600.0
#: The page each of the table's buttons opens.
_PAGES: dict[str, str] = {"repairs": "/config/repairs", "integration": f"/config/integrations/integration/{DOMAIN}"}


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


class Outbox:
    """What the owner has been told: each occurrence once, kept until it has ended."""

    def __init__(self, told: Mapping[str, Told] | None = None) -> None:
        self.told: dict[str, Told] = dict(told or {})
        self._up: set[str] = set()

    def sync(
        self, standing: Mapping[str, str], now: datetime, age_s: float, answered: Container[str], urging: Iterable[str] = (),
    ) -> tuple[list[list[str]], bool]:
        """What to tell now, a list of ids a message, and whether the kept state changed.

        ``urging`` are the ids whose cause is measured now: those the table tells again once their wait is over.
        """
        self._up |= set(standing)
        ended = [oid for oid in self.told if oid not in standing and self._over(oid, age_s, answered)]
        for oid in ended:
            del self.told[oid]
        late = {k for k in urging if k in self.told and self._wait_over(k, now)}
        new = messages.due(standing, {k: told.key for k, told in self.told.items()}, late)
        for oid in (o for message in new for o in message):
            self.told[oid] = Told(standing[oid], now, self.told[oid].times + 1 if oid in late else 1)
        return new, bool(new or ended)

    def _over(self, oid: str, age_s: float, answered: Container[str]) -> bool:
        """Whether an occurrence that is not up has ended: it was up in this run, or was not found again ``SETTLE_S`` into
        it. An event's only once its detector, one of ``answered``, has spoken."""
        found = messages.row_of(oid).kind == "notice" or oid.partition(":")[0] in answered
        return found and (oid in self._up or age_s >= SETTLE_S)

    def _wait_over(self, oid: str, now: datetime) -> bool:
        """Whether ``oid`` is to be told again; a telling stamped ahead of the clock has no age, and is over."""
        told = self.told[oid]
        wait = messages.again_after(oid, told.times)
        return wait is not None and told.at is not None and not timedelta(0) <= now - told.at < wait

    def held_back(self, since: datetime, until: datetime | None, standing: Container[str]) -> list[str]:
        """The ids told from ``since`` to ``until`` (None: now) that still stand and were not urgent: what quiet hours held back."""
        return [oid for oid, told in self.told.items() if told.at is not None and told.at >= since
                and (until is None or told.at < until) and oid in standing and messages.row_of(oid).urgency != "act_now"]


def told_before(sent: Mapping[str, str], known: Iterable[str]) -> dict[str, Told]:
    """What a home that updates counts as told: the events the old version fired, and the notices it had up when it stopped.

    ``cold_unwatched`` with them: a new notice about a house that did not change.
    """
    return {oid: Told(key) for oid, key in (dict.fromkeys((*known, ISSUE_COLD_UNWATCHED), "up") | dict(sent)).items()}


#: The running notifier of each entry, for the action that asks it (:func:`waiting`).
_NOTIFIERS: WeakKeyDictionary[HeatPumpOptimizerConfigEntry, Notifier] = WeakKeyDictionary()


def waiting(entry: HeatPumpOptimizerConfigEntry, since: datetime, until: datetime | None) -> list[dict[str, Any]]:
    """What ``entry`` told from ``since`` to ``until``, still stands and was not urgent, a message each."""
    notifier = _NOTIFIERS.get(entry)
    return [] if notifier is None else notifier.messages_held(since, until)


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
        #: what each detector that has answered in this run sees now
        self._seen: dict[str, dict[str, Occurrence]] = {}
        #: whether an automation can hear a message yet (:func:`once_heard`)
        self.heard = False
        self._gathering: Callable[[], None] | None = None

    async def async_load(self) -> None:
        # A bad store only costs a repeat; one that is not a mapping is a bad store.
        raw = await load_mapping(self._store, "notifier state")
        sent = raw.get("sent") if raw else None
        if raw:
            told = raw.get("told")
            self._outbox = Outbox(
                {oid: kept for oid, one in told.items() if (kept := Told.load(one)) is not None} if isinstance(told, dict)
                else told_before(sent if isinstance(sent, dict) else {}, issues.known(self._hass, self._entry_id)))
            self._cold = cold_watch.load(raw.get("cold"), dt_util.utcnow())
            if self._cold.standing:  # before a reading: a silent sensor does not end it
                self._show_cold()
        if isinstance(sent, dict):
            self._sent = {
                k: v for k, v in sent.items()
                if isinstance(k, str) and isinstance(v, str)
            }
            self._baseline = False

    async def _async_save(self) -> None:
        await save_held(
            self._store, "notifier state", lambda: self._store.async_save(lambda: {
                "sent": dict(self._sent), "told": {oid: told.as_record() for oid, told in self._outbox.told.items()},
                "cold": cold_watch.dump(self._cold)}),
        )

    def handle(self, data: Payload) -> None:
        """Fire what is new in ``data`` and forget what has cleared."""
        # The first payload that carries the receipt signal is the baseline.
        adopt = self._baseline and "insight" in data
        changed = adopt
        self._baseline = self._baseline and not adopt
        for prefix, detect in _DETECTORS:
            seen = detect(data)
            if seen is None:
                continue
            self._seen[prefix] = seen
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

    def watch_cold(self, data: Payload, config: EntryConfig, room_c: float | None, floor_c: float) -> None:
        """One cycle of the cold alarm: a reading of this cycle beside the floor in force, which mode off holds none of."""
        was, self._cold = self._cold, cold_watch.step(
            self._cold, dt_util.utcnow(), room_c, None if data.get("mode") == MODE_OFF else floor_c,
            not quiet_windows.off_now(config, dt_util.now()))
        if cold_watch.worth_keeping(was, self._cold):
            self._spawn(self._async_save())
        self._show_cold()

    def _show_cold(self) -> None:
        """Raise or clear the alarm's notice, with the last reading."""
        room = self._cold.readings[-1][1] if self._cold.readings else 0.0
        issues.set_issue(self._hass, ISSUE_HOUSE_COLD, self._cold.standing and bool(self._cold.readings), entry_id=self._entry_id,
                         placeholders={"name": self._title, "room": f"{room:.1f}"})

    def tell(self) -> None:
        """Fire what the table says is due now; until an automation can hear it, nothing is fired and nothing marked told."""
        if not self.heard:
            return
        now = dt_util.utcnow()
        urging = (ISSUE_HOUSE_COLD,) if cold_watch.measured(self._cold, now) else ()
        new, changed = self._outbox.sync(self._standing(), now, time.monotonic() - self._born, self._seen, urging)
        for message in new:
            self._hass.bus.async_fire(EVENT_MESSAGE, self._message(message))
        if changed:
            self._spawn(self._async_save())

    async def async_start(self, entry: HeatPumpOptimizerConfigEntry) -> None:
        """Load the texts, listen to Repairs, and tell from when an automation can hear it; all of it ends with ``entry``."""
        for category in ("issues", "exceptions"):
            await async_get_translations(self._hass, self._hass.config.language, category, {DOMAIN})
        _NOTIFIERS[entry] = self
        entry.async_on_unload(self.drop_timer)
        entry.async_on_unload(self._hass.bus.async_listen(ir.EVENT_REPAIRS_ISSUE_REGISTRY_UPDATED, self.on_registry))
        once_heard(self._hass, entry, self.start_telling)

    def start_telling(self) -> None:
        """An automation can hear a message from now on."""
        self.heard = True
        self.tell_soon()

    @callback
    def on_registry(self, event: Event[Any]) -> None:
        """A notice of ours went up or down, between two cycles too."""
        if event.data["domain"] == DOMAIN:
            self.tell_soon()

    def tell_soon(self) -> None:
        """Tell ``GATHER_S`` after the first of a burst of notices."""
        if self._gathering is None and self.heard:
            self._gathering = async_call_later(self._hass, GATHER_S, self._gathered)

    @callback
    def _gathered(self, _now: datetime) -> None:
        self._gathering = None
        self.tell()

    def drop_timer(self) -> None:
        """Drop the timer a burst armed."""
        if self._gathering is not None:
            self._gathering()
            self._gathering = None

    def messages_held(self, since: datetime, until: datetime | None) -> list[dict[str, Any]]:
        """What quiet hours held back, a message each, in today's words."""
        return [self._message([oid]) for oid in self._outbox.held_back(since, until, self._standing())]

    def _standing(self) -> dict[str, str]:
        """Every message that could be told now, by id: the notices up, and what the detectors see, each with its key."""
        notices = dict.fromkeys(issues.up_now(self._hass, self._entry_id), "up")
        return notices | {oid: occurrence.key for seen in self._seen.values() for oid, occurrence in seen.items()}

    def _message(self, ids: list[str]) -> dict[str, Any]:
        """``MESSAGE_DATA`` of one message: what ``ids``, of one group, say, a line each."""
        row, up = messages.row_of(ids[0]), issues.up_now(self._hass, self._entry_id)
        events = {oid: occurrence for seen in self._seen.values() for oid, occurrence in seen.items()}
        lines = [self._text("issues", up[oid][0], "title", up[oid][1]) if oid in up
                 else " ".join(self._text("exceptions", key, "message", self._named(filled)) for key, filled in events[oid].told)
                 for oid in ids]
        page = row.button or "repairs"
        return dict(zip(MESSAGE_DATA, (
            self._entry_id, ids[0], row.urgency, row.group, self._title, "\n".join(lines), _PAGES[page],
            self._text("exceptions", f"message_button_{page}", "message", {})), strict=True))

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
    floor_return = FloorReturnWatch(hass, entry.entry_id)

    def _on_update() -> None:
        if coordinator.data is not None:
            notifier.handle(coordinator.data)
            floor_return.handle(coordinator.data)
            notifier.watch_cold(coordinator.data, coordinator.effective_config, *coordinator.measured_beside_floor(dt_util.now()))
        notifier.tell()

    entry.async_on_unload(coordinator.async_add_listener(_on_update))
    await notifier.async_start(entry)
