"""The anti-legionella guard: when the cycle runs, and what it refuses.

Extracted from ``HeatPumpOptimizerCoordinator`` by W5-G10 (#193's follow-on).
The guard owns the cycle's own state -- when disinfection last completed, what
a commanded cycle reached, how long the tank has held temperature, and the
three repair notices it raises -- and holds none of the coordinator. It reads
two shared objects it never writes, ``ThermalParameters`` and the effective
configuration, and observes one coordinator fact through a callable rather
than reaching for it: the action currently planned, which tells the cycle
whether the plan commanded it.

Every method body is the coordinator's, moved verbatim under the substitution
table the pull request publishes; the residual diff per method is the proof.
"""
from __future__ import annotations

import asyncio
import logging
from dataclasses import replace
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, Awaitable, Callable

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval
from .store import QuarantiningStore, save_held
from homeassistant.util import dt as dt_util

from .accuracy import utc_elapsed_seconds
from .const import (
    DEFAULT_DHW_LEGIONELLA_TEMP,
    DEFAULT_DHW_SETPOINT,
    DHW_LEGIONELLA_BOOST_MAX_HOURS,
    DHW_LEGIONELLA_HOLD_MINUTES,
    DOMAIN,
)
from .drift import stored_instant
from .disinfection import DisinfectionSwitch
from .entry_config import EntryConfig
from .payload import REASON_LEGIONELLA, CurrentAction
from .issues import clear_issue, create_issue, set_issue
from .pump_arbiter import cycle_write
from .tank_top import SensorStep, TopClimb
from .thermal_model import ThermalParameters

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)

LEGIONELLA_STORE_VERSION = 1

#: How soon a cycle that fell short is tried again, when a tank probe can tell
#: the next try apart. Spacing it by the whole interval let one cut-off boost
#: push the next try a week out, so a pump that never finished went weeks with
#: one 15-minute attempt each (D15 lead L8: 66 days without a completion). A
#: day keeps it off every plan while staying inside one 24 h horizon.
DHW_LEGIONELLA_RETRY_HOURS = 24.0

#: How far under the disinfection temperature a tank reading still credits a
#: cycle, K: at once, or held for ``DHW_LEGIONELLA_HOLD_MINUTES`` under free
#: disinfection (#24). ``OffStepNotice`` judges the cycle's own write by the same.
CREDIT_INSTANT_MARGIN_K = 1.0
CREDIT_HOLD_MARGIN_K = 0.5

#: A held cycle whose tank has made no new peak this long is stalled, minutes;
#: a peak is new when it is this much above the last.
STALL_MINUTES = 60
STALL_RISE_K = 0.1
#: How many held minutes may go unsaved.
SAVE_HELD_MINUTES = 5.0
#: How often the tank is read between solves while a cycle is followed.
SAMPLE_EVERY = timedelta(minutes=1)


def watch_tank(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    guard: LegionellaGuard,
    lock: Callable[[], asyncio.Lock],
    refresh: Callable[[], Awaitable[None]],
) -> None:
    """Read the tank every minute, where a probe and a cycle are configured.

    A cycle that stopped being held since the last reading is followed at once,
    under the step tail's lock, and one refresh is asked for.
    """
    params = guard._params()
    if not (guard._has_probe() and params.dhw_enabled and params.legionella_cycle_active):
        return
    held = [False]

    async def tick(_now: datetime) -> None:
        await guard.async_sample()
        ended = held[0] and not guard.holding and guard.boost_active
        held[0] = guard.holding
        if ended:
            async with lock():
                await guard.follower.async_follow()
            await refresh()

    entry.async_on_unload(async_track_time_interval(hass, tick, SAMPLE_EVERY))


