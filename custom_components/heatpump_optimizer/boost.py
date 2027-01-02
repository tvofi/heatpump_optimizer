"""Timed boost and block overlays for hot water and space heating.

Each channel is a maximum-heat overlay on the live action for the length
the user chose (two hours from the switch, 15 min to eight hours from the
``set_boost`` service), or a block that zeroes that duty. A block switch
blocks for two hours. The card's block panel blocks every channel the entry
has at once (``CHANNEL_ALL``) for the length chosen. Space
boost matches the global boost mode (nameplate electrical power, the comfort
ceiling, full ECL displace).
DHW boost matches the planner's own hot-water ceiling (80 % of nameplate).
The channels are independent: one does not rewrite the other, and neither
stomps comfort or economy the way selecting the global boost mode does. A
block and a boost on one channel exclude each other. A safety floor holds a
block off while it acts, and the block resumes for what is left of its
period (``hold_off``); ``frost_hold`` and ``fault_hold`` act downstream of
the block on the supply switch and override it the same way.

State lives in a Store next to the away override, and in a weak map keyed
by coordinator so the coordinator class does not grow another attribute.
The coordinator adopts each cycle's plan action here, the overlay is
applied to a copy of it, and the switches call in.
"""
from __future__ import annotations

import asyncio
import math
from functools import partial
from collections.abc import Awaitable, Callable, Coroutine, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Protocol
from weakref import WeakKeyDictionary

from .store import QuarantiningStore, load_mapping, save_held
from .store_schema import admitted
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import away as away_mode, solve_gate, work
from .ceilings import FuseRoom
from . import hybrid_source
from . import room_source
from .drift import utc_elapsed_seconds, utc_shift
from .const import (
    BOOST_MAX_HOURS,
    BOOST_SPACE_SETTLE_TAIL_HOURS,
    BOOST_SPACE_SETTLE_TAIL_MAX_HOURS,
    DOMAIN,
    ECONOMY_ABSOLUTE_FLOOR,
    ECONOMY_MIN_TEMP_WIDENING,
    HOUSE_LOSS_MAX_SAMPLE_HOURS,
    MODE_BOOST,
    MODE_COMFORT,
    SPACE_PUMP_FLOOR_MARGIN_C,
)
from .dhw_schedule import hour_in_windows, windows_in_force
from .drift import stored_instant
from .zone_solver import widened_floor
from .entity import has_hot_water
from .payload import CurrentAction, REASON_BLOCK, REASON_BOOST, REASON_IDLE_FUSE, REASON_LEGIONELLA

BOOST_STORE_VERSION = 1
#: The switch's boost length, and the length of a boost stored without one.
BOOST_HOURS = 2
#: The bounds of a chosen length, and of a boost extended past its start.
BOOST_MIN = timedelta(minutes=15)
BOOST_MAX = timedelta(hours=BOOST_MAX_HOURS)
#: A block is the opposite of a boost, the duty zeroed: a block switch's
#: length, and that of a block stored without one.
BLOCK_HOURS = 2
#: ``set_boost``'s channel for a block of every channel the entry has.
CHANNEL_ALL = "all"
#: A held-off block resumes no sooner than this after it was held off, and
#: only once its reason's test fails by the margin below (no 15 min flapping:
#: the plan, which does not see the block, keeps planning heat).
HOLD_OFF_MIN = timedelta(minutes=60)
#: Resume margins, K: above the room threshold, above the cold rail outdoors,
#: and above the tank's minimum.
RESUME_ROOM_K = 0.5
RESUME_OUTDOOR_K = 1.0
RESUME_TANK_K = 2.0
_BLOCK_LEAD = timedelta(hours=BLOCK_HOURS)
#: The store's look-ahead: the furthest a stored expiry legitimately lies.
_MAX_LEAD = max(BOOST_MAX, _BLOCK_LEAD)
#: Why a safety floor released a block, published on the switch.
RELEASE_LEGIONELLA = "anti-legionella cycle is due"
RELEASE_DISINFECTION = "disinfection is running"
RELEASE_TANK = "the tank is at its minimum inside a demand window"
RELEASE_ROOM = "the room is at the safety floor"
RELEASE_COLD = "the house is below its plan while it is cold outside"
RELEASE_SYSID = "a measurement experiment is running"
RELEASE_STALE = "the plan is stale"
#: Installed by the pump arbiter, called ``(snap, now, room_k, outdoor_k)``.
#: boost does not import that module.
_cold_lease: Any = None
#: #1935: how long after a two-hour space overlay ends the interval
#: learners stay frozen; ``settle_tail`` scales it to the boosted time. The replay integrates from a plant state
#: propagated open-loop from the PLAN's trajectory, so the slab heat the
#: overlay added -- real in the house, absent from the model's -- keeps every
#: replay residual warm-side until the slab coupling re-equilibrates. The
#: slab's own time constant at the default parameters is C/H = 5.0/0.8 =
#: 6.25 h, and the gate arm measured the pre-study's 2 h guess insufficient
#: on its own (-34 % on the scale across two boost days, with the window
#: freeze already holding); two time constants clear ~86 % of the divergence.
SPACE_SETTLE_TAIL = timedelta(hours=BOOST_SPACE_SETTLE_TAIL_HOURS)
#: The decay constant the tail is two of.
_SETTLE_TAU = SPACE_SETTLE_TAIL / 2
#: The shortest tail: the interval learners' longest sample. A boost cancelled
#: inside one cycle leaves neither the overlay nor the interval tag at the next
#: learner run, and a counter span opened before the press would replay across
#: it; held this long, every interval and span that overlaps the boost carries
#: a frozen cycle.
_SETTLE_FLOOR = timedelta(hours=HOUSE_LOSS_MAX_SAMPLE_HOURS)
_BOOST_WINDOW = timedelta(hours=BOOST_HOURS)
#: The tail of a boosted sum of ``BOOST_MAX`` or more, and of an unknown one.
_SETTLE_CAP = timedelta(hours=BOOST_SPACE_SETTLE_TAIL_MAX_HOURS)


def settle_tail(boosted: timedelta | None, floor: timedelta = _SETTLE_FLOOR) -> timedelta:
    """The settling tail a space boost that ran for ``boosted`` in all owes.

    The divergence an overlay leaves is the heat it added, at most the
    nameplate times its length, and it decays with the slab's constant. The
    two-hour window's tail leaves ``e**-2`` of that window's divergence; any
    other boosted sum is held until it has decayed to the same residual, so its
    tail is ``tail + tau * ln(boosted / window)``, never longer than the tail
    of ``BOOST_MAX`` and never shorter than ``floor``. ``None``, a
    length nobody saw begin, owes the longest tail. Owner rulings 2026-11-12
    (round 10): the contributor's scaling, priced on the boosted sum; and
    2026-11-30 (R11-OWNER-BOOST-DURATION, remedy A): continued past the
    window up to ``BOOST_MAX``. Measured against the two-hour press by
    dev/audit/harnesses/boost_press_tail_walk.py.
    """
    if boosted is None or boosted >= BOOST_MAX:
        return _SETTLE_CAP
    if boosted <= timedelta(0):
        return floor
    return max(floor, SPACE_SETTLE_TAIL + _SETTLE_TAU * math.log(boosted / _BOOST_WINDOW))
