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

One payload signal is a repair rather than an event: a configured
floor-return sensor that has given no usable value for
``FLOOR_RETURN_SILENT_MINUTES``. Without it the slab is advanced open-loop
from the plan's own trajectory, which a live install ran on unannounced.
:func:`floor_return_silence` is the pure finding; :class:`FloorReturnWatch`
holds its clock and writes it through ``issues.set_issue``.
"""
from __future__ import annotations

from collections.abc import Callable, Container, Coroutine, Iterable, Mapping
from datetime import datetime
from typing import TYPE_CHECKING, Any, NamedTuple

from homeassistant.core import CoreState, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from .const import CONF_FLOOR_RETURN_TEMP_ENTITY, DOMAIN, MODE_OFF
from .drift import utc_elapsed_seconds
from . import cold_watch, issues, messages, plan_rows, rooms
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


class Occurrence(NamedTuple):
    """One thing worth an event: its type, the key naming this occurrence, its data."""

    event: str
    key: str
    data: dict[str, Any]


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
    return {"receipt": Occurrence(EVENT_MONTHLY_RECEIPT, month, {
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
    })}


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
    })}


def _inputs(data: Payload) -> Detected:
    problems = data.get("input_problems")
    if problems is None:
        return None
    return {
        f"input_stale:{p.get('input')}": Occurrence(EVENT_INPUT_STALE, "stale", {
            "input": p.get("input"),
            "age_minutes": p.get("age_minutes"),
            "max_age_minutes": p.get("max_age_minutes"),
        })
        for p in problems if p.get("problem") == "stale"
    }


def _plan(data: Payload) -> Detected:
    stale = data.get("plan_stale")
    if stale is None:
        return None
    if not stale:
        return {}
    return {"plan_stale": Occurrence(EVENT_PLAN_STALE, "stale", {
        "age_minutes": data.get("plan_age_minutes"),
    })}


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
                })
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


ISSUE_HOUSE_COLD = "house_cold"


def measured_beside_floor(coordinator: Any, data: Payload, now: datetime) -> tuple[float | None, float | None]:
    """The temperature a thermometer read this cycle, never a plan's, and the floor in force where it was read, °C.

    The indoor sensor stands in the first zone. Without one: the listed rooms' mean beside the mean of their own zones'
    floors. No floor in mode off.
    """
    if data.get("mode") == MODE_OFF:
        return None, None
    floors, params = coordinator.comfort_floors_c(now), coordinator._ctx._thermal_params
    if (data.get("reading_ok") or {}).get("upper_floor_temperature"):
        return data.get("indoor_temperature"), floors[0]
    readings = rooms.readings_of(coordinator)
    mean = rooms.measured_c(readings, params.two_floors)
    own = {name: floor for group, floor in zip(params.zone_groups, floors) for name in group.rooms}
    beside = [own.get(r.entity_id, floors[0]) for r in readings if rooms.usable_c(r) is not None]
    return mean, floors[0] if mean is None else sum(beside) / len(beside)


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


EVENT_MESSAGE = f"{DOMAIN}_message"
#: After Home Assistant has started, s: older versions arm the automations only on the event that says so.
ARMED_S = 60.0


def once_heard(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, tell: Callable[[], None]) -> None:
    """Call ``tell`` when an automation can hear it: now where Home Assistant runs, else ``ARMED_S`` after it has started."""
    if hass.state is CoreState.running:
        tell()
        return

    @callback
    def _started(_hass: HomeAssistant) -> None:
        entry.async_on_unload(async_call_later(hass, ARMED_S, callback(lambda _now: tell())))

    entry.async_on_unload(async_at_started(hass, _started))


#: How long a run may take to find again what stood before it, s: past the longest cycle (120 min) and a check's own clock
#: (a fault latches after 10 min, a silent floor return after 60). Until then "not up" is no proof that it ended.
SETTLE_S = 3 * 3600.0


class Outbox:
    """What the owner is told: the table's choice of what stands, each occurrence once, kept for the end of quiet hours."""

    def __init__(self, told: dict[str, dict[str, Any]] | None = None) -> None:
        self.told = told or {}
        self._up: set[str] = set()

    def sync(self, standing: Mapping[str, str], now: datetime, age_s: float, answered: Container[str]) -> tuple[list[list[str]], bool]:
        """What to tell now, a list of ids a message, and whether the kept state changed.

        An occurrence has ended once it was up in this run and is not now, or where it was not found again ``SETTLE_S``
        into the run; an event's only once its detector, one of ``answered``, has spoken.
        """
        self._up |= set(standing)
        ended = [k for k in self.told if k not in standing and (k in self._up or age_s >= SETTLE_S)
                 and (messages.row_of(k).kind == "notice" or k.partition(":")[0] in answered)]
        for oid in ended:
            del self.told[oid]
        new = messages.due(standing, {k: m["key"] for k, m in self.told.items()})
        for oid in (o for message in new for o in message):
            self.told[oid] = {"key": standing[oid], "at": now.isoformat()}
        return new, bool(new or ended)

    def waiting(self, since: datetime, standing: Container[str]) -> list[str]:
        """The ids told after ``since`` that still stand and were not urgent: what quiet hours held back."""
        return [oid for oid, m in self.told.items() if m["at"] and datetime.fromisoformat(m["at"]) >= since
                and oid in standing and messages.row_of(oid).urgency != "act_now"]


