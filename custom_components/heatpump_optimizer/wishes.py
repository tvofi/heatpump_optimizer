"""What a person asked for until when: one record, one table of its kinds, one answer to "has it ended"."""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, NamedTuple
from weakref import WeakKeyDictionary

from homeassistant.core import callback
from homeassistant.helpers.event import async_call_later

from .comfort_floor import HOUSE as HOUSE
from .const import MODE_OFF
from .drift import utc_elapsed_seconds, utc_shift

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

BOOST = "boost"
BLOCK = "block"
AWAY = "away"
ROOM = "room"
SPACE = "space"
DHW = "dhw"

#: What a wish lies on, and so where it ends. On the running action: at its minute, whoever opens the book.
#: On the plan, or on the state of the house a plan was made for: at the start of a cycle, which makes the next one.
#: A plan made for another state of the house does not outlive it (``BoostState.void``); one made for a wish does.
ON_ACTION, ON_PLAN, ON_HOUSE = "action", "plan", "house"

#: What a wish may wait for.
OFF, PAUSE, PUMP_MODE = "off", "pause", "pump_mode"


@dataclass(frozen=True)
class Kind:
    """One kind of wish. A new kind is a row here and its readers: no line of the code that ends, times, stores or loads."""

    lies_on: str
    #: Whether it may stand until it is taken back.
    endless: bool = False
    #: The mode in force while it stands; None leaves it.
    mode: str | None = None
    #: How long before its end it asks for a cycle.
    wakes: timedelta = timedelta(0)
    #: What holds it back while it stands, in the order it is told.
    waits: tuple[str, ...] = (OFF, PAUSE)
    #: The figures it is stored with; a record without one of them is no wish.
    figures: tuple[str, ...] = ()


KINDS: dict[str, Kind] = {
    BOOST: Kind(ON_ACTION, waits=(OFF, PAUSE, PUMP_MODE)),
    BLOCK: Kind(ON_ACTION),
    AWAY: Kind(ON_HOUSE, endless=True, waits=()),
    ROOM: Kind(ON_PLAN, endless=True, waits=(OFF, PAUSE, AWAY, BLOCK, BOOST), figures=("value", "turned")),
}


@dataclass(frozen=True)
class Wish:
    """One wish. No ``until`` lasts until it is taken back. ``start`` belongs to a length pressed: an end given as a time of day has none, and no step of the clock moves it."""

    kind: str
    target: str
    start: datetime | None
    until: datetime | None
    #: What was asked for, where a kind has a figure: a room's °C, and how far that is from the schedule it was turned from.
    value: float | None = None
    turned: float | None = None

    @property
    def row(self) -> Kind:
        return KINDS[self.kind]

    @property
    def length(self) -> timedelta | None:
        if self.start is None or self.until is None:
            return None
        return timedelta(seconds=utc_elapsed_seconds(self.until, self.start))

    def as_record(self) -> dict[str, object]:
        """The wish as the store keeps it; no end is written as no end."""
        length = self.length
        return {"until": None if self.until is None else self.until.isoformat(),
                **({} if length is None else {"hours": length.total_seconds() / 3600.0}),
                **{name: figure for name, figure in asdict(self).items() if name in self.row.figures}}

    def ended(self, now: datetime) -> bool:
        return self.until is not None and utc_elapsed_seconds(self.until, now) <= 0


def read_record(kind: str, target: str, record: object, when: Callable[[object], datetime | None]) -> Wish | None:
    """The stored wish, by its kind's row; None for one nobody can read: an end lost is not "no end"."""
    row = KINDS[kind]
    if not isinstance(record, Mapping) or "until" not in record:
        return None
    until = when(record["until"])
    if until is None and not (row.endless and record["until"] is None):
        return None
    figures: dict[str, Any] = {name: record.get(name) for name in row.figures}
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in figures.values()):
        return None
    return Wish(kind, target, None, until, **figures)


class Wake(NamedTuple):
    """When the one timer calls, and whether a cycle is due then or the overlay alone."""

    at: datetime
    cycle: bool


