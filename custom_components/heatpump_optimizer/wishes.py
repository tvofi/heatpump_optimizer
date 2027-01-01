"""What a person asked for until when: one record, one answer to "has it ended"."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta

from .drift import utc_elapsed_seconds, utc_shift

BOOST = "boost"
BLOCK = "block"
AWAY = "away"
#: The target of a wish for the whole house; otherwise a duty, later a zone.
HOUSE = "house"


@dataclass(frozen=True)
class Wish:
    """One wish. No ``until`` lasts until it is taken back; no ``start`` was not seen."""

    kind: str
    target: str
    start: datetime | None
    until: datetime | None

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

    def lapse(self, now: datetime) -> list[Wish]:
        """Take out and return what has ended; hold the rest to its own length from ``now``."""
        over = [w for w in self.held.values() if w.ended(now)]
        for wish in over:
            del self.held[wish.kind, wish.target]
        for key, wish in self.held.items():
            if wish.until is None or wish.start is None:
                continue
            length = utc_elapsed_seconds(wish.until, wish.start)
            if utc_elapsed_seconds(wish.until, now) > length:
                self.held[key] = replace(wish, start=now, until=utc_shift(now, timedelta(seconds=length)))
                self.shortened = True
        return over

    def put(self, wish: Wish) -> Wish | None:
        """``wish`` in place of the one of its kind and target, which is returned."""
        old = self.get(wish.kind, wish.target)
        self.held[wish.kind, wish.target] = wish
        return old

    def take(self, kind: str, target: str) -> Wish | None:
        return self.held.pop((kind, target), None)

    def next_end(self) -> datetime | None:
        """The instant the one timer is set for."""
        ends = [w.until for w in self.held.values() if w.until is not None]
        return min(ends, key=lambda end: end.timestamp(), default=None)


def timer(track: Callable[..., Callable[[], None]], due: Callable[[datetime], None]) -> Callable[[datetime | None], None]:
    """``arm(end)``: one pending call of ``due`` at ``end``, in place of the last; ``None`` only drops it."""
    pending: list[Callable[[], None]] = []

    def arm(end: datetime | None) -> None:
        while pending:
            pending.pop()()
        if end is not None:
            pending.append(track(due, end))

    return arm
