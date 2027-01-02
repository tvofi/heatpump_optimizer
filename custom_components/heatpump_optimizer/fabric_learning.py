"""The fabric learners' folds: interval values in, the new parameter out.

The buffer cooling rate, the hourly internal gains, the house heat-loss scale
and the re-anchor of that scale against an edited nameplate. Every function
here is a function of the values it is handed: it reads no coordinator, no
clock and no store, and it writes nothing it was given. The coordinator asks
the freeze question, keeps the baselines and the sample counters, and applies
and saves what a fold returns.
"""
from __future__ import annotations

import logging
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any, NamedTuple
from weakref import WeakKeyDictionary, WeakSet

import numpy as np

from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_COP_SCALE,
    CONF_DHW_TEMP_ENTITY,
    CONF_COP_ENTITY,
    CONF_BUFFER_ROOM_TEMP_ENTITY,
    CONF_ENERGY_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_FLOW_METER_ENTITY,
    CONF_HEAT_ENERGY_ENTITY,
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    CONF_HOUSE_FLOW_METER_ENTITY,
    CONF_HOUSE_RETURN_TEMP_ENTITY,
    CONF_HOUSE_SUPPLY_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_SOLAR_RADIATION_ENTITY,
    CONF_THERMAL_POWER_ENTITY,
    CONF_VALVE_OUTLET_TEMP_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    DHW_COOLING_REFERENCE_DELTA,
    HEAT_LOSS_LEARNERS,
    HOUSE_HEAT_LOSS_SCALE_MAX,
    HOUSE_HEAT_LOSS_SCALE_MIN,
    HOUSE_LOSS_MAX_SAMPLE_HOURS,
    HOUSE_LOSS_MIN_DELTA as HOUSE_LOSS_MIN_DELTA,
    INTERNAL_GAINS_ALPHA,
    INTERNAL_GAINS_MAX_FACTOR,
    INTERNAL_GAINS_MIN_UA_CONFIDENCE,
    LOWER_FLOOR_LOSS_RATIO_MAX,
    LOWER_FLOOR_LOSS_RATIO_MIN,
    SOLAR_APERTURE_ALPHA,
    SOLAR_APERTURE_MAX,
    SOLAR_APERTURE_MIN,
    SOLAR_APERTURE_MIN_SAMPLES,
    finite_float,
)
from .drift import utc_elapsed_seconds, utc_instant
from .thermal_model import (
    FLOW_HEAT_KEYS,
    ThermalModel,
    ThermalParameters,
    ThermalState,
    heat_loss_basis,
    is_sunlit_interval,
    learner_newton_step,
    probe_install,
)
from .zone_groups import Losses, reanchor_zone_losses, zone_anchor_pair, zone_temperatures

_LOGGER = logging.getLogger(__name__)

# The step sizes of both tanks' lower envelope (``StandbyDecay``): it drops
# quickly towards a quieter reading and only creeps upward, which keeps a
# single shower from convincing the model that the tank is badly insulated.
COOLING_ALPHA_DOWN = 0.25
COOLING_ALPHA_UP = 0.02
#: Falls of a stepped reading that make one observation (``StandbyDecay``).
COARSE_FALLS = 3
# The buffer is a much smaller vessel than the DHW tank and is charged
# frequently, so quiet intervals are shorter and rarer. The window is therefore
# tighter and the minimum useful ΔT lower.
BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.15
BUFFER_COOLING_MIN_DELTA = 4.0

# House heat loss learning.
#
# The estimator is a one-step model correction: simulate the interval that just
# elapsed with the power that was actually applied, compare the predicted
# indoor temperature to the measured one, and attribute the residual to the
# heat loss coefficient. The sensitivity of the predicted change to UA is
#
#     d(ΔT_room)/dUA = -(T_room - T_out) * Δt / C_room
#
# so a Newton step gives the correction directly. Unlike the tank, the bias
# here is two-sided (unmodelled solar and occupancy gains push it down, an open
# window or a draughty day pushes it up), so a symmetric EWMA is correct and
# the lower-envelope trick from the DHW learner deliberately does *not* apply.
HOUSE_LOSS_ALPHA = 0.02
# The re-anchor threshold gate: a nameplate edit within this fraction keeps
# the learned scale verbatim (``reanchor_zones``). It is no per-interval
# limit: one sample moves the estimate by at most
# ``HOUSE_LOSS_ALPHA * LEARNER_TRUST_REGION`` of it (``learner_newton_step``).
HOUSE_LOSS_MAX_STEP = 0.05
# Symmetric bound on how far one sample's Newton target may sit from the
# *current* estimate before it is clipped, as a fraction of that estimate.
# Centred on the current value, zero-mean noise has zero-mean effect after
# clipping; rejecting or clamping against fixed global bounds does not have
# that property, because the midpoint of a fixed range is not the current
# estimate. A fraction rather than a multiplier offset (#2252), so the bound
# in UA is the same whether the learned value sits in the settings or in
# the multiplier.
LEARNER_TRUST_REGION = 0.5
#: The same for a settled correction, per hour the sample spans. Under 0.3 it cuts an ordinary house's widest samples and moves the level it settles at.
LOSS_TRUST_PER_H = 0.3
# Residuals beyond this are a door left open, a wood stove, or a sensor glitch
# rather than a heat loss error.
HOUSE_LOSS_MAX_RESIDUAL = 1.0  # °C


