"""A turn of the thermostat: what a person asked of a room, until when, and what the house answers.

A turn is a wish (``wishes.ROOM``), the house's or a zone group's, kept in the store of the others.
``OptimizationConfig.asked`` carries it to the solve, its savings reference and every runtime reader of the
comfort target: no option is written, and nothing is reloaded. Off, away, a boost and a block win
over it: it waits, and the answer says for what.
"""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable, Container, Iterable, Mapping
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any, Final
from weakref import WeakKeyDictionary

import numpy as np

from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

from . import boost, comfort_band, wishes
from .comfort_floor import BAND_GAP_C, Asked, wanted
from .comfort_learning import MIN_OVERRIDE_DELTA
from .const import CONF_COMFORT_TEMP_DAY, CONF_MAX_TEMP, CONF_MIN_TEMP, CONF_TARGET_TEMP, DOMAIN, MODE_BOOST, MODE_COMFORT, SOLVING_MODES, finite_float
from .drift import utc_shift
from .plan_step import PLAN_STEP_MINUTES, plan_step_start
from .wishes import HOUSE
from .zone_groups import zone_place
from .zone_solver import zone_configs

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig
    from .solve_record import SolveRecord

#: A call within this of what the thermostat shows asks for nothing new: half a degree Fahrenheit, or the same turn twice.
SAME_C: Final = MIN_OVERRIDE_DELTA
#: How far one press of the two buttons goes, and the least it lasts.
STEP_C: Final = 1.0
LEAST: Final = timedelta(hours=2)
#: How near its wish a room counts as there: the gap its floor is held under it, and what a display rounds away.
NEAR_C: Final = BAND_GAP_C + 0.05
#: The day that makes a habit: the third one pressed the same way, each within a week of the one before.
HABIT, NEAR_DAYS = 3, 7
#: What a call can name for an end: whether it is the schedule's next day, or its next night; and no end at all.
NEXT: Final = {"tonight": False, "tomorrow_morning": True}
ALWAYS: Final = "always"
#: What the answer says stops a room, and which passes its own warmest (``_stop``).
STOPS: Final = ("asked_stopped_room", "asked_stopped_at", "asked_stopped_by", "asked_stopped_max", "asked_over", "asked_over_at")
_LOGGER = logging.getLogger(__name__)
_OUTSIDE = ("min_above_target", "max_below_target")


@dataclass
class Answer:
    """What the last plan made of the wishes in force."""

    asked: Mapping[str, Asked] = field(default_factory=dict)
    reached: dict[str, datetime | None] = field(default_factory=dict)
    cost: float | None = None
    #: What ``cost`` is the price of, and the day it is that day's: a wish without an end costs another sum tomorrow.
    priced: tuple[Mapping[str, Asked], date] | None = None
    stops: dict[str, dict[str, Any]] = field(default_factory=dict)
    again: set[str] = field(default_factory=set)  # the rooms whose last turn was the press of a habit


_ANSWERS: WeakKeyDictionary[Any, Answer] = WeakKeyDictionary()


def answer_of(coord: Any) -> Answer:
    return _ANSWERS.setdefault(coord, Answer())


def asked_of(book: wishes.Wishes, config: OptimizationConfig) -> dict[str, Asked]:
    """The room wishes of ``book`` as a solve reads them: of the house, and of each group that is there and heated."""
    places = {HOUSE, *(zone_place(z.group_id) for z in config.zones if z.heated)}
    return {w.target: Asked(w.value, w.until, w.turned) for w in book.held.values()
            if w.kind == wishes.ROOM and w.target in places and w.value is not None and w.turned is not None}


def of_zone(config: OptimizationConfig, zone: str) -> OptimizationConfig:
    """``config`` as ``zone`` reads it: the house's own, or that of the group placed there."""
    places = [zone_place(z.group_id) for z in config.zones]
    return zone_configs(config)[places.index(zone)] if zone in places else config


def _aim(config: OptimizationConfig, now: datetime, mode: str, zone: str) -> tuple[float, Asked | None]:
    """The schedule's figure for ``zone`` now, in Comfort mode its one target, and what was asked instead."""
    own, hour = of_zone(config, zone), now.hour + now.minute / 60.0
    return own.target_temp if mode == MODE_COMFORT else own.scheduled_temp(hour, now), own.asked_at(hour, now)


def shown_c(config: OptimizationConfig, now: datetime, mode: str, zone: str = HOUSE) -> float:
    """What ``zone``'s thermostat shows, °C: what the plan aims at now, and in Comfort mode the pump."""
    scheduled, asked = _aim(config, now, mode, zone)
    return scheduled if asked is None else asked.over(scheduled)


