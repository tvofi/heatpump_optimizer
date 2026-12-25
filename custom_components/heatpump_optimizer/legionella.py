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
from typing import Any, Awaitable, Callable

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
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
from .drift import not_ahead, stored_instant, utc_shift
from .disinfection import DisinfectionSwitch
from .entry_config import EntryConfig
from .payload import REASON_LEGIONELLA, CurrentAction
from .issues import clear_issue, create_issue, set_issue
from .pump_arbiter import cycle_write
from .thermal_model import ThermalParameters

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


async def _async_reanchor(guard: LegionellaGuard) -> None:
    """Bring a stamp ahead of the clock back to now, as the store's load does,
    so a set-back restarts the countdown once instead of holding it at zero.

    A pending attempt keeps its distance from the completion before it.
    """
    now = dt_util.now()
    pending = guard._pending_attempt()
    last, attempt = not_ahead(guard.last_cycle, now), not_ahead(guard.attempt, now)
    if (last, attempt) == (guard.last_cycle, guard.attempt):
        return
    if pending is not None and guard.last_cycle is not None and last != guard.last_cycle:
        last = utc_shift(now, timedelta(seconds=-utc_elapsed_seconds(pending, guard.last_cycle)))
    guard.last_cycle, guard.attempt = last, attempt
    await guard.async_save()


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
    ) -> None:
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
        #: The (switch record, latch) pair as last written to the store.
        self._switch_saved: tuple[dict[str, list[str]], bool] = ({}, False)
        self.last_cycle: datetime | None = None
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
        """Load the timestamp of the last completed anti-legionella cycle.

        A fresh install has no record. It is initialised to "now" rather than
        "never" so a brand-new setup does not immediately blast the tank to the
        legionella temperature.
        """
        try:
            stored = await self.store.async_load()
            raw = (stored or {}).get("last_cycle")
            parsed = stored_instant(raw, dt_util.DEFAULT_TIME_ZONE)
            # A cycle that ran but fell short is remembered separately, so a
            # restart cannot turn a failed attempt back into an overdue timer
            # that pins a boost on every plan.
            attempt_raw = (stored or {}).get("last_attempt")
            attempt = stored_instant(attempt_raw, dt_util.DEFAULT_TIME_ZONE)
            self._load_switch_record(stored or {})
            if attempt is not None:
                self.attempt = attempt
                peak = (stored or {}).get("last_attempt_peak")
                if isinstance(peak, (int, float)):
                    self.attempt_peak = float(peak)
            if parsed is not None:
                self.last_cycle = parsed
                return
        except Exception as err:
            _LOGGER.debug("Could not load DHW legionella timestamp: %s", err)

        self.last_cycle = dt_util.now()
        await self.async_save()

    def _load_switch_record(self, stored: dict[str, Any]) -> None:
        """The switches a previous run turned on and never saw off, lost or
        not, and whether the boost bound's latch was holding them off."""
        self.disinfect.load(stored)
        self.switch_latched = stored.get("disinfection_latched") is True
        self._switch_saved = (self.disinfect.dump(), self.switch_latched)

    async def async_save(self) -> None:
        """Persist the timestamp of the last completed anti-legionella cycle."""
        if self.last_cycle is None:
            return
        payload: dict[str, Any] = {
            "last_cycle": self.last_cycle.isoformat()
        }
        self._switch_saved = (self.disinfect.dump(), self.switch_latched)
        payload.update(self._switch_saved[0])
        if self.switch_latched:
            payload["disinfection_latched"] = True
        if self.attempt is not None:
            payload["last_attempt"] = self.attempt.isoformat()
            if self.attempt_peak is not None:
                payload["last_attempt_peak"] = round(
                    float(self.attempt_peak), 2
                )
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
                    return
            else:
                # Not at temperature: the accumulation chain breaks, and a
                # clear fall below the band starts the hold over.
                self.hold_last = None
                if dhw_temp < target - 1.5:
                    self.hold_minutes = 0.0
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

        The observer above credits only a tank seen at temperature, so a pump
        that cannot get there, or a tank with no probe, would leave the cycle
        overdue and pinned on every plan. The commanded boost is followed to
        its end instead, and judged: an attempt, never a completion, spaced by
        ``hours_since``. The end is bounded by
        ``DHW_LEGIONELLA_BOOST_MAX_HOURS``, because a cycle the tank cannot
        finish is re-commanded on every solve and its window never closes.
        Success is the observer's credit during the boost, never this peak:
        the observer's rule differs with the free-disinfection flag.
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
        if commanded or self._program_held():
            if not self.boost_active:
                self.boost_active = True
                self.boost_started = now
            if dhw_temp is not None:
                self.boost_peak = max(
                    self.boost_peak
                    if self.boost_peak is not None
                    else float(dhw_temp),
                    float(dhw_temp),
                )
            started = self.boost_started
            expired = (
                started is not None
                and utc_elapsed_seconds(now, started)
                >= DHW_LEGIONELLA_BOOST_MAX_HOURS * 3600.0
            )
            if not expired:
                await self._drive_switch(True)
                return
            # Still commanded after the bound: a cycle the tank cannot finish
            # never ends by itself, so it is closed and judged here.
            _LOGGER.warning(
                "DHW anti-legionella boost has been commanded for %.0f h "
                "without completing; recording what it achieved",
                DHW_LEGIONELLA_BOOST_MAX_HOURS,
            )
            self.switch_latched = True
        elif not self.boost_active:
            # Idle: an owned switch that still reads on is turned off here,
            # which is also what retries an OFF the close failed to land.
            await self._drive_switch(False)
            return

        # The boost window closed — either the plan moved on, or it outlasted
        # the bound above. Decide what it achieved. A controlled switch whose
        # ON does not hold at the close (refused, reverted, or the mode made no
        # hot water) is read BEFORE the close resets it: no hardware shortfall.
        unhonoured = self.disinfect.controlling and self.disinfect.memo is not True
        await self._drive_switch(False)
        started = self.boost_started
        self.boost_active = False
        self.boost_started = None
        peak = self.boost_peak
        self.boost_peak = None
        target = float(params.dhw_legionella_temp)

        # The observer's credit during the boost is the only evidence of
        # success, the same test on both sides of the free-disinfection flag.
        if self._credited(started):
            return
        pending = self._pending_attempt()
        if pending is not None and (
            utc_elapsed_seconds(now, pending) < self._retry_hours() * 3600.0
        ):
            # Reopened inside its retry (the cycle step flaps between steps 0
            # and 1): the same attempt, or a re-stamp per solve never expires.
            if peak is not None:
                self.attempt_peak = max(peak, self.attempt_peak or peak)
            return

        self.attempt = now
        self.attempt_peak = peak if self._has_probe() else None
        if not self._has_probe():
            # No way to verify, ever: an ATTEMPT, never a completion. It
            # spaces ``hours_since`` exactly as a completion would, so claiming
            # success would buy nothing and hide that the cycle is unverified.
            self.hold_minutes = 0.0
            _LOGGER.warning(
                "DHW anti-legionella cycle commanded but cannot be verified: "
                "no tank temperature sensor is configured, so nothing confirms "
                "the tank reached %.0f °C",
                target,
            )
            self.raise_unverified_issue(target)
            await self.async_save()
            return

        if peak is None:
            # A silent probe: nothing claimed, the retry still spaced.
            _LOGGER.warning(
                "DHW anti-legionella cycle ran with no usable tank reading; "
                "it cannot be confirmed and will be retried within a day"
            )
            await self.async_save()
            return

        if peak >= target - 1.0:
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
            # Commanded, run, and the tank topped out below the disinfection
            # temperature. This is the achievable maximum for this pump and
            # this tank, so repeating the same boost cannot do better.
            _LOGGER.warning(
                "DHW anti-legionella cycle reached only %.1f °C against a "
                "%.0f °C target; the tank is not being disinfected",
                peak,
                target,
            )
            self.raise_unreachable_issue(float(peak), target)
        await self.async_save()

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
        dropped as unreadable raises its own, taken down once that switch
        reads a state again (``DisinfectionSwitch.recover``).
        """
        switch = self.disinfect
        now = dt_util.now()
        for entity_id in switch.recover():
            clear_issue(self.hass, f"dhw_disinfection_switch_lost_{entity_id}", self.entry_id)
        reported = list(switch.lost)
        if on and not self.switch_latched and switch.controlling:
            await switch.turn_on(dhw_blocked=self._dhw_blocked())
            await switch.release(now, keep=switch.entity_id)
        else:
            switch.end_boost()
            await switch.release(now)
        for entity_id in (e for e in switch.lost if e not in reported):
            create_issue(
                self.hass,
                DOMAIN,
                f"dhw_disinfection_switch_lost_{entity_id}",
                is_fixable=False,
                # Persistent: the switch may still be on after a restart, and
                # nothing raises it again until ``recover`` takes it down.
                is_persistent=True,
                severity=ir.IssueSeverity.WARNING,
                translation_key="dhw_disinfection_switch_lost",
                translation_placeholders={"entity_id": entity_id},
                entry_id=self.entry_id,
            )
        # After the repairs, so a record saved as lost has its repair up.
        if (switch.dump(), self.switch_latched) != self._switch_saved:
            await self.async_save()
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
        await _async_reanchor(self)
        if dhw_temp is not None:
            await self.async_track(dhw_temp)
        self.disinfect.observe(reader)
        self.off_step.check(self._params(), self._config)
        self.follower.observe(dhw_temp)
        self.check_ceiling()
        self.check_overdue()
        return self.hours_since()

    def _program_held(self) -> bool:
        """Whether a boost whose switch holds ON waits, with a probe, for the
        observer's credit: the plan's model may heat the tank in one step."""
        switch = self.disinfect
        return self.boost_active and switch.controlling and switch.memo is True and (
            self._has_probe() and not self._credited(self.boost_started))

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
        self, peak: float, target: float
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
            placeholders={"reached": f"{peak:.1f}", "target": f"{target:.0f}"},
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
        last = self.last_cycle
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
        attempt, last = self.attempt, self.last_cycle
        if attempt is None or (last is not None and utc_elapsed_seconds(attempt, last) <= 0):
            return None
        return attempt

    def _retry_hours(self) -> float:
        """How long after an attempt the cycle is due again (``hours_since``)."""
        interval_h = max(0.0, float(self._params().dhw_legionella_interval_days) * 24.0)
        return min(interval_h, DHW_LEGIONELLA_RETRY_HOURS) if self._has_probe() else interval_h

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
        days = days_since_confirmed(
            self.last_cycle,
            dt_util.now(),
            float(params.dhw_legionella_interval_days),
            watched=bool(params.dhw_enabled and params.legionella_cycle_active)
            and self._has_probe(),
        )
        if days == self.overdue_notice:
            return
        self.overdue_notice = days
        self._interval_notice("dhw_legionella_overdue", "days", days, params)

    def _interval_notice(self, key: str, field: str, days: int | None, params: Any) -> None:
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