#: The freeze reason ``_learning_frozen`` reports while the space overlay
#: (channel or global mode) is live or settling (#1935).
FREEZE_REASON = "boost_space"
CHANNEL_DHW = "dhw"
CHANNEL_SPACE = "space"
CHANNELS = (CHANNEL_DHW, CHANNEL_SPACE)


@dataclass(frozen=True)
class BoostOverlay:
    """The numbers the overlay prices its channels with (#1739).

    Built by the coordinator at each cycle from its own members; ``apply``
    receives it instead of reading the coordinator's privates. ``ecl_min``
    is the Off row's displace, which a space block writes; ``None`` leaves
    the plan's.
    """

    max_power: float
    max_temp: float
    ecl_max: float
    ecl_min: float | None = None


class _BoostCoord(Protocol):
    hass: Any
    entry: Any

    def adopt_action(self, action: CurrentAction) -> None: ...


@dataclass
class BoostState:
    """Per-channel expiry. A missing key is off."""

    until: dict[str, datetime] = field(default_factory=dict)
    #: The running boost's length, so its start is ``until - length``; a
    #: channel absent here is ``BOOST_HOURS`` long. Read only while on.
    length: dict[str, timedelta] = field(default_factory=dict)
    #: Per-duty block expiry. Same channel names as ``until``; a block and a
    #: boost on one channel are never both set.
    blocked: dict[str, datetime] = field(default_factory=dict)
    #: The block's length, the mirror of ``length``; absent is ``BLOCK_HOURS``.
    block_length: dict[str, timedelta] = field(default_factory=dict)
    #: The hold-off verdict: channel -> (reason, since) for a live block a
    #: safety floor holds off. Computed once per cycle by ``apply``, never
    #: persisted: a restart recomputes it at its first cycle.
    held_off: dict[str, tuple[str, datetime]] = field(default_factory=dict)
    #: The channels the entry has, set by ``apply``: a tankless entry has
    #: space alone, so its space block is a full block.
    channels: tuple[str, ...] = CHANNELS
    #: The block wrote the supply switch OFF over a cooling mode that read
    #: it ON; ``supply_link`` writes it ON once when the full block ends.
    #: Persisted: in a cooling season nothing else writes the switch back.
    cool_off: bool = False
    #: #1935: when the space overlay's settling tail ends -- set when the
    #: overlay ends (expiry or cancel) and when the global boost mode is
    #: left, ``settle_tail`` of the boosted sum from that end. Persisted: the replay
    #: baseline is gone after a restart, but the slab heat is not, so every
    #: replay after the first one would fold it.
    space_settle_until: datetime | None = None
    #: When the space overlay went live; ``None`` unseen.
    space_since: datetime | None = None
    #: When the global boost mode went live, ``None`` while it is not: the one
    #: answer to "is the mode live" (ADR-005). A mode restored as boost reads
    #: its restore, and its unseen start makes ``space_boosted`` unknown.
    mode_since: datetime | None = None

    #: The boosted time, over both surfaces, that ended since the learners
    #: were last free of a boost: boosts add up, so the heat a tail must clear
    #: is that of the sum, not of the last boost alone: ``settle_tail`` prices
    #: the tail on it, and it is persisted with the tail. ``None`` once a start nobody
    #: saw is in it. Cleared only by ``_clear_spent``.
    space_boosted: timedelta | None = timedelta(0)
    #: #3862: the user's "External heat block override" switch. Persisted, no
    #: timeout; ``external_heat.blocking`` applies it.
    ignore_extheat_block: bool = False
    #: What the main fuse leaves, read each cycle with the house meter: a boost it leaves no level waits (:meth:`running`). Never persisted.
    fuse: FuseRoom = FuseRoom()
    #: An end lay past its own length from the clock and was shortened: what
    #: is held is no longer what the store holds (#4481). Never persisted.
    held_to_length: bool = False
    #: The interval learners' longest sample at the configured interval; the coordinator sets it. Never persisted.
    sample_floor: timedelta = _SETTLE_FLOOR

    def settle(self, end: datetime, since: datetime | None) -> None:
        """Start the tail a space boost live from ``since`` until ``end`` owes.

        Adds the time it ran to ``space_boosted`` and prices the tail on the
        sum. Never shortens a tail already running: a short boost pressed
        inside a long one's tail leaves the longer.
        """
        self.space_boosted = self._boosted_with(end, since)
        until = utc_shift(end, settle_tail(self.space_boosted, self.sample_floor))
        held = self.space_settle_until
        if held is None or utc_elapsed_seconds(until, held) > 0:
            self.space_settle_until = until

    def _boosted_with(self, end: datetime, since: datetime | None) -> timedelta | None:
        """``space_boosted`` with a boost live from ``since`` until ``end`` added."""
        if since is None or self.space_boosted is None:
            return None
        return self.space_boosted + timedelta(seconds=max(0.0, utc_elapsed_seconds(end, since)))

    def freeze_end(self) -> datetime | None:
        """When the learners' boost freeze ends: the live overlay's end plus its tail, else the running tail.

        A forecast while the overlay is live: run to its end, the overlay
        adds its whole window to the boosted sum, and ``settle_tail`` prices
        that sum as ``settle`` will at the end. A cancel re-prices it on the
        time that ran (earlier), a second press or an extension moves it later. ``None`` with no overlay and no tail. A tail
        already running from an earlier boost is kept when it outlasts the
        live overlay's.
        """
        end, since = self.until.get(CHANNEL_SPACE), self.space_since
        if end is None and CHANNEL_SPACE in self.blocked:
            # A space block diverges the slab the other way, and is priced alike.
            end, since = self.blocked[CHANNEL_SPACE], self.started(CHANNEL_SPACE, block=True)
        projected = None if end is None else utc_shift(
            end, settle_tail(self._boosted_with(end, since), self.sample_floor))
        held = self.space_settle_until
        if projected is None or (held is not None and utc_elapsed_seconds(held, projected) > 0):
            return held
        return projected

    def _clear_spent(self, now: datetime) -> None:
        """Free the learners of past boosts once their tail ran out with no overlay live."""
        tail = self.space_settle_until
        if (tail is not None and utc_elapsed_seconds(tail, now) <= 0
                and CHANNEL_SPACE not in self.until and CHANNEL_SPACE not in self.blocked
                and self.mode_since is None):
            self.space_settle_until, self.space_boosted = None, timedelta(0)

    def note_mode(self, live: bool, now: datetime, *, seen: bool = True) -> None:
        """The global boost mode was entered (``live``) or left: leaving starts its tail.

        An entry not ``seen`` is a restart restoring the mode: its start, and so
        the boosted sum, is unknown.
        """
        if live:
            self._clear_spent(now)
            self.mode_since = now
            if not seen:
                self.space_boosted = None
        else:
            self.settle(now, self.mode_since)
            self.mode_since = None

    def active(self, channel: str, now: datetime) -> bool:
        end = self.until.get(channel)
        return end is not None and utc_elapsed_seconds(end, now) > 0

    def running(self, channel: str, now: datetime) -> bool:
        """:meth:`active`, and not waiting for room under the main fuse: what the pump is told to do."""
        return self.active(channel, now) and not self.fuse.full

    def block_active(self, channel: str, now: datetime) -> bool:
        end = self.blocked.get(channel)
        return end is not None and utc_elapsed_seconds(end, now) > 0

    def block_in_force(self, channel: str, now: datetime | None = None) -> bool:
        """A block set on ``channel`` and not held off; ``now`` also tests it live."""
        if channel not in self.blocked or channel in self.held_off:
            return False
        return now is None or self.block_active(channel, now)

    def full_block(self, now: datetime | None = None) -> bool:
        """Every channel the entry has is blocked and in force: no duty left."""
        return all(self.block_in_force(c, now) for c in self.channels)

    def _slots(self, block: bool) -> tuple[dict[str, datetime], dict[str, timedelta]]:
        """The (expiry, length) pair a boost or a block is kept in."""
        return (self.blocked, self.block_length) if block else (self.until, self.length)

    def length_of(self, channel: str, *, block: bool = False) -> timedelta:
        """The boost's (or block's) length on ``channel``: what it was pressed or extended to."""
        return self._slots(block)[1].get(channel, _BOOST_WINDOW)

    def started(self, channel: str, *, block: bool = False) -> datetime | None:
        """When the running boost (or block) on ``channel`` began, ``None`` while off."""
        end = self._slots(block)[0].get(channel)
        return None if end is None else utc_shift(end, -self.length_of(channel, block=block))

    def _expire_one(
        self,
        slots: dict[str, datetime],
        channel: str,
        end: datetime,
        now: datetime,
        lead: timedelta,
        *,
        settle: bool,
    ) -> None:
        if utc_elapsed_seconds(end, now) <= 0:
            slots.pop(channel, None)
            if settle and channel == CHANNEL_SPACE:
                # Anchored to the window's own end, not to when this
                # expiry was observed: re-equilibration starts when the
                # heat stopped (#1935).
                self.settle(end, self.space_since)
        elif utc_elapsed_seconds(end, now) > lead.total_seconds():
            # The clock stepped back since the window was set: its length is
            # a duration, not an instant (D1-s3-05), so it is held to that
            # length from now rather than for the step as well.
            slots[channel] = utc_shift(now, lead)
            self.held_to_length = True

    def expire(self, now: datetime) -> None:
        for channel, end in list(self.until.items()):
            self._expire_one(
                self.until, channel, end, now, self.length_of(channel), settle=True
            )
        for channel, end in list(self.blocked.items()):
            since = self.started(channel, block=True)
            self._expire_one(
                self.blocked, channel, end, now, self.length_of(channel, block=True), settle=False
            )
            if channel not in self.blocked:
                self._block_ended(channel, end, since)
        self._clear_spent(now)

    def _block_ended(self, channel: str, end: datetime, since: datetime | None) -> None:
        """Forget an ended block; a space block owes the learners its tail."""
        self.blocked.pop(channel, None)
        self.block_length.pop(channel, None)
        self.held_off.pop(channel, None)
        if channel == CHANNEL_SPACE:
            self.settle(end, since)

    def _note_space_boost_ended(self, now: datetime) -> None:
        # A cancel leaves the same diverged plant state an expiry does
        # (#1935), so it owes the same settling tail, for the time it ran.
        self.settle(now, self.space_since)

    def _set_blocked(
        self, channel: str, active: bool, now: datetime, duration: timedelta = _BLOCK_LEAD
    ) -> None:
        if channel in self.blocked:
            # A re-press or cancel ends the running block where it stands.
            self._block_ended(channel, now, self.started(channel, block=True))
        if active:
            # The later press wins. Cancelling a live space boost owes the
            # settling tail a cancel from the switch owes.
            if channel == CHANNEL_SPACE and self.active(channel, now):
                self._note_space_boost_ended(now)
            self.until.pop(channel, None)
            if channel == CHANNEL_SPACE:
                self._clear_spent(now)
            self.blocked[channel] = utc_shift(now, duration)
            if duration != _BLOCK_LEAD:
                self.block_length[channel] = duration

    def set(
        self,
        channel: str,
        active: bool,
        now: datetime,
        *,
        block: bool = False,
        duration: timedelta = _BOOST_WINDOW,
        extend: timedelta | None = None,
    ) -> None:
        """One press: a block or a boost started ``duration`` long, the running
        one extended by ``extend``, or a cancel."""
        if channel not in CHANNELS:
            raise ValueError(channel)
        if active and extend is not None:
            self.extend(channel, now, extend, block=block)
            return
        if block:
            self._set_blocked(channel, active, now, duration)
            return
        if active:
            # A boost press clears a block on the same channel, and a press
            # on a running boost restarts it: the later press wins.
            if channel in self.blocked:
                self._block_ended(channel, now, self.started(channel, block=True))
            if channel == CHANNEL_SPACE and not self.active(channel, now):
                self._clear_spent(now)
                self.space_since = now
            self.until[channel] = utc_shift(now, duration)
            self.length[channel] = duration
        else:
            was_live = self.active(channel, now)
            self.until.pop(channel, None)
            if channel == CHANNEL_SPACE and was_live:
                self._note_space_boost_ended(now)

    def overlay_start(self, end: datetime) -> datetime:
        """When the live space overlay ending at ``end`` began: its first
        press, else its window's start (a restore that kept no start)."""
        return self.space_since or utc_shift(end, -self.length_of(CHANNEL_SPACE))

    def drop(self, channel: str) -> None:
        """Forget ``channel``'s boost and block, settling no tail."""
        self.until.pop(channel, None)
        self.length.pop(channel, None)
        self.blocked.pop(channel, None)
        self.block_length.pop(channel, None)
        self.held_off.pop(channel, None)

    def restore_boost(self, channel: str, end: datetime, length: timedelta, now: datetime) -> None:
        """Adopt a stored boost, held to its own ``length`` from ``now``: the
        store admits ``_MAX_LEAD`` ahead, so a clock stepped back is held here,
        before any cycle runs."""
        self.until[channel] = end
        self.length[channel] = length
        self._expire_one(self.until, channel, end, now, length, settle=False)

    def extend(self, channel: str, now: datetime, delta: timedelta, *, block: bool = False) -> None:
        """Add ``delta`` to the running boost (or block), its start kept; off, start one of ``delta``.

        Capped at ``BOOST_MAX`` from the start, so the countdown's bar and the
        learners' boosted sum both stay continuous.
        """
        start = self.started(channel, block=block)
        live = self.block_active(channel, now) if block else self.active(channel, now)
        if start is None or not live:
            self.set(channel, True, now, block=block, duration=delta)
            return
        slots, lengths = self._slots(block)
        until = utc_shift(slots[channel], delta)
        cap = utc_shift(start, BOOST_MAX)
        if utc_elapsed_seconds(until, cap) > 0:
            until = cap
        slots[channel] = until
        lengths[channel] = dt_util.as_utc(until) - dt_util.as_utc(start)

    def as_dict(self) -> dict[str, Any]:
        self.expire(dt_util.now())
        dhw = self.until.get(CHANNEL_DHW)
        space = self.until.get(CHANNEL_SPACE)
        return {
            "boost_dhw_active": dhw is not None,
            "boost_dhw_until": dhw.isoformat() if dhw is not None else None,
            "boost_space_active": space is not None,
            "boost_space_until": space.isoformat() if space is not None else None,
        }


