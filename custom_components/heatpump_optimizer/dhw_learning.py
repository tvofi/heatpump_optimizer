"""The hot-water usage profile and draw learner.

The first subsystem carved out of ``HeatPumpOptimizerCoordinator`` (W5-G9,
2026-09-10). It owns the learned hourly draw profile, the weekday/weekend
day-type profiles (#18), the per-window draw statistics (#32) and the tank's
standby cooling rate, together with the two Home Assistant stores that persist
them. The coordinator constructs one, hands it the shared ``ThermalParameters``
it learns into, and three narrow callables for the state it must observe; the
learner never holds the coordinator.

Bodies moved verbatim from the coordinator; the only edits are the substitution
of the coordinator's private names for this class's public ones, the three
observed values that arrive through callables instead of ``self``, and the
freeze reason that is returned to the caller instead of written onto it.
"""

from __future__ import annotations

import logging
import math
from collections.abc import Awaitable, Callable, Collection, Mapping
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from typing import Any

import numpy as np

from homeassistant.core import HomeAssistant
from .store import QuarantiningStore, load_mapping, save_held
from homeassistant.util import dt as dt_util

from .accuracy import utc_elapsed_seconds
from .const import (
    CONF_DHW_COOLING_RATE,
    CONF_DHW_TEMP_ENTITY,
    DHW_COOLING_RATE_MAX,
    DHW_COOLING_RATE_MIN,
    DHW_COOLING_REFERENCE_DELTA,
    DHW_DAYTYPE_BLEND_K,
    DOMAIN,
    finite_float,
)
from .fabric_learning import sensor_changed
from .dhw_schedule import hour_in_windows, overlap_fraction, windows_in_force
from .dhw_draws import DrawStats, labels_for, window_label as draw_window_label
from .heat_energy import SPAN_CLOSE_ALLOWANCE_H, HeatStep
from .inputs import plausible_c
from .payload import DhwAdvisor, DhwCandidate
from .thermal_model import ThermalModel, ThermalParameters, power_for_heat_kw
from .learning_freeze import Evidence, Sample

_LOGGER = logging.getLogger(__name__)

DHW_PROFILE_STORE_VERSION = 1
DHW_DRAWS_STORE_VERSION = 1
DHW_PROFILE_EWMA_ALPHA = 0.12
DHW_PROFILE_MIN_INTENSITY = 0.2
DHW_PROFILE_MAX_INTENSITY = 3.5

# Learning rates for the tank cooling model. Every observation is an upper
# bound on the true standby loss — an unnoticed draw can only make the tank
# look leakier than it is, never tighter. So the estimate follows the lower
# envelope of what is observed: it drops quickly towards a quieter reading and
# only creeps upward, which keeps a single shower from convincing the model
# that the tank is badly insulated.
DHW_COOLING_ALPHA_DOWN = 0.25
DHW_COOLING_ALPHA_UP = 0.02
# Sample intervals outside this range are useless: too short and sensor
# quantisation dominates, too long and the tank was almost certainly used.
DHW_COOLING_MIN_SAMPLE_HOURS = 0.25
DHW_COOLING_MAX_SAMPLE_HOURS = 6.0
# The tank has to be meaningfully warmer than its surroundings for the decay
# to carry any information about the loss coefficient.
DHW_COOLING_MIN_DELTA = 5.0
# A charge start drops the tank reading 3-5 K within 4-10 min (lukewarm
# heating-circuit water reaches the sensor zone as the valve swings to hot
# water; observed live on a 600 l combi tank, 2026-11), and after a very
# short charge that dip lands just after the plan slot ends. Intervals ending
# within twice this long after the charge's end are still treated as heated, so
# the tank has time to mix; an unflagged charge's heat is awaited this long.
DHW_CHARGE_SETTLE_HOURS = 0.25
# The deepest charge-start dip the recovery may take back per charge: the top
# of the same observed 3-5 K, so an unheated rise after a charge (a device
# finishing its charge past the plan slot) erases at most this much draw.
DHW_CHARGE_DIP_MAX_K = 5.0