#: The sine of the sun's height at sunrise and sunset: 0.833 degrees under the horizon.
SUNRISE_SINE = math.sin(math.radians(-0.833))


def sun_sine(home: tuple[float, float], now: datetime) -> float:
    """The sine of the sun's height at ``home`` (latitude, longitude); its rise and set are right to 20 minutes."""
    when, lat = utc_instant(now), math.radians(home[0])
    tilt = math.radians(-23.44) * math.cos(2.0 * math.pi * (when.timetuple().tm_yday + 10) / 365.24)
    hour = math.radians(15.0 * (when.hour + when.minute / 60.0 - 12.0) + home[1])
    return math.sin(lat) * math.sin(tilt) + math.cos(lat) * math.cos(tilt) * math.cos(hour)


def is_dark(irradiance: float | None, home: tuple[float, float] | None, now: datetime) -> bool:
    """Whether no sun warms the house now: by the measured ``irradiance``, and where there is
    none (``None``: no source, or a lost one) by the sun being down at ``home``."""
    if irradiance is not None:
        return not is_sunlit_interval(irradiance)
    return home is not None and sun_sine(home, now) < SUNRISE_SINE


def loss_residual_rejected(residual: float, what: str) -> bool:
    """Whether a fabric-loss residual is too large to be a heat-loss error.

    The one magnitude gate both loss learners fold behind; a refusal is
    logged naming the learner (``what``), so the two cannot disagree on the
    bound or on whether a refused sample is reported.
    """
    if abs(residual) <= HOUSE_LOSS_MAX_RESIDUAL:
        return False
    _LOGGER.debug(
        "Ignoring %s sample: residual %.2f°C is too large to be a heat loss error",
        what,
        residual,
    )
    return True


def house_loss_confidence(samples: int) -> float:
    """The fraction of an EWMA walk from 1.0 the learner has traversed.

    The learner moves ``scale`` toward its target by ``HOUSE_LOSS_ALPHA``
    per sample, so after ``n`` samples the distance still to travel is
    ``(1 - alpha) ** n`` and the traversed fraction is one minus that.
    This is the phi of the re-anchor law: how much of the stored scale
    is measurement rather than starting prior. It is derived from the
    learner's own constant and nothing else, and it lives at module
    level so tests import it rather than re-implement it (issue #91).
    """
    return 1.0 - (1.0 - HOUSE_LOSS_ALPHA) ** max(0, int(samples))


#: The confidence one EWMA time constant (``1 / HOUSE_LOSS_ALPHA`` samples)
#: reaches, about ``1 - 1/e``: from here on more of the scale is measurement
#: than starting prior. Derived from the learner's constant, no tuning of its own.
_HOUSE_LOSS_CONVERGED_CONFIDENCE = house_loss_confidence(round(1.0 / HOUSE_LOSS_ALPHA))


def house_loss_converged(samples: int) -> bool:
    """Whether the heat-loss scale is the house as measured (#2258).

    The one predicate the learning view's ``house_heat_loss_learned`` (the
    Health tab's "learned") and the envelope grade both read, so the two
    cannot disagree about whether the learner has converged.
    """
    return house_loss_confidence(samples) >= _HOUSE_LOSS_CONVERGED_CONFIDENCE


def internal_gains_gate_open(house_samples: int) -> bool:
    """#2223: the gains profile folds only once the heat-loss level has converged.

    The one gate ``ThermalLearning._fold_gains`` and the learner progress view read.
    """
    return house_loss_confidence(house_samples) >= INTERNAL_GAINS_MIN_UA_CONFIDENCE


def house_loss_terms(params: ThermalParameters) -> tuple[float, float]:
    """``(base_u, capacity)`` the house heat-loss scale is fitted about.

    Two-zone fits from the upper zone alone, matching the indoor sensor the
    residual is read from. The scale still multiplies both zones -- it owns
    the overall *level* -- while ``lower_floor_loss_ratio`` owns the split
    and is fitted separately from the lower zone. Splitting the jobs this
    way is what keeps the two identifiable: the ratio does not touch the
    upper zone, so this fit is unaffected by it. Zone groups fit the whole
    house at once: every group's loss at its learned ratio, over every group's mass.
    """
    if params.nzone_active:
        return params.house_heat_loss_base, sum(g.thermal_mass_kwh_per_k for g in params.zone_groups)
    if params.two_zone_enabled:
        return params.upper_floor_heat_loss, params.upper_floor_thermal_mass
    return params.heat_loss_coefficient, params.room_thermal_mass


def learned_zone_temperature(
    state: ThermalState, params: ThermalParameters, read: Sequence[bool] | None = None, *, by_loss: bool = False,
) -> float:
    """The temperature a heat-loss fold's residual is read on: upper floor, else room.

    Of zone groups, the mean of those ``read`` (all, without it) by their mass, so that heat
    booked to the wrong group cancels, or, ``by_loss``, by their configured loss, which is what drives the loss.
    """
    if params.nzone_active:
        weights = params.zone_loss_bases if by_loss else [g.thermal_mass_kwh_per_k for g in params.zone_groups]
        used = [w * ok for w, ok in zip(weights, read or (True,) * len(weights))]
        air, _slab = zone_temperatures(params, state)
        return float(np.dot(air, used) / sum(used)) if sum(used) > 0.0 else float("nan")
    if params.two_zone_enabled:
        return state.upper_floor_temperature
    return state.room_temperature