_STATES: WeakKeyDictionary[Any, BoostState] = WeakKeyDictionary()
# Each coordinator's session-restore gate (``spawn_restore_session``, L3).
_RESTORES: WeakKeyDictionary[Any, asyncio.Event] = WeakKeyDictionary()

# The last plan action, kept pristine for re-overlay (#1752). The overlay
# used to mutate ``_current_action`` in place, so a cycle that kept the plan
# (``no_prices``, ``solve_failed``, busy) also kept the boost: after a
# cancel the pump ran at nameplate power and maximum displace until the
# plan-stale gate. The same weak-map discipline as ``_STATES``.
_PLAN_BASES: WeakKeyDictionary[Any, CurrentAction] = WeakKeyDictionary()
# The fixed mode whose own action each base is (``base_mode``).
_BASE_MODES: WeakKeyDictionary[Any, str | None] = WeakKeyDictionary()


def adopt_plan(coord: _BoostCoord, action: CurrentAction, fixed: str | None = None) -> None:
    """Adopt ``action`` as the plan base the cycle overlays onto (#1752).

    Every whole-dict writer of the running action -- the solve, the fixed
    modes, the sysid override -- routes through here. The live action is
    the base unchanged until ``apply`` lays the overlay on a copy of it,
    so a cancelled or expired boost disappears on the next cycle whatever
    that cycle's solve outcome is. The slot itself is written by the
    coordinator's ``adopt_action`` (#1739): the state transition has one
    owner. ``fixed`` names the mode whose own action it is, not a plan's.
    """
    _PLAN_BASES[coord], _BASE_MODES[coord] = action, fixed
    coord.adopt_action(action)


