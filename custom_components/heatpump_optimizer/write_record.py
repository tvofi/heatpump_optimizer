"""What became of a command to a device, and whether the device still shows it.

Plain records, importing neither Home Assistant nor the latch, so the modules the solve
process loads may hold one (``mixing_valve.ValveTarget``). ``write_door`` makes
the calls these describe.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any

#: How long a written value may read otherwise before that is a miss: two of
#: Home Assistant's default 30 s polls and margin.
HELD_GRACE_S = 90.0
#: A value the entity did not hold after one more write is sent again this far apart.
NOT_HELD_RETRY_S = 6 * 3600.0
#: The writes of a standing value again that one entity gets in 24 h.
RESENDS_PER_DAY = 6
DAY_S = 86400.0


class Sent(IntEnum):
    """What became of a command; true only where it landed."""

    #: Nothing was sent and nothing is owed: not due, not ours to write, or no value the entity takes.
    HELD = 0
    #: The call was made and raised nothing.
    LANDED = 1
    #: It did not arrive: the entity is away or the call raised. The next pass sends it again.
    OWED = 2

    def __bool__(self) -> bool:
        return self is Sent.LANDED


def delivers_to(state: Any) -> bool:
    """Whether Home Assistant delivers a service call to the entity: it has a
    state and that state is not ``unavailable``.

    An ``unknown`` entity is still available and takes the call (D16-s1-05).
    """
    return state is not None and str(getattr(state, "state", "")) != "unavailable"


def by_person(state: Any) -> bool:
    """Whether a signed-in person's call made this state write: the optimizer's own calls name no user."""
    context = getattr(state, "context", None)
    return context is not None and context.user_id is not None


@dataclass
class Standing:
    """The value one entity was last sent, and whether it still shows it.

    Stamps are seconds on one clock of the caller's, which hands in ``now``.
    """

    #: The last value written, in the unit its reading comes in; ``None`` before any.
    written: float | None = None
    written_at: float = 0.0
    #: Consecutive misses of ``written`` after the grace; two and it is not held.
    misses: int = 0
    #: A person set the value the entity shows instead (``off_restore.watch_person``): theirs until the next new value.
    theirs: bool = False
    #: The stamps of the writes of a standing value again in the last 24 h.
    resent: deque[float] = field(default_factory=deque)

    def note(self, value: float, now: float) -> None:
        """``value`` landed."""
        if value != self.written:
            self.misses = 0
        else:
            self.resent.append(now)
        self.written, self.written_at, self.theirs = value, now, False

    def unsent(self) -> None:
        """The write :meth:`resend` asked for did not land, so the entity did not miss it: still due."""
        self.misses = 0 if self.misses < 2 else self.misses

    def lost(self, reading: float | None, tolerance: float, now: float) -> bool:
        """Whether the standing value is to be sent again: once after the grace, then every
        :data:`NOT_HELD_RETRY_S`. A missing reading is no miss."""
        if self.written is None or reading is None:
            return False
        if abs(reading - self.written) <= tolerance:
            self.misses, self.theirs = 0, False
            return False
        if now - self.written_at < HELD_GRACE_S:
            return False
        if self.misses >= 2:
            return now - self.written_at >= NOT_HELD_RETRY_S
        self.misses += 1
        return self.misses < 2

    def resend(self, state: Any, reading: float | None, tolerance: float, now: float) -> bool:
        """:meth:`lost`, at most :data:`RESENDS_PER_DAY` a day, and never over a person's own change."""
        while self.resent and now - self.resent[0] > DAY_S:
            self.resent.popleft()
        if not self.lost(reading, tolerance, now):
            return False
        self.theirs = self.theirs or by_person(state)
        if self.theirs:
            self.misses = 0
            return False
        if len(self.resent) >= RESENDS_PER_DAY:
            self.misses = 2
            return False
        return True
