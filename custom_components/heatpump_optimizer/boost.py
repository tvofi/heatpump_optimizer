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
from collections.abc import Awaitable, Callable, Coroutine, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from typing import Any, Protocol
from weakref import WeakKeyDictionary

from .store import QuarantiningStore, load_mapping, save_held
from .store_schema import admitted
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.util import dt as dt_util

from . import away as away_mode, solve_gate, work
from . import hybrid_source, off_restore
from . import room_source, rooms
from . import wishes
from .drift import utc_elapsed_seconds, utc_shift
from .const import (
    BOOST_MAX_HOURS,
    CONF_DHW_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    BOOST_SPACE_SETTLE_TAIL_HOURS,
    BOOST_SPACE_SETTLE_TAIL_MAX_HOURS,
    DOMAIN,
    ECONOMY_ABSOLUTE_FLOOR,
    ECONOMY_MIN_TEMP_WIDENING,
    HOUSE_LOSS_MAX_SAMPLE_HOURS,
    MODE_AUTO,
    MODE_BOOST,
    MODE_COMFORT,
    SOLVING_MODES,
    SPACE_PUMP_FLOOR_MARGIN_C,
)
from .dhw_schedule import hour_in_windows, windows_in_force
from .drift import stored_instant
from .zone_solver import widened_floor
from .entity import has_hot_water
from .payload import CurrentAction, REASON_BLOCK, REASON_BOOST, REASON_LEGIONELLA, REASON_PUMP_MODE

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
    #: Nothing is laid on Off's action: nothing of it is written.
    off: bool = False
    #: The words that hold in the house now (``Wishes.waits_for``).
    standing: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    #: The duties the pump's own mode cannot serve, space and hot water.
    no_duty: tuple[bool, bool] = (False, False)


class _BoostCoord(Protocol):
    hass: Any
    entry: Any

    def adopt_action(self, action: CurrentAction) -> None: ...