def plan_base(coord: Any) -> CurrentAction | None:
    """The plan base the last cycle adopted, which the overlay is laid on; None before any."""
    return _PLAN_BASES.get(coord)


def base_mode(coord: Any) -> str | None:
    """The fixed mode whose own action :func:`plan_base` is; None for a plan's, and before any. It is not the mode
    in force where a mode was chosen and no cycle has come to its end since."""
    return _BASE_MODES.get(coord)


async def carry_out(
    coord: _BoostCoord, mode: str, action: Callable[[], CurrentAction], actuate: Callable[[], Awaitable[Any]],
) -> None:
    """Comfort and Boost in a cycle whose reads failed, as where no price covers now. Neither asks a price, so the
    mode's ``action`` is adopted and written as in any cycle. A timed pause in it ends on time (#5817)."""
    if mode in (MODE_COMFORT, MODE_BOOST):
        adopt_plan(coord, action(), mode)
        await actuate()


def held_for(coord: Any) -> BoostState:
    """In-memory boost state for this coordinator, created on first use."""
    held = _STATES.get(coord)
    if held is None:
        held = BoostState()
        _STATES[coord] = held
    return held


def extheat_block_ignored(coord: Any) -> bool:
    """The held switch; before the restore gate opens, the default False."""
    return held_for(coord).ignore_extheat_block


def space_boost_active(coord: Any, now: datetime | None = None) -> bool:
    """#1935: is boost space heating governing the action right now?

    Either surface — the channel overlay live, or the global boost mode
    selected. The live window only, not the settling tail: prediction
    suppression and the accuracy tag ask exactly "is the plan being
    overridden this interval". The learners' question
    (``space_learning_frozen``) additionally covers the plant-state
    divergence the overlay leaves behind.
    """
    return _mode_live(coord) or held_for(coord).running(CHANNEL_SPACE, now or dt_util.now())


def _mode_live(coord: Any) -> bool:
    """Is the global boost mode selected? Read from what ``note_mode_change`` was told."""
    return held_for(coord).mode_since is not None


def space_learning_frozen(coord: Any, now: datetime | None = None) -> bool:
    """#1935: boost space heating live, plus its settling tail.

    ``True`` from the moment either surface goes live until the plant state
    it diverged has re-equilibrated. The interval learners replay from a
    plant state propagated open-loop from the PLAN's trajectory, so heat the
    overlay added -- real in the house's slab, absent from the model's --
    leaves every replay residual warm-side until the slab coupling catches
    up: two boost days walked a converged, persisted
    ``house_heat_loss_scale`` from 1.04 to the 0.5 trust-region floor
    (R9-DIAG-1, #1935). Freezing through the tail is fail-closed -- a
    skipped interval loses convergence, a folded one corrupts a parameter
    that is persisted to disk.

    The channel check is PRESENCE in ``until``, not activity: the learners
    run before ``apply`` expires a window, so at the cycle that ends it the
    elapsed time reads zero and an activity test would fold the very
    interval the overlay governed for its whole span -- measured as a leak
    of one boosted sample per window on top of the tail below.
    """
    now = now or dt_util.now()
    held = held_for(coord)
    # A space block is frozen like a boost (R11-OWNER-HEAT-BLOCK): the plant
    # state it leaves is as far from the plan's trajectory, the other way.
    if space_boost_active(coord, now) or CHANNEL_SPACE in held.until or CHANNEL_SPACE in held.blocked:
        return True
    tail = held.space_settle_until
    return tail is not None and utc_elapsed_seconds(tail, now) > 0


def learning_freeze(coord: Any, raw: str | None) -> tuple[str, datetime | None] | None:
    """The answer the learners obey (``raw``, their ``_learning_frozen``) with its end.

    The end is known only for this module's own reason, and not while the
    global boost mode is selected (it ends when the user leaves it).
    """
    if raw is None:
        return None
    if raw != FREEZE_REASON or _mode_live(coord):
        return raw, None
    return raw, held_for(coord).freeze_end()


def interval_boosted(pending: Mapping[str, Any], coord: Any) -> bool:
    """#1935: did a boost overlay govern the interval ``pending`` describes?

    The flag captured when the interval began, or an overlay live at
    settlement -- a boost switched on mid-interval contaminates the pair
    even though the prediction was made clean. An overlay that begins
    exactly AT settlement governs only the next interval, not the one
    closing, so it does not tag this one.
    """
    if pending.get("boost_space"):
        return True
    now = dt_util.now()
    held = held_for(coord)
    end = held.until.get(CHANNEL_SPACE)
    if end is None or utc_elapsed_seconds(end, now) <= 0:
        return False
    return utc_elapsed_seconds(held.overlay_start(end), now) < 0


def note_mode_change(coord: Any, old: str | None, new: str, now: datetime | None = None) -> None:
    """#1935: the global boost mode entered or left; leaving starts its tail.

    The mode surface diverges the replayed plant state exactly as the
    channel overlay does -- same actuation, same mechanism -- so it owes
    the same tail, for the time the mode ran. ``old`` ``None`` is a restart
    restoring ``new``, whose start nobody saw (ADR-005).
    """
    if (old == MODE_BOOST) != (new == MODE_BOOST):
        held_for(coord).note_mode(new == MODE_BOOST, now or dt_util.now(), seen=old is not None)
        if old == MODE_BOOST:
            _schedule_persist(coord)

