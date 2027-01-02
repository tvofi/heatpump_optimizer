"""A turn of the thermostat: what a person asked of a room, until when, and what the house answers.

A turn is a wish (``wishes.ROOM``), the house's or a zone group's, kept in the store of the others.
``OptimizationConfig.asked`` carries it to the solve, its savings reference and every runtime reader of the
comfort target: no option is written, and nothing is reloaded. Off, away, a boost and a block win
over it: it waits, and the answer says for what.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any, Final
from weakref import WeakKeyDictionary

import numpy as np

from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

from . import boost, comfort_band, wishes
from .comfort_floor import BAND_GAP_C, Asked
from .comfort_learning import MIN_OVERRIDE_DELTA
from .const import CONF_MAX_TEMP, CONF_MIN_TEMP, CONF_TARGET_TEMP, DOMAIN, MODE_BOOST, MODE_COMFORT, SOLVING_MODES, finite_float
from .drift import utc_shift
from .plan_step import PLAN_STEP_MINUTES
from .wishes import HOUSE
from .zone_groups import zone_place
from .zone_solver import zone_configs

if TYPE_CHECKING:
    from .optimizer import OptimizationConfig

#: A call within this of what the thermostat shows asks for nothing new: half a degree Fahrenheit, or the same turn twice.
SAME_C: Final = MIN_OVERRIDE_DELTA
#: A thermostat that mirrors this one repeats each change rounded to its own step: half a degree of a whole one, at most this late.
ECHO_C: Final = 0.5
ECHO: Final = timedelta(minutes=1)
#: How far one press of the two buttons goes, and the least it lasts.
STEP_C: Final = 1.0
LEAST: Final = timedelta(hours=2)
#: The day that makes a habit: the third one pressed the same way, each within a week of the one before.
HABIT, NEAR_DAYS = 3, 7
#: What a call can name for an end: whether it is the schedule's next day, or its next night.
NEXT: Final = {"tonight": False, "tomorrow_morning": True}
_OUTSIDE = ("min_above_target", "max_below_target")


@dataclass
class Answer:
    """What the last plan made of the wishes in force."""

    asked: Mapping[str, Asked] = field(default_factory=dict)
    reached: dict[str, datetime | None] = field(default_factory=dict)
    cost: float | None = None
    #: What ``cost`` is the price of, and the day it is that day's: a wish without an end costs another sum tomorrow.
    priced: tuple[Mapping[str, Asked], date] | None = None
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


def _taken_back(held: boost.BoostState, zone: str, now: datetime) -> list[wishes.Wish]:
    """``zone``'s wish, or for the house every room's."""
    gone = [w.target for w in held.book.held.values() if w.kind == wishes.ROOM and zone in (HOUSE, w.target)]
    return [w for target in gone if (w := held.finish(wishes.ROOM, target, now)) is not None]


def settle(
    held: boost.BoostState, config: OptimizationConfig, mode: str, value: float | None, zone: str, now: datetime,
    until: datetime | None = None, *, dial: bool = False,
) -> list[wishes.Wish] | None:
    """One turn onto the book: what it took the place of, None where it asks for what is there already.

    No ``value`` with an ``until`` moves the end of the wish in force; with neither, back to the schedule. ``dial``: a
    call that can give no end (the climate entity's). Near what is shown it changes nothing, so a repeat keeps
    a running wish and its end; at the schedule's own figure it is the way back."""
    book, scheduled, shown = held.book, _aim(config, now, mode, zone)[0], shown_c(config, now, mode, zone)
    there = book.get(wishes.ROOM, zone) or book.get(wishes.ROOM, HOUSE)
    if value is None and until is not None:
        return None if there is None else book.put(replace(there, until=until))
    if dial and value is not None:
        if abs(value - shown) < SAME_C:
            return None
        value = None if abs(value - scheduled) < SAME_C else value
    if value is None:
        return _taken_back(held, zone, now) or None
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


def is_echo(value: float, shown: float | None, moved: datetime | None, now: datetime) -> bool:
    """Whether a call is a whole-degree mirror's answer to the half degree this thermostat has just gone to by itself."""
    return (moved is not None and shown is not None and now - moved < ECHO and value.is_integer()
            and not float(shown).is_integer() and abs(value - shown) <= ECHO_C)


def rest_of(config: OptimizationConfig, now: datetime) -> datetime:
    """The end of the day or the night ``now`` is in, two hours at least, on a step of the plan: no end tells the minute of a press."""
    least = utc_shift(now, LEAST)
    late = timedelta(minutes=least.minute % PLAN_STEP_MINUTES, seconds=least.second, microseconds=least.microsecond)
    return max(min(config.next_switch(now, to_day=True), config.next_switch(now, to_day=False)),
               utc_shift(least, timedelta(minutes=PLAN_STEP_MINUTES) - late if late else late))


def next_end(config: OptimizationConfig, now: datetime, name: str) -> datetime:
    """``tonight``: when the night begins, or ends where it already runs. ``tomorrow_morning``: when the day begins."""
    day, night = config.next_switch(now, to_day=True), config.next_switch(now, to_day=False)
    return day if NEXT[name] or day < night else night


def end_of(config: OptimizationConfig, now: datetime, until: str | None) -> datetime | None:
    """The end a call names: the schedule's next night or next morning, or a date and time; None stays until it is changed."""
    if until is None:
        return None
    if until in NEXT:
        return next_end(config, now, until)
    at = dt_util.parse_datetime(until)
    at = at if at is None or at.tzinfo is not None else at.replace(tzinfo=now.tzinfo)
    if at is None or at.timestamp() <= now.timestamp():
        raise ServiceValidationError(f"{until!r} is not a time ahead", translation_domain=DOMAIN,
                                     translation_key="room_temperature_invalid_until", translation_placeholders={"until": until})
    return at


def place_of(config: OptimizationConfig, zone: str | None) -> str:
    """The wish's target for the action's ``zone``, the id of a zone group; refused where the plan keeps no such room warm."""
    heated = [z.group_id for z in config.zones if z.heated]
    if zone is not None and zone not in heated:
        raise ServiceValidationError(f"No heated zone {zone!r}", translation_domain=DOMAIN, translation_key="room_temperature_unknown_zone",
                                     translation_placeholders={"zone": zone, "zones": ", ".join(heated) or "-"})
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


def note_plan(coord: Any, config: OptimizationConfig, result: Any) -> None:
    """When each asked room gets there in the plan just made, for the answer."""
    held, asked = answer_of(coord), config.asked
    held.asked, held.reached = asked, {zone: _reached_at(config, result, zone) for zone in asked}
    if held.priced is not None and held.priced[0] != asked:
        held.cost = held.priced = None


def _reached_at(config: OptimizationConfig, result: Any, zone: str) -> datetime | None:
    """From when every heated room of ``zone`` is, and while the wish lasts stays, within the band's gap of what was
    asked. Only after its end, in a house slower than the wish: that instant, which the answer says is late."""
    start, until = result.timestamps[0], config.asked[zone].until
    there = np.ones(len(result.timestamps), dtype=bool)
    for own, track in _rooms_of(config, result, zone):
        if (goal := own.asked_at(start.hour + start.minute / 60.0, start)) is None:
            continue
        air = np.asarray(track, dtype=float)[:there.size]
        there[:air.size] &= air <= goal.value + BAND_GAP_C + 0.05 if goal.turned < 0.0 else air >= goal.value - BAND_GAP_C - 0.05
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


def _rooms_of(config: OptimizationConfig, result: Any, zone: str) -> list[tuple[OptimizationConfig, Any]]:
    """``zone``'s planned air, each track with the comfort it is held to; of every heated room for the house."""
    if result.zone_temps:
        return [(own, track) for z, own, track in zip(config.zones, zone_configs(config), result.zone_temps.values())
                if z.heated and zone in (HOUSE, zone_place(z.group_id))]
    return [(config, t) for t in (result.upper_temp_trajectory, result.lower_temp_trajectory) if t] or [(config, result.room_temp_trajectory)]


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


def view(coord: Any, zone: str = HOUSE) -> dict[str, Any]:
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
    return {
        "asked_temperature": wish.value, "asked_of": name,
        "asked_until": None if wish.until is None else wish.until.isoformat(),
        "asked_waits_for": waits, "asked_calculating": planned and not made,
        "asked_stopped_at": config.asked_top_c if name == HOUSE and config.asked_top_c < asked[name].value else None,
        **(_planned(answer, name, wish) if made else {}),
        "scheduled_temperature": scheduled,
        "asked_ends": {end: next_end(config, now, end).isoformat() for end in NEXT},
        "asked_again": wish.until is not None and zone in answer.again,
    }


async def turn(
    coord: Any, value: float | None, zone: str = HOUSE, *, until: datetime | None = None, dial: bool = False, again: bool = False,
) -> list[wishes.Wish] | None:
    """One turn of ``coord``'s thermostat (:func:`settle`), on the book, on the disk and before the next plan.
    What it took the place of; None: it changed nothing."""
    await boost.session_restored(coord)
    now, config, mode = dt_util.now(), coord.comfort_now(), coord.plan_mode
    shown = shown_c(config, now, mode, zone)
    gone = settle(boost.held_for(coord), config, mode, value, zone, now, until, dial=dial)
    if gone is None:
        return None
    (answer_of(coord).again.add if again else answer_of(coord).again.discard)(zone)
    coord.publish_asked()
    boost.arm_end(coord, now)
    await boost.persist(coord)
    if value is not None and not config.asked and zone == HOUSE:  # a room on its way to a wish says nothing of the plan
        await coord.async_turned(float(value), shown)
    return gone


async def press(coord: Any, warmer: bool, zone: str) -> bool:
    """One press of too cold (``warmer``) or too warm: a degree on, for the rest of the day or the night."""
    await boost.session_restored(coord)
    config, now = coord.comfort_now(), dt_util.now()
    again = note_press(boost.held_for(coord).feel_days, zone, warmer, now)
    asked = pressed_c(config, now, coord.plan_mode, zone, coord.arbiter_inputs().state, warmer)
    return await turn(coord, asked, zone, until=rest_of(config, now), again=again) is not None
