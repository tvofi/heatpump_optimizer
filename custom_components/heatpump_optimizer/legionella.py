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
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any, Awaitable, Callable, Mapping, NamedTuple, cast

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval
from .store import QuarantiningStore, save_held
from homeassistant.util import dt as dt_util

from . import boost, fault_hold, quiet_windows
from .accuracy import utc_elapsed_seconds
from .const import (
    CREDIT_HOLD_MARGIN_K,
    DHW_LEGIONELLA_BOOST_MAX_HOURS,
    DHW_LEGIONELLA_HOLD_MINUTES,
    DOMAIN,
    MODE_AUTO,
    MODE_ECONOMY,
    typed_number,
)
from .dhw_charges import shows_a_cycle
from .drift import not_ahead, stored_instant
from .disinfection import DisinfectionSwitch
from .entry_config import EntryConfig
from . import legionella_notices
from .legionella_notices import CREDIT_INSTANT_MARGIN_K, OffStepNotice, credit_margin_k
from .payload import REASON_LEGIONELLA, REASON_MANUAL, CurrentAction, LegionellaView
from .running_cycle import RunningCycle, SensorStep, Verdict, judge
from .plan_step import PLAN_STEP_MINUTES, plan_step_start
from .issues import LOST_SWITCH, clear_found_switches, clear_issue, create_issue, handed, row, set_issue
from .thermal_model import ThermalParameters

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry
    from .optimizer import OptimizationResult

_LOGGER = logging.getLogger(__name__)

LEGIONELLA_STORE_VERSION = 1

#: How soon a cycle that fell short is tried again, when a tank probe can tell
#: the next try apart. Spacing it by the whole interval let one cut-off boost
#: push the next try a week out, so a pump that never finished went weeks with
#: one 15-minute attempt each (D15 lead L8: 66 days without a completion). A
#: day keeps it off every plan while staying inside one 24 h horizon.
DHW_LEGIONELLA_RETRY_HOURS = 24.0

#: The longest gap between readings across which the tank counts as held, a few
#: reading intervals: a longer one proves nothing and starts the hold over.
HOLD_GAP_MINUTES = 5.0
#: How often the tank is read between solves, a cycle running or not.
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
    if not (guard._has_probe() and params.legionella_cycle_active):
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


def cycle_interrupt(
    started: datetime, mode: str, entry: HeatPumpOptimizerConfigEntry, held: boost.BoostState,
    action: Any, signals: Any, off_windows: str,
) -> str | None:
    """What ends a cycle begun at ``started``: ``hand`` (a person), ``cut_off`` or ``None``."""
    now = dt_util.now()
    if mode not in (MODE_AUTO, MODE_ECONOMY):
        return "hand"
    blocked_at = held.started(boost.CHANNEL_DHW, block=True)
    if (held.block_active(boost.CHANNEL_DHW, now) and blocked_at is not None
            and utc_elapsed_seconds(blocked_at, started) > 0):
        return "hand"
    action = action or {}
    if action.get("dhw_reason") == REASON_MANUAL and not action.get("dhw_power"):
        return "hand"
    if fault_hold.held(entry) or signals.dhw_blocked:
        return "cut_off"
    off = quiet_windows.step_actions(
        plan_step_start(now), 1, PLAN_STEP_MINUTES / 60.0, None, off_windows)
    return "cut_off" if off is not None and int(off[0]) == quiet_windows.ACTION_OFF else None


class CycleRecord(NamedTuple):
    """The cycle record as values: what is stored, and what a load reads back."""

    last_cycle: datetime | None = None
    counted_from: datetime | None = None
    cycle_started: datetime | None = None
    cycle_peak: float | None = None
    overdue_periods: int = 0
    #: ``DisinfectionSwitch.dump``'s part: the owned and the lost switches.
    switch: Mapping[str, Any] = {}
    latched: bool = False
    attempt: datetime | None = None
    attempt_peak: float | None = None
    attempt_stalled: bool = False
    programme_on: bool = False
    programme_off: bool = False


