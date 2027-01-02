"""What a person asked for until when: one record, one answer to "has it ended"."""
from __future__ import annotations

from collections.abc import Callable, Collection
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from typing import Any
from weakref import WeakKeyDictionary

from homeassistant.core import callback
from homeassistant.helpers.event import async_call_later

from .drift import utc_elapsed_seconds, utc_shift

BOOST = "boost"
BLOCK = "block"
AWAY = "away"
PAUSE = "pause"
#: A pause a cold room ended, kept until the time the person chose: the notice that says so stands as long.
PAUSE_CUT = "pause_cut"
HOUSE = "house"
#: Laid on the action in hand; the end of any other kind needs a new plan.
ON_THE_ACTION = (BOOST, BLOCK)


@dataclass(frozen=True)
class Wish:
    """One wish. No ``until`` lasts until it is taken back. ``start`` belongs to a length pressed: an end given as a time of day has none, and no step of the clock moves it."""

    kind: str
    target: str
    start: datetime | None
    until: datetime | None

    @property
    def length(self) -> timedelta | None:
        if self.start is None or self.until is None:
            return None
        return timedelta(seconds=utc_elapsed_seconds(self.until, self.start))

    def as_record(self) -> dict[str, object]:
        """The wish as the store keeps it."""
        length = self.length
        return {**({} if self.until is None else {"until": self.until.isoformat()}),
                **({} if length is None else {"hours": length.total_seconds() / 3600.0})}

    def ended(self, now: datetime) -> bool:
        return self.until is not None and utc_elapsed_seconds(self.until, now) <= 0


@dataclass
class Wishes:
    """An install's wishes, one per kind and target. Every writer lapses first."""

    held: dict[tuple[str, str], Wish] = field(default_factory=dict)
    #: A clock stepped back shortened one: what is held is not what is stored.
    shortened: bool = False

    def get(self, kind: str, target: str) -> Wish | None:
        return self.held.get((kind, target))

    def live(self, kind: str, target: str, now: datetime) -> bool:
        wish = self.get(kind, target)
        return wish is not None and not wish.ended(now)

    def lapse(self, now: datetime, kinds: Collection[str]) -> list[Wish]:
        """Take out and return what has ended of ``kinds``; hold the rest to its own length from ``now``.

        Each writer lapses its own kinds. A kind that changes the mode or the plan ends at a cycle's
        start alone: anywhere else the action in hand is still the one cut under it."""
        over = [w for w in self.held.values() if w.kind in kinds and w.ended(now)]
        for wish in over:
            del self.held[wish.kind, wish.target]
        for key, wish in self.held.items():
            if wish.until is None or (length := wish.length) is None:
                continue
            if utc_elapsed_seconds(wish.until, now) > length.total_seconds():
                self.held[key] = replace(wish, start=now, until=utc_shift(now, length))
                self.shortened = True
        return over

    def put(self, wish: Wish) -> Wish | None:
        """``wish`` in place of the one of its kind and target, which is returned."""
        old = self.get(wish.kind, wish.target)
        self.held[wish.kind, wish.target] = wish
        return old

    def take(self, kind: str, target: str) -> Wish | None:
        return self.held.pop((kind, target), None)

    def next_end(self) -> Wish | None:
        """The wish the one timer is set for: the first to end."""
        return min((w for w in self.held.values() if w.until is not None), key=lambda w: w.until.timestamp(), default=None)


_BOOKS: WeakKeyDictionary[Any, Wishes] = WeakKeyDictionary()


def book_of(coord: Any) -> Wishes:
    """The one book of ``coord``'s entry, whoever asks first."""
    return _BOOKS.setdefault(coord, Wishes())



class EndTimer:
    """One pending call at the next end, in place of the last; the entry's unload drops it."""

    def __init__(self) -> None:
        self._drop: Callable[[], None] | None = None
        self._bound = False

    def arm(self, end: datetime | None, now: datetime, hass: Any, entry: Any, due: Callable[[], object]) -> None:
        self.drop()
        on_unload = getattr(entry, "async_on_unload", None)
        if end is None or on_unload is None:
            return
        if not self._bound:
            self._bound = True
            on_unload(self.drop)

        @callback
        def _due(_now: datetime) -> None:
            self._drop = None
            due()

        # A delay, not an instant: a clock that steps does not move it, and the next cycle sets it anew.
        self._drop = async_call_later(hass, max(0.0, utc_elapsed_seconds(end, now)), _due)

    def drop(self) -> None:
        if self._drop is not None:
            self._drop()
            self._drop = None