@dataclass
class BoostState:
    """Per-channel expiry. A missing key is off."""

    book: wishes.Wishes = field(default_factory=wishes.Wishes)
    #: The one timer, set for the next end: an end is actuated as a press is, from the plan in hand.
    end: wishes.EndTimer = field(default_factory=wishes.EndTimer)
    #: The hold-off verdict: channel -> (reason, since) for a live block a
    #: safety floor holds off. Computed once per cycle by ``apply``, never
    #: persisted: a restart recomputes it at its first cycle.
    held_off: dict[str, tuple[str, datetime]] = field(default_factory=dict)
    #: What holds wishes back in this house now, and which duties (``Wishes.waits_for``); told by ``apply``, as ``channels`` is.
    standing: Mapping[str, tuple[str, ...]] = field(default_factory=dict)
    #: The state of the house the plan in hand was made for is over and no plan has been made since; ``void``: none
    #: came of the cycle that owed it, so the one in hand is let go. ``adopt_plan`` clears both.
    owes_plan: bool = False
    void: bool = False
    #: The mode in force the learners and the ledger were last told (``mode_moved``, ``mode_restored``); a start is Auto.
    mode_told: str = MODE_AUTO
    #: Whether the house was away when they were.
    away_told: bool = False
    #: By room: on how many days in a row too cold (above zero) or too warm was pressed, and the last, a day's number (``thermostat.note_press``).
    feel_days: dict[str, tuple[int, int]] = field(default_factory=dict)
    #: Something was taken out that the store still has.
    unsaved: bool = False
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
        boosted, blocked = self.wish(CHANNEL_SPACE), self.wish(CHANNEL_SPACE, block=True)
        end, since = None if boosted is None else boosted.until, self.space_since
        if boosted is None and blocked is not None:
            # A space block diverges the slab the other way, and is priced alike.
            end, since = blocked.until, blocked.start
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
                and self.wish(CHANNEL_SPACE) is None and self.wish(CHANNEL_SPACE, block=True) is None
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

    def wish(self, channel: str, *, block: bool = False) -> wishes.Wish | None:
        """The boost (or block) held on ``channel``, ended or not."""
        return self.book.held.get((wishes.BLOCK if block else wishes.BOOST, channel))

    def active(self, channel: str, now: datetime) -> bool:
        """A boost in force: standing, and held back by nothing."""
        wish = self.wish(channel)
        return wish is not None and not wish.ended(now) and self.book.waits_for(wish, now, self.standing) is None

    def block_active(self, channel: str, now: datetime) -> bool:
        return self.book.live(wishes.BLOCK, channel, now)

    def block_in_force(self, channel: str, now: datetime | None = None) -> bool:
        """A block set on ``channel`` and not held off; ``now`` also tests it live."""
        if self.wish(channel, block=True) is None or channel in self.held_off:
            return False
        return now is None or self.block_active(channel, now)

    def full_block(self, now: datetime | None = None) -> bool:
        """Every channel the entry has is blocked and in force: no duty left."""
        return all(self.block_in_force(c, now) for c in self.channels)

    def expire(self, now: datetime, *, cycle: bool = False) -> list[wishes.Wish]:
        """The one door for what has ended: taken out, and paid at its own end, not at this look. ``cycle``: at
        the start of one, where what a plan was made under ends too. Returned for who has something to tell."""
        over = self.book._lapse(now, cycle)
        for wish in over:
            self._over(wish, wish.until or now)
        self._clear_spent(now)
        return over

    def finish(self, kind: str, target: str, now: datetime) -> wishes.Wish | None:
        """The same door by name, before its time: taken back, met, or a room too cold."""
        if (wish := self.book.take(kind, target)) is not None:
            self._over(wish, now)
        return wish

    def no_plan_came(self) -> None:
        """A cycle is past its solve: a plan still owed will not come from it, so the one in hand is let go."""
        self.void = self.owes_plan

    def handed_on(self, data: Any) -> Any:
        """What a reload hands the next instance: ``data``, marked stale where its plan is owed or let go."""
        return {**data, "plan_stale": True} if self.owes_plan or self.void else data

    def takes_over(self, handover: Mapping[str, Any], same_away: bool) -> bool:
        """Whether ``handover`` may be published at once. A plan let go before the reload, or made under another
        Away, stays owed here too: with no plan after it the pump is given back, as it would have been."""
        self.void = same_away and handover.get("plan_stale") is True
        self.owes_plan = self.void or not same_away
        return same_away

    def in_outage(self, handover: Any, err: Exception, away: Any) -> Any:
        """Setup after a reload does not wait for a price: the plan from before, let go, beside the Away in force.
        Else ``err``, which the price latch logged once (#216)."""
        if handover is None or isinstance(err, ConfigEntryAuthFailed):
            raise err
        self.no_plan_came()
        return {**handover, **away}

    def _over(self, wish: wishes.Wish, end: datetime) -> None:
        """``wish`` is over at ``end``: a space one owes the learners its tail (#1935), a state of the house a new plan."""
        self.unsaved = True
        if wish.row.lies_on == wishes.ON_HOUSE:
            self.owes_plan = True
        if wish.kind == wishes.BLOCK:
            self.held_off.pop(wish.target, None)
        if wish.row.lies_on == wishes.ON_ACTION and wish.target == CHANNEL_SPACE:
            self.settle(end, self.space_since if wish.kind == wishes.BOOST else wish.start)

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
        one extended by ``extend``, or a cancel. The later press wins."""
        if channel not in CHANNELS:
            raise ValueError(channel)
        self.expire(now)  # what ended before this press ended at its own end (#5100)
        if active and extend is not None:
            self.extend(channel, now, extend, block=block)
            return
        kind, other = (wishes.BLOCK, wishes.BOOST) if block else (wishes.BOOST, wishes.BLOCK)
        # A boost pressed on a running one goes on: its first press stays the start of its heat.
        goes_on = active and not block and self.book.get(kind, channel) is not None
        if not goes_on:
            self.finish(kind, channel, now)
        if not active:
            return
        self.finish(other, channel, now)
        if channel == CHANNEL_SPACE and not goes_on:
            self._clear_spent(now)
            if not block:
                self.space_since = now
        self.book.put(wishes.Wish(kind, channel, now, utc_shift(now, duration)))

    def drop(self, channel: str) -> None:
        """Forget every wish for ``channel``, which the house has not got, settling no tail."""
        for kind in wishes.KINDS:
            self.book.take(kind, channel)
        self.held_off.pop(channel, None)

    def extend(self, channel: str, now: datetime, delta: timedelta, *, block: bool = False) -> None:
        """Add ``delta`` to the running boost (or block), its start kept; off, start one of ``delta``.

        Capped at ``BOOST_MAX`` from the start, so the countdown's bar and the
        learners' boosted sum both stay continuous.
        """
        running = self.wish(channel, block=block)
        if running is None or running.ended(now) or running.start is None or running.until is None:
            self.set(channel, True, now, block=block, duration=delta)
            return
        cap = utc_shift(running.start, BOOST_MAX)
        self.book.put(replace(running, until=min(utc_shift(running.until, delta), cap, key=datetime.timestamp)))


_STATES: WeakKeyDictionary[Any, BoostState] = WeakKeyDictionary()
# Each coordinator's session-restore gate (``spawn_restore_session``, L3).
_RESTORES: WeakKeyDictionary[Any, asyncio.Event] = WeakKeyDictionary()

# The last plan action, kept pristine for re-overlay (#1752). The overlay
# used to mutate ``_current_action`` in place, so a cycle that kept the plan
# (``no_prices``, ``solve_failed``, busy) also kept the boost: after a
# cancel the pump ran at nameplate power and maximum displace until the
# plan-stale gate. The same weak-map discipline as ``_STATES``.
_PLAN_BASES: WeakKeyDictionary[Any, CurrentAction] = WeakKeyDictionary()


def adopt_plan(coord: _BoostCoord, action: CurrentAction) -> None:
    """Adopt ``action`` as the plan base the cycle overlays onto (#1752).

    Every whole-dict writer of the running action -- the solve, the fixed
    modes, the sysid override -- routes through here. The live action is
    the base unchanged until ``apply`` lays the overlay on a copy of it,
    so a cancelled or expired boost disappears on the next cycle whatever
    that cycle's solve outcome is. The slot itself is written by the
    coordinator's ``adopt_action`` (#1739): the state transition has one
    owner.
    """
    _PLAN_BASES[coord] = action
    held = held_for(coord)
    held.owes_plan = held.void = False
    coord.adopt_action(action)


def plan_base(coord: Any) -> CurrentAction | None:
    """The plan base the last cycle adopted, which the overlay is laid on; None before any."""
    return _PLAN_BASES.get(coord)


async def carry_out(
    coord: _BoostCoord, mode: str, action: Callable[[], CurrentAction], actuate: Callable[[], Awaitable[Any]],
) -> None:
    """Comfort and Boost in a cycle whose reads failed, as where no price covers now. Neither asks a price, so the
    mode's ``action`` is adopted and written as in any cycle. A timed pause in it ends on time (#5817)."""
    if mode in (MODE_COMFORT, MODE_BOOST):
        adopt_plan(coord, action())
        await actuate()


def held_for(coord: Any) -> BoostState:
    """In-memory boost state for this coordinator, created on first use."""
    held = _STATES.get(coord)
    if held is None:
        held = BoostState(book=wishes.book_of(coord))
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
    return _mode_live(coord) or held_for(coord).active(CHANNEL_SPACE, now or dt_util.now())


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
    if space_boost_active(coord, now) or held.wish(CHANNEL_SPACE) or held.wish(CHANNEL_SPACE, block=True):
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
    wish = held.wish(CHANNEL_SPACE)
    if wish is None or wish.ended(now):
        return False
    start = held.space_since or wish.start
    return start is not None and utc_elapsed_seconds(start, now) < 0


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

def overlay(action: CurrentAction, held: BoostState, specs: BoostOverlay, now: datetime) -> None:
    """Mutate ``action`` for every channel that is still live.

    A boosted channel's reason becomes ``REASON_BOOST``: the overlay replaced
    the plan's power for that channel, so the plan's reason for the step — an
    idle one, usually, since a boost is pressed when the plan is not heating —
    describes energy the plan never asked for. The settlement books the
    boosted draw under this code (#2256).

    The anti-legionella cycle is the one cause that survives: the observer in
    ``legionella.py`` reads ``dhw_reason`` to know the cycle is running and to
    credit it, and a user boost does not stop it.
    """
    if specs.off:
        return
    space, dhw = held.active(CHANNEL_SPACE, now), held.active(CHANNEL_DHW, now)
    if space:
        action["power"] = specs.max_power
        action["setpoint"] = specs.max_temp
        action["mode"] = "boost"
        action["power_normalized"] = 1.0
        action["heat_pump_on"] = True
        action["displace_value"] = specs.ecl_max
        action["boost_space"] = True
        action["space_reason"] = REASON_BOOST
    if dhw:
        action["dhw_power"] = max(0.1, specs.max_power * 0.8)
        action["dhw_heating_active"] = True
        action["heat_pump_on"] = True
        action["boost_dhw"] = True
        if action.get("dhw_reason") != REASON_LEGIONELLA:
            action["dhw_reason"] = REASON_BOOST
        # The pump now runs for the tank, so a mode saying it does not would
        # publish a false Heat Pump Action (#1499).
        if action.get("mode") in (None, "off", "idle"):
            action["mode"] = "hot_water"
    _zero_unserved(action, *specs.no_duty)
    _zero_blocked(action, held, specs)
    left = max(0.0, specs.max_power - action.get("dhw_power", 0.0))
    if (space or dhw) and action.get("power", 0.0) > left:  # one pump serves both: together they draw what it can
        action["power"], action["power_normalized"] = left, left / specs.max_power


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


def _zero_unserved(action: CurrentAction, no_space: bool, no_dhw: bool) -> None:
    """Zero a duty the pump's own mode cannot serve, as the solver zeroes it; one at zero keeps its words.

    ``heat_pump_on`` stays: the supply gate reads the same mode, and a pump left on in hot water makes its hot water.
    """
    if no_dhw and action.get("dhw_power"):
        action["dhw_power"], action["dhw_heating_active"] = 0.0, False
        action["dhw_reason"] = REASON_PUMP_MODE
    if no_space and action.get("power"):
        action["power"] = action["power_normalized"] = 0.0
        action["space_reason"] = REASON_PUMP_MODE
        action["mode"] = "hot_water" if action.get("dhw_heating_active") else "idle"


def _zero_blocked(action: CurrentAction, held: BoostState, specs: BoostOverlay) -> None:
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
        if specs.ecl_min is not None:
            action["displace_value"] = specs.ecl_min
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
    held.standing = specs.standing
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
    overlay(action, held, specs, now)
    coord.adopt_action(action)
    if held.unsaved or held.space_settle_until != tail:
        held.unsaved = False
        _schedule_persist(coord)
    arm_end(coord, now)


def arm_end(coord: Any, now: datetime) -> None:
    """The one timer onto the first instant a wish needs somebody."""
    held = held_for(coord)
    if (wake := held.book.next_wake(now)) is None:
        held.end.drop()
        return
    due = coord.async_request_refresh if wake.cycle else coord.async_apply_held
    held.end.arm(wake.at, now, coord.hass, coord.entry, lambda: coord.tasks.spawn(due()))


def begin_cycle(coord: Any, now: datetime) -> list[wishes.Wish]:
    """A cycle starts: what its plan was made under and is over ends here, before the prices are asked for."""
    held = held_for(coord)
    over = held.expire(now, cycle=True)
    if held.unsaved:
        held.unsaved = False
        _schedule_persist(coord)
    arm_end(coord, now)
    return over


async def mode_moved(coord: Any, mode: str, config: Any, *ledgers: Any) -> None:
    """Tell everybody who judges the mode in force that it changed, whoever changed it: a choice, a wish, presence."""
    held, away = held_for(coord), coord.away_state.active
    was = held.mode_told
    # Home again, by presence too: the setback's plan does not outlive the empty house.
    held.owes_plan, held.away_told = held.owes_plan or (held.away_told and not away), away
    if was == mode:
        return
    held.mode_told = mode
    # Two solving modes share a plan, and two fixed ones heat alike; else what runs was made for a mode no longer in force.
    held.owes_plan = held.owes_plan or not any({was, mode} <= set(alike) for alike in (SOLVING_MODES, (MODE_COMFORT, MODE_BOOST)))
    note_mode_change(coord, was, mode)  # #1935: the mode's settling tail
    await off_restore.async_mode_change(coord.hass, coord.entry, config, was, mode)
    if mode not in SOLVING_MODES:
        # The plan stops being what runs, so its unmatured promises (T5 #16) are void.
        for ledger in ledgers:
            ledger.void_pending()


def mode_restored(coord: Any, mode: str) -> None:
    """The stored mode is back: the learners are told it as it lands, and no change is made of it (ADR-005)."""
    note_mode_change(coord, None, mode)
    held_for(coord).mode_told = mode


def _store(coord: _BoostCoord) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(
        coord.hass,
        BOOST_STORE_VERSION,
        f"{DOMAIN}_{coord.entry.entry_id}_boost",
        lead=_MAX_LEAD,  # the settling tail's own field declares its longer lead
        naive_zone=dt_util.DEFAULT_TIME_ZONE,  # _parse_until's zone
    )


#: The kinds v12.0.0 reads, by their flat keys there; every later kind has its place under ``WISHES_KEY``.
_FLAT = {wishes.BOOST: "", wishes.BLOCK: "block_"}
WISHES_KEY = "wishes"


def _parse_until(raw: Any) -> datetime | None:
    return stored_instant(raw, dt_util.DEFAULT_TIME_ZONE)


def _parse_epoch(raw: Any) -> datetime | None:
    """The end of a wish under ``WISHES_KEY``, in the home's zone (``store_schema.DOMAINS`` says why a number)."""
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        return None
    try:
        return datetime.fromtimestamp(raw, dt_util.DEFAULT_TIME_ZONE)
    except (OverflowError, ValueError, OSError):
        return None


def _store_payload(held: BoostState) -> dict[str, Any]:
    """What ``persist`` stores: an install that never boosted stores what it always did."""
    payload: dict[str, Any] = {}
    for wish in held.book.held.values():
        record = wish.as_record()
        if (prefix := _FLAT.get(wish.kind)) is None:
            record["until"] = None if wish.until is None else wish.until.timestamp()
            payload.setdefault(WISHES_KEY, {}).setdefault(wish.kind, {})[wish.target] = record
            continue
        payload[prefix + wish.target] = record
        if wish.length == _BOOST_WINDOW:  # the switch's two hours are not written
            record.pop("hours", None)
    if held.feel_days:
        payload["feel_days"] = {place: {"days": days, "last": last} for place, (days, last) in held.feel_days.items()}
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
    if held.space_since is not None and held.wish(CHANNEL_SPACE):
        payload[CHANNEL_SPACE]["since"] = held.space_since.isoformat()
    # Only when on, so the store of an install that never touches it is unchanged.
    if held.ignore_extheat_block:
        payload["ignore_extheat_block"] = True
    return payload


async def persist(coord: _BoostCoord) -> bool:
    return await save_held(
        coord, "boost state", lambda: _store(coord).async_save(lambda: _store_payload(held_for(coord))),
    )


async def restore(coord: Any, newer: str | None = None) -> None:
    """``newer``: a kind another file has the newer word on (``away.restore_override``)."""
    raw = await load_mapping(_store(coord), "boost state")
    if raw is None:
        return
    held = held_for(coord)
    _adopt_stored(held, raw, dt_util.now(), newer)
    if held.book.shortened:
        # A stored end lies past the window it was pressed for: a later boot
        # would open that window afresh from the same stamp (#4481).
        await persist(coord)


def _stored_records(raw: Mapping[str, Any]) -> Iterator[tuple[str, str, Any, timedelta | None]]:
    """Every stored wish: its kind, its target, its record and, for one pressed for a length, that length."""
    for kind, prefix in _FLAT.items():
        for channel in CHANNELS:
            record = raw.get(prefix + channel)
            yield kind, channel, record, _restored_length(prefix + channel, record if isinstance(record, Mapping) else None)
    later = raw.get(WISHES_KEY)
    for kind, targets in (later if isinstance(later, Mapping) else {}).items():
        if kind in wishes.KINDS and kind not in _FLAT and isinstance(targets, Mapping):
            for target, record in targets.items():
                yield kind, target, record, None


def _adopt_stored(held: BoostState, raw: Mapping[str, Any], now: datetime, newer: str | None = None) -> None:
    """The stored document onto ``held``, by the one reader. What lies on the action and ended while Home
    Assistant was down ends here, and pays; what lies on a plan ends at the first cycle, which tells it."""
    for kind, target, record, length in _stored_records(raw):
        wish = None if kind == newer else wishes.read_record(kind, target, record, _parse_until if kind in _FLAT else _parse_epoch)
        if wish is not None:
            held.book.put(replace(wish, start=None if length is None or wish.until is None else utc_shift(wish.until, -length)))
    feel = raw.get("feel_days")
    held.feel_days = {place: (int(row["days"]), row["last"]) for place, row in (feel if isinstance(feel, Mapping) else {}).items()
                      if isinstance(row, Mapping) and {"days", "last"} <= set(row) and admitted("boost", {"feel_days": {place: row}})}
    held.ignore_extheat_block = raw.get("ignore_extheat_block") is True
    held.cool_off = raw.get("block_cool_off") is True
    _restore_settle(held, raw, now)
    held.expire(now)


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
    if since is not None and held.wish(CHANNEL_SPACE):
        held.space_since = since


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
    owed = await away_mode.restore_override(coord, adopt_away, config, read_entity)
    await restore(coord, newer=wishes.AWAY if owed else None)
    if owed and await persist(coord):  # the record first: a stop between finds the switch in both
        await away_mode.persist_override(coord, coord.away_state)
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
    temp = getattr(snap.state, "dhw_temperature", None) if snap.reading_ok(CONF_DHW_TEMP_ENTITY) else None
    floor = getattr(snap.params, "dhw_min_temp", None)
    if (
        temp is not None
        and floor is not None
        and float(temp) <= snap.params.dhw_store.store_temp_for_tap(float(floor)) + (RESUME_TANK_K if resume else 0.0)
        and _window_open(snap, now)
    ):
        return RELEASE_TANK
    return None


def _space_floor(coord: Any, snap: Any, now: datetime, resume: bool = False) -> str | None:
    """Released when a zone a thermometer reads is at its comfort floor in force less economy's widening, never under 15 degC."""
    room_k = RESUME_ROOM_K if resume else 0.0
    for air, comfort_floor_c in zones_read(snap, rooms.readings_of(coord), coord.comfort_floors_c(now)):
        economy_floor_c = max(ECONOMY_ABSOLUTE_FLOOR, widened_floor(comfort_floor_c, (ECONOMY_MIN_TEMP_WIDENING,)))
        if air <= economy_floor_c + SPACE_PUMP_FLOOR_MARGIN_C + room_k:
            return RELEASE_ROOM
    if _cold_lease is not None and _cold_lease(snap, now, room_k, RESUME_OUTDOOR_K if resume else 0.0):
        return RELEASE_COLD
    return None


def zones_read(snap: Any, listed: Sequence[rooms.RoomReading], floors: Sequence[float]) -> list[tuple[float, float]]:
    """Each zone a thermometer reads beside its own figure of ``floors``: the room and, in a house of two floors,
    the lower one. With zone groups it is each heated group by its own rooms' mean, and the first by the house's
    where its rooms read nothing. A mean, so one room kept cold on purpose speaks for no group."""
    if not getattr(snap.params, "nzone_active", False):
        two = getattr(snap.params, "two_floors", False) and snap.reading_ok(CONF_LOWER_FLOOR_TEMP_ENTITY)
        lower = snap.state.lower_floor_temperature if two else None
        return [(float(air), floors[0]) for air in (snap.room_c(), lower) if air is not None]
    read = []
    for i, (group, floor) in enumerate(zip(snap.params.zone_groups, floors)):
        air = rooms.measured_c([r for r in listed if r.entity_id in group.rooms], False) if group.emitter_share > 0.0 else None
        if air is None and i == 0:
            air = snap.room_c()
        if air is not None:
            read.append((float(air), floor))
    return read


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
        why = _space_floor(coord, snap, now, resume)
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
        if held.wish(channel, block=True) is None:
            held.held_off.pop(channel)
    for channel in CHANNELS:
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