#: Models whose baseline holds a lower zone a replay carried; nothing keeps it across a setup,
#: so until one has, the carry opens at ``ThermalModel.lower_zone_at_rest`` (R11-D12-TWOZONE-LEARNER-P2).
LOWER_ZONE_CARRIED: WeakSet[Any] = WeakSet()


def opening_lower_interval(
    interval: Any, model: ThermalModel, weather: tuple[float, float],
) -> Any:
    """``interval`` opened at ``model.lower_zone_at_rest`` until a replay has carried this setup."""
    if interval is None or model in LOWER_ZONE_CARRIED:
        return interval
    rest = model.lower_zone_at_rest(
        interval.state, *weather, interval.start.hour + interval.start.minute / 60.0,
    )
    return interval._replace(state=replace(interval.state, lower_floor_temperature=rest))


def slab_prior(prior: ThermalState, interval: Any) -> ThermalState:
    """``prior`` opened at ``interval``'s lower zone when one closed (carried or rest), else untouched."""
    if interval is None:
        return prior
    return replace(prior, lower_floor_temperature=interval.state.lower_floor_temperature)


def carried_lower_zone(
    baseline: ThermalState, opening: ThermalState, end: ThermalState | None,
    model: ThermalModel | None = None,
) -> ThermalState:
    """``baseline`` with the lower zone the model carried over the interval: the replay's ``end``, else the ``opening``'s.

    For a lower zone nothing measures, whose state holds the room temperature: the value the
    next interval's replay opens at (R11-D12-TWOZONE-NO-LOWER-LEARNER).
    """
    if end is not None and model is not None:
        LOWER_ZONE_CARRIED.add(model)
    return replace(baseline, lower_floor_temperature=(end or opening).lower_floor_temperature)


def zone_capacity(params: ThermalParameters) -> float:
    """The thermal mass the #36 and #53 folds scale a residual by (same zone)."""
    return house_loss_terms(params)[1]


@dataclass
class StandbyDecay:
    """A tank's quiet decay as one cooling rate: the estimator the hot-water and buffer tanks share.

    Every contaminating effect (an unnoticed draw, a heating call) can only
    make a tank look leakier than it is, so the rate follows the lower
    envelope of what is observed: down fast, up slowly.

    A sensor that reports in steps reads flat for some intervals and falls a
    whole step in one. That interval's fall over its own hours is the decay's
    jumps without its pauses, up to ten times the rate (D2-s4-02). Once the
    reading has held still, a fall is measured from the fall before it, the
    hours between included. ``COARSE_FALLS`` of them make one observation: a
    pause is a whole number of cycles, and the envelope would settle on the
    longest. The first fall after a rise only sets the mark: how long the
    reading had already stood there is unknown. A sensor that moves every
    interval is measured interval by interval. In memory: a restart forgets it.
    """

    min_hours: float
    min_delta: float
    #: The reading has held still over a quiet interval: it reports in steps.
    coarse: bool = False
    #: The reading at the last fall this quiet run was measured to, degC, or ``None``;
    #: the hours since, and the room air summed over them, degC h.
    mark_c: float | None = None
    hours: float = 0.0
    room_ch: float = 0.0
    #: Falls measured since the last observation: their summed log ratio, hours and count.
    pooled: tuple[float, float, int] = (0.0, 0.0, 0)

    def interrupt(self) -> None:
        """An interval the decay cannot be read over: heated, frozen or missing."""
        self._mark(None)

    def _mark(self, reading_c: float | None) -> None:
        self.mark_c, self.hours, self.room_ch = reading_c, 0.0, 0.0

    def fold(
        self, rate: float, previous_c: float, now_c: float, dt_h: float,
        bounds: tuple[float, float], room_c: float,
    ) -> tuple[float, float] | None:
        """``(observed, new rate)``, in degC/h at the reference difference, or ``None``: no observation.

        ``UA/C = -ln((T_end - T_room) / (T_start - T_room)) / hours``. ``bounds``
        is the plausible ``(low, high)``; an observation outside is refused,
        not clipped.
        """
        span = self._span(previous_c, now_c, dt_h, bounds[1], room_c)
        if span is None or not bounds[0] <= (observed := span[0] / span[1] * DHW_COOLING_REFERENCE_DELTA) <= bounds[1]:
            return None
        alpha = COOLING_ALPHA_DOWN if observed < rate else COOLING_ALPHA_UP
        return observed, (1.0 - alpha) * rate + alpha * observed

    def _span(self, previous_c: float, now_c: float, dt_h: float, high: float, room_c: float) -> tuple[float, float] | None:
        """The fall one interval completes, ``(log ratio, hours)``, else ``None``."""
        if not now_c <= previous_c or now_c - room_c < self.min_delta or not dt_h > 0.0:
            self.interrupt()
            return None
        self.hours, self.room_ch = self.hours + dt_h, self.room_ch + room_c * dt_h
        if now_c == previous_c:
            self.coarse = True
            return None
        if not self.coarse:
            self._mark(now_c)
            return None if dt_h < self.min_hours else (float(-np.log((now_c - room_c) / (previous_c - room_c))), dt_h)
        return self._stepped(now_c, high)

    def _stepped(self, now_c: float, high: float) -> tuple[float, float] | None:
        """A fall of a stepped reading, from the last one and against the room air between them.

        One that comes within ``min_hours`` waits for the next: dropped alone,
        it would leave only the slow falls to teach."""
        start_c, hours = self.mark_c, self.hours
        if start_c is not None and hours < self.min_hours:
            return None
        room_c = self.room_ch / hours
        self._mark(now_c)
        if start_c is None or now_c - room_c < self.min_delta:
            return None
        ratio = float(-np.log((now_c - room_c) / (start_c - room_c)))
        if ratio / hours * DHW_COOLING_REFERENCE_DELTA > high:
            self._mark(None)  # a draw: where in a step it left the reading is unknown
            return None
        return self._pool(ratio, hours)

    def _pool(self, ratio: float, hours: float) -> tuple[float, float] | None:
        """Add a stepped reading's fall; the pool, emptied, at ``COARSE_FALLS`` of them."""
        pooled = (self.pooled[0] + ratio, self.pooled[1] + hours, self.pooled[2] + 1)
        full = pooled[2] >= COARSE_FALLS
        self.pooled = (0.0, 0.0, 0) if full else pooled
        return pooled[:2] if full else None