def _own(book: wishes.Wishes, zone: str) -> wishes.Wish | None:
    """``zone``'s own wish. Refused where it only follows the house's: an end or a way back would be the whole house's."""
    wish = book.get(wishes.ROOM, zone)
    if wish is None and zone != HOUSE and book.get(wishes.ROOM, HOUSE) is not None:
        raise ServiceValidationError("This room follows what was asked of the whole house. Ask for a temperature for this room, or change the request for the house.",
                                     translation_domain=DOMAIN, translation_key="room_temperature_of_house")
    return wish


def _taken_back(held: boost.BoostState, zone: str, now: datetime) -> list[wishes.Wish]:
    """``zone``'s wish, or for the house every room's."""
    _own(held.book, zone)
    gone = [w.target for w in held.book.held.values() if w.kind == wishes.ROOM and zone in (HOUSE, w.target)]
    return [w for target in gone if (w := held.finish(wishes.ROOM, target, now)) is not None]


def settle(
    held: boost.BoostState, config: OptimizationConfig, mode: str, value: float | None, zone: str, now: datetime,
    until: datetime | None = None, *, dial: bool = False, back: bool = False,
) -> list[wishes.Wish] | None:
    """One turn onto the book: what it took the place of, None where it asks for what is there already.

    No ``value`` moves the end of the wish in force; ``back`` goes to the schedule. ``dial``: a figure as a thermostat
    takes it. At the schedule's own it is the way back. Near what is shown it changes nothing, so a repeat keeps a
    running wish and its end; only a figure meant to stay (no ``until``) takes that end away."""
    book, scheduled, shown = held.book, _aim(config, now, mode, zone)[0], shown_c(config, now, mode, zone)
    if dial and value is not None:
        running = book.get(wishes.ROOM, zone)
        if abs(value - shown) < SAME_C and (until is not None or running is None or running.until is None):
            return None
        back = abs(value - scheduled) < SAME_C
    if back:
        return _taken_back(held, zone, now) or None
    if value is None:
        if (own := _own(book, zone)) is None:
            raise ServiceValidationError("No temperature is asked for whose end could be changed.", translation_domain=DOMAIN, translation_key="room_temperature_no_wish")
        return book.put(replace(own, until=until))
    return book.put(wishes.Wish(wishes.ROOM, zone, None, until, value, value - scheduled))


def pressed_c(config: OptimizationConfig, now: datetime, mode: str, zone: str, state: Any, warmer: bool) -> float:
    """What one press asks for: a degree past both the target shown and the room, to half a degree, inside the band."""
    own, aim = of_zone(config, zone), shown_c(config, now, mode, zone)
    places = [zone_place(z.group_id) for z in config.zones]
    room = (state.zone_temperatures or {})[places.index(zone)] if zone in places else state.room_temperature
    asked = max(aim, room) + STEP_C if warmer else min(aim, room) - STEP_C
    return min(max(round(asked * 2.0) / 2.0, own.min_temp), own.max_temp)


def note_press(days: dict[str, tuple[int, int]], zone: str, warmer: bool, now: datetime) -> bool:
    """Count the day; whether it makes a habit, which the card then offers to keep. No time of a press is kept, and
    nothing lasting changes by itself. The store holds one pair of numbers a room, and none once the offer is made."""
    way, today = 1 if warmer else -1, dt_util.as_local(now).date().toordinal()
    count, last = days.get(zone, (0, 0))
    goes_on = count * way > 0 and 0 <= today - last <= NEAR_DAYS
    count = (abs(count) + (today > last) if goes_on else 1) * way
    if abs(count) >= HABIT:
        del days[zone]
        return True
    days[zone] = (count, today)
    return False


def next_switch(config: OptimizationConfig, now: datetime, *, to_day: bool) -> datetime:
    """When the schedule next goes to the day, or to the night, in local time."""
    for ahead in range(8):
        noon = (now + timedelta(days=ahead)).replace(hour=12, minute=0, second=0, microsecond=0, fold=0)
        at = noon.replace(hour=0) + timedelta(hours=config._comfort_pair(noon)[2 if to_day else 3])
        if at.timestamp() > now.timestamp():
            return at
    raise AssertionError("a day has a switch")


def rest_of(config: OptimizationConfig, now: datetime) -> datetime:
    """The end of the day or the night ``now`` is in, two hours at least, on a step of the plan: no end tells the minute of a press."""
    least = utc_shift(now, LEAST)
    if (step := plan_step_start(least)) != least:
        step = utc_shift(step, timedelta(minutes=PLAN_STEP_MINUTES))
    switch = min(next_switch(config, now, to_day=True), next_switch(config, now, to_day=False), key=datetime.timestamp)
    return max(switch, step, key=datetime.timestamp)