def days_since_confirmed(
    last_cycle: datetime | None, now: datetime, interval_days: float, *, watched: bool
) -> int | None:
    """Whole days since the last confirmed cycle once past the interval, else None."""
    if not watched or last_cycle is None:
        return None
    age_h = utc_elapsed_seconds(now, last_cycle) / 3600.0
    return int(age_h // 24.0) if age_h > interval_days * 24.0 else None


class OffStepNotice:
    """Say so before a cycle runs when the entity's step leaves it uncreditable.

    The arbiter writes a cycle on the hot-water entity's step at or below
    ``dhw_hard_max_temp`` (``pump_arbiter.cycle_write``, its own answer); a
    write under the credit threshold in force can never complete, so the
    cycle is credited nothing and retried daily. ``dhw_legionella_off_step``
    names it with the two on-step temperatures the user can pick, in place of
    ``dhw_legionella_unreachable``, whose hardware advice does not apply to a
    rounding gap: raising this takes that one down, and the guard raises it
    not while this stands. Only a gap: the step above must be writable, inside
    the entity's range (else its maximum binds and ``above_c`` is the write
    itself) and at or under the hard maximum a cycle at that step would hold
    (``dhw_hard_max_temp``; else, as for a 75 stored before the service
    stopped at the 70 °C cap, the cap is the shortfall). Otherwise no step is the remedy and the
    unreachable notice's advice stands. Not persistent:
    derived from configuration, and re-raised on the next cycle while it
    stands.
    """

    def __init__(self, hass: HomeAssistant, entry_id: str | None = None) -> None:
        self.hass = hass
        self.entry_id = entry_id
        #: (disinfection temp, write, step, below, above) as last raised, or None.
        self.signature: tuple[float, ...] | None = None

    def check(self, params: ThermalParameters, config: dict[str, Any]) -> None:
        """Raise, rewrite or clear the notice for the parameters in force."""
        target = float(params.dhw_legionella_temp)
        cycle = bool(params.dhw_enabled and params.legionella_cycle_active)
        write = cycle_write(self.hass, config, params) if cycle else None
        free = EntryConfig.from_mapping(config).dhw_free_disinfection_enabled
        margin = CREDIT_HOLD_MARGIN_K if free else CREDIT_INSTANT_MARGIN_K
        signature = None
        if write is not None and write.written_c < target - margin and write.written_c < write.above_c <= (
            replace(params, dhw_legionella_temp=write.above_c).dhw_hard_max_temp
        ):
            signature = (target, write.written_c, write.step, write.below_c, write.above_c)
        if signature == self.signature:
            return
        self.signature = signature
        if signature is None:
            clear_issue(self.hass, "dhw_legionella_off_step", self.entry_id)
            return
        clear_issue(self.hass, "dhw_legionella_unreachable", self.entry_id)
        target, written, step, below, above = signature
        set_issue(
            self.hass,
            "dhw_legionella_off_step",
            True,
            placeholders={
                "legionella_temp": f"{target:g}",
                "written": f"{written:g}",
                "step": f"{step:g}",
                "below": f"{below:g}",
                "above": f"{above:g}",
            },
            entry_id=self.entry_id,
        )


class FollowerCycle:
    """When the disinfection follower runs: once per cycle, on that cycle's tank reading.

    The step tail runs it after adoption (:meth:`async_follow`), and so does
    the step tick. A cycle that raised before its tail -- a price, weather or
    solve fault -- runs it from its ``finally`` (:meth:`async_follow_missed`)
    unless something followed since the observe. So the boost bound, the OFF
    when disinfection is disabled and the idle OFF retry do not wait for a
    cycle that succeeds, which a stale plan's tick never replaces (#3897).
    What a follow decides is :meth:`LegionellaGuard.async_track_cycle`'s.
    """

    def __init__(self, follow: Callable[[float | None], Awaitable[None]]) -> None:
        self._follow = follow
        #: The last observed tank reading, the one the follower runs on.
        self.tank_c: float | None = None
        #: Whether the follower ran since the last observe.
        self.followed = False

    def observe(self, tank_c: float | None) -> None:
        """A new cycle's reading, which nothing has followed yet."""
        self.tank_c = tank_c
        self.followed = False

    async def async_follow(self) -> None:
        """The follower on the last reading: the step tail's writer."""
        self.followed = True
        await self._follow(self.tank_c)

    async def async_follow_missed(self, lock: asyncio.Lock) -> None:
        """Under the step tail's ``lock``, the follower for a cycle that raised before its tail."""
        async with lock:
            if not self.followed:
                await self.async_follow()


class LegionellaGuard:
    """The disinfection cycle's state, its ceilings and its repair notices."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        params: Callable[[], ThermalParameters],
        config: dict[str, Any],
        *,
        action: Callable[[], CurrentAction],
        disinfect: DisinfectionSwitch,
        dhw_blocked: Callable[[], bool],
        interrupted: Callable[[datetime], str | None] = lambda started: None,
        read_tank: Callable[[], float | None] = lambda: None,
    ) -> None:
        #: What ends a cycle begun at a given time, ``pump_arbiter.cycle_interrupt``.
        self._interrupted = interrupted
        self._read_tank = read_tank
        self.hass = hass
        self.entry_id = entry_id
        #: Reads the coordinator's published parameters, never holds a snapshot.
        self._params = params
        self._config = config
        #: The action the plan currently commands, observed and never held.
        self._action = action
        #: #1067: the pump's own disinfection switch, driven by the boost's
        #: edges in control mode and only read in observe mode.
        self.disinfect = disinfect
        disinfect.persist = self.async_save
        #: Whether the pump's live mode makes no hot water, owned or not, read
        #: on THIS cycle. The last solve's reading (``check_mode_block``) lags
        #: a mode change until the next solve, and the ON edge must not.
        self._dhw_blocked = dhw_blocked
        #: Whether the switch's write-failure repair is currently raised.
        self.write_failed_notice: bool = False
        #: Whether the refused-switch repair is currently raised.
        self.reverted_notice: bool = False
        #: Set when the bound closed a boost the plan still commands; the
        #: switch is not turned back on until the plan stops commanding it.
        self.switch_latched: bool = False
        #: The (owned switches, latch) pair as last written to the store.
        self._switch_saved: tuple[tuple[str, ...], bool] = ((), False)
        #: The last CONFIRMED completion, and where the countdown runs from before one.
        self.last_cycle: datetime | None = None
        self.counted_from: datetime | None = None
        #: The newest new peak of the running boost, its time, and what the
        #: configured programme switch did during it.
        self._peak_mark: float | None = None
        self.peak_at: datetime | None = None
        self.programme_was_on = False
        self.programme_went_off = False
        #: The start of the cycle a person ended, while that may still stand.
        self._refused_since: datetime | None = None
        self.top_climb = TopClimb()
        self.sensor_step = SensorStep()
        #: Whole intervals overdue when the notice was last raised.
        self.overdue_periods = 0
        self._unsaved = False
        self._saved_hold = 0.0
        self.follower = FollowerCycle(lambda tank_c: self.async_track_cycle(tank_c))
        self.store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass,
            LEGIONELLA_STORE_VERSION,
            f"{DOMAIN}_{entry_id}_dhw_legionella",
            naive_zone=dt_util.DEFAULT_TIME_ZONE,  # async_load's zone
        )
        # #24: minutes the tank has HELD the disinfection temperature.
        self.hold_minutes: float = 0.0
        self.hold_last: datetime | None = None
        # The cycle the PLAN commanded, followed whether or not the tank is
        # ever seen hot, so a pump that cannot get there still moves the timer.
        self.boost_active: bool = False
        self.boost_peak: float | None = None
        self.boost_started: datetime | None = None
        #: When a commanded cycle last FINISHED SHORT of the disinfection
        #: temperature, and how far it got. This is not success and is never
        #: reported as such; it exists so the retry is spaced by ``hours_since``
        #: instead of landing on the first step of every single plan.
        self.attempt: datetime | None = None
        self.attempt_peak: float | None = None
        #: The (disinfection temp, charge limit, interval) the ceiling notice
        #: was last raised for, so it is only rewritten when the pair changes.
        self.ceiling_notice: tuple[float, float, float] | None = None
        self.off_step = OffStepNotice(hass, entry_id)
        #: Signature of the "disinfection is blocked by the pump's mode"
        #: notice currently raised, or None when none is. Coarsened to whole
        #: overdue days so a worsening situation updates the text without
        #: re-raising the issue every cycle.
        self.mode_block_notice: int | None = None
        #: Whole days since the last confirmed cycle while the overdue notice
        #: stands, or None when none is.
        self.overdue_notice: int | None = None

    async def async_load(self) -> None:
        """Load the cycle record; a fresh install counts from now, confirming nothing."""
        try:
            _load_record(self, await self.store.async_load() or {})
        except Exception as err:
            _LOGGER.debug("Could not load DHW legionella timestamp: %s", err)
        if self.anchor is None:
            self.counted_from = dt_util.now()
            await self.async_save()

    def _load_switch_record(self, stored: dict[str, Any]) -> None:
        """The switches a previous run turned on and never saw off, and
        whether the boost bound's latch was holding them off."""
        owned = stored.get("disinfection_owned")
        if isinstance(owned, list):
            self.disinfect.owned = [o for o in owned if isinstance(o, str) and o]
        self.switch_latched = stored.get("disinfection_latched") is True
        self._switch_saved = (tuple(self.disinfect.owned), self.switch_latched)

    async def async_save(self) -> None:
        """Persist the cycle record, the running boost's included."""
        if self.anchor is None:
            return
        payload = _record(self)
        self._unsaved, self._saved_hold = False, self.hold_minutes
        self._switch_saved = (tuple(self.disinfect.owned), self.switch_latched)
        await save_held(self.store, "DHW legionella timestamp", lambda: self.store.async_save(payload))

    async def async_track(self, dhw_temp: float) -> None:
        """Reset the anti-legionella timer whenever the tank actually gets hot.

        Any reason for the tank reaching the disinfection temperature counts —
        a planned cycle, a manual boost, a wood coil or an immersion heater.

        With free disinfection (#24) switched on, the credit is
        hold-verified: the tank must spend ``DHW_LEGIONELLA_HOLD_MINUTES``
        at temperature, integrated across observations, before the
        completion timestamp is written — exactly the timestamp a planned
        cycle writes. A momentary blip at 60 °C kills nothing and credits
        nothing. With the flag off the historical instant-credit rule is
        untouched.
        """
        # #2674: the store's startup read would land on top of a cycle
        # credited before it, and the credit would be lost.
        await self.store.async_wait_for_read()
        target = float(self._params().dhw_legionella_temp)
        now = dt_util.now()

        if EntryConfig.from_mapping(self._config).dhw_free_disinfection_enabled:
            if dhw_temp >= target - CREDIT_HOLD_MARGIN_K:
                previous_obs = self.hold_last
                # Accumulate only hot-to-hot gaps: an interval that STARTED
                # cold proves nothing about the water in between. Capped so
                # a long observation gap cannot claim more than was
                # plausibly held.
                if previous_obs is not None:
                    gap_min = utc_elapsed_seconds(now, previous_obs) / 60.0
                    self.hold_minutes += min(gap_min, 90.0)
                self.hold_last = now
                if self.hold_minutes < DHW_LEGIONELLA_HOLD_MINUTES:
                    if self.hold_minutes - self._saved_hold >= SAVE_HELD_MINUTES:
                        await self.async_save()
                    return
            else:
                # Not at temperature: the accumulation chain breaks, and a
                # clear fall below the band starts the hold over.
                self.hold_last = None
                if dhw_temp < target - 1.5:
                    self.hold_minutes = 0.0
                    if self._saved_hold:
                        await self.async_save()
                return
        elif dhw_temp < target - CREDIT_INSTANT_MARGIN_K:
            return

        previous = self.last_cycle
        if previous is not None and utc_elapsed_seconds(now, previous) < 3600:
            return
        self.hold_minutes = 0.0
        self.last_cycle = now
        # A real cycle clears any record of one that fell short, and takes the
        # "cannot reach temperature" notice down with it.
        self.attempt = None
        self.attempt_peak = None
        self.clear_unreachable_issue()
        self.clear_unverified_issue()
        self.check_overdue()
        _LOGGER.info(
            "DHW anti-legionella cycle observed at %.1f°C, timer reset", dhw_temp
        )
        await self.async_save()

    async def async_track_cycle(
        self, dhw_temp: float | None
    ) -> None:
        """Follow the disinfection boost the PLAN commanded, to its end.

        A boost opens on a commanded step. With a probe it then holds until the
        observer credits it, an interrupt ends it or the bound passes
        (``DHW_LEGIONELLA_BOOST_MAX_HOURS``), whether or not the plan still
        commands it; with none it closes when the plan moves on.
        """
        params = self._params()
        if not params.legionella_cycle_active:
            self.boost_active = False
            self.boost_peak = None
            self.boost_started = None
            await self._drive_switch(False)
            return

        now = dt_util.now()
        commanded = (
            str(self._action().get("dhw_reason") or "") == REASON_LEGIONELLA
        )
        self.switch_latched = self.switch_latched and commanded
        if not self.refused:
            self._refused_since = None
        opened = False
        if not self.boost_active:
            if (not commanded or self.switch_latched or self._refused_since is not None
                    or self._interrupted(now) is not None):
                # Idle: an owned switch that still reads on is turned off here,
                # which is also what retries an OFF the close failed to land.
                await self._drive_switch(False)
                return
            self._open(now, now)
            opened = True
        self._note_peak(dhw_temp, now)
        started = self.boost_started or now
        why = self._interrupted(started)
        expired = utc_elapsed_seconds(now, started) >= DHW_LEGIONELLA_BOOST_MAX_HOURS * 3600.0
        credited = self._credited(started)
        if not (credited or expired or why) and (commanded or (self._has_probe() and params.dhw_enabled)):
            await self._drive_switch(True)
            if opened:
                await self.async_save()
            return
        if expired:
            # A cycle the tank cannot finish never ends by itself.
            _LOGGER.warning(
                "DHW anti-legionella boost has run for %.0f h without "
                "completing; recording what it achieved",
                DHW_LEGIONELLA_BOOST_MAX_HOURS,
            )
        self.switch_latched = self.switch_latched or expired or (credited and commanded)
        cause = self._cause(why, expired, now)
        # A controlled switch whose ON does not hold at the close (refused,
        # reverted, or the mode made no hot water) is read BEFORE the close
        # resets it: no hardware shortfall.
        unhonoured = (self.disinfect.controlling and self.disinfect.memo is not True
                      and cause != "programme_off")
        await self._drive_switch(False)
        peak = self.boost_peak
        self.boost_active = False
        self.boost_started = None
        self.boost_peak = None
        # The observer's credit during the boost is the only evidence of
        # success, the same test on both sides of the free-disinfection flag.
        if not credited:
            _judge(self, now, peak, started, why, cause, unhonoured)
        await self.async_save()

    def _open(self, started: datetime, now: datetime) -> None:
        """Begin following a boost that started at ``started``."""
        self.boost_active = True
        self.boost_started = started
        self.boost_peak = self._peak_mark = None
        self.peak_at = now
        self.programme_was_on = self.disinfect.observed is True
        self.programme_went_off = False

    def _note_peak(self, tank_c: float | None, now: datetime) -> None:
        """Keep the boost's highest reading and when it last climbed."""
        if tank_c is None:
            return
        tank_c = float(tank_c)
        self.boost_peak = tank_c if self.boost_peak is None else max(self.boost_peak, tank_c)
        if self._peak_mark is None or tank_c >= self._peak_mark + STALL_RISE_K - 1e-9:
            self._peak_mark = tank_c
            self.peak_at = now

    def _cause(self, why: str | None, expired: bool, now: datetime) -> str:
        """What ended an uncredited boost: the notice's text is chosen by it."""
        if why is not None:
            return "hand" if why == "hand" else "moved"
        if self.programme_went_off:
            return "programme_off"
        if not expired:
            return "moved"
        return "stopped" if self._flat(now) else "bound"

    def _flat(self, now: datetime) -> bool:
        """No new peak for ``STALL_MINUTES``."""
        return self.peak_at is not None and utc_elapsed_seconds(now, self.peak_at) >= STALL_MINUTES * 60.0

    async def _drive_switch(self, on: bool) -> None:
        """Put the pump's disinfection switch in the boost's state.

        ON goes to the configured switch only in control mode, while the
        boost wants it and the bound's close is not latched: the command that
        outlasted the bound is still the plan's until the next solve, and it
        re-opens the boost window on the very next cycle. Every switch this
        integration owns and is not keeping on is released against its real
        state (``DisinfectionSwitch.release``), whatever the mode says now,
        so a closed boost, disabled disinfection, and an options change to
        observe, to another switch or to none all end with it off -- and an
        older record never blocks the configured switch. The record and the
        latch are persisted whenever they change. A write that raised raises
        a repair, and the next write that lands takes it down; a record
        dropped as unreadable raises its own.
        """
        switch = self.disinfect
        now = dt_util.now()
        if on and not self.switch_latched and switch.controlling:
            await switch.turn_on(dhw_blocked=self._dhw_blocked())
            await switch.release(now, keep=switch.entity_id)
        else:
            switch.end_boost()
            await switch.release(now)
        if (tuple(switch.owned), self.switch_latched) != self._switch_saved:
            await self.async_save()
        lost, switch.lost = switch.lost, []
        for entity_id in lost:
            create_issue(
                self.hass,
                DOMAIN,
                f"dhw_disinfection_switch_lost_{entity_id}",
                is_fixable=False,
                # Persistent: the record is gone, so nothing would raise it
                # again after a restart, and the switch may still be on.
                is_persistent=True,
                severity=ir.IssueSeverity.WARNING,
                translation_key="dhw_disinfection_switch_lost",
                translation_placeholders={"entity_id": entity_id},
                entry_id=self.entry_id,
            )
        # Raised once the device reverted the ON or refused the bound's last
        # write; cleared when an ON holds or control stops.
        refused = switch.controlling and switch.unhonoured
        if refused != self.reverted_notice and (refused or switch.memo is True or not switch.controlling):
            self.reverted_notice = refused
            set_issue(
                self.hass,
                "dhw_disinfection_reverted",
                refused,
                placeholders={"entity_id": str(switch.entity_id)},
                entry_id=self.entry_id,
            )
        if switch.failed == self.write_failed_notice:
            return
        self.write_failed_notice = switch.failed
        # Not persistent: the write is retried every cycle, and the notice
        # goes with the first one that lands.
        set_issue(
            self.hass,
            "dhw_disinfection_write_failed",
            switch.failed,
            placeholders={"entity_id": str(switch.failed_entity)},
            entry_id=self.entry_id,
        )

    async def async_release_switch(self) -> None:
        """On unload: turn off every switch this integration owns, unread.

        No further cycle will reconcile them, and a switch left on keeps the
        tank heating for as long as the integration stays unloaded. A record
        is dropped once its OFF has landed, so a program the user starts by
        hand while the integration is unloaded is not switched off at the
        next setup; a record whose OFF failed is kept for that setup.
        """
        await self.disinfect.release_blind()

    async def async_observe(self, dhw_temp: float | None, reader: Any) -> float | None:
        """One cycle: the observer on a reading, kept for the step tail's follower; ``hours_since``."""
        if dhw_temp is not None:
            await self.async_track(dhw_temp)
        self.disinfect.observe(reader)
        if self.boost_active:
            self.programme_was_on = self.programme_was_on or self.disinfect.observed is True
            self.programme_went_off = self.programme_went_off or (
                self.programme_was_on and self.disinfect.observed is False)
        if dhw_temp is not None:
            await self._learn(dhw_temp)
        self.off_step.check(self._params(), self._config)
        self.follower.observe(dhw_temp)
        self.check_ceiling()
        self.check_overdue()
        if self._unsaved:
            await self.async_save()
        return self.hours_since()

    async def async_sample(self) -> None:
        """One tank reading between solves."""
        tank = self._read_tank()
        if tank is None:
            return
        await self.async_track(tank)
        self.follower.tank_c = tank
        if self.boost_active:
            self._note_peak(float(tank), dt_util.now())
        await self._learn(tank)

    async def _learn(self, tank_c: float) -> None:
        """Feed the top-climb rate and the sensor's step."""
        self.sensor_step.observe(tank_c)
        charging = self.holding or str(self._action().get("dhw_reason") or "") == REASON_LEGIONELLA
        if self.top_climb.observe(tank_c, float(self._params().dhw_legionella_temp), dt_util.now(), charging):
            await self.async_save()

    @property
    def holding(self) -> bool:
        """Whether a started boost waits, with a probe, for the observer's credit."""
        started = self.boost_started
        if not self.boost_active or self.switch_latched or started is None or not self._has_probe():
            return False
        params = self._params()
        return (
            not self._credited(started)
            and utc_elapsed_seconds(dt_util.now(), started) < DHW_LEGIONELLA_BOOST_MAX_HOURS * 3600.0
            and params.legionella_cycle_active
            and params.dhw_enabled
            and self._interrupted(started) is None
        )

    @property
    def stalled(self) -> bool:
        """A held cycle whose tank has stopped climbing."""
        return self.holding and self._flat(dt_util.now())

    @property
    def cycle_duty(self) -> str | None:
        """The duty a held cycle asks of the pump: hot water, both once stalled."""
        if not self.holding:
            return None
        return "both" if self.stalled else "dhw"

    @property
    def refused(self) -> bool:
        """A person ended the cycle and that interrupt still stands."""
        since = self._refused_since
        return since is not None and self._interrupted(since) is not None

    @property
    def headroom_c(self) -> float:
        """How far above the disinfection temperature a cycle is aimed, K."""
        free = EntryConfig.from_mapping(self._config).dhw_free_disinfection_enabled
        return self.sensor_step.step_c if free else 0.0

    @property
    def anchor(self) -> datetime | None:
        """Where the countdown to the next cycle runs from."""
        return self.last_cycle or self.counted_from

    def _credited(self, started: datetime | None) -> bool:
        """Whether the observer credited a cycle since ``started``."""
        return self.last_cycle is not None and started is not None and utc_elapsed_seconds(self.last_cycle, started) >= 0

    def _has_probe(self) -> bool:
        """Whether a tank sensor is configured to verify a cycle at all."""
        return bool(EntryConfig.from_mapping(self._config).dhw_temp_entity)

    def check_ceiling(self) -> None:
        """Say so when disinfection takes the tank above the charge limit.

        A warning, not a block. Since v5.1.10 the charge limit really is the
        highest temperature the plan charges to, and the disinfection
        temperature applies only during a cycle — so a 52/60 pair is a valid
        configuration with a consequence: once an interval the tank goes 8 °C
        above the limit. Judged from the parameters actually in force, which
        is what makes it cover the ``set_thermal_parameters`` service as well
        as the two config-flow pages; the flow's own validator warns at save
        time, but a service call never touches a form.
        """
        params = self._params()
        legionella = float(params.dhw_legionella_temp)
        setpoint = float(params.dhw_setpoint)
        # The stock pair (both DEFAULT_*) says nothing: a card on it sat on
        # every fresh install. A pair the user edited to differ still does.
        stock = (
            legionella == float(DEFAULT_DHW_LEGIONELLA_TEMP)
            and setpoint == float(DEFAULT_DHW_SETPOINT)
        )
        active = (
            bool(params.dhw_enabled and params.legionella_cycle_active)
            and legionella > setpoint
            and not stock
        )
        signature = (
            (
                round(legionella, 1),
                round(setpoint, 1),
                round(float(params.dhw_legionella_interval_days), 1),
            )
            if active
            else None
        )
        if signature == self.ceiling_notice:
            return
        self.ceiling_notice = signature
        legionella, setpoint, interval = signature or (0.0, 0.0, 0.0)
        # Not persistent: it is derived from configuration, so it is
        # re-raised on the next cycle for as long as the pair stands.
        set_issue(
            self.hass,
            "dhw_legionella_above_setpoint",
            signature is not None,
            placeholders={
                "legionella_temp": f"{legionella:.0f}",
                "setpoint": f"{setpoint:.0f}",
                "interval_days": f"{interval:.0f}",
            },
            entry_id=self.entry_id,
        )

    def raise_unreachable_issue(
        self, peak: float, target: float, cause: str = "stopped"
    ) -> None:
        """Tell the user the disinfection cycle is not reaching temperature.

        Silent failure is the worst outcome available here: the user believes
        the tank is being disinfected weekly and it is not. Persistent, because
        the fact survives a restart in the store; cleared under ``off_step``.
        """
        set_issue(
            self.hass,
            "dhw_legionella_unreachable",
            self.off_step.signature is None,
            persistent=True,
            translation_key=f"dhw_legionella_unreachable_{cause}",
            placeholders={
                "reached": f"{peak:.1f}",
                "target": f"{target:.0f}",
                "hours": f"{DHW_LEGIONELLA_BOOST_MAX_HOURS:.0f}",
                "entity_id": str(self.disinfect.entity_id),
            },
            entry_id=self.entry_id,
        )

    def clear_unreachable_issue(self) -> None:
        """Take the notice down once a cycle actually reaches temperature."""
        clear_issue(self.hass, "dhw_legionella_unreachable", self.entry_id)

    def raise_unverified_issue(self, target: float) -> None:
        """Say that the cycle was commanded but nothing confirmed it ran.

        Only a tank temperature says whether the pump obeyed the plan.
        Persistent, because the fact survives a restart.
        """
        set_issue(
            self.hass,
            "dhw_legionella_unverified",
            True,
            persistent=True,
            placeholders={"target": f"{target:.0f}"},
            entry_id=self.entry_id,
        )

    def clear_unverified_issue(self) -> None:
        """Take it down once a cycle is actually observed at temperature."""
        clear_issue(self.hass, "dhw_legionella_unverified", self.entry_id)

    def hours_since(self) -> float | None:
        """The countdown's age in hours, which the planner places the cycle by.

        Hours since the last completed cycle, except after a newer cycle that
        RAN but fell short. That is not success and nothing pretends it was,
        but it bounds the retry rate: an overdue age used to pin a 60 °C
        requirement on the first step of every plan, re-commanded every
        quarter of an hour and never once completed. So the age after an
        attempt leaves the cycle due again ``DHW_LEGIONELLA_RETRY_HOURS``
        later, never later than the completion itself makes it. With no tank
        probe a retry learns nothing a later one would not, and the attempt
        spaces the next by the whole interval, as a completion would.
        """
        last = self.anchor
        attempt = self._pending_attempt()
        # #1299: UTC instants — a shared ZoneInfo subtracts as wall clocks.
        now = dt_util.now()
        since = None if last is None else utc_elapsed_seconds(now, last) / 3600.0
        if attempt is not None:
            interval_h = max(0.0, float(self._params().dhw_legionella_interval_days) * 24.0)
            age = interval_h - self._retry_hours() + utc_elapsed_seconds(now, attempt) / 3600.0
            since = age if since is None else min(since, age)
        if since is None:
            return None
        return max(0.0, since)

    def _pending_attempt(self) -> datetime | None:
        """The attempt newer than the last completion, which the retry serves."""
        attempt, last = self.attempt, self.anchor
        if attempt is None or (last is not None and utc_elapsed_seconds(attempt, last) <= 0):
            return None
        return attempt

    def _retry_hours(self) -> float:
        """How long after an attempt the cycle is due again (``hours_since``)."""
        interval_h = max(0.0, float(self._params().dhw_legionella_interval_days) * 24.0)
        return min(interval_h, DHW_LEGIONELLA_RETRY_HOURS) if self._has_probe() else interval_h

    def view(self) -> dict[str, Any]:
        """The published attributes: the last confirmed cycle and the switch's."""
        last = self.last_cycle
        return {
            "dhw_legionella_last_confirmed": None if last is None else last.isoformat(),
            **self.disinfect.view(),
        }

    def due_in_hours(self) -> float | None:
        """Hours left before the next anti-legionella cycle is required."""
        params = self._params()
        if not params.legionella_cycle_active:
            return None
        since = self.hours_since()
        if since is None:
            return None
        return float(round(params.dhw_legionella_interval_days * 24.0 - since, 1))

    def check_overdue(self) -> None:
        """Say so while no cycle has been confirmed for longer than the interval.

        The attempt notices each speak for one way a cycle can fall short,
        and a cycle cut off before it got hot, or one with a silent probe,
        raises none of them: the countdown restarted on each attempt and the
        tank went weeks undisinfected without a word (D15 lead L8). This one
        reads the last confirmed completion alone, whatever the attempts did.
        With no tank probe ``dhw_legionella_unverified`` is that notice.
        """
        params = self._params()
        interval = float(params.dhw_legionella_interval_days)
        days = days_since_confirmed(
            self.anchor,
            dt_util.now(),
            interval,
            watched=bool(params.dhw_enabled and params.legionella_cycle_active)
            and self._has_probe(),
        )
        periods = 0 if days is None else int(days // max(interval, 1.0))
        if periods > self.overdue_periods:
            # A dismissed notice returns after a further interval.
            clear_issue(self.hass, "dhw_legionella_overdue", self.entry_id)
        if periods != self.overdue_periods and self.anchor is not None:
            self.overdue_periods, self._unsaved = periods, True
        if days == self.overdue_notice:
            return
        self.overdue_notice = days
        self._interval_notice("dhw_legionella_overdue", "days", days, params,
                              None if self.last_cycle else "dhw_legionella_overdue_never")

    def _interval_notice(
        self, key: str, field: str, days: int | None, params: Any, translation_key: str | None = None
    ) -> None:
        """Raise notice ``key`` while ``days`` is a number, clear it while it is None.

        The two day-count notices carry the same placeholders: the count under its own
        name and the configured interval, formatted once here.
        """
        set_issue(
            self.hass,
            key,
            days is not None,
            placeholders={
                field: f"{days}",
                "interval_days": f"{float(params.dhw_legionella_interval_days):.0f}",
            },
            translation_key=translation_key,
            entry_id=self.entry_id,
        )

    def check_mode_block(self, dhw_blocked: bool) -> None:
        """Say so when a mode block is holding disinfection past its deadline.

        A hot-water channel the pump's mode has blocked is hard-zeroed for
        the whole horizon, so the anti-legionella cycle simply never gets
        placed: ``dhw_legionella_due_in_hours`` goes negative in an attribute
        and nothing else happens. A pump left in a heating-only mode for a
        fortnight therefore stops disinfecting the tank silently, which is
        the same failure ``dhw_legionella_unreachable`` exists to prevent,
        arriving by a different route — the cycle is not falling short of
        temperature, it is not being scheduled at all.

        Only ever a notice: the mode block is never released, here or
        anywhere else. Putting hot water back into the plan would promise
        water the hardware refuses to heat.
        """
        params = self._params()
        due = self.due_in_hours()
        overdue_days: int | None = None
        if (
            dhw_blocked
            and bool(params.dhw_enabled)
            and bool(params.legionella_cycle_active)
            and due is not None
            and due < 0.0
        ):
            overdue_days = max(1, int(-due // 24.0) + 1)
        if overdue_days == self.mode_block_notice:
            return
        self.mode_block_notice = overdue_days
        if overdue_days is not None:
            _LOGGER.warning(
                "The anti-legionella cycle has been due for %d day(s) but the "
                "heat pump's mode makes no hot water, so it cannot be planned",
                overdue_days,
            )
        # Not persistent: it is derived from the live mode reading, so it is
        # re-raised on the next cycle for as long as the mode stands.
        self._interval_notice("dhw_legionella_mode_blocked", "overdue_days", overdue_days, params)


def _load_record(guard: LegionellaGuard, stored: dict[str, Any]) -> None:
    """``last_cycle`` counts as a completion only when ``confirmed``; else the countdown runs from it."""
    zone = dt_util.DEFAULT_TIME_ZONE
    last = stored_instant(stored.get("last_cycle"), zone)
    confirmed = stored.get("confirmed") is True
    guard.last_cycle = last if confirmed else None
    guard.counted_from = stored_instant(stored.get("counted_from"), zone) or (None if confirmed else last)
    # A cycle that ran but fell short is remembered separately, so a
    # restart cannot turn a failed attempt back into an overdue timer
    # that pins a boost on every plan.
    attempt = stored_instant(stored.get("last_attempt"), zone)
    guard._load_switch_record(stored)
    if attempt is not None:
        guard.attempt = attempt
        peak = stored.get("last_attempt_peak")
        if isinstance(peak, (int, float)):
            guard.attempt_peak = float(peak)
    _load_progress(guard, stored)
    _resume_boost(guard, stored)


def _load_progress(guard: LegionellaGuard, stored: dict[str, Any]) -> None:
    """The hold, the learned top rate and the overdue count."""
    zone = dt_util.DEFAULT_TIME_ZONE
    held, held_at = stored.get("hold_minutes"), stored_instant(stored.get("hold_last"), zone)
    if isinstance(held, (int, float)):
        guard.hold_minutes = guard._saved_hold = float(held)
        guard.hold_last = held_at
    rate, periods = stored.get("top_climb"), stored.get("overdue_periods")
    if isinstance(rate, (int, float)):
        guard.top_climb.rate = float(rate)
    if isinstance(periods, int):
        guard.overdue_periods = periods


def _resume_boost(guard: LegionellaGuard, stored: dict[str, Any]) -> None:
    """Resume a boost still younger than its bound; an older one is dropped."""
    zone = dt_util.DEFAULT_TIME_ZONE
    started = stored_instant(stored.get("cycle_started"), zone)
    now = dt_util.now()
    if started is not None and 0 <= utc_elapsed_seconds(now, started) < DHW_LEGIONELLA_BOOST_MAX_HOURS * 3600.0:
        peak = stored.get("cycle_peak")
        guard._open(started, now)
        if isinstance(peak, (int, float)):
            guard._note_peak(float(peak), now)


def _record(guard: LegionellaGuard) -> dict[str, Any]:
    """The cycle record as stored."""
    payload: dict[str, Any] = {}
    if guard.last_cycle is not None:
        payload.update(last_cycle=guard.last_cycle.isoformat(), confirmed=True)
    if guard.counted_from is not None:
        payload["counted_from"] = guard.counted_from.isoformat()
    payload.update(_progress_record(guard))
    return payload


def _progress_record(guard: LegionellaGuard) -> dict[str, Any]:
    """The running boost, the hold, the learned top rate and the overdue count."""
    payload: dict[str, Any] = {}
    if guard.boost_active and guard.boost_started is not None:
        payload["cycle_started"] = guard.boost_started.isoformat()
        if guard.boost_peak is not None:
            payload["cycle_peak"] = round(guard.boost_peak, 2)
    if guard.hold_minutes and guard.hold_last is not None:
        payload.update(hold_minutes=round(guard.hold_minutes, 2), hold_last=guard.hold_last.isoformat())
    if guard.top_climb.rate is not None:
        payload["top_climb"] = round(guard.top_climb.rate, 3)
    if guard.overdue_periods:
        payload["overdue_periods"] = guard.overdue_periods
    if guard.disinfect.owned:
        payload["disinfection_owned"] = list(guard.disinfect.owned)
    if guard.switch_latched:
        payload["disinfection_latched"] = True
    if guard.attempt is not None:
        payload["last_attempt"] = guard.attempt.isoformat()
        if guard.attempt_peak is not None:
            payload["last_attempt_peak"] = round(
                float(guard.attempt_peak), 2
            )
    return payload


def _judge(
    guard: LegionellaGuard, now: datetime, peak: float | None, started: datetime,
    why: str | None, cause: str, unhonoured: bool,
) -> None:
    """Record what an uncredited boost achieved: an attempt, never a completion."""
    target = float(guard._params().dhw_legionella_temp)
    short = peak is not None and peak < target - 1.0
    if why == "cut_off":
        # No attempt: the cycle stays due and starts again after the cut-off.
        if short and peak is not None and guard._has_probe() and not unhonoured:
            guard.raise_unreachable_issue(float(peak), target, "moved")
        return
    if why == "hand":
        guard._refused_since = started
        guard.attempt, guard.attempt_peak = now, peak
        return
    pending = guard._pending_attempt()
    if pending is not None and (
        utc_elapsed_seconds(now, pending) < guard._retry_hours() * 3600.0
    ):
        # Reopened inside its retry (the cycle step flaps between steps 0
        # and 1): the same attempt, or a re-stamp per solve never expires.
        if peak is not None:
            guard.attempt_peak = max(peak, guard.attempt_peak or peak)
        return

    _judge_attempt(guard, now, peak, short, cause, unhonoured)


def _judge_attempt(
    guard: LegionellaGuard, now: datetime, peak: float | None, short: bool, cause: str, unhonoured: bool
) -> None:
    """Stamp the attempt and say what it lacked."""
    target = float(guard._params().dhw_legionella_temp)
    guard.attempt = now
    guard.attempt_peak = None
    if not guard._has_probe():
        # No way to verify, ever: an ATTEMPT, never a completion. It
        # spaces ``hours_since`` exactly as a completion would, so claiming
        # success would buy nothing and hide that the cycle is unverified.
        guard.hold_minutes = 0.0
        _LOGGER.warning(
            "DHW anti-legionella cycle commanded but cannot be verified: "
            "no tank temperature sensor is configured, so nothing confirms "
            "the tank reached %.0f °C",
            target,
        )
        guard.raise_unverified_issue(target)
        return
    if peak is None:
        # A silent probe: nothing claimed, the retry still spaced.
        _LOGGER.warning(
            "DHW anti-legionella cycle ran with no usable tank reading; "
            "it cannot be confirmed and will be retried within a day"
        )
        return
    guard.attempt_peak = float(peak)
    if not short:
        # At temperature but never credited (under free disinfection, a
        # hold too short): retried, and no unreachable notice.
        _LOGGER.warning(
            "DHW anti-legionella cycle reached %.1f °C but the completion "
            "could not be confirmed; it will be retried within a day",
            peak,
        )
    elif unhonoured:
        _LOGGER.warning(
            "DHW anti-legionella cycle reached only %.1f °C with its "
            "disinfection switch not on; retried within a day",
            peak,
        )
    else:
        _LOGGER.warning(
            "DHW anti-legionella cycle reached only %.1f °C against a "
            "%.0f °C target; the completion was not confirmed",
            peak,
            target,
        )
        guard.raise_unreachable_issue(float(peak), target, cause)