def told_before(sent: Mapping[str, str], known: Iterable[str]) -> dict[str, dict[str, Any]]:
    """What a home that updates counts as told: the events the old version fired, and the notices it had up when it stopped.

    ``cold_unwatched`` with them: a new notice about a house that did not change.
    """
    return {oid: {"key": key, "at": None} for oid, key in (dict.fromkeys((*known, "cold_unwatched"), "up") | dict(sent)).items()}


class Notifier:
    """Fires the events, remembering what it has sent."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        spawn: Callable[[Coroutine[Any, Any, None]], object],
    ) -> None:
        self._hass = hass
        self._entry_id = entry_id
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
        self._outbox, self._born = Outbox(), hass.loop.time()
        self._cold = cold_watch.Cold()
        self._seen: dict[str, dict[str, Occurrence]] = {}
        self.heard = False

    async def async_load(self) -> None:
        # A bad store only costs a repeat; one that is not a mapping is a bad store.
        raw = await load_mapping(self._store, "notifier state")
        sent = raw.get("sent") if raw else None
        if raw:
            told = raw.get("told")
            self._outbox = Outbox(told if isinstance(told, dict) else told_before(
                sent if isinstance(sent, dict) else {}, issues.known(self._hass, self._entry_id)))
            self._cold = cold_watch.load(raw.get("cold"), dt_util.utcnow())
        if isinstance(sent, dict):
            self._sent = {
                k: v for k, v in sent.items()
                if isinstance(k, str) and isinstance(v, str)
            }
            self._baseline = False

    async def _async_save(self) -> None:
        await save_held(
            self._store, "notifier state", lambda: self._store.async_save({"sent": dict(self._sent), "told": self._outbox.told,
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
                    self._outbox.told[oid] = {"key": occurrence.key, "at": None}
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

    def watch_cold(self, room: float | None, floor: float | None, heat_allowed: bool) -> None:
        """One cycle of the cold alarm, on what :func:`measured_beside_floor` read."""
        was, self._cold = self._cold, cold_watch.step(self._cold, dt_util.utcnow(), room, floor, heat_allowed)
        if cold_watch.worth_keeping(was, self._cold):
            self._spawn(self._async_save())
        if room is None and self._cold.standing:
            return
        set_issue(self._hass, ISSUE_HOUSE_COLD, self._cold.standing, entry_id=self._entry_id, placeholders={
            "room": f"{room or 0.0:.1f}", "floor": f"{floor or 0.0:.1f}"})

    def tell(self) -> None:
        """Fire what the table says is due now; until an automation can hear it, nothing is fired and nothing marked told."""
        if not self.heard:
            return
        new, changed = self._outbox.sync(self._standing(), dt_util.utcnow(), self._hass.loop.time() - self._born, self._seen)
        for message in new:
            self._hass.bus.async_fire(EVENT_MESSAGE, self._message(message))
        if changed:
            self._spawn(self._async_save())

    def waiting(self, since: datetime) -> list[dict[str, Any]]:
        """What quiet hours held back, in today's words."""
        return [self._message([oid]) for oid in self._outbox.waiting(since, self._standing())]

    def _standing(self) -> dict[str, str]:
        notices = dict.fromkeys(issues.standing(self._hass, self._entry_id), "up")
        return notices | {oid: o.key for seen in self._seen.values() for oid, o in seen.items()}

    def _message(self, ids: list[str]) -> dict[str, Any]:
        row = messages.row_of(ids[0])
        up = issues.standing(self._hass, self._entry_id)
        texts = [up[oid][0] if oid in up else oid for oid in ids]  # the sketch: a text's key stands for the text
        return {"entry_id": self._entry_id, "id": ids[0], "urgency": row.urgency, "group": row.group, "button": row.button,
                "message": "\n".join(texts)}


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
    )
    await notifier.async_load()
    from . import services
    floor_return = FloorReturnWatch(hass, entry.entry_id)

    def _on_update() -> None:
        if coordinator.data is not None:
            notifier.handle(coordinator.data)
            floor_return.handle(coordinator.data)
            notifier.watch_cold(*measured_beside_floor(coordinator, coordinator.data, dt_util.now()), True)
        notifier.tell()

    def _heard() -> None:
        notifier.heard = True
        notifier.tell()

    @callback
    def _on_registry(event: Any) -> None:
        if event.data["domain"] == DOMAIN:
            notifier.tell()

    entry.async_on_unload(coordinator.async_add_listener(_on_update))
    entry.async_on_unload(hass.bus.async_listen(ir.EVENT_REPAIRS_ISSUE_REGISTRY_UPDATED, _on_registry))
    once_heard(hass, entry, _heard)
    services.offer_messages(hass, entry, notifier.waiting)