def overlay(
    action: CurrentAction,
    held: BoostState,
    *,
    max_power: float,
    max_temp: float,
    ecl_max: float,
    ecl_min: float | None = None,
) -> None:
    """Mutate ``action`` for every channel that is still live.

    A boosted channel's reason becomes ``REASON_BOOST``: the overlay replaced
    the plan's power for that channel, so the plan's reason for the step — an
    idle one, usually, since a boost is pressed when the plan is not heating —
    describes energy the plan never asked for. The settlement books the
    boosted draw under this code (#2256).

    The anti-legionella cycle is the one cause that survives: the observer in
    ``legionella.py`` reads ``dhw_reason`` to know the cycle is running and to
    credit it, and a user boost does not stop it.

    A boost is held to what the main fuse leaves, and waits where that is no level: the plan's action stands,
    which is bounded by the same fuse, and an idle channel says why.
    """
    nameplate, max_power = max_power, held.fuse.held(max_power)
    boosted = () if held.fuse.full else tuple(held.until)
    if held.fuse.full:
        _wait_for_fuse(action, held)
    if CHANNEL_SPACE in boosted:
        action["power"] = max_power
        action["setpoint"] = max_temp
        action["mode"] = "boost"
        action["power_normalized"] = max_power / nameplate
        action["heat_pump_on"] = True
        action["displace_value"] = ecl_max
        action["boost_space"] = True
        action["space_reason"] = REASON_BOOST
    if CHANNEL_DHW in boosted:
        action["dhw_power"] = max(0.1, max_power * 0.8)
        action["dhw_heating_active"] = True
        action["heat_pump_on"] = True
        action["boost_dhw"] = True
        if action.get("dhw_reason") != REASON_LEGIONELLA:
            action["dhw_reason"] = REASON_BOOST
        # The pump now runs for the tank, so a mode saying it does not would
        # publish a false Heat Pump Action (#1499).
        if action.get("mode") in (None, "off", "idle"):
            action["mode"] = "hot_water"
    _zero_blocked(action, held, ecl_min)


def _wait_for_fuse(action: CurrentAction, held: BoostState) -> None:
    """Name the main fuse on each idle channel whose boost waits for room under it."""
    if CHANNEL_SPACE in held.until and not action.get("power"):
        action["space_reason"] = REASON_IDLE_FUSE
    if CHANNEL_DHW in held.until and not action.get("dhw_power") and action.get("dhw_reason") != REASON_LEGIONELLA:
        action["dhw_reason"] = REASON_IDLE_FUSE


def within_fuse(row: dict[str, Any], room: FuseRoom, p_max: float, ecl_min: float) -> dict[str, Any]:
    """Comfort's or Boost's fixed ``row`` held to what the main fuse leaves, on a pump of ``p_max`` kW; off where that is no level.

    Without a guard, or on a row that runs nothing as Off's, the row itself."""
    if room.left_kw is None or not row["heat_pump_on"]:
        return row
    if room.full:
        return {**row, "mode": "idle", "power_normalized": 0.0, "heat_pump_on": False, "dhw_power": 0.0, "dhw_heating_active": False,
                "displace_value": ecl_min, "space_reason": REASON_IDLE_FUSE, "dhw_reason": REASON_IDLE_FUSE}
    held = {"power_normalized": room.held(p_max * row["power_normalized"]) / p_max}
    if row.get("dhw_power"):
        held["dhw_power"] = room.held(row["dhw_power"])
    return {**row, **held}


def drawn(action: Mapping[str, Any] | None, held: BoostState) -> tuple[float, datetime | None]:
    """What a person's boost draws now, kW, 0.0 without one, and when it ends; the Boost mode has no end.

    Two boosted channels share one pump: the larger draw, to the later end.
    """
    a = action or {}
    if a.get("mode") == MODE_BOOST and not a.get("boost_space"):
        return float(a.get("power") or 0.0), None
    live = [(float(a.get(leg) or 0.0), held.until[channel]) for channel, leg, flag in (
        (CHANNEL_SPACE, "power", "boost_space"), (CHANNEL_DHW, "dhw_power", "boost_dhw")) if a.get(flag) and channel in held.until]
    return (max(kw for kw, _ in live), max((end for _, end in live), key=datetime.timestamp)) if live else (0.0, None)


def blocks(held: BoostState, now: datetime) -> tuple[bool, bool]:
    """The space and the hot-water block in force."""
    return held.block_in_force(CHANNEL_SPACE, now), held.block_in_force(CHANNEL_DHW, now)


def unblocked(held: BoostState, duty: str | None, now: datetime) -> str | None:
    """``duty`` less a blocked one in force: ``None`` is the baseline's both, ``idle`` neither. No block leaves it."""
    space_off, dhw_off = blocks(held, now)
    if not space_off and not dhw_off:
        return duty
    space = duty in (None, "space", "both") and not space_off
    dhw = duty in (None, "dhw", "both") and not dhw_off
    return "both" if space and dhw else "space" if space else "dhw" if dhw else "idle"


def _zero_blocked(action: CurrentAction, held: BoostState, ecl_min: float | None = None) -> None:
    """Zero a blocked duty in force on the action copy.

    A single-channel block leaves ``heat_pump_on`` as the plan wrote it.
    ``_apply_action`` commands the supply switch from that flag, and it
    skips OFF only when the pump's own mode blocks both channels or is
    cooling. Zeroing the flag here would switch the supply off for one
    duty. The arbiter drops that duty and gates it off (``pump_arbiter._idle_row``).

    A full block (``BoostState.full_block``) leaves no duty, so that reason
    is gone: the action takes the Off row's ``heat_pump_on`` and mode too,
    and a supply-switch-only or ECL install is told to stop. The space
    block writes the ECL displace minimum, the one space actuation the
    action carries for it. The setpoint is left as planned. No actuator
    writes it outside a boost, and ``record_setpoint_override`` measures a
    user's override against it.
    """
    if held.block_in_force(CHANNEL_SPACE):
        action["power"] = 0.0
        if "power_normalized" in action:
            action["power_normalized"] = 0.0
        if ecl_min is not None:
            action["displace_value"] = ecl_min
        action["space_reason"] = REASON_BLOCK
    if held.block_in_force(CHANNEL_DHW):
        action["dhw_power"] = 0.0
        action["dhw_heating_active"] = False
        action["dhw_reason"] = REASON_BLOCK
    if held.full_block():
        action["heat_pump_on"] = False
        action["mode"] = "idle"


def apply(coord: _BoostCoord, specs: BoostOverlay) -> None:
    """Expire, then lay the overlay on a COPY of the plan base (#1752).

    The published and actuated action is rebuilt every cycle from the base
    the solve or mode block last adopted, never carried forward from the
    previous cycle's overlaid dict, so a boost that is no longer live is
    gone from the action whatever kept the plan. ``specs`` are the
    coordinator's overlay numbers, passed in (#1739) rather than read off
    its privates.
    """
    now = dt_util.now()
    held = held_for(coord)
    tail = held.space_settle_until
    held.expire(now)
    if not has_hot_water(coord):
        # No tank to heat: a DHW boost or block set or restored anyway is
        # dropped here, the one place it could reach the action (#1527).
        held.drop(CHANNEL_DHW)
    held.channels = CHANNELS if has_hot_water(coord) else (CHANNEL_SPACE,)
    snap = _floor_snap(coord)
    if snap is not None:
        hold_off(held, partial(block_release_reason, coord, now=now, snap=snap), now)
    base = _PLAN_BASES.get(coord)
    action: CurrentAction = {**base} if base else {}
    overlay(
        action,
        held,
        max_power=specs.max_power,
        max_temp=specs.max_temp,
        ecl_max=specs.ecl_max,
        ecl_min=specs.ecl_min,
    )
    coord.adopt_action(action)
    if held.space_settle_until != tail:
        _schedule_persist(coord)