def read_record(stored: dict[str, Any]) -> CycleRecord:
    """``last_cycle`` counts as a completion only when ``confirmed``; else the countdown runs from it."""
    zone = dt_util.DEFAULT_TIME_ZONE

    def instant(key: str) -> datetime | None:
        return stored_instant(stored.get(key), zone)

    last, confirmed = instant("last_cycle"), stored.get("confirmed") is True
    periods = stored.get("overdue_periods")
    attempt = instant("last_attempt")
    return CycleRecord(
        last_cycle=last if confirmed else None,
        counted_from=instant("counted_from") or (None if confirmed else last),
        cycle_started=instant("cycle_started"),
        cycle_peak=typed_number(stored.get("cycle_peak")),
        overdue_periods=periods if type(periods) is int else 0,
        switch=stored,
        latched=stored.get("disinfection_latched") is True,
        attempt=attempt,
        attempt_peak=None if attempt is None else typed_number(stored.get("last_attempt_peak")),
        attempt_stalled=attempt is not None and stored.get("last_attempt_stalled") is True,
        programme_on=stored.get("cycle_programme_on") is True,
        programme_off=stored.get("cycle_programme_off") is True,
    )


def stored_form(record: CycleRecord) -> dict[str, Any]:
    """The cycle record as stored: only what there is to say."""
    payload: dict[str, Any] = {}
    if record.last_cycle is not None:
        payload.update(last_cycle=record.last_cycle.isoformat(), confirmed=True)
    if record.counted_from is not None:
        payload["counted_from"] = record.counted_from.isoformat()
    if record.cycle_started is not None:
        payload["cycle_started"] = record.cycle_started.isoformat()
        if record.cycle_peak is not None:
            payload["cycle_peak"] = round(record.cycle_peak, 2)
        if record.programme_on:
            payload["cycle_programme_on"] = True
        if record.programme_off:
            payload["cycle_programme_off"] = True
    if record.overdue_periods:
        payload["overdue_periods"] = record.overdue_periods
    payload.update(record.switch)
    if record.latched:
        payload["disinfection_latched"] = True
    if record.attempt is not None:
        payload["last_attempt"] = record.attempt.isoformat()
        if record.attempt_peak is not None:
            payload["last_attempt_peak"] = round(float(record.attempt_peak), 2)
        if record.attempt_stalled:
            payload["last_attempt_stalled"] = True
    return payload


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


def held_after(
    minutes: float, last: datetime | None, seen: datetime | None,
    reading_c: float, target_c: float, now: datetime,
) -> tuple[float, datetime | None]:
    """The held minutes and the time of this hot reading (None when not hot) after a reading.

    ``last`` is the previous reading if it was hot, ``seen`` the previous
    reading of any temperature. Only hot-to-hot gaps accumulate, and a clear
    fall below the band, or a silence past ``HOLD_GAP_MINUTES``, starts over.
    """
    if seen is not None and utc_elapsed_seconds(now, seen) > HOLD_GAP_MINUTES * 60.0:
        minutes, last = 0.0, None
    if reading_c < target_c - CREDIT_HOLD_MARGIN_K:
        return (0.0 if reading_c < target_c - 1.5 else minutes), None
    if last is not None:
        minutes += utc_elapsed_seconds(now, last) / 60.0
    return minutes, now


def planned_cycle(plan: OptimizationResult | None, params: ThermalParameters) -> CurrentAction:
    """What a plan says of a cycle it commands: where its grid starts (it was made at that instant or after it), and
    whether it shows the tank at the disinfection temperature for the whole hold."""
    if plan is None or not plan.timestamps:
        return {"plan_start": None, "cycle_shown": False}
    return {"plan_start": plan.timestamps[0], "cycle_shown": shows_a_cycle(
        plan.dhw_temp_trajectory, params.dhw_legionella_temp, params.dhw_store, PLAN_STEP_MINUTES / 60.0)}


def predates(plan_start: datetime | None, credit: datetime | None) -> bool:
    """Whether a plan was made before the last credit: it asks for a cycle already done."""
    return plan_start is not None and credit is not None and utc_elapsed_seconds(plan_start, credit) < 0