@dataclass
class ChargeSettle:
    """The open DHW charge's loading transient, in memory (a restart forgets it).

    A drop on a charge-affected interval may be the dip rather than a draw,
    and only the reading tells them apart afterwards: the dip recovers once
    the charge stops, a draw does not. So the draw statistics book such a
    drop provisionally, the usage learner defers a settle interval's drop,
    and each later unheated rise takes back what it recovered, up to
    DHW_CHARGE_DIP_MAX_K per charge. The first unheated interval past the
    settle window that does not rise closes the charge and learns what is
    left.
    """

    last_heated_time: datetime | None = None
    open: bool = False
    credit_k: float = 0.0
    #: deferred usage observations: [previous_temp, temp_drop, dt_h, hour, weekend]
    pending: list[list[Any]] = field(default_factory=list)

    def classify(self, now: datetime, heating: bool, started_heated: bool) -> tuple[bool, bool]:
        """Stamp a heated interval; (heated interval, settling unheated interval).

        An interval is heated when it starts or ends on a heated sample. Only
        one that started heated, or is settling, can hold the charge-start
        dip: the plan's flag marks the charge no earlier than its slot, so an
        interval ending at the first heated sample holds the draw before it,
        which at a 10-120 min refresh is all of that draw. The settle window
        anchors on the end of the last heated interval (the charge's observed
        end, not its last heated sample one cadence earlier).
        """
        heated_interval = started_heated or heating
        if heated_interval:
            self.last_heated_time = now
        if heated_interval or self.last_heated_time is None:
            return heated_interval, False
        elapsed_h = utc_elapsed_seconds(now, self.last_heated_time) / 3600.0
        return False, elapsed_h <= 2.0 * DHW_CHARGE_SETTLE_HOURS

    def advance(
        self, heated_interval: bool, settling: bool, obs: list[Any]
    ) -> tuple[float, list[list[Any]]]:
        """Step over one interval's usage observation ``obs`` (see ``pending``).

        Returns the dip its rise recovered, in K, and the deferred
        observations it releases to the usage learner.
        """
        if (heated_interval or settling) and not self.open:
            self.open, self.credit_k = True, DHW_CHARGE_DIP_MAX_K
        if not self.open or heated_interval:
            return 0.0, []
        if obs[1] < 0:
            taken = left = min(-obs[1], self.credit_k)
            self.credit_k -= taken
            for deferred in self.pending:
                cut = min(left, max(0.0, deferred[1]))
                deferred[1] -= cut
                left -= cut
            return taken, []
        if settling:
            self.pending.append(obs)
            return 0.0, []
        due, self.pending, self.open = self.pending, [], False
        return 0.0, due

    def quiet(self, heated_interval: bool, settling: bool) -> bool:
        """Whether an interval is past every charge's reach: unheated, not settling, no charge open."""
        return not (heated_interval or settling or self.open)


@dataclass(frozen=True)
class Held:
    """One unflagged interval: its end, its start reading, its fall and hours, and its standby fall, in K."""

    now: datetime
    previous_temp: float
    temp_drop: float
    dt_h: float
    standby_k: float


@dataclass
class UnflaggedCharge:
    """A charge the plan never flagged, told from the draw before it by its heat (#3769, D2-s3-08).

    A self-setting pump charges on its own, mostly because a draw cooled the
    tank. The charge's start dip then reads as that draw: the readings and the
    plan's flag are the same for both (m5_tankfall's ``draw_then_charge``
    arm). The hot-water heat the counter delivered is not.

    An unflagged interval whose fall books a draw is held. Each interval after
    it joins while hot-water heat flows, or for DHW_CHARGE_SETTLE_HOURS until
    it does. The first interval without that heat closes the episode, its
    reading clear of the dip. The held falls' draw is then the energy balance:
    the most heat hot water can have taken, less the tank's net rise and its
    standby loss. The dip, refilled without the tank having lost the heat,
    books nothing; a triggering draw books what the balance leaves, never more
    than the falls one by one.

    A fall within one counter step (``HeatStep.quantum``) is not held: the
    counter cannot decide it. No metered step, no heat within the settle
    hours, or an episode past DHW_COOLING_MAX_SAMPLE_HOURS releases what is
    held as it books without the counter. So does an interval the learner
    skips (a freeze, a sample gap, ``end``): its rise would reach the balance
    with none of its heat. In memory: a restart forgets it.
    """

    held: list[Held] = field(default_factory=list)
    #: Set with each first held fall: whether hot-water heat has flowed, and the most it can have been.
    charged: bool = False
    heat_kwh: float = 0.0

    def step(self, obs: Held, heat: HeatStep | None, cap: float) -> tuple[list[Held], bool]:
        """Read one interval: (the falls to learn now, oldest first, whether ``obs`` is among them or held).

        ``heat`` is ``None`` for an interval the episode cannot read (flagged,
        settling, frozen or unmetered), which the caller learns itself.
        ``cap`` is the tank's kWh per kelvin.
        """
        if heat is None or abs(heat.hours - obs.dt_h) > SPAN_CLOSE_ALLOWANCE_H:
            return self._release(1.0), False
        if self.held and self._joins(obs, heat):
            self.held.append(obs)
            self.heat_kwh += heat.dhw_max_kwh
            if self.charged and not heat.dhw_kwh > 0.0:
                return self._release(self._share(cap)), True
            self.charged = self.charged or heat.dhw_kwh > 0.0
            return [], True
        out = self._release(1.0)
        if heat.quantum is None or cap * (obs.temp_drop - obs.standby_k) <= heat.quantum:
            return [*out, obs], True
        self.held, self.charged, self.heat_kwh = [obs], heat.dhw_kwh > 0.0, heat.dhw_max_kwh
        return out, True

    def end(self) -> list[Held]:
        """Close the episode at an interval it cannot read: the held falls, each booked as without the counter."""
        return self._release(1.0)

    def _joins(self, obs: Held, heat: HeatStep) -> bool:
        """Whether ``obs`` joins the open episode: its charge's heat, the interval after it, or the wait for one."""
        hours = sum(h.dt_h for h in self.held) + obs.dt_h
        if hours > DHW_COOLING_MAX_SAMPLE_HOURS:
            return False
        return self.charged or heat.dhw_kwh > 0.0 or hours - self.held[0].dt_h <= DHW_CHARGE_SETTLE_HOURS

    def _share(self, cap: float) -> float:
        """The share of the held falls' beyond-standby part the episode's energy balance keeps."""
        booked_kwh = cap * sum(max(0.0, h.temp_drop - h.standby_k) for h in self.held)
        first, last = self.held[0], self.held[-1]
        rise_k = last.previous_temp - last.temp_drop - first.previous_temp
        drawn_kwh = self.heat_kwh - cap * (rise_k + sum(h.standby_k for h in self.held))
        return min(1.0, max(0.0, drawn_kwh) / booked_kwh)

    def _release(self, share: float) -> list[Held]:
        """Empty the episode: each held fall with ``share`` of its beyond-standby part."""
        out = [replace(h, temp_drop=h.temp_drop - (1.0 - share) * max(0.0, h.temp_drop - h.standby_k))
               for h in self.held]
        self.held = []
        return out