def next_end(config: OptimizationConfig, now: datetime, name: str) -> datetime:
    """``tonight``: when the night begins, or ends where it already runs. ``tomorrow_morning``: when the day begins."""
    day, night = next_switch(config, now, to_day=True), next_switch(config, now, to_day=False)
    return day if NEXT[name] or day.timestamp() < night.timestamp() else night


def end_of(config: OptimizationConfig, now: datetime, until: str | None) -> datetime | None:
    """The end a call names: the schedule's next night or next morning, a date and time, or ``ALWAYS``, which has none."""
    if until is None:  # whoever turned it, the thermostat, a button or an automation: as long as a button's
        return rest_of(config, now)
    if until == ALWAYS:
        return None
    if until in NEXT:
        return next_end(config, now, until)
    at = dt_util.parse_datetime(until)
    at = at if at is None or at.tzinfo is not None else at.replace(tzinfo=now.tzinfo)
    if at is None or at.timestamp() <= now.timestamp():
        raise ServiceValidationError(f'"{until}" is not tonight, tomorrow_morning, always, or a date and time ahead.', translation_domain=DOMAIN,
                                     translation_key="room_temperature_invalid_until", translation_placeholders={"until": until})
    return at


def place_of(config: OptimizationConfig, zone: str | None) -> str:
    """The wish's target for the action's ``zone``, the id of a zone group; refused where the plan keeps no such room warm."""
    heated = [z.group_id for z in config.zones if z.heated]
    if zone is not None and zone not in heated:
        zones = ", ".join(heated) or "-"
        raise ServiceValidationError(f'No heated zone "{zone}". Heated zones: {zones}.', translation_domain=DOMAIN,
                                     translation_key="room_temperature_unknown_zone", translation_placeholders={"zone": zone, "zones": zones})
    return HOUSE if zone is None else zone_place(zone)


def refuse_outside(value: float, own: OptimizationConfig) -> None:
    """Refuse a figure no band can hold, in the words the band's own rules have."""
    if finite_float(value) is None:  # "nan" passes HA's min/max test
        raise ServiceValidationError("The target temperature is not a finite number", translation_domain=DOMAIN,
                                     translation_key="target_temperature_not_finite")
    band = {CONF_MIN_TEMP: own.min_temp, CONF_MAX_TEMP: own.max_temp}
    if found := [v for v in comfort_band.violations({CONF_TARGET_TEMP: float(value)}, band) if v.code in _OUTSIDE]:
        raise ServiceValidationError(comfort_band.describe(found), translation_domain=DOMAIN, translation_key=f"comfort_band_{found[0].variant}",
                                     translation_placeholders=comfort_band.numbers(found))


def note_plan(coord: Any, record: SolveRecord, result: Any) -> None:
    """When each asked room gets there in the plan just made, and which room stops it, for the answer."""
    held, asked = answer_of(coord), record.config.asked
    held.asked, held.reached = asked, {zone: _reached_at(record, result, zone) for zone in asked}
    held.stops = {zone: _stop(record, result, zone) for zone in asked}
    if held.priced is not None and held.priced[0] != asked:
        held.cost = held.priced = None


def _reached_at(record: SolveRecord, result: Any, zone: str) -> datetime | None:
    """From when every heated room of ``zone`` is, and while the wish lasts stays, within the band's gap of what was
    asked. Only after its end, in a house slower than the wish: that instant, which the answer says is late."""
    start, until = result.timestamps[0], record.config.asked[zone].until
    there = np.ones(len(result.timestamps), dtype=bool)
    for own, _name, track, here in _rooms(record, result, zone):
        if not here or (goal := own.asked_at(start.hour + start.minute / 60.0, start)) is None:
            continue
        air = np.asarray(track, dtype=float)[:there.size]
        there[:air.size] &= air <= goal.value + NEAR_C if goal.turned < 0.0 else air >= goal.value - NEAR_C
    lasts = there.size if until is None else sum(at.timestamp() < until.timestamp() for at in result.timestamps)
    short = np.flatnonzero(~there[:lasts])
    first = 0 if not short.size else int(short[-1]) + 1
    if first >= lasts:
        late = np.flatnonzero(there[lasts:])
        if not late.size:
            return None
        first = lasts + int(late[0])
    at: datetime = result.timestamps[first]
    return at