# How far entered apertures stand from true ones, as a share: what a slope from
# a noisy room sensor is weighed against.
SOLAR_APERTURE_SPREAD = 0.3


def fresh_solar_aperture() -> dict[str, float]:
    """``n`` samples ever, ``k`` of them in the moments: the means of the entered gain ``mx`` and
    of the surplus over it ``my``, kW, their variances ``var`` and ``vy`` and covariance ``cov``."""
    return {"n": 0.0, "k": 0.0, "mx": 0.0, "my": 0.0, "cov": 0.0, "var": 0.0, "vy": 0.0, "scale": 1.0}


def fold_aperture(m: Mapping[str, float], gain_kw: float, surplus_kw: float) -> dict[str, float]:
    """The moments ``m`` with one sunny sample more, and the scale they give (D2-s4-73).

    The moments are plain averages until they hold ``1 / SOLAR_APERTURE_ALPHA`` samples and
    decay after that: from a zero origin a constant surplus reads as a slope."""
    k = m["k"] + 1.0
    a = max(SOLAR_APERTURE_ALPHA, 1.0 / k)
    dx, dy = gain_kw - m["mx"], surplus_kw - m["my"]
    mx, my = m["mx"] + a * dx, m["my"] + a * dy
    out = {**m, "n": m["n"] + 1.0, "k": k, "mx": mx, "my": my,
           "cov": m["cov"] + a * (dx * (surplus_kw - my) - m["cov"]),
           "var": m["var"] + a * (dx * (gain_kw - mx) - m["var"]),
           "vy": m["vy"] + a * (dy * (surplus_kw - my) - m["vy"])}
    if k < SOLAR_APERTURE_MIN_SAMPLES or out["var"] <= 1e-6:
        return out
    return {**out, "scale": float(np.clip(1.0 + _aperture_slope(out), SOLAR_APERTURE_MIN, SOLAR_APERTURE_MAX))}


def _aperture_slope(m: Mapping[str, float]) -> float:
    """The surplus per kW of entered gain: the true aperture over the entered one, less 1.

    A fitted line with its own level tells a constant surplus from the sun, but a noisy room
    sensor moves it far; one through the origin is steady, but books the surplus as sun. So the
    level counts by how far it stands out of its own sampling noise, and the slope is drawn to 0
    as if apertures were entered within ``SOLAR_APERTURE_SPREAD``. Without noise it is the plain fit."""
    steady = SOLAR_APERTURE_ALPHA / (2.0 - SOLAR_APERTURE_ALPHA)
    past = m["k"] - 1.0 / SOLAR_APERTURE_ALPHA
    held = min(m["k"], 1.0 / (steady + (SOLAR_APERTURE_ALPHA - steady) * (1.0 - SOLAR_APERTURE_ALPHA) ** (2.0 * past)))
    fit = m["cov"] / m["var"]
    noise = max(m["vy"] - fit * m["cov"], 0.0) / (held - 2.0)  # of a mean of ``held`` samples, kW2
    level = max((m["my"] - fit * m["mx"]) ** 2 - noise * (1.0 + m["mx"] ** 2 / m["var"]), 0.0)
    origin = noise / (level + noise) if noise > 0.0 else 0.0
    return (m["cov"] + origin * m["mx"] * m["my"]) / (m["var"] + origin * m["mx"] ** 2 + noise / SOLAR_APERTURE_SPREAD ** 2)


def _internal_gains_ceiling(params: ThermalParameters) -> float:
    """Upper clip bound on learned internal gains from the configured baseline."""
    return INTERNAL_GAINS_MAX_FACTOR * max(float(params.internal_gains), 0.05)


