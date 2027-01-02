"""The pause: Off until a chosen time, then back in the mode the person chose.

It is one wish in the one book (``wishes``), and the chosen mode is never overwritten: while it
stands ``coordinator.mode`` answers Off, so every reader of Off -- the writers, the hand-back, the
plan, the thermostat -- treats the house as Off treats it, and taking the wish out is the whole
way back. It ends at its time, by hand, by any mode chosen, and where a thermometer reads the room
at the house's own lowest temperature (``boost.room_at_lowest``), with a notice. An estimated room
ends nothing and neither does the cold outdoors: the pump's own control serves both.
"""
from __future__ import annotations

from collections.abc import Awaitable
from dataclasses import replace
from datetime import datetime, timedelta
from typing import Any

from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

from . import boost, issues, wishes
from .const import DOMAIN, MODE_AUTO, MODE_OFF
from .drift import utc_shift

#: The switch's length, as a boost's and a block's; the time entity sets any other end.
LENGTH = timedelta(hours=boost.BOOST_HOURS)
ISSUE_COLD = "pause_ended_cold"


def wish_of(coord: Any) -> wishes.Wish | None:
    """The pause in force. Its presence is the answer, never the clock: it ends at a cycle's start."""
    return wishes.book_of(coord).get(wishes.PAUSE, wishes.HOUSE)


def mode_in_force(coord: Any, chosen: str) -> str:
    """Off in a pause, else the mode ``chosen``."""
    return chosen if wish_of(coord) is None else MODE_OFF


def for_length(now: datetime, length: timedelta = LENGTH) -> wishes.Wish:
    return wishes.Wish(wishes.PAUSE, wishes.HOUSE, now, utc_shift(now, length))


def until(end: datetime) -> wishes.Wish:
    return wishes.Wish(wishes.PAUSE, wishes.HOUSE, None, end)


def _refusal(key: str, text: str) -> ServiceValidationError:
    return ServiceValidationError(text, translation_domain=DOMAIN, translation_key=key)


def _too_cold(coord: Any, now: datetime) -> bool:
    return boost.room_at_lowest(coord.comfort_floors_c(now)[0], coord.arbiter_inputs())


def comes_back(chosen: str, wish: wishes.Wish | None) -> str:
    """The mode after ``wish``: the one chosen, Auto where a pause is pressed in Off."""
    return MODE_AUTO if wish is not None and chosen == MODE_OFF else chosen


def put(coord: Any, wish: wishes.Wish | None, now: datetime) -> Awaitable[None]:
    """``wish`` in place of the pause and of an earlier one's notice, and the save still to be awaited. Refused where it would end at once."""
    book = wishes.book_of(coord)
    if wish is not None:
        if wish.ended(now):
            raise _refusal("pause_end_not_ahead", "The end of the pause must lie ahead")
        if _too_cold(coord, now):
            raise _refusal("pause_room_too_cold", "A thermometer reads the room at the lowest temperature of the house")
    had = [kind for kind in (wishes.PAUSE, wishes.PAUSE_CUT) if book.take(kind, wishes.HOUSE) is not None]
    if wish is not None:
        book.put(wish)
    return _saved(coord, bool(had) or wish is not None)


async def _saved(coord: Any, changed: bool) -> None:
    if changed:
        await boost.persist(coord)


async def async_settle(coord: Any) -> None:
    """A cycle's start, once the sensors are read: the pause ends if its time has come or the room is at the line."""
    await boost.session_restored(coord)
    now, book, was = dt_util.now(), wishes.book_of(coord), coord.mode
    over = book.lapse(now, (wishes.PAUSE, wishes.PAUSE_CUT))
    if (wish := wish_of(coord)) is not None and _too_cold(coord, now):
        over.append(wish)
        book.take(wishes.PAUSE, wishes.HOUSE)
        book.put(replace(wish, kind=wishes.PAUSE_CUT))
    if over:
        await coord.mode_moved(was)
        await boost.persist(coord)
    boost.arm_end(coord, now)
    cut = book.get(wishes.PAUSE_CUT, wishes.HOUSE)
    end = "" if cut is None or cut.until is None else dt_util.as_local(cut.until).strftime("%Y-%m-%d %H:%M")
    issues.set_issue(coord.hass, ISSUE_COLD, cut is not None, placeholders={"until": end}, entry_id=coord.entry.entry_id)


async def async_turn_on(coord: Any) -> None:
    """The optimizer turned on, from the switch or the thermostat: back from a pause in the mode chosen, else Auto."""
    await coord.async_set_mode(MODE_AUTO if wish_of(coord) is None else None, refresh=False)
