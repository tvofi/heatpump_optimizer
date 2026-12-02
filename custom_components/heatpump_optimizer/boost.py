"""Timed boost and block overlays for hot water and space heating.

Each channel is a maximum-heat overlay on the live action for the length
the user chose (two hours from the switch, 15 min to eight hours from the
``set_boost`` service), or a two-hour block that zeroes that duty. Space
boost matches the global boost mode (nameplate electrical power, the comfort
ceiling, full ECL displace).
DHW boost matches the planner's own hot-water ceiling (80 % of nameplate).
The channels are independent: one does not rewrite the other, and neither
stomps comfort or economy the way selecting the global boost mode does. A
block and a boost on one channel exclude each other. A safety floor releases
a block; there is no separate frost-protection feature.

State lives in a Store next to the away override, and in a weak map keyed
by coordinator so the coordinator class does not grow another attribute.
The coordinator adopts each cycle's plan action here, the overlay is
applied to a copy of it, and the switches call in.
"""
from __future__ import annotations

import asyncio
import math
from collections.abc import Callable, Coroutine, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Protocol
from weakref import WeakKeyDictionary

from .store import QuarantiningStore, admitted, load_mapping, save_held
from homeassistant.util import dt as dt_util

from . import away as away_mode
from .drift import utc_elapsed_seconds, utc_shift
from .const import (
    BOOST_MAX_HOURS,
    BOOST_SPACE_SETTLE_TAIL_HOURS,
    BOOST_SPACE_SETTLE_TAIL_MAX_HOURS,
    DOMAIN,
    ECONOMY_ABSOLUTE_FLOOR,
    HOUSE_LOSS_MAX_SAMPLE_HOURS,
    MODE_BOOST,
    SPACE_PUMP_FLOOR_MARGIN_C,
)
from .dhw_schedule import hour_in_windows, windows_in_force
from .drift import stored_instant
from .entity import has_hot_water
from .payload import CurrentAction, REASON_BOOST, REASON_LEGIONELLA

BOOST_STORE_VERSION = 1
#: The switch's boost length, and the length of a boost stored without one.
BOOST_HOURS = 2
#: The bounds of a chosen length, and of a boost extended past its start.
BOOST_MIN = timedelta(minutes=15)
BOOST_MAX = timedelta(hours=BOOST_MAX_HOURS)
#: A block is the opposite of a boost: two hours, the duty zeroed.
BLOCK_HOURS = 2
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
#: Installed by the pump arbiter. boost does not import that module.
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


def settle_tail(boosted: timedelta | None) -> timedelta:
    """The settling tail a space boost that ran for ``boosted`` in all owes.

    The divergence an overlay leaves is the heat it added, at most the
    nameplate times its length, and it decays with the slab's constant. The
    two-hour window's tail leaves ``e**-2`` of that window's divergence; any
    other boosted sum is held until it has decayed to the same residual, so its
    tail is ``tail + tau * ln(boosted / window)``, never longer than the tail
    of ``BOOST_MAX`` and never shorter than ``_SETTLE_FLOOR``. ``None``, a
    length nobody saw begin, owes the longest tail. Owner rulings 2026-11-12
    (round 10): the contributor's scaling, priced on the boosted sum; and
    2026-11-30 (R11-OWNER-BOOST-DURATION, remedy A): continued past the
    window up to ``BOOST_MAX``. Measured against the two-hour press by
    dev/audit/harnesses/boost_press_tail_walk.py.
    """
    if boosted is None or boosted >= BOOST_MAX:
        return _SETTLE_CAP
    if boosted <= timedelta(0):
        return _SETTLE_FLOOR
    return max(_SETTLE_FLOOR, SPACE_SETTLE_TAIL + _SETTLE_TAU * math.log(boosted / _BOOST_WINDOW))
#: The freeze reason ``_learning_frozen`` reports while the space overlay
#: (channel or global mode) is live or settling (#1935).
FREEZE_REASON = "boost_space"
CHANNEL_DHW = "dhw"
CHANNEL_SPACE = "space"
CHANNELS = (CHANNEL_DHW, CHANNEL_SPACE)