def _stop(record: SolveRecord, result: Any, zone: str) -> dict[str, Any]:
    """Which room of ``zone`` falls shortest of its wish because the loop may warm no other past its own warmest, with the
    figure the plan gives it and that other room; and the room the plan has over its own warmest all the same."""
    config, until = record.config, record.config.asked[zone].until
    loop = next((s for s in config.asked_loop if s.until == until), None)  # the stretch that runs to this wish's own end
    lasts = slice(None) if until is None else slice(0, max(1, sum(at.timestamp() < until.timestamp() for at in result.timestamps)))
    rows = [(own, name, float(np.max(np.asarray(track, dtype=float)[lasts])), here) for own, name, track, here in _rooms(record, result, zone)]
    at = result.timestamps[0]
    short = [(missed, name, peak) for k, (own, name, peak, here) in enumerate(rows)
             if here and loop is not None and k != loop.first and (missed := _missed(own, at, peak, loop.of(own.asked_row))) > 0.0]
    over = max((round(peak, 1) - own.max_temp, name, peak) for own, name, peak, _ in rows)  # as the card shows it
    out: dict[str, Any] = {}
    if short:
        assert loop is not None
        _, out["asked_stopped_room"], peak = max(short)
        out["asked_stopped_at"] = round(peak, 1)
        out["asked_stopped_by"], out["asked_stopped_max"] = rows[loop.first][1], rows[loop.first][0].max_temp
    if over[0] > 0.0:
        out["asked_over"], out["asked_over_at"] = over[1], round(over[2], 1)
    return out


def _missed(own: OptimizationConfig, at: datetime, peak: float, top: float) -> float:
    """How far under its wish a room stays that the plan brings as far as the loop's bound ``top`` lets it, K; else 0."""
    hour = at.hour + at.minute / 60.0
    wish = wanted(own, at, lambda who: (who.scheduled_temp(hour, at), who._comfort_pair(at)[0]))
    if wish is None or wish.turned < 0.0 or top >= wish.value or peak < top - NEAR_C:
        return 0.0
    return max(0.0, wish.value - BAND_GAP_C - peak)


def _rooms(record: SolveRecord, result: Any, zone: str) -> list[tuple[OptimizationConfig, str, Any, bool]]:
    """Every room the plan tells apart: the comfort it is held to, its name, its planned air, and whether ``zone`` is it or holds it."""
    config, groups = record.config, record.params.zone_groups
    if result.zone_temps:
        return [(own, g.label or g.group_id, track, z.heated and zone in (HOUSE, zone_place(z.group_id)))
                for z, g, own, track in zip(config.zones, groups, zone_configs(config), result.zone_temps.values())]
    floors = result.zone_trajectories(record.params.two_zone_enabled)
    return [(config, name, track, True) for name, track in (((HOUSE, result.room_temp_trajectory),) if floors is None else zip(("upper", "lower"), floors))]


async def price_asked(coord: Any, simulate: Callable[..., Awaitable[Mapping[str, Any]]], record: SolveRecord) -> None:
    """What the wishes in force cost over the plan: its difference to the plan without them."""
    answer = await simulate({"asked": {}}, base=record)
    note_price(coord, record.config.asked, dt_util.now().date(), answer.get("cost_delta"))


def owes_price(coord: Any, today: date) -> bool:
    """Whether the wishes of the plan in hand have no price, or for one without an end none of today's."""
    held = answer_of(coord)
    if not held.asked:
        return False
    endless = any(wish.until is None for wish in held.asked.values())
    return held.priced is None or held.priced[0] != held.asked or (endless and held.priced[1] != today)


def note_price(coord: Any, asked: Mapping[str, Asked], today: date, cost_delta: float | None) -> None:
    held = answer_of(coord)
    held.priced, held.cost = (asked, today), None if cost_delta is None else -cost_delta


def _planned(answer: Answer, name: str, wish: wishes.Wish) -> dict[str, Any]:
    """What the plan in hand makes of ``wish``: from when, and what it costs."""
    at, today = answer.reached.get(name), answer.priced[1] if answer.priced is not None and answer.priced[0] == answer.asked else None
    return {
        "asked_reached_at": None if at is None else at.isoformat(),
        "asked_late": at is not None and wish.until is not None and at.timestamp() >= wish.until.timestamp(),
        "asked_cost": None if today is None else answer.cost,
        "asked_cost_day": today.isoformat() if today is not None and wish.until is None else None,
    }