def _store(coord: _BoostCoord) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(
        coord.hass,
        BOOST_STORE_VERSION,
        f"{DOMAIN}_{coord.entry.entry_id}_boost",
        lead=_MAX_LEAD,  # the settling tail's own field declares its longer lead
        naive_zone=dt_util.DEFAULT_TIME_ZONE,  # _parse_until's zone
    )


def _parse_until(raw: Any) -> datetime | None:
    return stored_instant(raw, dt_util.DEFAULT_TIME_ZONE)


def _store_payload(held: BoostState) -> dict[str, Any]:
    """What ``persist`` stores: an install that never boosted stores what it always did."""
    payload: dict[str, Any] = {
        channel: {"until": end.isoformat()}
        for channel, end in held.until.items()
    }
    # A length is stored only when it is not the switch's two hours, so a
    # two-hour boost stores what it always did.
    for channel, record in payload.items():
        if held.length_of(channel) != _BOOST_WINDOW:
            record["hours"] = held.length_of(channel).total_seconds() / 3600.0
    # Absent when no block is set, so a boost-only store is unchanged; a
    # block's length likewise only when not a switch's two hours.
    for channel, end in held.blocked.items():
        record = payload[f"block_{channel}"] = {"until": end.isoformat()}
        if held.length_of(channel, block=True) != _BLOCK_LEAD:
            record["hours"] = held.length_of(channel, block=True).total_seconds() / 3600.0
    if held.cool_off:
        payload["block_cool_off"] = True
    # #1935: the settling tail, the boosted time it was priced on, and the
    # live space overlay's start, so a restart neither drops the tail nor
    # prices a boost from its restart.
    if held.space_settle_until is not None:
        boosted = held.space_boosted
        payload["space_settle"] = {
            "until": held.space_settle_until.isoformat(),
            "boosted_h": None if boosted is None else boosted.total_seconds() / 3600.0,
        }
    if held.space_since is not None and CHANNEL_SPACE in held.until:
        payload[CHANNEL_SPACE]["since"] = held.space_since.isoformat()
    # Only when on, so the store of an install that never touches it is unchanged.
    if held.ignore_extheat_block:
        payload["ignore_extheat_block"] = True
    return payload


async def persist(coord: _BoostCoord) -> None:
    await save_held(
        coord, "boost state", lambda: _store(coord).async_save(lambda: _store_payload(held_for(coord))),
    )


async def restore(coord: Any) -> None:
    raw = await load_mapping(_store(coord), "boost state")
    if raw is None:
        return
    now = dt_util.now()
    held = held_for(coord)
    for channel in CHANNELS:
        payload = raw.get(channel)
        parsed = _parse_until(payload.get("until")) if isinstance(payload, Mapping) else None
        # Both sides through as_utc (#1299's rule): the loader keeps a naive
        # stamp naive when no zone is configured (F3.1's recorded decision),
        # and comparing it straight against an aware now is the TypeError the
        # store boundary exists to make unreachable. The comparison stays the
        # line the mutation pins name.
        if parsed is not None and dt_util.as_utc(parsed) > dt_util.as_utc(now):
            length = _restored_length(channel, payload)
            held.restore_boost(channel, parsed, length, now)
        block = raw.get(f"block_{channel}")
        if isinstance(block, Mapping):
            parsed_block = _parse_until(block.get("until"))
            if (
                parsed_block is not None
                and dt_util.as_utc(parsed_block) > dt_util.as_utc(now)
            ):
                _restore_block(held, channel, parsed_block, block, now)
    held.ignore_extheat_block = raw.get("ignore_extheat_block") is True
    held.cool_off = raw.get("block_cool_off") is True
    _restore_settle(held, raw, now)
    if held.held_to_length:
        # A stored end lies past the window it was pressed for: a later boot
        # would open that window afresh from the same stamp (#4481).
        await persist(coord)


def _restore_block(held: BoostState, channel: str, end: datetime, record: Mapping[str, Any], now: datetime) -> None:
    """Adopt a stored block: the store admits a boost's eight hours ahead, so a
    block is held to its own length from ``now``, before any cycle runs."""
    length = _restored_length(f"block_{channel}", record)
    held.blocked[channel] = end
    if length != _BLOCK_LEAD:
        held.block_length[channel] = length
    held._expire_one(held.blocked, channel, end, now, length, settle=False)


def _restored_length(channel: str, payload: Mapping[str, Any] | None) -> timedelta:
    """A stored boost's (``block_<channel>``: block's) length; absent or outside its declaration, two hours."""
    hours = (payload or {}).get("hours")
    if isinstance(hours, (int, float)) and admitted("boost", {channel: {"hours": hours}}):
        return timedelta(hours=hours)
    return _BOOST_WINDOW


def _restore_settle(held: BoostState, raw: Mapping[str, Any], now: datetime) -> None:
    """The persisted settling tail, while it runs, and the live overlay's start."""
    tail = raw.get("space_settle")
    tail = tail if isinstance(tail, Mapping) else {}
    until = _parse_until(tail.get("until"))
    if until is not None and dt_util.as_utc(until) > dt_util.as_utc(now):
        held.space_settle_until = until
        # Boosted time outside its declaration -- unreadable, or longer than any
        # run between two instants -- reads as a start nobody saw: unknown (D1-s2-06).
        hours = tail.get("boosted_h")
        # A restored boost mode's unknown sum stays unknown, whichever restore ran first.
        held.space_boosted = (timedelta(hours=hours) if isinstance(hours, (int, float))
                              and admitted("boost", {"space_settle": {"boosted_h": hours}})
                              and held.space_boosted is not None else None)
    space = raw.get(CHANNEL_SPACE)
    since = _parse_until(space.get("since")) if isinstance(space, Mapping) else None
    if since is not None and CHANNEL_SPACE in held.until:
        held.space_since = since
    end = _parse_until(space.get("until")) if isinstance(space, Mapping) else None
    if end is not None and CHANNEL_SPACE not in held.until:
        # The overlay ended while Home Assistant was down: it owes its tail.
        held.settle(end, since)
        held._clear_spent(now)


_HYBRID = "hybrid source flags"


def _hybrid_store(coord: Any) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(coord.hass, hybrid_source.HYBRID_STORE_VERSION,
                             f"{DOMAIN}_{coord.entry.entry_id}_hybrid_source", lead=None)


async def set_hybrid_source(
    coord: Any, config: Mapping[str, Any], *, enabled: bool | None = None, manual: bool | None = None,
    refresh: Callable[[], Coroutine[Any, Any, object]] | None = None,
) -> None:
    """The hybrid source's two switches (#4001): published once the session is restored, persisted
    whole, then ``refresh``. An unconfigured mode writes nothing."""
    await session_restored(coord)
    if not hybrid_source.configured(config):
        return
    flags = hybrid_source.adopt(coord, hybrid_source.changed(hybrid_source.flags_of(coord), enabled, manual))
    await save_held(coord, _HYBRID, lambda: _hybrid_store(coord).async_save(hybrid_source.payload(flags)))
    if refresh is not None:
        await refresh()