@dataclass(frozen=True)
class BoostOverlay:
    """The three numbers the overlay prices its channels with (#1739).

    Built by the coordinator at each cycle from its own members; ``apply``
    receives it instead of reading the coordinator's privates.
    """

    max_power: float
    max_temp: float
    ecl_max: float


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

    def settle(self, end: datetime, since: datetime | None) -> None:
        """Start the tail a space boost live from ``since`` until ``end`` owes.

        Adds the time it ran to ``space_boosted`` and prices the tail on the
        sum. Never shortens a tail already running: a short boost pressed
        inside a long one's tail leaves the longer.
        """
        self.space_boosted = self._boosted_with(end, since)
        until = utc_shift(end, settle_tail(self.space_boosted))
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
        end = self.until.get(CHANNEL_SPACE)
        projected = None if end is None else utc_shift(
            end, settle_tail(self._boosted_with(end, self.space_since)))
        held = self.space_settle_until
        if projected is None or (held is not None and utc_elapsed_seconds(held, projected) > 0):
            return held
        return projected

    def _clear_spent(self, now: datetime) -> None:
        """Free the learners of past boosts once their tail ran out with no overlay live."""
        tail = self.space_settle_until
        if (tail is not None and utc_elapsed_seconds(tail, now) <= 0
                and CHANNEL_SPACE not in self.until and self.mode_since is None):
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

    def block_active(self, channel: str, now: datetime) -> bool:
        end = self.blocked.get(channel)
        return end is not None and utc_elapsed_seconds(end, now) > 0

    def length_of(self, channel: str) -> timedelta:
        """The boost's length on ``channel``: what it was pressed or extended to."""
        return self.length.get(channel, _BOOST_WINDOW)

    def started(self, channel: str) -> datetime | None:
        """When the running boost on ``channel`` began, ``None`` while off."""
        end = self.until.get(channel)
        return None if end is None else utc_shift(end, -self.length_of(channel))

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

    def expire(self, now: datetime) -> None:
        for channel, end in list(self.until.items()):
            self._expire_one(
                self.until, channel, end, now, self.length_of(channel), settle=True
            )
        for channel, end in list(self.blocked.items()):
            self._expire_one(
                self.blocked, channel, end, now, _BLOCK_LEAD, settle=False
            )
        self._clear_spent(now)

    def _note_space_boost_ended(self, now: datetime) -> None:
        # A cancel leaves the same diverged plant state an expiry does
        # (#1935), so it owes the same settling tail, for the time it ran.
        self.settle(now, self.space_since)

    def _set_blocked(self, channel: str, active: bool, now: datetime) -> None:
        if active:
            # The later press wins. Cancelling a live space boost owes the
            # settling tail a cancel from the switch owes.
            if channel == CHANNEL_SPACE and self.active(channel, now):
                self._note_space_boost_ended(now)
            self.until.pop(channel, None)
            self.blocked[channel] = utc_shift(now, _BLOCK_LEAD)
        else:
            self.blocked.pop(channel, None)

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
        """One press: a block, a boost started ``duration`` long, the running
        one extended by ``extend``, or a cancel."""
        if channel not in CHANNELS:
            raise ValueError(channel)
        if block:
            self._set_blocked(channel, active, now)
            return
        if active and extend is not None:
            self.extend(channel, now, extend)
            return
        if active:
            # A boost press clears a block on the same channel, and a press
            # on a running boost restarts it: the later press wins.
            self.blocked.pop(channel, None)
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

    def restore_boost(self, channel: str, end: datetime, length: timedelta, now: datetime) -> None:
        """Adopt a stored boost, held to its own ``length`` from ``now``: the
        store admits ``_MAX_LEAD`` ahead, so a clock stepped back is held here,
        before any cycle runs."""
        self.until[channel] = end
        self.length[channel] = length
        self._expire_one(self.until, channel, end, now, length, settle=False)

    def extend(self, channel: str, now: datetime, delta: timedelta) -> None:
        """Add ``delta`` to the running boost, its start kept; off, start one of ``delta``.

        Capped at ``BOOST_MAX`` from the start, so the countdown's bar and the
        learners' boosted sum both stay continuous.
        """
        start = self.started(channel)
        if start is None or not self.active(channel, now):
            self.set(channel, True, now, duration=delta)
            return
        until = utc_shift(self.until[channel], delta)
        cap = utc_shift(start, BOOST_MAX)
        if utc_elapsed_seconds(until, cap) > 0:
            until = cap
        self.until[channel] = until
        self.length[channel] = dt_util.as_utc(until) - dt_util.as_utc(start)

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
    coord.adopt_action(action)


