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
    #: What the entity read ahead of the first write of ``written``, in the same unit.
    before: float | None = None
    #: The value written before ``written``, which a slow device may still show late.
    earlier: float | None = None
    #: The device has a knob or a button of its own, so the value from before is no sign of a loss once it kept ours.
    by_hand: bool = False
    #: What the entity shows need not be anybody's wish: it went away since it last showed ``written``, as a
    #: device that restarts does (``off_restore.watch_change``), or a later call to it raised and may have arrived.
    gone: bool = False
    #: The entity still showed ``written`` once its grace was over, so it had heard it.
    kept: bool = False
    #: Somebody set the value the entity shows instead: theirs until the next new value.
    theirs: bool = False
    #: The stamps of the writes of a standing value again in the last 24 h.
    resent: deque[float] = field(default_factory=deque)

    def note(self, value: float, now: float, before: float | None = None, *, by_hand: bool = False) -> None:
        """``value`` landed on an entity that read ``before``."""
        if value != self.written:
            self.misses, self.before, self.earlier = 0, before, self.written
        else:
            self.resent.append(now)
        self.written, self.written_at, self.by_hand = value, now, by_hand
        self.theirs, self.gone, self.kept = False, False, False

    def unsent(self, *, raised: bool = False) -> None:
        """A write did not land, so the entity did not miss it: still due. One that ``raised`` may have arrived."""
        self.misses = 0 if self.misses < 2 else self.misses
        self.gone = self.gone or raised

    def lost(self, reading: float | None, tolerance: float, now: float) -> bool:
        """Whether the standing value is to be sent again: once after the grace, then every
        :data:`NOT_HELD_RETRY_S`. A missing reading is no miss."""
        if self.written is None or reading is None:
            return False
        late = now - self.written_at >= HELD_GRACE_S
        if abs(reading - self.written) <= tolerance:
            self.misses, self.theirs, self.gone, self.kept = 0, False, False, self.kept or late
            return False
        if not late:
            return False
        if self.misses >= 2:
            return now - self.written_at >= NOT_HELD_RETRY_S
        self.misses += 1
        return self.misses < 2

    def saw(self, before: float | None, after: float | None, person: bool, away: bool, tolerance: float, now: float) -> None:
        """The entity went from showing ``before`` to ``after``, None for no value, by a signed-in ``person`` or not, or ``away``."""
        if self.written is None or (after == before and not away):
            return
        if before is not None and abs(before - self.written) <= tolerance:
            self.kept = self.kept or now - self.written_at >= HELD_GRACE_S
        elif away and before is not None and not self.gone:
            self.theirs = self.theirs or not self._came_back(before, tolerance)
        if after is not None and abs(after - self.written) <= tolerance:
            self.gone = self.theirs = False  # shown again: an outage is over
        elif after is not None:
            self.theirs = self.theirs or person
        self.gone = self.gone or away

    def _came_back(self, reading: float, tolerance: float) -> bool:
        """Whether ``reading`` is a value from before ``written``, and a device turned by hand never kept ours."""
        return any(value is not None and abs(reading - value) <= tolerance for value in (self.before, self.earlier)) \
            and not (self.by_hand and self.kept)

    def resend(self, state: Any, reading: float | None, tolerance: float, now: float) -> bool:
        """:meth:`lost`, at most :data:`RESENDS_PER_DAY` a day, and never over somebody's own change.

        A device that lost the value reads one from before it again, or went away in between.
        Any other value is somebody's, whether set in Home Assistant or on the device itself.
        """
        while self.resent and now - self.resent[0] > DAY_S:
            self.resent.popleft()
        if not self.lost(reading, tolerance, now):
            return False
        self.theirs = self.theirs or by_person(state) or not (self.gone or (reading is not None and self._came_back(reading, tolerance)))
        if self.theirs:
            self.misses = 0
            return False
        if len(self.resent) >= RESENDS_PER_DAY:
            self.misses = 2
            return False
        return True
