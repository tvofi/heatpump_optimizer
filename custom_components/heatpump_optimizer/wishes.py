"""What a person asked for until when: one record, one answer to "has it ended"."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta

from .drift import utc_elapsed_seconds, utc_shift

BOOST = "boost"
BLOCK = "block"


@dataclass(frozen=True)
class Wish:
    """One wish. No ``until`` lasts until it is taken back; no ``start`` was not seen."""

    kind: str
    target: str
    start: datetime | None
    until: datetime | None

    @property
    def length(self) -> timedelta | None:
        if self.start is None or self.until is None:
            return None
        return timedelta(seconds=utc_elapsed_seconds(self.until, self.start))

    def stored(self) -> dict[str, object]:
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

    def lapse(self, now: datetime) -> list[Wish]:
        """Take out and return what has ended; hold the rest to its own length from ``now``."""
        over = [w for w in self.held.values() if w.ended(now)]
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

    def next_end(self) -> datetime | None:
        """The instant the one timer is set for."""
        ends = [w.until for w in self.held.values() if w.until is not None]
        return min(ends, key=lambda end: end.timestamp(), default=None)


def timer(later: Callable[[float], Callable[[], None]]) -> Callable[[float | None], None]:
    """``arm(seconds)``: one pending call ``later``, in place of the last; ``None`` only drops it."""
    pending: list[Callable[[], None]] = []

    def arm(after: float | None) -> None:
        while pending:
            pending.pop()()
        if after is not None:
            pending.append(later(after))

    return arm
