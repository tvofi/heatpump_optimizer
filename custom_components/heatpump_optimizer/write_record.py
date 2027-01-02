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


def _near(value: float | None, tolerance: float, *ours: float | None) -> bool:
    """Whether ``value`` shows one of ``ours``."""
    return value is not None and any(one is not None and abs(value - one) <= tolerance for one in ours)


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
    #: The entity is away, or shows the first value since, as a device that restarts does (``off_restore.watch_change``);
    #: or what it shows may be a call that raised and arrived.
    gone: bool = False
    #: When a call to it last raised since the last write; it may still arrive.
    raised_at: float | None = None
    #: The entity still showed ``written`` once its grace was over, so it had heard it.
    kept: bool = False
    #: Somebody set the value the entity shows instead: theirs until the next new value.
    theirs: bool = False
    #: A command under way or owed: its value, what the entity read ahead of it, and ``by_hand``.
    asked: tuple[float, float | None, bool] | None = None
    #: The stamps of the writes of a standing value again in the last 24 h.
    resent: deque[float] = field(default_factory=deque)

    def sending(self, value: float, before: float | None = None, *, by_hand: bool = False) -> None:
        """``value`` is about to be sent to an entity that reads ``before``: owed until it landed, :meth:`saw` it or it is dropped."""
        self.asked = value, before, by_hand

    def landed(self, now: float) -> None:
        """The call returned. What the entity has shown since stands where it told first (:meth:`saw`)."""
        if self.asked is not None:
            value, before, by_hand = self.asked
            self.note(value, now, before, by_hand=by_hand)

    def note(self, value: float, now: float, before: float | None = None, *, by_hand: bool = False) -> None:
        """``value`` landed on an entity that read ``before``."""
        if value != self.written:
            self.misses, self.before, self.earlier = 0, before, self.written
        else:
            self.resent.append(now)
        self.written, self.written_at, self.by_hand = value, now, by_hand
        self.theirs, self.gone, self.kept, self.raised_at, self.asked = False, False, False, None, None

    def unsent(self, raised_at: float | None = None) -> None:
        """A write did not land, so the entity did not miss it: still due. One that raised may have arrived."""
        self.misses = 0 if self.misses < 2 else self.misses
        if raised_at is not None:
            self.raised_at, self.gone, self.theirs = raised_at, True, False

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
        """The entity went from showing ``before`` to ``after``, None for no value, by a signed-in ``person`` or not, or ``away``.

        Judged here, not at the next step, which reads only the last of several changes: a value
        somebody set ahead of an outage stays theirs, and one set after it is no loss. A command still :attr:`asked`
        for arrived once the entity shows it, and is over where a ``person`` sets another value: neither is sent again.
        """
        if self._settled(before, after, person, tolerance, now):
            return
        if after != before and _near(before, tolerance, self.written):
            self.kept = self.kept or now - self.written_at >= HELD_GRACE_S
        if away:
            self.gone = True
        elif _near(after, tolerance, self.written):
            self.gone = self.theirs = False
        elif after is not None and after != before:
            # The first value after an outage, or soon after a call that raised, is the device's; the next one is somebody's.
            late_call = self.raised_at is not None and now - self.raised_at < HELD_GRACE_S
            self.gone, self.raised_at = late_call or (self.gone and before is None), None
            self.theirs = self.theirs or person or not self._dropped(after, tolerance)

    def _settled(self, before: float | None, after: float | None, person: bool, tolerance: float, now: float) -> bool:
        """Whether the change ends the command still :attr:`asked` for: it arrived, or a ``person`` set another value."""
        if self.asked is None or after is None or after == before:
            return False
        ours = _near(after, tolerance, self.asked[0])
        if ours or person:
            self.landed(now)
            self.theirs = not ours
        return ours or person

    def _dropped(self, value: float | None, tolerance: float) -> bool:
        """Whether the entity shows ``value`` because it dropped ours: after an outage, or one from before ours, which a
        device turned by hand shows for that reason only until it kept ours."""
        return self.gone or (_near(value, tolerance, self.before, self.earlier) and not (self.by_hand and self.kept))

    def resend(self, state: Any, reading: float | None, tolerance: float, now: float) -> bool:
        """:meth:`lost`, at most :data:`RESENDS_PER_DAY` a day, and never over somebody's own change.

        A device that lost the value reads one from before it again, or went away in between.
        Any other value is somebody's, whether set in Home Assistant or on the device itself.
        """
        while self.resent and now - self.resent[0] > DAY_S:
            self.resent.popleft()
        if not self.lost(reading, tolerance, now):
            return False
        self.theirs = self.theirs or by_person(state) or not self._dropped(reading, tolerance)
        if self.theirs:
            self.misses = 0
            return False
        if len(self.resent) >= RESENDS_PER_DAY:
            self.misses = 2
            return False
        return True