async def _close_disabled(guard: LegionellaGuard) -> None:
    """Clear a running cycle when disinfection is disabled, persisting a cleared stored start.

    What it said of a cycle goes with it: no later cycle will clear it (D10-s2-02).
    """
    guard.clear_attempt_notices()
    had_shown = guard.cycle is not None and guard.cycle.shown
    guard.cycle = None
    if not await guard._drive_switch(False) and had_shown:
        await guard.async_save()


def _cycle_limits_c(params: ThermalParameters, switch: DisinfectionSwitch) -> tuple[float | None, float | None]:
    """Disinfection ceilings: (pump outlet limit, combi store maximum)."""
    return (
        None if switch.controlling and switch.memo is True else params.pump_max_outlet_c,
        float(params.buffer_max_temp) if params.one_store else None,
    )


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
        publish: Callable[..., None] = lambda **params: None,
    ) -> None:
        #: What ends a cycle begun at a given time, ``cycle_interrupt``.
        self._interrupted = interrupted
        self._read_tank = read_tank
        #: Writes the learned parameters the planner reads.
        self._publish = publish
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
        #: The last CONFIRMED completion, and where the countdown runs from before one.
        self.last_cycle: datetime | None = None
        self.counted_from: datetime | None = None
        #: The start of the cycle a person ended, while that may still stand.
        self._refused_since: datetime | None = None
        self.sensor_step = SensorStep()
        #: Whole intervals overdue when the notice was last raised.
        self.overdue_periods = 0
        self._unsaved = False
        #: The last reading the observer was given.
        self._seen: datetime | None = None
        self.follower = FollowerCycle(lambda tank_c: self.async_track_cycle(tank_c))
        self.store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass, LEGIONELLA_STORE_VERSION, f"{DOMAIN}_{entry_id}_dhw_legionella",
            naive_zone=dt_util.DEFAULT_TIME_ZONE)  # async_load's zone
        # #24: minutes the tank has HELD the disinfection temperature.
        self.hold_minutes: float = 0.0
        self.hold_last: datetime | None = None
        # The cycle the PLAN commanded, followed whether or not the tank is
        # ever seen hot, so a pump that cannot get there still moves the timer.
        self.cycle: RunningCycle | None = None
        #: When a commanded cycle last FINISHED SHORT of the disinfection
        #: temperature, and how far it got. This is not success and is never
        #: reported as such; it exists so the retry is spaced by ``hours_since``
        #: instead of landing on the first step of every single plan.
        self.attempt: datetime | None = None
        self.attempt_peak: float | None = None
        self.attempt_stalled = False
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

    @property
    def boost_active(self) -> bool:
        """Whether a cycle is being followed."""
        return self.cycle is not None

    @boost_active.setter
    def boost_active(self, value: bool) -> None:
        self.cycle = (self.cycle or RunningCycle(None)) if value else None

    @property
    def boost_started(self) -> datetime | None:
        """When the followed cycle began."""
        return None if self.cycle is None else self.cycle.started

    @boost_started.setter
    def boost_started(self, value: datetime | None) -> None:
        if self.cycle is not None:
            self.cycle.started = value

    @property
    def boost_peak(self) -> float | None:
        """The followed cycle's highest reading."""
        return None if self.cycle is None else self.cycle.peak

    @boost_peak.setter
    def boost_peak(self, value: float | None) -> None:
        if self.cycle is not None:
            self.cycle.peak = value

    async def async_load(self) -> None:
        """Load the cycle record; a fresh install counts from now, confirming nothing."""
        try:
            self._adopt(read_record(await self.store.async_load() or {}))
            clear_found_switches(self.hass, self.entry_id, self.disinfect.lost)
            self._judge_handed()
        except Exception as err:
            _LOGGER.debug("Could not load DHW legionella timestamp: %s", err)
        if self.anchor is None:
            self.counted_from = dt_util.now()
            await self.async_save()

    def _judge_handed(self) -> None:
        """Take down what an update gave this entry of another's cycle (``issues.adopt``).

        ``unverified`` is said only without a tank sensor and ``unreachable`` only with one, each of a booked
        attempt, but for a cycle that was cut off (``_moved``): that one goes with this entry's next good cycle.
        """
        probe, said = self._has_probe(), row(self.hass, "dhw_legionella_unreachable", self.entry_id)
        cut = said is not None and said.translation_key == "dhw_legionella_unreachable_moved"
        for issue_id, mine in (("dhw_legionella_unverified", not probe and self.attempt is not None),
                               ("dhw_legionella_unreachable", probe and (self.attempt is not None or cut))):
            if not mine and handed(self.hass, issue_id, self.entry_id):
                clear_issue(self.hass, issue_id, self.entry_id)

    def _adopt(self, record: CycleRecord) -> None:
        """Take a stored record as this guard's state."""
        self.last_cycle, self.counted_from = record.last_cycle, record.counted_from
        # The switches a previous run turned on and never saw off, lost or not,
        # and whether the boost bound's latch was holding them off.
        self.disinfect.load(record.switch)
        self.switch_latched = record.latched
        self._switch_saved = (self.disinfect.dump(), record.latched)
        # A cycle that ran but fell short is remembered separately, so a
        # restart cannot turn a failed attempt back into an overdue timer
        # that pins a boost on every plan.
        if record.attempt is not None:
            self.attempt, self.attempt_peak, self.attempt_stalled = record.attempt, record.attempt_peak, record.attempt_stalled
        self.overdue_periods = record.overdue_periods
        # A boost still younger than its bound resumes; an older one is dropped.
        started, now = record.cycle_started, dt_util.now()
        if started is not None and 0 <= utc_elapsed_seconds(now, started) < DHW_LEGIONELLA_BOOST_MAX_HOURS * 3600.0:
            self._open(started, now, record.programme_on, record.programme_off, shown=True)
            self._note_peak(record.cycle_peak, now)

    def _snapshot(self) -> CycleRecord:
        """This guard's state as the values to store."""
        return CycleRecord(
            last_cycle=self.last_cycle, counted_from=self.counted_from,
            # A cycle that is not held ends with the plan, so with a stop too.
            cycle_started=self.boost_started if self.cycle is not None and self.cycle.shown else None, cycle_peak=self.boost_peak,
            overdue_periods=self.overdue_periods,
            switch=self.disinfect.dump(), latched=self.switch_latched,
            attempt=self.attempt, attempt_peak=self.attempt_peak, attempt_stalled=self.attempt_stalled,
            programme_on=self.cycle is not None and self.cycle.programme_was_on,
            programme_off=self.cycle is not None and self.cycle.programme_went_off,
        )

    async def async_save(self) -> None:
        """Persist the cycle record, the running boost's included."""
        if self.anchor is None:
            return
        payload = stored_form(self._snapshot())
        self._unsaved = False
        self._switch_saved = (self.disinfect.dump(), self.switch_latched)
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
            seen, self._seen = self._seen, now
            self.hold_minutes, self.hold_last = held_after(
                self.hold_minutes, self.hold_last, seen, dhw_temp, target, now)
            if self.hold_last is None or self.hold_minutes < DHW_LEGIONELLA_HOLD_MINUTES:
                # Not stored: a stop starts the hold over, not the cycle.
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
        self.clear_attempt_notices()
        self.check_overdue()
        _LOGGER.info("DHW anti-legionella cycle observed at %.1f°C, timer reset", dhw_temp)
        await self.async_save()

    async def async_track_cycle(
        self, dhw_temp: float | None
    ) -> None:
        """Follow the disinfection boost the PLAN commanded, to its end.

        A boost opens on a commanded step. When the plan shows the tank reaching
        and holding the temperature with a readable probe, the boost holds. It
        ends when the observer credits it, an interrupt or stall stops it, or
        ``DHW_LEGIONELLA_BOOST_MAX_HOURS`` passes, even if the plan moves on.
        Any other boost closes as an attempt when the plan moves on.
        """
        params = self._params()
        if not params.legionella_cycle_active:
            await _close_disabled(self)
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
            if not self._may_open(commanded, now):
                # Idle: an owned switch that still reads on is turned off here,
                # which is also what retries an OFF the close failed to land.
                await self._drive_switch(False)
                return
            self._open(now, now)
            opened = True
        self._note_peak(dhw_temp, now)
        cycle, started = cast(RunningCycle, self.cycle), self.boost_started or now
        why = self._interrupted(started)
        expired = utc_elapsed_seconds(now, started) >= DHW_LEGIONELLA_BOOST_MAX_HOURS * 3600.0
        credited = self._credited(started)
        if commanded and self._action().get("cycle_shown") and not cycle.shown:
            cycle.shown = opened = True
        over = expired or cycle.given_up(now)
        if not (credited or over or why) and (commanded or (cycle.shown and self._has_probe() and params.dhw_enabled)):
            await self._drive_switch(True)
            if opened:
                await self.async_save()
            return
        self.switch_latched = self.switch_latched or over or (credited and commanded)
        # Judged BEFORE the switch goes off, which resets what it read.
        verdict = None if credited else self._judged(cycle, why, expired, now)
        await self._drive_switch(False)
        self.cycle = None
        if verdict is not None:
            self._carry_out(verdict, now, started)
        await self.async_save()

    def _judged(self, cycle: RunningCycle, why: str | None, expired: bool, now: datetime) -> Verdict:
        """What a cycle ending uncredited amounts to: the observer's credit is the only evidence of success, the same test
        on both sides of the free-disinfection flag."""
        if expired:
            # A cycle the tank cannot finish never ends by itself.
            _LOGGER.warning(
                "DHW anti-legionella boost has run for %.0f h without "
                "completing; recording what it achieved",
                DHW_LEGIONELLA_BOOST_MAX_HOURS,
            )
        params, cause, pending = self._params(), cycle.cause(why, expired or cycle.given_up(now), now), self._pending_attempt()
        return judge(
            peak=cycle.peak, target=float(params.dhw_legionella_temp), why=why, cause=cause,
            # A controlled switch whose ON does not hold at the close (refused, reverted,
            # or the mode made no hot water) is no hardware shortfall.
            unhonoured=self.disinfect.controlling and self.disinfect.memo is not True and cause != "programme_off",
            probe=self._has_probe(),
            pending=pending is not None and utc_elapsed_seconds(now, pending) < self._retry_hours() * 3600.0,
            attempt_peak=self.attempt_peak, margin_k=credit_margin_k(self._config),
            limits_c=_cycle_limits_c(params, self.disinfect),
        )

    def _may_open(self, commanded: bool, now: datetime) -> bool:
        """Whether the plan's command opens a boost: not latched, refused, interrupted or stale."""
        return (commanded and not self.switch_latched and self._refused_since is None
                and not predates(self._action().get("plan_start"), self.last_cycle) and self._interrupted(now) is None)

    def _open(self, started: datetime, now: datetime, programme_on: bool = False,
              programme_off: bool = False, shown: bool = False) -> None:
        """Begin following a boost that started at ``started``."""
        self.cycle = RunningCycle(
            started, now, programme_on or self.disinfect.observed is True, programme_off, shown=shown)

    def _note_peak(self, tank_c: float | None, now: datetime) -> None:
        """Feed a reading to the followed cycle."""
        if self.cycle is not None:
            self.cycle.note_peak(tank_c, now, self.sensor_step.step_c)

    def _carry_out(self, verdict: Verdict, now: datetime, started: datetime) -> None:
        """Record and say what an uncredited close amounts to."""
        target = float(self._params().dhw_legionella_temp)
        if verdict.refused:
            self._refused_since = started
        if verdict.stamp:
            self.attempt, self.attempt_stalled = now, verdict.stalled
        if verdict.set_peak:
            self.attempt_peak = verdict.peak
        if verdict.drop_hold:
            self.hold_minutes = 0.0
        if verdict.log:
            _LOGGER.warning(*verdict.log)
        if verdict.notice == "unverified":
            legionella_notices.unverified(self.hass, self.entry_id, target)
        elif verdict.notice and verdict.peak is not None:
            self.raise_unreachable_issue(float(verdict.peak), target, verdict.notice, started)

    def _cycle_ahead(self) -> bool:
        """Whether a cycle is still to come: disinfection runs, and the optimizer, whose action is empty at Off, plans."""
        return self._params().legionella_cycle_active and bool(self._action())

    async def _drive_switch(self, on: bool) -> bool:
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
            clear_issue(self.hass, LOST_SWITCH + entity_id, self.entry_id)
        reported = list(switch.lost)
        # The pump's own programme that ran and ended itself is not restarted.
        ended = self.cycle is not None and self.cycle.programme_went_off
        if on and not self.switch_latched and switch.controlling:
            if not ended:
                await switch.turn_on(dhw_blocked=self._dhw_blocked())
            await switch.release(now, keep=switch.entity_id)
        else:
            switch.end_boost()
            await switch.release(now)
        for entity_id in (e for e in switch.lost if e not in reported):
            create_issue(
                self.hass,
                DOMAIN,
                LOST_SWITCH + entity_id,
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
        changed = (switch.dump(), self.switch_latched) != self._switch_saved
        if changed:
            await self.async_save()
        if not ended:
            self.reverted_notice = legionella_notices.reverted(
                self.hass, self.entry_id, switch, self.reverted_notice, self._cycle_ahead)
        self.write_failed_notice = legionella_notices.write_failed(
            self.hass, self.entry_id, switch, self.write_failed_notice, self._cycle_ahead)
        return changed

    async def async_release_switch(self) -> None:
        """On unload: turn off every switch this integration owns, unread.

        No further cycle will reconcile them, and a switch left on keeps the
        tank heating for as long as the integration stays unloaded. A record
        is dropped once its OFF has landed, so a program the user starts by
        hand while the integration is unloaded is not switched off at the
        next setup; a record whose OFF failed is kept for that setup.
        """
        if self.cycle is not None and self.disinfect.entity_id in self.disinfect.owned:
            # This OFF is ours, so the next setup must not read it as the pump's.
            self.cycle.programme_was_on = False
        await self.disinfect.release_blind()

    async def async_observe(self, dhw_temp: float | None, reader: Any) -> float | None:
        """One cycle: the observer on a reading, kept for the step tail's follower; ``hours_since``."""
        # A stamp ahead of the clock (set back since) reads as now, as the store's load bounds it.
        now = dt_util.now()
        last, attempt = not_ahead(self.last_cycle, now), not_ahead(self.attempt, now)
        if (last, attempt) != (self.last_cycle, self.attempt):
            self.last_cycle, self.attempt = last, attempt
            await self.async_save()
        if dhw_temp is not None:
            await self.async_track(dhw_temp)
        self.disinfect.observe(reader)
        if self.cycle is not None:
            seen = self.cycle.programme_was_on, self.cycle.programme_went_off
            self.cycle.note_programme(self.disinfect.observed)
            self._unsaved = self._unsaved or (self.cycle.programme_was_on, self.cycle.programme_went_off) != seen
        if dhw_temp is not None:
            self.sensor_step.observe(dhw_temp)
        self.off_step.check(self._params(), self._config)
        self.follower.observe(dhw_temp)
        self.check_ceiling()
        self.check_overdue()
        if self._unsaved:
            await self.async_save()
        self._publish(dhw_cycle_headroom_c=self.headroom_c)
        return self.hours_since()

    async def async_sample(self) -> None:
        """One tank reading between solves."""
        tank = self._read_tank()
        if tank is None:
            return
        await self.async_track(tank)
        self.follower.tank_c = tank
        self.sensor_step.observe(tank)
        self._note_peak(tank, dt_util.now())

    @property
    def holding(self) -> bool:
        """Whether a started boost waits, with a probe, for the observer's credit."""
        started = self.boost_started
        if not self.boost_active or self.switch_latched or started is None or not self._has_probe():
            return False
        params = self._params()
        return (
            cast(RunningCycle, self.cycle).shown
            and not self._credited(started)
            and utc_elapsed_seconds(dt_util.now(), started) < DHW_LEGIONELLA_BOOST_MAX_HOURS * 3600.0
            and params.legionella_cycle_active
            and self._interrupted(started) is None
            and not cast(RunningCycle, self.cycle).given_up(dt_util.now())
        )

    @property
    def cycle_duty(self) -> str | None:
        """The duty a held cycle asks of the pump: hot water, until it is credited, ended or stalled."""
        return "dhw" if self.holding else None

    @property
    def refused(self) -> bool:
        """A person ended the cycle and that interrupt still stands."""
        since = self._refused_since
        return since is not None and self._interrupted(since) is not None

    @property
    def headroom_c(self) -> float:
        """How far above the disinfection temperature a cycle is aimed, K."""
        free = EntryConfig.from_mapping(self._config).dhw_free_disinfection_enabled
        step_c = self.sensor_step.step_c
        # A cut no larger than the credit's own margin loses no reading.
        return step_c if free and step_c > CREDIT_HOLD_MARGIN_K else 0.0

    @property
    def anchor(self) -> datetime | None:
        """Where the countdown to the next cycle runs from."""
        return self.last_cycle or self.counted_from

    def deadline(self) -> datetime | None:
        """When the next cycle is required by, None before the countdown starts."""
        anchor = self.anchor
        if anchor is None:
            return None
        return anchor + timedelta(days=float(self._params().dhw_legionella_interval_days))

    def arbiter_view(self) -> dict[str, Any]:
        """The guard's part of ``pump_arbiter.ArbiterInputs``."""
        duty = self.cycle_duty
        return {
            "disinfecting": self.disinfect.memo is True or duty is not None,
            "cycle_duty": duty,
            "cycle_refused": self.refused,
        }

    def _credited(self, started: datetime | None) -> bool:
        """Whether the observer credited a cycle since ``started``."""
        return self.last_cycle is not None and started is not None and utc_elapsed_seconds(self.last_cycle, started) >= 0

    def _has_probe(self) -> bool:
        """Whether a tank sensor is configured to verify a cycle at all."""
        return bool(EntryConfig.from_mapping(self._config).dhw_temp_entity)

    def check_ceiling(self) -> None:
        """Say so when disinfection takes the tank above the charge limit."""
        self.ceiling_notice = legionella_notices.ceiling(
            self.hass, self.entry_id, self._params(), self.ceiling_notice)

    def raise_unreachable_issue(
        self, peak: float, target: float, cause: str = "stopped", started: datetime | None = None
    ) -> None:
        """Say the cycle is not reaching temperature, unless ``off_step`` speaks for it."""
        outlet_c, store_c = _cycle_limits_c(self._params(), self.disinfect)
        legionella_notices.mark_unreachable(
            self.hass, self.entry_id, self.off_step.signature is None,
            peak, target, cause, self.disinfect.entity_id, started,
            max_outlet_c=outlet_c, store_max_c=store_c)

    def clear_attempt_notices(self) -> None:
        """Take down what a cycle that fell short said: one is observed at temperature, or none runs any more."""
        for issue_id in ("dhw_legionella_unreachable", "dhw_legionella_unverified"):
            clear_issue(self.hass, issue_id, self.entry_id)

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
        spaces the next by the whole interval, as a completion would; so does
        one whose tank stopped climbing, which another day would not mend.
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
        # A stamp ahead of the clock has an unknowable age, never 0.
        return None if since is None or since < 0.0 else since

    def _pending_attempt(self) -> datetime | None:
        """The attempt newer than the last completion, which the retry serves."""
        attempt, last = self.attempt, self.anchor
        if attempt is None or (last is not None and utc_elapsed_seconds(attempt, last) <= 0):
            return None
        return attempt

    def _retry_hours(self) -> float:
        """How long after an attempt the cycle is due again (``hours_since``)."""
        interval_h = max(0.0, float(self._params().dhw_legionella_interval_days) * 24.0)
        soon = self._has_probe() and not self.attempt_stalled
        return min(interval_h, DHW_LEGIONELLA_RETRY_HOURS) if soon else interval_h

    def view(self) -> LegionellaView:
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
            watched=params.legionella_cycle_active and self._has_probe(),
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
            key, days is not None,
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
            and params.legionella_cycle_active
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