def fold_internal_gains(
    profile: list[float] | None,
    params: ThermalParameters,
    previous_time: datetime | None,
    residual: float,
    dt_h: float,
) -> list[float] | None:
    """#53: the hourly gains profile after one dark interval pulls its hour toward the residual.

    Each hour starts at the configured constant and is tethered by the clip
    below and the caller's convergence gate, not by a pull back toward it
    (D2-s3-11). Returns ``profile`` itself where a gate refuses before the
    profile is seeded, and otherwise a new list: the list handed in is never
    written.
    """
    if previous_time is None or dt_h <= 1e-6:
        return profile
    capacity = zone_capacity(params)
    if capacity <= 1e-6:
        return profile
    g0 = float(params.internal_gains)
    folded = [g0] * 24 if profile is None else list(profile)
    hour = int(previous_time.hour) % 24
    y = residual * capacity / dt_h
    if not np.isfinite(y):
        return folded
    # D2-s3-11: no pull toward g0. A ridge's fixed point is
    # alpha/(alpha+ridge) of the true gain; the step's expectation is zero
    # only at a zero residual. The clip and the convergence gate tether it.
    g = folded[hour] + INTERNAL_GAINS_ALPHA * y
    folded[hour] = float(np.clip(g, 0.0, _internal_gains_ceiling(params)))
    return folded


def fold_house_heat_loss(
    scale: float, params: ThermalParameters, residual: float, delta_t: float, dt_h: float, trust: float = LEARNER_TRUST_REGION,
) -> tuple[float, float] | None:
    """``(target scale, new scale)`` of one accepted residual, or ``None``.

    The Newton step is taken about the fitted zone's terms at the current
    effective coefficient, i.e. what actually produced the prediction.
    """
    base_u, capacity = house_loss_terms(params)
    return learner_newton_step(
        scale,
        base_u, capacity, residual, delta_t, dt_h,
        trust_region=trust,
        alpha=HOUSE_LOSS_ALPHA,
    )


def loss_trust(samples: int, dt_h: float, settled: float = INTERNAL_GAINS_MIN_UA_CONFIDENCE) -> float:
    """How far from its value one sample may pull a loss correction: wide until it has travelled ``settled`` of its way.

    Then by the sample's own hours, so that an evening's open window moves it a few percent and not a fifth (#5373)."""
    if house_loss_confidence(samples) < settled:
        return LEARNER_TRUST_REGION
    return min(LEARNER_TRUST_REGION, LOSS_TRUST_PER_H * dt_h)


#: Exponential forget factor for the joint ``(dT, z)`` OLS moments (#4667, #4668).
#: Effective sample count is ``1 / (1 - decay) = 2000`` (~21 days at 15-min steps),
#: spanning a multi-day weather swing while attenuating white sensor noise before
#: applying the internal-gains clip.
JOINT_GAINS_DECAY = 0.9995
#: Minimum accumulated effective dark samples before joint OLS replaces the two
#: independent 1-D EWMAs (above the convergence gate's ~114 samples, preserving #2223).
JOINT_GAINS_MIN_SAMPLES = 192.0
#: The indoor-outdoor variance WITHIN the hours of day the joint fit needs, K^2, noise left out by the lag.
#: Half the 4 K^2 once asked of the raw variance, of which a 2 K daily swing alone, centred out, was the other half.
JOINT_GAINS_MIN_DT_VAR = 2.0


def longest_sample_hours(interval_min: float, floor: float = HOUSE_LOSS_MAX_SAMPLE_HOURS) -> float:
    """The longest gap that is still one cycle at the configured interval, hours: a refresh is scheduled once the
    last one has ended, so a cycle runs over its interval."""
    return max(floor, 1.25 * interval_min / 60.0)


class JointGainsMoments:
    """Decayed sums per hour of day of ``z = G(hour) - UA * dT``: ``(1, dT, w, z, w*dT, w*z)``,
    ``w`` the dT one interval earlier, whose reading noise ``z`` does not hold."""

    __slots__ = ("hours", "last")

    def __init__(self) -> None:
        self.hours = np.zeros((24, 6))
        self.last: tuple[datetime, float] | None = None

    def add(self, hour: int, at: datetime, delta_t: float, z: float, dt_h: float) -> bool:
        """Fold one interval opened ``at``; False where none preceded it closely enough to lend its dT."""
        last, self.last = self.last, (at, delta_t)
        if last is None or not 0.0 < utc_elapsed_seconds(at, last[0]) / 3600.0 <= longest_sample_hours(60.0 * dt_h):
            return False
        self.hours *= JOINT_GAINS_DECAY
        self.hours[hour] += (1.0, delta_t, last[1], z, last[1] * delta_t, last[1] * z)
        return True

    def solve(self) -> tuple[float, np.ndarray, np.ndarray] | None:
        """``(UA, gains per hour, weight per hour)``, or None below the evidence gates.

        UA is the pooled slope within the hours: centring each hour takes out
        the time of day that gains and dT share, and the lagged dT as the
        instrument the reading noise. An hour never sampled weighs 0.
        """
        n, x, lx, y, lxx, lxy = self.hours.T
        if (total := float(n.sum())) < JOINT_GAINS_MIN_SAMPLES:
            return None
        per = np.divide(1.0, n, out=np.zeros(24), where=n > 0.0)
        spread = float((lxx - lx * x * per).sum()) / total
        if spread < JOINT_GAINS_MIN_DT_VAR:
            return None
        ua = -float((lxy - lx * y * per).sum()) / total / spread
        return ua, (y + ua * x) * per, n


_JOINT_MOMENTS: WeakKeyDictionary[Any, JointGainsMoments] = WeakKeyDictionary()


def joint_gains_moments(owner: Any) -> JointGainsMoments:
    """Return the per-coordinator joint ``(dT, z)`` accumulator, creating it on first use."""
    return _JOINT_MOMENTS.setdefault(owner, JointGainsMoments())