_PACE = "solve pace"


def _pace_store(hass: HomeAssistant, entry_id: str) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(hass, work.PACE_STORE_VERSION, f"{DOMAIN}_{entry_id}_solve_pace", lead=None)


async def keep_pace(hass: HomeAssistant, entry_id: str, gate: solve_gate.SolveGate) -> None:
    """Persist what the entry's solves took once one was killed, and the pace that ends such a spell.

    A computer that never had a solve killed writes nothing: its first full solve tells all there is to know.
    """
    pace, saved = gate.pace, gate.pace_saved
    if pace == saved or not (pace.kills or pace.row or saved.kills or saved.row):
        return
    store = _pace_store(hass, entry_id)
    if await save_held(store, _PACE, lambda: store.async_save(pace._asdict())):
        gate.pace_saved = pace


async def restore_pace(hass: HomeAssistant, entry_id: str, gate: solve_gate.SolveGate) -> None:
    """The pace of before the restart, so a computer known to be too slow is not tried in full again."""
    gate.pace_saved = work.stored_pace(await load_mapping(_pace_store(hass, entry_id), _PACE))
    if gate.pace == work.Pace():
        gate.pace = gate.pace_saved


_ROOM_SOURCE = "room source state"
_ROOM_SAVED_AT: WeakKeyDictionary[Any, datetime] = WeakKeyDictionary()
_ROOM_STORES: WeakKeyDictionary[Any, QuarantiningStore[dict[str, Any]]] = WeakKeyDictionary()


def room_source_store(coord: Any) -> QuarantiningStore[dict[str, Any]]:
    """Per-coordinator room-source store so wait_for_read sees the startup load."""
    if (store := _ROOM_STORES.get(coord)) is None:
        store = _ROOM_STORES[coord] = QuarantiningStore(
            coord.hass, room_source.ROOM_SOURCE_STORE_VERSION,
            f"{DOMAIN}_{coord.entry.entry_id}_room_source",
            naive_zone=dt_util.DEFAULT_TIME_ZONE,  # room_source.restore's zone, its reading clock's
        )
    return store


async def restore_room_source(coord: Any, config: Mapping[str, Any]) -> None:
    """Restore decaying room-source stored state after restart."""
    if not room_source.configured(config):
        return
    raw = await load_mapping(room_source_store(coord), _ROOM_SOURCE)
    room_source.restore(room_source.states_for(coord), config, raw, dt_util.now())


async def persist_room_source(coord: Any, config: Mapping[str, Any], *, throttle: bool = True) -> None:
    """Persist room-source stored state hourly during cycles or at unload."""
    if not room_source.configured(config):
        return
    await session_restored(coord)
    now = dt_util.now()
    if throttle and (prev := _ROOM_SAVED_AT.get(coord)) is not None:
        if utc_elapsed_seconds(now, prev) < 3600.0:
            return
    data = room_source.dump(room_source.states_for(coord), config, now)
    if not data:
        return
    if await save_held(coord, _ROOM_SOURCE, lambda: room_source_store(coord).async_save(data)):
        _ROOM_SAVED_AT[coord] = now  # a failed save is due again next cycle


async def restore_session(
    coord: Any,
    adopt_away: Callable[[dict[str, Any]], away_mode.AwayState],
    config: Mapping[str, Any],
    read_entity: away_mode.EntityReader,
) -> None:
    """Away override, boost channels and the hybrid/room source flags, one spawn from the coordinator.

    The away half's inputs pass through to ``away_mode.restore_override``
    (#1739); the boost half keeps only the coordinator's public surface.
    """
    await away_mode.restore_override(coord, adopt_away, config, read_entity)
    await restore(coord)
    await restore_pace(coord.hass, coord.entry.entry_id, solve_gate.gate_for(coord))
    if hybrid_source.configured(config):
        hybrid_source.adopt(coord, hybrid_source.flags_from(await load_mapping(_hybrid_store(coord), _HYBRID)))
    await restore_room_source(coord, config)


def spawn_restore_session(
    coord: Any,
    spawn: Callable[[Coroutine[Any, Any, None]], Any],
    adopt_away: Callable[[dict[str, Any]], away_mode.AwayState],
    config: Mapping[str, Any],
    read_entity: away_mode.EntityReader,
) -> None:
    """Spawn ``restore_session`` behind the gate its user writers await (L3).

    The gate exists from the spawn line, so a writer arriving before the
    restore's first step still waits. It opens when the task ends, however it
    ends, and at once where ``spawn`` returns no task: a coroutine closed or
    cancelled before its first step never runs a ``finally``.
    """
    gate = _RESTORES[coord] = asyncio.Event()
    task = spawn(restore_session(coord, adopt_away, config, read_entity))
    if task is None:
        gate.set()
    else:
        task.add_done_callback(lambda _task: gate.set())


async def session_restored(coord: Any) -> None:
    """Return once ``coord``'s session restore, if one was spawned, has ended."""
    gate = _RESTORES.get(coord)
    if gate is not None:
        await gate.wait()


async def set_channel(
    coord: Any,
    channel: str,
    active: bool,
    *,
    refresh: bool = True,
    duration: timedelta = _BOOST_WINDOW,
    extend: timedelta | None = None,
) -> None:
    """Start (``duration`` long), extend by ``extend``, or cancel a boost."""
    await session_restored(coord)
    held_for(coord).set(channel, active, dt_util.now(), duration=duration, extend=extend)
    await persist(coord)
    if refresh:
        await coord.async_request_refresh()


def length_refused(length: timedelta) -> bool:
    """Is ``length`` outside what a press or an extension may set?"""
    return not BOOST_MIN <= length <= BOOST_MAX


async def press(
    coord: Any,
    write: Coroutine[Any, Any, None],
    *,
    publish: Callable[[], None],
    spawn: Callable[[Coroutine[Any, Any, None]], Any],
) -> None:
    """One press, from a switch or the ``set_boost`` service: ``write`` (a
    ``set_channel`` or ``set_block`` with ``refresh=False``), then publish,
    then actuate the plan in hand.

    ``spawn`` runs the actuation as an entry background task, so the press
    returns before any solve that actuation may ask for.
    """
    await write
    publish()
    spawn(coord.async_apply_held())


def _block_targets(held: BoostState, channel: str, entry: tuple[str, ...], now: datetime, *, extending: bool) -> tuple[str, ...]:
    """The channels one block press writes: ``CHANNEL_ALL`` is every channel
    in ``entry``, and its extension adds to the live blocks alone, so a
    channel the user freed stays free."""
    if channel != CHANNEL_ALL:
        return (channel,)
    if extending:
        return tuple(one for one in entry if held.block_active(one, now))
    return entry