class StandbyCooling:
    """The tank's self-learned standby cooling, in °C/h at the reference
    condition (45 °C tank, 20 °C ambient), owned by ``DhwProfileLearner``.

    Seeded from the configured default until enough quiet decay has been
    observed. ``params`` reads the published ``ThermalParameters`` and
    ``publish`` proposes the rate to their one writer; ``save`` persists the
    owner's profile store, which holds ``rate``, ``samples`` and ``configured``
    (the setting the learning started from) under ``cooling_rate``,
    ``cooling_samples`` and ``cooling_configured``.
    """

    def __init__(
        self,
        params: Callable[[], ThermalParameters],
        publish: Callable[..., None],
        save: Callable[[], Awaitable[None]],
    ) -> None:
        self._params = params
        self._publish = publish
        self._save = save
        self.configured: float = float(params().dhw_cooling_rate)
        self.tank_volume: float | None = finite_float(getattr(params(), "dhw_tank_volume", None))
        self.rate: float = self.configured
        self.samples: int = 0

    def load(self, stored: dict[str, Any]) -> None:
        """Restore the rate and its sample count from the profile store."""
        rate = stored.get("cooling_rate")
        if rate is None or self.superseded(stored):
            return
        try:
            self.apply(float(rate))
            self.samples = max(0, int(stored.get("cooling_samples", 0)))
        except (TypeError, ValueError, OverflowError) as err:
            _LOGGER.debug("Could not load learned DHW cooling rate: %s", err)
            return
        _LOGGER.info(
            "Loaded learned DHW tank cooling rate %.2f °C/h (%d samples)",
            self.rate,
            self.samples,
        )

    async def async_restore(self, stored: dict[str, Any]) -> None:
        """``load``, then record the setting in force where the store holds
        another or none, so that an edit made before the next learned sample
        is still seen as one."""
        self.load(stored)
        if "cooling_rate" in stored and (
            stored.get("cooling_configured") != self.configured
            or (self.tank_volume is not None and stored.get("cooling_tank_volume") != self.tank_volume)
        ):
            await self._save()

    def superseded(self, stored: Mapping[str, Any]) -> bool:
        """Whether the setting or tank volume has been edited since ``stored``
        was written (#4926). A record from before either anchor was stored says
        nothing of that: it gives way only when nothing had been learned."""
        began = stored.get("cooling_configured")
        if began is None:
            if stored.get("cooling_samples") == 0:
                return True
        else:
            val = finite_float(began)
            if val is not None and val != self.configured:
                return True
        stored_vol = stored.get("cooling_tank_volume")
        if stored_vol is not None and self.tank_volume is not None:
            vol = finite_float(stored_vol)
            return vol is not None and vol != self.tank_volume
        return False

    def apply(self, rate: float) -> None:
        """Clamp a cooling rate to a plausible range and push it to the model."""
        self.rate = float(
            np.clip(rate, DHW_COOLING_RATE_MIN, DHW_COOLING_RATE_MAX)
        )
        self._publish(dhw_cooling_rate=self.rate)

    def reset(self, rate: float) -> None:
        """An explicit value replaces the learned one and resets the sample
        count, so the learner treats it as the new starting point. A caller
        that can run before the startup read lands awaits the profile
        learner's ``async_wait_for_read`` first (ls-r1)."""
        self.configured = rate
        self.tank_volume = finite_float(getattr(self._params(), "dhw_tank_volume", None))
        self.apply(rate)
        self.samples = 0

    def at(self, previous_temp: float) -> float:
        """The modelled standby cooling, in °C/h, of a tank at ``previous_temp``."""
        return (
            self.rate
            * max(0.0, previous_temp - self._params().tank_room_temp)
            / DHW_COOLING_REFERENCE_DELTA
        )

    async def async_learn(self, previous_temp: float, dhw_temp: float, dt_h: float) -> None:
        """Refine the tank cooling model from an interval with no heating.

        Standby decay follows ``C·dT/dt = -UA·(T - T_ambient)``, so a pair of
        temperatures bracketing an idle interval pins down the time constant:

            UA/C = -ln((T_end - T_amb) / (T_start - T_amb)) / Δt

        Scaled to the reference condition that gives a cooling rate in °C/h
        directly comparable to the configured default. ``T_amb`` is ``tank_room_temp``;
        a conductance at the reference *difference*, the rate survives a room change.

        Any hot water drawn during the interval inflates the estimate, which is
        why the result is folded in as a lower envelope rather than a plain
        average — see the alpha constants.
        """
        if dt_h < DHW_COOLING_MIN_SAMPLE_HOURS:
            return
        # A rise means the tank was heated or refilled from a hotter source;
        # either way it says nothing about standby loss.
        if dhw_temp > previous_temp:
            return

        room = self._params().tank_room_temp
        start_delta = previous_temp - room
        end_delta = dhw_temp - room
        if start_delta < DHW_COOLING_MIN_DELTA or end_delta < DHW_COOLING_MIN_DELTA:
            return

        time_constant = -np.log(end_delta / start_delta) / dt_h  # 1/h
        observed = float(time_constant * DHW_COOLING_REFERENCE_DELTA)
        if not np.isfinite(observed):
            return
        if observed < DHW_COOLING_RATE_MIN or observed > DHW_COOLING_RATE_MAX:
            return

        alpha = (
            DHW_COOLING_ALPHA_DOWN
            if observed < self.rate
            else DHW_COOLING_ALPHA_UP
        )
        self.apply(
            (1.0 - alpha) * self.rate + alpha * observed
        )
        self.samples += 1

        _LOGGER.debug(
            "Learned DHW cooling: %.2f°C→%.2f°C over %.2fh gives %.2f °C/h, "
            "model now %.2f °C/h (%d samples)",
            previous_temp,
            dhw_temp,
            dt_h,
            observed,
            self.rate,
            self.samples,
        )
        await self._save()