def asked_view(coord: Any, zone: str = HOUSE) -> dict[str, Any]:
    """What ``zone`` was asked for, itself or with the house, as its entities and the card read it.

    ``asked_reached_at`` is there once a plan answers, ``asked_late`` where that is after the end; the cost is that of
    every wish, ``asked_cost_day`` the day it was made for where one has no end."""
    held, answer, config, mode, now = boost.held_for(coord), answer_of(coord), coord.comfort_now(), coord.plan_mode, dt_util.now()
    asked = asked_of(held.book, config)
    name = zone if zone in asked else HOUSE
    wish = held.book.get(wishes.ROOM, name)
    if wish is None:
        return {}
    scheduled = _aim(config, now, mode, zone)[0]
    waits = wishes.BOOST if mode == MODE_BOOST else held.book.waits_for(wish, now, held.standing)
    planned = waits is None and mode in SOLVING_MODES
    made = planned and answer.asked == asked
    stops = answer.stops.get(name, {}) if made else {}
    if config.asked_top_c < asked[name].value:
        stops = {"asked_stopped_at": config.asked_top_c, "asked_stopped_by": "valve"}
    return {
        "asked_temperature": wish.value, "asked_of": name,
        "asked_until": None if wish.until is None else wish.until.isoformat(),
        "asked_waits_for": waits, "asked_calculating": planned and not made,
        **{key: stops[key] for key in STOPS if key in stops},
        **(_planned(answer, name, wish) if made else {}),
        "scheduled_temperature": scheduled,
        "asked_ends": {end: next_end(config, now, end).isoformat() for end in NEXT},
        "asked_again": wish.until is not None and zone in answer.again,
    }


def room_of(coord: Any, zone: str) -> dict[str, str]:
    """The id and the name of the zone group at ``zone``, as its buttons say them; of the house nothing."""
    for group in () if zone == HOUSE else coord.thermal_params.zone_groups:
        if zone_place(group.group_id) == zone:
            return {"zone": group.group_id, "zone_name": group.label or group.group_id}
    return {}


async def turn(
    coord: Any, value: float | None, zone: str = HOUSE, *, until: str | None = None, dial: bool = False, again: bool = False, back: bool = False,
) -> list[wishes.Wish] | None:
    """One turn of ``coord``'s thermostat (:func:`settle`), on the book, on the disk and before the next plan. ``until``: :func:`end_of`.
    What it took the place of; None: it changed nothing."""
    await boost.session_restored(coord)
    now, config, mode = dt_util.now(), coord.comfort_now(), coord.plan_mode
    shown = shown_c(config, now, mode, zone)
    gone = settle(boost.held_for(coord), config, mode, value, zone, now, None if back else end_of(config, now, until), dial=dial, back=back)
    if gone is None:
        return None
    _LOGGER.info("Asked of %s: %s °C until %s", zone, value, until)
    (answer_of(coord).again.add if again else answer_of(coord).again.discard)(zone)
    coord.publish_asked()
    boost.arm_end(coord, now)
    await boost.persist(coord)
    if value is not None and not config.asked and zone == HOUSE:  # a room on its way to a wish says nothing of the plan
        await coord.record_setpoint_override(float(value), shown)
    return gone


def ask_plan(hass: Any, entry: Any) -> None:
    """A new plan for what was just asked, off the call: the solve takes 30 to 70 s on a Pi."""
    entry.async_create_background_task(hass, entry.runtime_data.async_request_refresh(), name=f"{DOMAIN}_action_refresh")


def lone_target(updates: dict[str, Any]) -> float | None:
    """The target of a schedule call that names no day's comfort, taken out of ``updates``: it is asked for, not stored (#5168)."""
    return None if CONF_COMFORT_TEMP_DAY in updates else updates.pop(CONF_TARGET_TEMP, None)


async def state_schedule(hass: Any, entries: Iterable[Any], value: float | None, reloading: Container[str]) -> None:
    """A stated schedule onto the wishes of ``entries``: ``value`` is asked of the house without an end, and no value ends
    what was asked. ``reloading``: the ids of the entries whose options are written next, which plan anew by themselves."""
    if value is not None:  # of every entry before the first is turned
        for entry in entries:
            refuse_outside(value, entry.runtime_data.comfort_now())
    for entry in entries:
        gone = await turn(entry.runtime_data, value, until=ALWAYS, dial=True, back=value is None)
        if gone is not None and entry.entry_id not in reloading:
            ask_plan(hass, entry)


async def press(coord: Any, warmer: bool, zone: str) -> bool:
    """One press of too cold (``warmer``) or too warm: a degree on, for the rest of the day or the night."""
    await boost.session_restored(coord)
    config, now = coord.comfort_now(), dt_util.now()
    again = note_press(boost.held_for(coord).feel_days, zone, warmer, now)
    asked = pressed_c(config, now, coord.plan_mode, zone, coord.arbiter_inputs().state, warmer)
    return await turn(coord, asked, zone, again=again) is not None