async def set_block(
    coord: Any,
    channel: str,
    active: bool,
    *,
    refresh: bool = True,
    duration: timedelta = _BLOCK_LEAD,
    extend: timedelta | None = None,
) -> None:
    """Start (``duration`` long), extend by ``extend``, or cancel a block.

    ``CHANNEL_ALL`` is every channel the entry has, one expiry for each
    (``_block_targets``). A live safety floor does not refuse the
    press: the block is held off until it clears (``hold_off``).
    """
    await session_restored(coord)
    now = dt_util.now()
    held = held_for(coord)
    entry = CHANNELS if has_hot_water(coord) else (CHANNEL_SPACE,)
    for one in _block_targets(held, channel, entry, now, extending=active and extend is not None):
        held.set(one, active, now, block=True, duration=duration, extend=extend)
    await persist(coord)
    if refresh:
        await coord.async_request_refresh()


async def set_extheat_block_ignored(coord: Any, on: bool) -> None:
    """Set and persist the #3862 switch; the caller publishes and refreshes."""
    await session_restored(coord)
    held_for(coord).ignore_extheat_block = on
    await persist(coord)


def bind_cold_lease(fn: Any) -> None:
    """The arbiter registers the cold-rail test. No import the other way."""
    global _cold_lease
    _cold_lease = fn


def _floor_snap(coord: Any) -> Any:
    fn = getattr(coord, "arbiter_inputs", None)
    if not callable(fn):
        return None
    return fn()


def _schedule_persist(coord: Any) -> None:
    coord.tasks.spawn(_persist_restored(coord))


async def _persist_restored(coord: _BoostCoord) -> None:
    await session_restored(coord)  # the restore reads this store late
    await persist(coord)


def _due_inside_horizon(coord: Any) -> bool:
    """Whether the anti-legionella hard deadline falls inside this horizon.

    ``dhw_legionella_due_in_hours`` is ``legionella.due_in_hours``: hours
    left before the cycle is required. The planner places that cycle when
    the same remainder, in steps, is still inside the horizon
    (``deadline_step < n_steps``). Equal to the horizon is the next
    horizon, so the comparison is strict.
    """
    data = getattr(coord, "data", None)
    if not isinstance(data, Mapping):
        return False
    due = data.get("dhw_legionella_due_in_hours")
    if due is None:
        return False
    horizon = data.get("horizon_hours", 24.0)
    try:
        return float(due) < float(horizon)
    except (TypeError, ValueError):
        return False


def _window_open(snap: Any, now: datetime) -> bool:
    holidays = away_mode.holiday_dates(
        getattr(snap, "hass", None), getattr(getattr(snap, "config", None), "holiday_calendar_entity", None), now)
    windows = windows_in_force(snap.params, snap.plan, now, holidays, binding=True)
    return hour_in_windows(now.hour + now.minute / 60.0, windows)


def _dhw_floor(coord: Any, snap: Any, now: datetime, resume: bool = False) -> str | None:
    if snap.disinfecting:
        return RELEASE_DISINFECTION
    if not getattr(snap, "cycle_refused", False) and _due_inside_horizon(coord):
        return RELEASE_LEGIONELLA
    temp = getattr(snap.state, "dhw_temperature", None)
    floor = getattr(snap.params, "dhw_min_temp", None)
    if (
        temp is not None
        and floor is not None
        and float(temp) <= snap.params.dhw_store.store_temp_for_tap(float(floor)) + (RESUME_TANK_K if resume else 0.0)
        and _window_open(snap, now)
    ):
        return RELEASE_TANK
    return None


def _space_floor(comfort_floor_c: float, snap: Any, now: datetime, resume: bool = False) -> str | None:
    """Released at the comfort floor in force less economy's widening, never under 15 degC."""
    economy_floor_c = max(ECONOMY_ABSOLUTE_FLOOR, widened_floor(comfort_floor_c, (ECONOMY_MIN_TEMP_WIDENING,)))
    room = snap.room_c()
    room_k = RESUME_ROOM_K if resume else 0.0
    if (
        room is not None
        and float(room) <= economy_floor_c + SPACE_PUMP_FLOOR_MARGIN_C + room_k
    ):
        return RELEASE_ROOM
    if _cold_lease is not None and _cold_lease(snap, now, room_k, RESUME_OUTDOOR_K if resume else 0.0):
        return RELEASE_COLD
    return None


def block_release_reason(
    coord: Any, channel: str, now: datetime | None = None, snap: Any = None, *, resume: bool = False
) -> str | None:
    """Why this block cannot hold, or None when it may stand.

    ``resume`` asks the test a held-off block must fail to resume: each
    threshold moved by its resume margin, so a reading at the line does not
    flap the block every cycle.
    """
    now = now or dt_util.now()
    if snap is None:
        snap = _floor_snap(coord)
    if snap is None:
        return None
    if channel == CHANNEL_DHW:
        why = _dhw_floor(coord, snap, now, resume)
        if why is not None:
            return why
    elif channel == CHANNEL_SPACE:
        # With zone groups the first one's floor: the indoor thermometer stands in it (``coordinator.house_level``).
        why = _space_floor(coord.comfort_floors_c(now)[0], snap, now, resume)
        if why is not None:
            return why
    action = snap.action or {}
    if action.get("mode") == "system_identification":
        return RELEASE_SYSID
    if snap.plan_stale:
        return RELEASE_STALE
    return None


def hold_off(held: BoostState, reason_of: Callable[..., str | None], now: datetime) -> None:
    """The cycle's hold-off verdict over every live block (R11-OWNER-HEAT-BLOCK).

    A safety floor holds a block off while it acts; the block is kept and
    resumes for what is left of its period. A block held off stays so for
    ``HOLD_OFF_MIN`` at least, then until the resume test passes.
    ``reason_of(channel, resume=...)`` is ``block_release_reason`` bound to
    the cycle's snapshot; ``apply`` skips the verdict with none.
    """
    for channel in list(held.held_off):
        if channel not in held.blocked:
            held.held_off.pop(channel)
    for channel in held.blocked:
        if not held.block_active(channel, now):
            continue
        prior = held.held_off.get(channel)
        if prior is None:
            why = reason_of(channel)
            if why is not None:
                held.held_off[channel] = (why, now)
        elif utc_elapsed_seconds(now, prior[1]) >= HOLD_OFF_MIN.total_seconds():
            why = reason_of(channel, resume=True)
            if why is None:
                held.held_off.pop(channel)
            else:
                held.held_off[channel] = (why, prior[1])


def supply_link(
    held: BoostState, value: bool | None, *, cooling: bool, switch_on: bool | None, now: datetime
) -> bool | None:
    """The block's link in the supply gate, after ``supply_write``.

    ``supply_write`` writes neither direction while the pump's mode reads
    cooling, so a full block writes OFF here. It marks that only where the
    switch read ON: the ON owed at the block's end never turns on a supply
    the user had off. The full block out of force (expiry, cancel, a
    hold-off) with the mark standing: ON, until the switch reads ON or the
    mode leaves cooling. With no mark and no full block, ``value`` passes.
    The caller persists a mark that moved (``persist_soon``).
    """
    marked = held.cool_off
    out = value
    if held.full_block(now):
        if cooling and value is None:
            out = False
            held.cool_off = marked or switch_on is True
    elif marked:
        if not cooling or switch_on is True:
            held.cool_off = False
        elif value is None:
            out = True
    return out


def persist_soon(coord: Any) -> None:
    """Persist ``coord``'s boost state from a synchronous caller, as ``apply`` does."""
    _schedule_persist(coord)