def _other_tank(stored: Mapping[str, Any], tank_entity: str) -> bool:
    """Whether ``stored`` was fitted on another tank sensor (``sensor_changed``)."""
    other = sensor_changed(stored.get("tank_entity"), tank_entity)
    if other:
        _LOGGER.warning("Learned hot-water record not used: the tank sensor changed")
    return other


class DhwProfileLearner:
    """Usage profile, day-type profiles, draw statistics and, through
    ``standby`` (``StandbyCooling``), the cooling rate.

    ``params`` reads the coordinator's published ``ThermalParameters`` and
    ``publish`` proposes the pattern and the cooling rate to their one
    writer, so the solver reads what was learned without a second copy and
    no snapshot is ever edited in place (D7-s1-82). ``frozen`` answers why learning should be skipped this
    interval, ``heating_active`` whether the plan is heating the tank now, and
    ``external_heat_active`` whether a wood burn is driving the tank — the
    three coordinator facts the learner observes and never owns. ``holidays``
    names the holiday dates around an instant, for the window in force.
    """

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        params: Callable[[], ThermalParameters],
        *,
        publish: Callable[..., None],
        frozen: Callable[..., str | None],
        heating_active: Callable[[], bool],
        external_heat_active: Callable[[], bool],
        holidays: Callable[[datetime], Collection[date]] = lambda _now: (),
        tank_entity: str | None = None,
    ) -> None:
        #: The tank sensor both stores are fitted on, saved with each: a
        #: record of another one is not read (D2-s3-04).
        self._tank_entity = tank_entity or ""
        self._params = params
        self._holidays = holidays
        self._publish = publish
        self._frozen = frozen
        self._heating_active = heating_active
        self._external_heat_active = external_heat_active
        self.last_temp_sample: float | None = None
        self.last_sample_time: datetime | None = None
        # Seeded through the loader's projection: the shipped pattern has hours below
        # the intensity floor, which the first restart reshaped (#1747's carry).
        self.hourly_profile: list[float] = self.normalize_profile(
            params().dhw_hourly_draw_pattern
        )
        self.standby = StandbyCooling(params, publish, self.async_save_profile)
        self.heating_since_sample: bool = False
        self.charge_settle = ChargeSettle()
        self.unflagged = UnflaggedCharge()
        self.profile_store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass,
            DHW_PROFILE_STORE_VERSION,
            f"{DOMAIN}_{entry_id}_dhw_profile",
        )

        # #18: day-type profiles learned BESIDE the pooled one, blended
        # toward pooled by their own evidence. A store that has only ever
        # seen the pooled profile loads with zero day-type samples, which
        # blends to exactly the pooled answer.
        self.profile_weekday: list[float] = self.hourly_profile.copy()
        self.profile_weekend: list[float] = self.hourly_profile.copy()
        #: Distinct DAYS with draw evidence per day type — the blend's
        #: trust must measure days lived, not sensor ticks survived.
        self.daytype_samples: list[int] = [0, 0]  # [weekday, weekend]
        self.daytype_last_day: list[str] = ["", ""]
        # #32/#20: per-window draw-occurrence statistics, own store.
        self.draw_stats = DrawStats()
        self.draws_store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass,
            DHW_DRAWS_STORE_VERSION,
            f"{DOMAIN}_{entry_id}_dhw_draws",
        )

    def normalize_profile(self, profile: list[float]) -> list[float]:
        """Project an hourly profile onto the admitted shapes: every hour in
        [DHW_PROFILE_MIN_INTENSITY, DHW_PROFILE_MAX_INTENSITY], mean 1.0.

        A projection, so normalising its own output returns it unchanged:
        the loader keeps exactly what the writer stored, and a restart never
        reshapes a profile (#1747's carry). One clip-and-divide pass is not
        one -- the clip after the division moves the mean again -- so where
        that pass misses mean 1, the scale is solved for instead.
        """
        try:
            # R5-D1-05 (#1296): ``np.clip`` clamps +-inf and propagates NaN, so a
            # non-finite hour from a corrupt store quarantines the whole profile to
            # the default, like a length mismatch.
            usable = len(profile) == 24 and all(math.isfinite(v) for v in profile)
        except (TypeError, ValueError, OverflowError):
            usable = False
        lo, hi = DHW_PROFILE_MIN_INTENSITY, DHW_PROFILE_MAX_INTENSITY
        raw = np.clip(np.asarray(profile if usable else self._params().dhw_hourly_draw_pattern, dtype=float), lo, hi)
        avg = float(np.mean(raw))
        out = raw if abs(avg - 1.0) <= 1e-12 else np.clip(raw / avg, lo, hi)
        if abs(float(np.mean(out)) - 1.0) > 1e-12:
            # The mean is monotone in the scale, 0.2 at the low end and 3.5
            # at the high one, so bisection pins the scale giving mean 1.
            low, high = lo / float(raw.max()), hi / float(raw.min())
            for _ in range(100):
                mid = 0.5 * (low + high)
                low, high = (mid, high) if np.mean(np.clip(raw * mid, lo, hi)) < 1.0 else (low, mid)
            out = np.clip(raw * high, lo, hi)
        return [float(v) for v in out]

    async def async_load_profile(self) -> None:
        """Load the persisted DHW usage profile and tank cooling rate."""
        try:
            stored = dict(await self.profile_store.async_load() or {})
        except Exception as err:
            _LOGGER.debug("Could not load learned DHW profile: %s", err)
            return
        if _other_tank(stored, self._tank_entity):
            return

        profile = stored.get("hourly_profile")
        if isinstance(profile, list) and len(profile) == 24:
            self.hourly_profile = self.normalize_profile(profile)
            self._publish(dhw_hourly_draw_pattern=self.hourly_profile.copy())
            _LOGGER.info("Loaded learned DHW usage profile from storage")

        self._restore_daytypes(stored, reset_missing=True)
        await self.standby.async_restore(stored)

    async def async_wait_for_read(self) -> None:
        """Return once the profile store's startup read, if in flight, has landed.

        ls-r1: a command written before that read lands is overwritten by it.
        """
        await self.profile_store.async_wait_for_read()



    def draws_payload(self) -> dict[str, Any]:
        """The draw store's save shape, for the store and the weekly snapshot."""
        return {**self.draw_stats.as_dict(), "tank_entity": self._tank_entity}

    def payload(self) -> dict[str, Any]:
        """The DHW profile store's exact save shape.

        One producer for both the store and the weekly snapshot (#42),
        same contract as ``ThermalLearning.payload``: a second
        hand-built copy is how formats drift.
        """
        return {
            "hourly_profile": self.hourly_profile,
            "cooling_rate": self.standby.rate, "cooling_samples": self.standby.samples,
            "cooling_configured": self.standby.configured,
            **({"cooling_tank_volume": self.standby.tank_volume} if self.standby.tank_volume is not None else {}),
            # #18: additive — old loaders ignore these keys.
            "profile_weekday": self.profile_weekday,
            "profile_weekend": self.profile_weekend,
            "profile_weekday_samples": self.daytype_samples[0],
            "profile_weekend_samples": self.daytype_samples[1],
            "tank_entity": self._tank_entity,
        }

    def apply_payload(self, profile: dict[str, Any]) -> None:
        """Restore the profile half of a learner snapshot (#42 rollback)."""
        if _other_tank(profile, self._tank_entity):
            return
        hourly = profile.get("hourly_profile")
        if isinstance(hourly, list) and len(hourly) == 24:
            self.hourly_profile = self.normalize_profile(hourly)
            self._publish(dhw_hourly_draw_pattern=self.hourly_profile.copy())
        # The day-type profiles restore alongside the pooled one, or a
        # rollback would blend a rolled-back pool with un-rolled-back
        # day shapes — half of one week, half of another.
        self._restore_daytypes(profile, reset_missing=False)
        rate = profile.get("cooling_rate")
        if rate is not None and not self.standby.superseded(profile):
            try:
                self.standby.apply(float(rate))
            except (TypeError, ValueError):
                pass

    def _restore_daytypes(self, source: dict[str, Any], *, reset_missing: bool) -> None:
        """Restore the #18 day-type profiles and their day counts.

        The keys are additive: a store written before T3 has neither, and the
        loader (``reset_missing``) leaves both at the pooled profile with zero
        samples, so the blend answers exactly the pooled pattern.
        """
        for idx, key in enumerate(("profile_weekday", "profile_weekend")):
            arr = source.get(key)
            if isinstance(arr, list) and len(arr) == 24:
                setattr(self, key, self.normalize_profile(arr))
            elif reset_missing:
                setattr(self, key, self.hourly_profile.copy())
            else:
                continue
            try:
                self.daytype_samples[idx] = max(0, int(source.get(f"{key}_samples", 0)))
            except (TypeError, ValueError, OverflowError):
                self.daytype_samples[idx] = 0

    def apply_draws(self, draws: dict[str, Any]) -> None:
        """Restore the draw statistics, from the store or a learner snapshot."""
        if not _other_tank(draws, self._tank_entity):
            self.draw_stats = DrawStats.from_dict(draws)

    async def async_save_profile(self) -> None:
        """Persist learned DHW profile to Home Assistant storage."""
        async def save() -> None:
            await self.profile_store.async_save(
                {
                    **self.payload(),
                    "updated_at": dt_util.now().isoformat(),
                }
            )
        await save_held(self.profile_store, "DHW profile", save)

    async def async_load_draws(self) -> None:
        """Load the per-window draw statistics (#32)."""
        stored = await load_mapping(self.draws_store, "DHW draw statistics")
        if stored is not None:
            self.apply_draws(stored)

    async def async_save_draws(self) -> None:
        async def save() -> None:
            await self.draws_store.async_save(self.draws_payload())
        await save_held(self.draws_store, "DHW draw statistics", save)

    def pattern_for(self, weekend: bool) -> list[float]:
        """The #18 blended pattern for one day type, volume-preserving.

        ``w = n/(n+K)`` leans on the pooled profile until the day type has
        real evidence of its own; the result is re-normalised so each day
        type still budgets the same daily volume — the profile decides
        *when*, never *how much*.
        """
        idx = 1 if weekend else 0
        daytype = (
            self.profile_weekend if weekend else self.profile_weekday
        )
        n = float(self.daytype_samples[idx])
        w = n / (n + DHW_DAYTYPE_BLEND_K) if n > 0 else 0.0
        if w <= 0.0:
            return self.hourly_profile.copy()
        blended = [
            (1.0 - w) * pooled + w * day
            for pooled, day in zip(self.hourly_profile, daytype)
        ]
        return self.normalize_profile(blended)

    async def async_learn_dynamics(self, dhw_temp: float, heat: HeatStep | None = None) -> str | None:
        """Learn the tank's usage profile and its standby cooling rate.

        Both models are fed by the same observation — how far the tank
        temperature moved since the previous sample — so they are derived
        together from a single consistent measurement. ``heat`` is the
        interval's metered hot-water heat (``UnflaggedCharge``). Returns the
        freeze reason when learning was skipped for one, so the caller can
        record it; ``None`` otherwise.
        """
        now = dt_util.now()
        heating = bool(self._heating_active())

        # The tank entity's plausibility window (round-9 D1-s1-03): a sensor
        # fault (-127 C, a 1e6 spike) booked as a draw inflated the published
        # p90 by orders of magnitude. Refused here too, as the interval's
        # temp_drop and the next one's baseline are derived from it.
        if not plausible_c(CONF_DHW_TEMP_ENTITY, dhw_temp):
            return "dhw_sample_implausible"

        previous_temp = self.last_temp_sample
        previous_time = self.last_sample_time
        started_heated = self.heating_since_sample
        heated_interval, settling = self.charge_settle.classify(now, heating, started_heated)

        self.last_temp_sample = dhw_temp
        self.last_sample_time = now
        self.heating_since_sample = heating

        frozen = self._frozen(CONF_DHW_TEMP_ENTITY, sample=Sample.PLANT, since=previous_time)
        if frozen:
            await self._learn_released(self.unflagged.end())
            return frozen
        # The usage hours and the draws are the occupied house's: an away
        # period holds them, never the tank's standby loss (D7-s2-01).
        occupied = self._frozen(CONF_DHW_TEMP_ENTITY, sample=Sample.TANK_DRAW, since=previous_time)

        if previous_temp is None or previous_time is None:
            return occupied

        dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
        if dt_h <= 0.02 or dt_h > DHW_COOLING_MAX_SAMPLE_HOURS:
            await self._learn_released(self.unflagged.end())
            return occupied

        temp_drop = previous_temp - dhw_temp
        weekend = now.weekday() >= 5
        recovered_k, due = self.charge_settle.advance(heated_interval, settling, [previous_temp, temp_drop, dt_h, now.hour, weekend])
        if not heated_interval:
            await self.standby.async_learn(previous_temp, dhw_temp, dt_h)
        obs = Held(now, previous_temp, temp_drop, dt_h, self.standby.at(previous_temp) * dt_h)
        readable = not occupied and self.charge_settle.quiet(heated_interval, settling)
        falls, took = self.unflagged.step(obs, heat if readable else None, self._params().dhw_store.capacity_kwh_per_c)
        if occupied:
            await self._learn_released(falls)
            return occupied
        for prev, drop, dt_p, hour, wkend in due:
            await self.async_learn_usage(prev, drop, dt_p, hour, False, weekend=wkend)
        for fall in falls:
            await self._learn_fall(fall, since=previous_time)
        if not took:
            await self._learn_fall(obs, heated_interval, settling, charge=started_heated or settling,
                                   recovered_k=recovered_k, since=previous_time)
        return None

    async def _learn_released(self, falls: list[Held]) -> None:
        """Teach the falls an episode released at a skipped interval, each ``cleared``: it passed the draw freeze when held."""
        for fall in falls:
            await self._learn_fall(fall, cleared=True)

    async def _learn_fall(self, fall: Held, heated: bool = False, settling: bool = False, *,
                          charge: bool = False, recovered_k: float = 0.0, cleared: bool = False, since: datetime | None = None) -> None:
        """Teach one interval's fall to the usage hours, unless settling, and to the draw statistics.
        ``since``: when the sample that lets it out opened, for the draw freeze."""
        if not settling:
            await self.async_learn_usage(fall.previous_temp, fall.temp_drop, fall.dt_h, fall.now.hour, heated,
                                         weekend=fall.now.weekday() >= 5)
        # D2-s3-08: an interval starting or ending on a heated sample holds
        # the charge-start dip, which the reading climbs out of while still
        # heated, so no unheated rise ever takes it back: it is no draw sample.
        if cleared or self._frozen(CONF_DHW_TEMP_ENTITY, sample=Sample.TANK_DRAW, evidence=Evidence(charge_open=heated), since=since) is None:
            await self.async_fold_draw_stats(fall.now, fall.previous_temp, fall.temp_drop, fall.dt_h,
                                             charge=charge, recovered_k=recovered_k)

    async def async_fold_draw_stats(
        self, now: datetime, previous_temp: float, temp_drop: float, dt_h: float,
        *, charge: bool = False, recovered_k: float = 0.0,
    ) -> None:
        """Fold one interval's beyond-standby draw energy into #32's stats.

        External heat is the one contamination the freeze guard upstream
        does not cover: a wood burn drives the tank temperature and every
        drop-based attribution with it, so those intervals are skipped
        outright. A charge-affected interval (``charge``) is folded
        provisionally: a charge start makes the reading FALL (the loading
        transient), and ``recovered_k``, the dip a later unheated rise
        recovered (``ChargeSettle``), is taken back from the open occurrence.
        """
        if self._external_heat_active():
            return
        params = self._params()
        if not params.dhw_enabled:
            return
        cap = params.dhw_store.capacity_kwh_per_c
        intensity = max(0.0, temp_drop / dt_h - self.standby.at(previous_temp))
        energy_kwh = intensity * dt_h * cap  # beyond standby
        # The stats table is keyed by the flat windows, as the planner reads
        # it; whether the draw fell in a window is the day's own answer
        # (dhw_schedule.windows_in_force, D17-s3-51).
        windows = params.dhw_demand_windows
        hour = now.hour + now.minute / 60.0
        in_force = hour_in_windows(hour, windows_in_force(params, None, now, self._holidays(now)))
        label = draw_window_label(hour, windows) if in_force else ""
        self.draw_stats.prune(labels_for(windows))
        before = {k: len(v) for k, v in self.draw_stats.reservoirs.items()}
        taken_kwh = self.draw_stats.take_back(recovered_k * cap)
        self.draw_stats.fold(now, label, energy_kwh, charge=charge)
        after = {k: len(v) for k, v in self.draw_stats.reservoirs.items()}
        # Persist when an occurrence closes, and also whenever real energy
        # was folded into the OPEN occurrence — as_dict carries it, and
        # saving only at close time meant a restart mid-shower silently
        # dropped everything since the last close, dragging the p90 down.
        # Zero-energy ticks (most of the day) still cause no churn.
        if before != after or energy_kwh > 1e-4 or taken_kwh > 1e-4:
            await self.async_save_draws()

    async def async_learn_usage(
        self,
        previous_temp: float,
        temp_drop: float,
        dt_h: float,
        hour: int,
        heated: bool,
        weekend: bool = False,
    ) -> None:
        """Learn hourly DHW usage profile from observed temperature drops."""
        # Learn only while DHW is not actively heated, and only from the part
        # of the drop that standby loss cannot explain. The tank cools all the
        # time — roughly 0.4 °C/h for a 55 °C tank at the default rate — and
        # attributing that to usage taught a phantom draw into every idle
        # hour, washing the real morning/evening pattern towards flat.
        if temp_drop < 0.15 or heated:
            return

        draw_intensity = temp_drop / dt_h - self.standby.at(previous_temp)
        if draw_intensity <= 0.05:
            return

        profile = self.hourly_profile.copy()
        profile[hour] = (
            (1.0 - DHW_PROFILE_EWMA_ALPHA) * profile[hour]
            + DHW_PROFILE_EWMA_ALPHA * draw_intensity
        )
        self.hourly_profile = self.normalize_profile(profile)
        self._publish(dhw_hourly_draw_pattern=self.hourly_profile.copy())

        # #18: the same observation also teaches this day type's own
        # profile. Both are normalised independently, so each day type
        # preserves the daily volume on its own — the invariant the ready
        # targets stand on.
        idx = 1 if weekend else 0
        daytype = (
            self.profile_weekend if weekend else self.profile_weekday
        ).copy()
        daytype[hour] = (
            (1.0 - DHW_PROFILE_EWMA_ALPHA) * daytype[hour]
            + DHW_PROFILE_EWMA_ALPHA * draw_intensity
        )
        normalized = self.normalize_profile(daytype)
        if weekend:
            self.profile_weekend = normalized
        else:
            self.profile_weekday = normalized
        # Trust counts distinct days, not ticks: at a five-minute sample
        # cadence a tick counter would reach half-trust inside one
        # Saturday morning.
        day = dt_util.now().date().isoformat()
        if self.daytype_last_day[idx] != day:
            self.daytype_last_day[idx] = day
            self.daytype_samples[idx] += 1

        _LOGGER.debug(
            "Learned DHW usage hour=%d drop=%.2f°C dt=%.2fh intensity=%.2f",
            hour,
            temp_drop,
            dt_h,
            draw_intensity,
        )
        await self.async_save_profile()