@dataclass
class Wishes:
    """An install's wishes, one per kind and target: the newest ask."""

    held: dict[tuple[str, str], Wish] = field(default_factory=dict)
    #: A clock stepped back shortened one: what is held is not what is stored.
    shortened: bool = False

    def get(self, kind: str, target: str) -> Wish | None:
        return self.held.get((kind, target))

    def live(self, kind: str, target: str, now: datetime) -> bool:
        wish = self.get(kind, target)
        return wish is not None and not wish.ended(now)

    def mode_asked(self) -> str | None:
        """The mode a standing wish puts in force. It stands until a cycle takes it out: the action in hand was made under it."""
        return next((mode for w in self.held.values() if (mode := w.row.mode) is not None), None) if self.held else None

    def waits_for(self, wish: Wish, now: datetime, standing: Mapping[str, tuple[str, ...]]) -> str | None:
        """What holds ``wish`` back, the first word of its row that holds; None while it acts.

        ``standing``: each word that holds in the house now, with the duties it holds back."""
        duty = DHW if wish.target == DHW else SPACE
        return next((word for word in wish.row.waits
                     if (self.live(word, duty, now) if word in (BOOST, BLOCK) else duty in standing.get(word, ()))), None)

    def _lapse(self, now: datetime, cycle: bool) -> list[Wish]:
        """Take out and return what has ended here; hold the rest to its own length. ``BoostState.expire`` alone calls it, and pays."""
        over = [w for w in self.held.values() if w.ended(now) and (cycle or w.row.lies_on == ON_ACTION)]
        for wish in over:
            del self.held[wish.kind, wish.target]
        for key, wish in self.held.items():
            if wish.until is None or (length := wish.length) is None:
                continue
            if utc_elapsed_seconds(wish.until, now) > length.total_seconds():
                self.held[key] = replace(wish, start=now, until=utc_shift(now, length))
                self.shortened = True
        return over

    def put(self, wish: Wish) -> list[Wish]:
        """The newest ask wins. Returned: what it took the place of, which the answer names; one for the house, every target's."""
        old = [w for w in self.held.values() if w.kind == wish.kind and wish.target in (w.target, HOUSE)]
        for gone in old:
            del self.held[gone.kind, gone.target]
        self.held[wish.kind, wish.target] = wish
        return old

    def take(self, kind: str, target: str) -> Wish | None:
        return self.held.pop((kind, target), None)

    def next_wake(self, now: datetime) -> Wake | None:
        """The first instant a wish needs somebody; at equal instants the cycle, which does the overlay's work too."""
        due = []
        for wish in self.held.values():
            if wish.until is None:
                continue
            early = utc_shift(wish.until, -wish.row.wakes)
            due.append(Wake(early if utc_elapsed_seconds(early, now) > 0 else wish.until, wish.row.lies_on != ON_ACTION))
        return min(due, key=lambda w: (w.at.timestamp(), not w.cycle), default=None)


def standing(chosen: str, in_force: str, away: bool, no_duty: tuple[bool, bool]) -> dict[str, tuple[str, ...]]:
    """What holds wishes back in a house now, and which duties (``Wishes.waits_for``)."""
    both = (SPACE, DHW)
    return {OFF: both if chosen == MODE_OFF else (), PAUSE: both if in_force == MODE_OFF else (), AWAY: both if away else (),
            PUMP_MODE: tuple(d for d, blocked in zip(both, no_duty) if blocked)}


_BOOKS: WeakKeyDictionary[Any, Wishes] = WeakKeyDictionary()


def book_of(coord: Any) -> Wishes:
    """The one book of ``coord``'s entry, whoever asks first."""
    if (book := _BOOKS.get(coord)) is None:
        book = _BOOKS[coord] = Wishes()
    return book


class EndTimer:
    """One pending call at the next end, in place of the last; the entry's unload drops it."""

    def __init__(self) -> None:
        self._drop: Callable[[], None] | None = None
        self._bound = False

    def arm(self, end: datetime | None, now: datetime, hass: Any, entry: HeatPumpOptimizerConfigEntry, due: Callable[[], object]) -> None:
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