def plan_base(coord: Any) -> CurrentAction | None:
    """The plan base the last cycle adopted, which the overlay is laid on; None before any."""
    return _PLAN_BASES.get(coord)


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
    if space_boost_active(coord, now) or CHANNEL_SPACE in held.until:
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
    """
    if CHANNEL_SPACE in held.until:
        action["power"] = max_power
        action["setpoint"] = max_temp
        action["mode"] = "boost"
        action["power_normalized"] = 1.0
        action["heat_pump_on"] = True
        action["displace_value"] = ecl_max
        action["boost_space"] = True
        action["space_reason"] = REASON_BOOST
    if CHANNEL_DHW in held.until:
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
    _zero_blocked(action, held)


def _zero_blocked(action: CurrentAction, held: BoostState) -> None:
    """Zero a blocked duty on the action copy. Never the power switch.

    A single-channel block leaves ``heat_pump_on`` as the plan wrote it.
    ``_apply_action`` commands the supply switch from that flag, and it
    skips OFF only when the pump's own mode blocks both channels or is
    cooling. Zeroing the flag here would switch the supply off for one
    duty. The arbiter drops that duty and serves the idle row instead.
    """
    if CHANNEL_SPACE in held.blocked:
        action["power"] = 0.0
        if "power_normalized" in action:
            action["power_normalized"] = 0.0
    if CHANNEL_DHW in held.blocked:
        action["dhw_power"] = 0.0
        action["dhw_heating_active"] = False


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
    snap = _floor_snap(coord)
    released = snap is not None and release_blocked(coord, snap, now)
    base = _PLAN_BASES.get(coord)
    action: CurrentAction = {**base} if base else {}
    overlay(
        action,
        held,
        max_power=specs.max_power,
        max_temp=specs.max_temp,
        ecl_max=specs.ecl_max,
    )
    coord.adopt_action(action)
    if released or held.space_settle_until != tail:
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
    # Absent when no block is set, so a boost-only store is unchanged.
    payload.update({
        f"block_{channel}": {"until": end.isoformat()}
        for channel, end in held.blocked.items()
    })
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
        coord, "boost state", lambda: _store(coord).async_save(_store_payload(held_for(coord))),
    )


async def restore(coord: Any) -> None:
    raw = await load_mapping(_store(coord), "boost state")
    if raw is None:
        return
    now = dt_util.now()
    held = held_for(coord)
    for channel in CHANNELS:
        payload = raw.get(channel)
        if isinstance(payload, Mapping):
            parsed = _parse_until(payload.get("until"))
        else:
            parsed = None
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
                # The store admits a boost's eight hours ahead; a block is
                # held to its own two from here, before any cycle runs.
                held.blocked[channel] = parsed_block
                held._expire_one(held.blocked, channel, parsed_block, now, _BLOCK_LEAD, settle=False)
    held.ignore_extheat_block = bool(raw.get("ignore_extheat_block"))
    _restore_settle(held, raw, now)


def _restored_length(channel: str, payload: Mapping[str, Any] | None) -> timedelta:
    """A stored boost's length; absent or outside its declaration, two hours."""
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


async def restore_session(
    coord: Any,
    adopt_away: Callable[[dict[str, Any]], away_mode.AwayState],
    config: Mapping[str, Any],
    read_entity: away_mode.EntityReader,
) -> None:
    """Away override and boost channels, one spawn from the coordinator.

    The away half's inputs pass through to ``away_mode.restore_override``
    (#1739); the boost half keeps only the coordinator's public surface.
    """
    await away_mode.restore_override(coord, adopt_away, config, read_entity)
    await restore(coord)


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


async def set_block(
    coord: Any, channel: str, active: bool, *, refresh: bool = True
) -> None:
    """Turn a block on or off. A live safety floor refuses the on-press."""
    await session_restored(coord)
    now = dt_util.now()
    if active and block_release_reason(coord, channel, now) is not None:
        held_for(coord).blocked.pop(channel, None)
    else:
        held_for(coord).set(channel, active, now, block=True)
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
    coord.hass.async_create_task(persist(coord))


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
    windows = windows_in_force(snap.params, snap.plan, now, holidays)
    return hour_in_windows(now.hour + now.minute / 60.0, windows)


def _dhw_floor(coord: Any, snap: Any, now: datetime) -> str | None:
    if snap.disinfecting:
        return RELEASE_DISINFECTION
    if _due_inside_horizon(coord):
        return RELEASE_LEGIONELLA
    temp = getattr(snap.state, "dhw_temperature", None)
    floor = getattr(snap.params, "dhw_min_temp", None)
    if (
        temp is not None
        and floor is not None
        and float(temp) <= float(floor)
        and _window_open(snap, now)
    ):
        return RELEASE_TANK
    return None


def _space_floor(snap: Any, now: datetime) -> str | None:
    room = getattr(snap.state, "room_temperature", None)
    if (
        room is not None
        and float(room) <= ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C
    ):
        return RELEASE_ROOM
    if _cold_lease is not None and _cold_lease(snap, now):
        return RELEASE_COLD
    return None


def block_release_reason(
    coord: Any, channel: str, now: datetime | None = None, snap: Any = None
) -> str | None:
    """Why this block cannot hold, or None when the press may stand."""
    now = now or dt_util.now()
    if snap is None:
        snap = _floor_snap(coord)
    if snap is None:
        return None
    if channel == CHANNEL_DHW:
        why = _dhw_floor(coord, snap, now)
        if why is not None:
            return why
    elif channel == CHANNEL_SPACE:
        why = _space_floor(snap, now)
        if why is not None:
            return why
    action = snap.action or {}
    if action.get("mode") == "system_identification":
        return RELEASE_SYSID
    if snap.plan_stale:
        return RELEASE_STALE
    return None


def release_blocked(coord: Any, snap: Any, now: datetime) -> bool:
    """Drop every live block a safety floor forbids. True if one dropped."""
    held = held_for(coord)
    released = False
    for channel in list(held.blocked):
        if not held.block_active(channel, now):
            continue
        if block_release_reason(coord, channel, now, snap) is None:
            continue
        held.blocked.pop(channel, None)
        released = True
    return released