def setpoint_sweep(
    model: ThermalModel, params: ThermalParameters, outdoor: float, mean_price: float, p90_of: Callable[[str], float | None],
) -> DhwAdvisor:
    """Each candidate setpoint's day cost, and the cheapest one that covers the heaviest window.

    Read-only. A candidate costs a day of standby loss at its temperature,
    through the LEARNED cooling rate, and the day's draw, from the learned
    consumption and the current inlet. Both are priced at the learned COP for
    that tank temperature and at ``mean_price``.
    ``p90_of`` gives a window's learned heavy draw by its label, if any.
    """
    # Both are properties built anew on each access, so read once for the loops.
    store = params.dhw_store
    draw_kw = params.dhw_draw_power
    c_dhw = store.capacity_kwh_per_c
    # The heaviest ready energy any window needs, learned where
    # evidence exists, profile-mean otherwise. Without the fallback a
    # fresh install has a 0 kWh "heaviest window", every candidate
    # trivially covers it, and the advisor recommends the sweep bottom
    # regardless of how the household actually lives.
    heaviest = 0.0
    pattern = params.effective_dhw_draw_pattern()
    windows = params.dhw_demand_windows
    for window, label in zip(windows, labels_for(windows)):
        p90 = p90_of(label)
        if p90 is None:
            p90 = sum(
                draw_kw
                * pattern[hour]
                * overlap_fraction(float(hour), float(hour) + 1.0, [window])
                for hour in range(24)
            )
        heaviest = max(heaviest, p90)
    # The model's own daily draw, not a re-derivation. The inline
    # `volume · cp · ΔT` this replaces omitted the greywater-recovery
    # factor the simulation applies. The advisor priced a heavier
    # draw than the model ever runs, and every candidate's absolute cost
    # sat high. `dhw_draw_power` carries the recovery and the shared
    # inlet reference. The draw is still referenced to the *configured*
    # setpoint, deliberately: the tank delivers at the tap mix whatever
    # the candidate stores at, so the term is candidate-independent and
    # cannot disturb the ranking.
    draw_day_kwh = draw_kw * 24.0
    candidates: list[DhwCandidate] = []
    best: DhwCandidate | None = None
    for setpoint in range(48, 61, 2):
        t = float(setpoint)
        standby_kwh = (
            store.ua_kw_per_c
            * max(0.5 * (t + params.dhw_min_temp) - store.ambient_c, 0.0)
            * 24.0
        )
        cop = max(float(model.marginal_cop(outdoor, "dhw", t)), 0.5)
        cost_day = mean_price * power_for_heat_kw(params, cop, standby_kwh + draw_day_kwh, hours=24.0)
        # Can a tank at this setpoint cover the heaviest window from
        # its usable band at all?
        usable_kwh = c_dhw * max(t - params.dhw_min_temp, 0.0)
        meets = usable_kwh >= heaviest
        entry: DhwCandidate = {
            "setpoint": setpoint,
            "cost_per_day": round(cost_day, 2),
            "meets_heaviest_window": meets,
        }
        candidates.append(entry)
        if meets and (best is None or cost_day < best["cost_per_day"]):
            best = entry
    # A tank too small to hold its heaviest window in the usable band
    # at ANY setpoint gets the advice a plumber would give — run it as
    # hot as allowed — flagged honestly rather than answered with
    # nothing. In-window reheat covers the remainder in practice; the
    # storage band is simply the margin.
    covers = best is not None
    if best is None and candidates:
        best = candidates[-1]
    return {
        "current_setpoint": params.dhw_setpoint,
        "recommended_setpoint": best["setpoint"] if best else None,
        "covers_heaviest_window": covers,
        "heaviest_window_kwh": round(heaviest, 2),
        "candidates": candidates,
    }