def reset_joint_gains_moments(owner: Any) -> None:
    """Clear joint ``(dT, z)`` moments when the heat-loss learner is reset or replaced."""
    _JOINT_MOMENTS.pop(owner, None)


def fold_joint_heat_loss_and_gains(
    moments: JointGainsMoments,
    scale: float,
    profile: list[float] | None,
    params: ThermalParameters,
    previous_time: datetime | None,
    residual: float,
    delta_t: float,
    dt_h: float,
) -> tuple[float, list[float] | None] | None:
    """Record one dark interval into frame-invariant ``(dT, z)`` OLS moments (#4667, #4668).

    Because ``r * C / dt = (G_true - g_cur) - (UA_true - ua_cur) * dT``, the
    reconstructed quantity ``z = r * C / dt - ua_cur * dT + g_cur`` estimates
    ``G_true - UA_true * dT`` independent of the current iterates ``(scale, g_cur)``.
    Returns ``(new_scale, new_profile)`` once enough samples and ``dT`` spread
    have accumulated, or ``None`` to leave the independent folds in charge.
    """
    if previous_time is None or dt_h <= 1e-6 or not np.isfinite(residual):
        return None
    base_u, capacity = house_loss_terms(params)
    if base_u <= 1e-6 or capacity <= 1e-6:
        return None
    hour = int(previous_time.hour) % 24
    g0 = float(params.internal_gains)
    g_cur = float(profile[hour]) if profile is not None else g0
    z = residual * capacity / dt_h - base_u * scale * delta_t + g_cur
    if not np.isfinite(z):
        return None
    if not moments.add(hour, previous_time, delta_t, z, dt_h) or (fit := moments.solve()) is None:
        return None
    ua_hat, g_hat, weight = fit
    if not np.isfinite([ua_hat, *g_hat]).all():
        return None
    target_scale = float(np.clip(ua_hat / base_u, HOUSE_HEAT_LOSS_SCALE_MIN, HOUSE_HEAT_LOSS_SCALE_MAX))
    g_hi = _internal_gains_ceiling(params)
    old = np.array([g0] * 24 if profile is None else profile, dtype=float)
    held = np.clip(g_hat, 0.0, g_hi)
    level = float(np.average(held, weights=weight))  # of what the hours hold, else the clipped part adds up each step
    # An hour never sampled in the dark keeps its shape and moves with the level.
    target = np.where(weight > 0.0, held, old + level - float(np.average(old, weights=weight)))
    new_profile = np.clip(old + HOUSE_LOSS_ALPHA * (target - old), 0.0, g_hi)
    return float(scale + HOUSE_LOSS_ALPHA * (target_scale - scale)), [float(v) for v in new_profile]


def restored_gains_profile(stored: Any, held: list[float] | None) -> list[float] | None:
    """The stored hourly gains, each at least 0; ``held`` where no 24 are stored, None where one is unreadable."""
    if not isinstance(stored, list) or len(stored) != 24:
        return held
    try:
        return [max(0.0, float(g)) for g in stored]
    except (TypeError, ValueError, OverflowError):
        return None


def fold_house_heat_loss_step(
    moments: JointGainsMoments | None,
    scale: float,
    profile: list[float] | None,
    params: ThermalParameters,
    previous_time: datetime | None,
    residual: float,
    delta_t: float,
    dt_h: float,
    *,
    fallback: tuple[Any, Any],
    trust: float = LEARNER_TRUST_REGION,
) -> tuple[float, float, list[float] | None] | None:
    """Fold one dark interval via joint ``(dT, z)`` OLS when enabled and ready, else legacy folds (#4667, #4668)."""
    if moments is not None and (joint := fold_joint_heat_loss_and_gains(
        moments, scale, profile, params, previous_time, residual, delta_t, dt_h,
    )) is not None:
        return joint[0], joint[0], joint[1]
    fallback[0]()
    updated_profile = fallback[1]()
    step = fold_house_heat_loss(scale, params, residual, delta_t, dt_h, trust)
    return None if step is None else (step[0], step[1], updated_profile)


def house_heat_loss_anchor(params: ThermalParameters, ratio: float) -> float:
    """The total base UA the learned scale currently multiplies.

    In two-zone mode the scale owns the *level* of both zones -- the
    ratio owns the split -- so the quantity it multiplies is the zone
    total with the learned ratio applied, not the upper zone the fit
    reads (taking the upper zone went sign-negative on single-zone edits).
    With zone groups it is every group's loss at its own ratio.
    """
    if params.nzone_active:
        return float(params.house_heat_loss_base)
    if params.two_zone_enabled:
        return float(
            params.upper_floor_heat_loss
            + params.lower_floor_heat_loss * ratio
        )
    return float(params.heat_loss_coefficient)


#: Each temperature sensor and the stored evidence fitted on it, by store key
#: (``a/b`` is one leaf), over the thermal-learning and the accuracy stores
#: (R10-HOTFIX-LEARNER-INPUTS, D2-s3-04). Evidence fitted against one sensor
#: says nothing about a sensor in another place. The hot-water stores carry
#: their tank sensor themselves (``DhwProfileLearner``).
class Learner(NamedTuple):
    """One learner's declaration: the one place its stored keys and its sensors are named."""

    #: its store paths (``a/b`` is one leaf)
    keys: tuple[str, ...]
    #: the sensors its value is fitted on: one replaced voids it
    fitted: tuple[str, ...]
    #: the store that holds them
    store: str = "thermal_learning"