def quantile_window_targets(draw_stats: Any, labels: Any) -> dict[str, tuple[float, int]] | None:
    """Per-window learned p90 draw targets and sample counts for configured DHW windows."""
    table: dict[str, tuple[float, int]] = {}
    for label in labels:
        count = draw_stats.count(label)
        p90 = draw_stats.quantile(label, 0.9)
        if count > 0 and p90 is not None:
            table[label] = (p90, count)
    return table or None
async def async_wait_for_dhw_keys(learner: DhwProfileLearner, keys: Collection[str]) -> None:
    """Wait for startup profile read when ``keys`` touches DHW cooling or tank volume."""
    if CONF_DHW_COOLING_RATE in keys or "dhw_tank_volume" in keys:
        await learner.async_wait_for_read()


async def async_apply_dhw_param_edit(learner: DhwProfileLearner, prior_volume: float, new_volume: float, params: Mapping[str, Any]) -> None:
    """Reset standby cooling after a service edit to cooling rate or tank volume."""
    if CONF_DHW_COOLING_RATE in params:
        learner.standby.reset(float(params[CONF_DHW_COOLING_RATE]))
        await learner.async_save_profile()
    elif "dhw_tank_volume" in params and new_volume != prior_volume:
        learner.standby.reset(learner.standby.configured)
        await learner.async_save_profile()