#: The room promises, how far off they were, and the drift watch's days of them.
ROOM_BAND_KEYS = ("accuracy/lead_sigma", "accuracy/lead_counts", "accuracy/lead_pending", "accuracy/drift_days")
#: What a row names that is no one sensor: the heat an interval is replayed on, and the pump's measured COP (:func:`_meters_read`).
HEAT, PUMP_COP = "heat", "pump_cop"
#: Every sensor either can rest on.
_METERS = (CONF_POWER_ENTITY, CONF_THERMAL_POWER_ENTITY, CONF_FLOW_METER_ENTITY, CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
           CONF_HEAT_ENERGY_ENTITY, CONF_ENERGY_ENTITY, CONF_COP_ENTITY)
LEARNERS: dict[str, Learner] = {
    "house": Learner((HEAT_LOSS_LEARNERS[0], "vent_cusum", "internal_gains_profile"),
                     (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, HEAT)),
    "lower": Learner((HEAT_LOSS_LEARNERS[1],), (CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, HEAT)),
    "solar": Learner(("solar_aperture",), (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_SOLAR_RADIATION_ENTITY, HEAT)),
    "curve": Learner(("curve_learner",), (CONF_INDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY)),
    "cop": Learner((CONF_COP_SCALE, "cop_baseline_measured", "cop_health_cusum_measured"),
                   (CONF_OUTDOOR_TEMP_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, PUMP_COP)),
    "envelope": Learner(("capacity_envelope",), (CONF_OUTDOOR_TEMP_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, HEAT)),
    "flow": Learner(("flow_bias",), (CONF_OUTDOOR_TEMP_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)),
    "charge_space": Learner(("flow_bias/charge_space",), (CONF_BUFFER_TANK_TEMP_ENTITY,)),
    "coupling": Learner(("flow_bias/coupling",), (CONF_BUFFER_TANK_TEMP_ENTITY, CONF_WOOD_TANK_TOP_ENTITY, CONF_WOOD_TANK_BOTTOM_ENTITY, HEAT)),
    "charge_dhw": Learner(("flow_bias/charge_dhw",), (CONF_DHW_TEMP_ENTITY,)),
    "buffer": Learner(("buffer_cooling_rate",), (CONF_BUFFER_TANK_TEMP_ENTITY, CONF_BUFFER_ROOM_TEMP_ENTITY)),
    "defrost": Learner(("defrost",), (CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY), "accuracy"),
    "emitter": Learner(("emitter_output", "emitter_evidence"), (
        CONF_INDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_BUFFER_TANK_TEMP_ENTITY,
        CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, CONF_HOUSE_FLOW_METER_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY,
        CONF_HOUSE_RETURN_TEMP_ENTITY, CONF_FLOOR_RETURN_TEMP_ENTITY, CONF_VALVE_OUTLET_TEMP_ENTITY, HEAT)),
    "room_band": Learner(ROOM_BAND_KEYS, (CONF_INDOOR_TEMP_ENTITY,), "accuracy"),
    "frequency": Learner(("freq_map",), (CONF_POWER_ENTITY,)),
    "draw": Learner(("accuracy/draw",), (CONF_POWER_ENTITY,), "accuracy"),
    "dhw_accuracy": Learner(("dhw_accuracy",), (CONF_DHW_TEMP_ENTITY,), "accuracy"),
}
#: Every sensor a learner is fitted on: the ids stored beside the learned values.
LEARNER_SENSORS = tuple(dict.fromkeys(s for row in LEARNERS.values() for s in (*row.fitted, *_METERS) if s not in (HEAT, PUMP_COP)))


def taught(count: Any) -> bool:
    """THE COUNT RULE: a stored value whose sample count is 0 is no evidence. A value with no count beside it is kept (#5070), as one sample;
    an unreadable count is the reader's own to refuse."""
    return finite_float(count) != 0


def learner_entities(config: Any) -> dict[str, str]:
    """The ``LEARNER_SENSORS`` ids configured now, "" where unset."""
    cfg = config or {}
    return {key: cfg.get(key) or "" for key in LEARNER_SENSORS}


def _meters_read(ids: Mapping[str, Any]) -> dict[str, tuple[str, ...]]:
    """The sensors ``HEAT`` and ``PUMP_COP`` rest on in the install that names ``ids``.

    A heat meter that reads power replays no draw and no COP. A heat counter's loss moves with what the COP is learned on, and
    without a meter the heat is the draw times the COP: an error in the COP cancels in the heat loss there and the two go
    together. The electricity counter is read beside a heat counter alone.
    """
    cap = probe_install(ids)
    if cap.heat_counter:
        over = CONF_COP_ENTITY if cap.cop_sensor else CONF_ENERGY_ENTITY
        return {HEAT: (CONF_HEAT_ENERGY_ENTITY, over), PUMP_COP: (over,) if cap.cop_sensor else (CONF_HEAT_ENERGY_ENTITY, over)}
    metered = FLOW_HEAT_KEYS if cap.flow_heat else (CONF_THERMAL_POWER_ENTITY,) if cap.measured_heat else ()
    return {HEAT: metered or (CONF_POWER_ENTITY, CONF_COP_ENTITY),
            PUMP_COP: (CONF_COP_ENTITY,) if cap.cop_sensor else (*metered, CONF_POWER_ENTITY)}


def sensor_changed(was: Any, now: str) -> bool:
    """Whether evidence fitted on the sensor ``was`` is another sensor's than ``now``'s.

    An added or removed sensor is a change. An id absent (a store from before
    the record) or unreadable proves none: the next save adopts the one in force.
    """
    return isinstance(was, str) and was != now


def swapped_learners(was: Any, now: Mapping[str, Any]) -> tuple[str, ...]:
    """The evidence whose sensor changed between the stored ids ``was`` and ``now`` (:func:`sensor_changed`).

    A meter voids only where another takes its place: what was learned without one owes an added one nothing, and a better
    source of heat is ``heat_loss_basis``'s to answer.
    """
    if not isinstance(was, Mapping):
        return ()
    changed = {key for key in LEARNER_SENSORS if sensor_changed(was.get(key), now[key])}
    replaced = {key for key in changed if was[key] and now[key]}
    found = changed - set(_METERS) | replaced | {role for role, keys in _meters_read(now).items() if replaced & set(keys)}
    return tuple(dict.fromkeys(key for row in LEARNERS.values() if found & set(row.fitted) for key in row.keys))


def without_swapped(stored: Mapping[str, Any], was: Any, now: Mapping[str, Any]) -> dict[str, Any]:
    """``stored`` without the evidence of a swapped sensor, so it loads unlearned.

    The heat-loss pair stays: its own path voids it and re-anchors what is
    left (``ThermalLearning._reanchor``).
    """
    kept = dict(stored)
    for path in swapped_learners(was, now):
        head, _, leaf = path.partition("/")
        if head in HEAT_LOSS_LEARNERS or not kept.get(head):
            continue
        if leaf and isinstance(kept[head], Mapping):
            kept[head] = {k: v for k, v in kept[head].items() if k != leaf}
        else:
            del kept[head]
        _LOGGER.warning("Learned %s starts again: its sensor changed", path)
    return kept


def heat_loss_anchors(params: ThermalParameters, config: Any, earned: bool, ratio: float) -> dict[str, Any]:
    """The stored anchor keys as the configuration in force writes them."""
    return {
        "house_heat_loss_anchor": round(house_heat_loss_anchor(params, ratio), 6),
        "lower_floor_loss_anchor": params.lower_floor_heat_loss
        if params.two_zone_enabled else None,
        "house_heat_loss_basis": heat_loss_basis(config, earned),
        "heat_loss_zone_entities": learner_entities(config),
        "house_heat_loss_emitters": "weaker",  # the figure emitters start at; a store without it began at the pump's
    }


def reanchor_zones(
    level: tuple[float, int], splits: Mapping[str, tuple[float, int]], then: Losses, now: Losses, void: bool,
) -> tuple[tuple[float, int], dict[str, tuple[float, int]]] | None:
    """The level and each zone's ratio, a ``(value, samples)`` each, against the losses now configured; ``None`` below the gate.

    ``then`` and ``now`` are ``(house total, the zones of splits in order)``, as ``zone_anchor_pair``
    takes them. ``void`` evidence counts for nothing, and a value the law cannot express against the
    new losses is reset with its count.
    """
    ratios = [ratio for ratio, _n in splits.values()]
    pair = zone_anchor_pair(then, now, ratios, void=void, step=HOUSE_LOSS_MAX_STEP)
    if pair is None:
        return None
    scale, scale_samples = level[0], 0 if void else level[1]
    samples = [0 if void else n for _ratio, n in splits.values()]
    phi = [house_loss_confidence(scale_samples), *(house_loss_confidence(n) for n in samples)]
    new_scale, new_ratios, scale_reset, reset = reanchor_zone_losses(
        *pair, scale, ratios, (phi[0], phi[1:]),
        scale_bounds=(HOUSE_HEAT_LOSS_SCALE_MIN, HOUSE_HEAT_LOSS_SCALE_MAX),
        ratio_bounds=(LOWER_FLOOR_LOSS_RATIO_MIN, LOWER_FLOOR_LOSS_RATIO_MAX),
    )
    for k, name in enumerate(splits):
        if k in reset:
            _LOGGER.warning(
                "Learned %s loss ratio %.3f (%d samples) cannot be expressed against "
                "the newly configured %s loss: resetting to the configuration", name, ratios[k], samples[k], name)
            samples[k], phi[k + 1] = 0, 0.0
    if scale_reset:
        _LOGGER.warning(
            "Learned house heat loss scale %.3f (fitted against %.4f kW/°C, %d samples) cannot be "
            "expressed against the newly configured %.4f kW/°C: resetting to the configuration",
            scale, then[0], scale_samples, now[0],
        )
        scale_samples, phi[0] = 0, 0.0
    _LOGGER.info(
        "Re-anchored learned house heat loss scale %.3f -> %.3f and ratio %s -> %s "
        "against the configured UA %.4f -> %.4f kW/°C (confidence %s; "
        "evidence voided by a later basis: %s)",
        scale, new_scale, _figures(ratios, 3), _figures(new_ratios, 3), then[0], now[0], _figures(phi, 2), void,
    )
    return (new_scale, scale_samples), dict(zip(splits, zip(new_ratios, samples)))


def _figures(values: Iterable[float], digits: int) -> str:
    return ", ".join(f"{value:.{digits}f}" for value in values)
