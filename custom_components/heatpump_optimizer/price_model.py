"""A learned prior for the part of the price horizon that is not published yet.

Nord Pool and Tibber publish tomorrow's prices around 13:00 local time. Before
that, a large fraction of a 24-hour-plus horizon has no data. The
coordinator used to fill it by repeating the last known value:

.. code-block:: python

    while len(prices) < n_steps:
        prices.append(prices[-1] if prices else 0.5)

A flat tail has no trough. The optimizer therefore cannot see a cheap period
ahead worth waiting for, and systematically under-defers load in the morning —
precisely when deferral is most valuable. It also interacts badly with the
terminal-cost term, which values stored heat against a price that is entirely
fictitious.

What replaces it is a normalised diurnal shape learned from the prices that
*have* been seen, scaled to the recent price level. Two design points matter:

**The prior must never displace real data.** If tomorrow's prices are known,
the learned shape is not consulted at all. It fills unknown steps only.

**Padded steps are marked.** Consumers get a per-step confidence flag so the
plan sensors and the dashboard card can show where the plan rests on a guess
rather than on published prices. A plan that looks identical whether or not it
is built on real prices is a plan nobody can audit.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Any, Iterable, Mapping, TypedDict

import aiohttp
import numpy as np

from .const import (
    CONF_PRICE_ENTITY,
    CONF_TIBBER_TOKEN,
    PRICE_SOURCE_ENTITY,
)
from .const import finite_float
from .currency import declared_currency, money_scale
from .drift import comparable_ts, utc_instant, utc_step_starts
from .entry_config import EntryConfig
from .inputs import normalize_price_per_kwh
from .log_latch import log_held
from .payload import PricePrior
from .plan_step import covering_index, plan_step_start

_LOGGER = logging.getLogger(__name__)

#: Market plausibility bound per kWh in SEK-sized whole units (#4502).
#: European day-ahead caps sit around 45-50 SEK/kWh; 1000 leaves >20x room
#: for extreme spikes and VAT while rejecting unit/exponent faults (e.g. 1e300).
MAX_ABS_PRICE_SEK_PER_KWH = 1000.0


def price_bound(currency: Any = None) -> float:
    """``MAX_ABS_PRICE_SEK_PER_KWH`` in ``currency``'s whole units (#4502)."""
    return MAX_ABS_PRICE_SEK_PER_KWH * money_scale(currency)

HOURS_PER_DAY = 24
QUARTERS_PER_HOUR = 4
QUARTERS_PER_DAY = HOURS_PER_DAY * QUARTERS_PER_HOUR
# Weekday and weekend price shapes differ enough to be worth separating: the
# morning peak is later and shallower at the weekend.
PROFILE_WEEKDAY = 0
PROFILE_WEEKEND = 1

# EWMA rate for the shape. Slow, because a single unusual day (a cold snap, a
# transmission outage) should not redefine what a normal day looks like.
SHAPE_ALPHA = 0.12
# Below this many observed days the shape is blended towards flat, so an early
# accidental pattern cannot drive the plan.
SHAPE_CONFIDENCE_DAYS = 5
# Guard rails on the normalised shape. Real spot curves do swing widely, but a
# factor outside this range is a data error rather than a market.
SHAPE_MIN = 0.2
SHAPE_MAX = 3.0

# The quarter-hour refinement (#19) rides its own confidence ramp. The hourly
# shape may be fully trusted while intra-hour structure is still unseen, and
# a factor of 1.0 at zero confidence makes the 96-bin model collapse exactly
# onto the 24-bin one. That is what keeps old stores and fresh installs
# byte-identical.
QUARTER_ALPHA = 0.12
QUARTER_CONFIDENCE_DAYS = 5
# Intra-hour ramps are real (the 06:45 quarter can be 50-100 öre from 06:00)
# but a quarter at several times its hour's mean is a data error.
QUARTER_FACTOR_MIN = 0.25
QUARTER_FACTOR_MAX = 4.0

# Dispersion of the prior's misses (#34), per (profile, hour), as an EWMA of
# squared normalised residuals. Slightly faster than the shape: how wrong the
# prior has been lately is more useful than a long memory of old regimes.
VAR_ALPHA = 0.15
# The largest variance observe_day can write: a normalised price and the
# shape's prediction both lie in the shape's cone (every bin positive, the
# largest at most SHAPE_MAX / SHAPE_MIN times the smallest), so no residual
# exceeds that ratio.
RESIDUAL_VAR_MAX = (SHAPE_MAX / SHAPE_MIN) ** 2

# Days each seen-set keeps. A price refresh carries today and tomorrow, so
# de-duplication needs only recent days; 90 is the window the store has
# always persisted, and an unbounded set grows with uptime.
DAYS_SEEN_RETENTION = 90


def _stored_rows(raw: Any, width: int, what: str) -> list[list[float]] | None:
    """Two stored profiles of ``width`` finite bins, or ``None``.

    ``None`` quietly for an absent or misshapen field, which an older store
    legitimately has, and with a warning for a non-finite or unreadable bin:
    a nan bin prices its hour at max(0.0, nan) == 0.0 (#922).
    """
    if not (
        isinstance(raw, list)
        and len(raw) == 2
        and all(isinstance(s, list) and len(s) == width for s in raw)
    ):
        return None
    try:
        parsed = [[float(v) for v in s] for s in raw]
    except (TypeError, ValueError, OverflowError):
        parsed = None
    if parsed is None or not np.all(np.isfinite(parsed)):
        _LOGGER.warning("Persisted %s has a non-finite or unreadable bin; restarting it", what)
        return None
    return parsed


def _stored_counts(raw: Any) -> list[int] | None:
    """Two stored day counts, floored at zero as observing leaves them."""
    if not (isinstance(raw, list) and len(raw) == 2):
        return None
    try:
        return [max(0, int(v)) for v in raw]
    except (TypeError, ValueError, OverflowError):
        return None


def _in_domain(values: list[float], lo: float, hi: float, what: str) -> list[float]:
    """A stored profile as its update path could have written it (D1-s5-02).

    ``observe_day`` and ``observe_day_quarters`` clip each observation to
    [lo, hi], fold it by EWMA and renormalise to mean 1.0. Each step keeps the
    profile in one cone: every bin positive, the largest at most ``hi / lo``
    times the smallest. A profile outside it is not learned evidence, so it is
    put through the same clip and renormalisation, and says so.
    """
    low, high = min(values), max(values)
    if low > 0.0 and high <= low * (hi / lo) * (1.0 + 1e-9):
        return values
    _LOGGER.warning(
        "Persisted %s hold a bin outside what the learner writes; clipped to "
        "[%s, %s] and renormalised",
        what,
        lo,
        hi,
    )
    clipped = np.clip(np.asarray(values, dtype=float), lo, hi)
    return [float(v) for v in clipped / float(np.mean(clipped))]


def _usable_day(prices: list[float], steps: int) -> np.ndarray | None:
    """One complete day of prices as an array, or ``None`` when it cannot be learned from.

    Complete, because a day missing its cheap hours biases every other one upward;
    finite; and with a positive mean: negative spot hours are real and are kept, but a
    whole day averaging at or below zero makes the normalisation meaningless.
    """
    if len(prices) != steps:
        return None
    values = np.asarray(prices, dtype=float)
    if not np.all(np.isfinite(values)) or float(np.mean(values)) <= 1e-6:
        return None
    return values


def _profile_index(when: datetime) -> int:
    return PROFILE_WEEKEND if when.weekday() >= 5 else PROFILE_WEEKDAY


class DayPrices:
    """The day's all-in prices, held for one price list, date and fee."""

    _day: tuple[list[dict[str, Any]], date, float, np.ndarray] | None = None

    def price_now(
        self, current: float | None, entries: list[dict[str, Any]], now: datetime,
        fee_at: Any, local_fn: Any = None,
    ) -> PriceNow:
        """``current``, and where it sits among today's published all-in prices.

        The share of the day's quarter-hours that are cheaper, plus half the
        share that cost the same; the day's cheapest reads 0, so one long
        cheap stretch is cheap and a flat day is never dear. ``fee_at`` gives
        the fee ``current`` was built with. ``None`` without a current price
        or a published price from local midnight on. The day is held for one
        price list, date and fee: the cycle asks several times.
        """
        if current is None:
            return {"current_price": None, "price_day_rank": None}
        today, fee_now = now.date(), fee_at(now) or 0.0
        held = self._day
        if held is None or held[0] is not entries or held[1:3] != (today, fee_now):
            midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
            steps = [
                at for at in utc_step_starts(midnight, 100, timedelta(minutes=15), 0)
                if at.date() == today
            ]
            known = known_prices_for(entries, steps, local_fn)
            day = np.array([spot + (fee_at(at) or 0.0) for spot, at in zip(known, steps)])
            held = self._day = (entries, today, fee_now, day)
        day = held[3]
        if not day.size:
            return {"current_price": current, "price_day_rank": None}
        same = np.isclose(day, current, rtol=0.0, atol=1e-9)
        cheapest = current <= float(day.min()) + 1e-9
        rank = 0.0 if cheapest else float(np.mean((day < current) & ~same) + np.mean(same) / 2.0)
        return {"current_price": current, "price_day_rank": rank}


@dataclass
class PriceShapeModel:
    """Normalised mean price by hour of day, split weekday/weekend.

    The 24-bin hourly ``shapes`` are the model as it has always been. The
    quarter factors (#19) and residual variance (#34) are strictly additive
    refinements. Absent from an old store they default to "no effect", and
    the loader never reshapes ``shapes`` itself — the silent-fallback loader
    would discard a reshaped payload, learned state and all.
    """

    #: ``shapes[profile][hour]``, each profile normalised to mean 1.0.
    shapes: list[list[float]] = field(
        default_factory=lambda: [[1.0] * HOURS_PER_DAY for _ in range(2)]
    )
    #: Number of complete days folded into each profile.
    days: list[int] = field(default_factory=lambda: [0, 0])
    #: ``quarter_factors[profile][hour*4+q]``: each quarter's price relative
    #: to its hour's mean, each hour's four factors normalised to mean 1.0.
    quarter_factors: list[list[float]] = field(
        default_factory=lambda: [[1.0] * QUARTERS_PER_DAY for _ in range(2)]
    )
    #: Complete quarter-resolution days folded into each profile.
    quarter_days: list[int] = field(default_factory=lambda: [0, 0])
    #: EWMA of squared normalised prior residuals per (profile, hour): how
    #: far the day's real normalised price landed from what the trusted
    #: shape would have predicted for that hour.
    residual_var: list[list[float]] = field(
        default_factory=lambda: [[0.0] * HOURS_PER_DAY for _ in range(2)]
    )
    #: Today's published prices, for where the current one stands among them.
    today: DayPrices = field(default_factory=lambda: DayPrices(), repr=False, compare=False)

    # -- learning -----------------------------------------------------------

    def observe_day(self, when: datetime, hourly_prices: list[float]) -> bool:
        """Fold one complete day of hourly prices into the shape.

        Returns whether the observation was used. A partial day is rejected:
        the shape is about the *relative* cost of each hour, and a day missing
        its cheap night hours would bias every hour upward.
        """
        values = _usable_day(hourly_prices, HOURS_PER_DAY)
        if values is None:
            return False
        mean = float(np.mean(values))

        normalised = np.clip(values / mean, SHAPE_MIN, SHAPE_MAX)
        idx = _profile_index(when)

        # The prior's miss, measured against what it would actually have
        # predicted — the trust-damped shape — *before* this day is folded
        # in. Folding first would let the day grade its own homework.
        predicted = np.asarray(self.shape_for(when), dtype=float)
        residuals = normalised - predicted
        var = np.asarray(self.residual_var[idx], dtype=float)
        if self.days[idx] == 0:
            var = residuals**2
        else:
            var = (1.0 - VAR_ALPHA) * var + VAR_ALPHA * residuals**2
        self.residual_var[idx] = [float(v) for v in var]

        current = np.asarray(self.shapes[idx], dtype=float)
        if self.days[idx] == 0:
            updated = normalised
        else:
            updated = (1.0 - SHAPE_ALPHA) * current + SHAPE_ALPHA * normalised
        # Re-normalise so the profile always has mean 1.0 and the scaling step
        # below is a pure level shift.
        updated = updated / max(float(np.mean(updated)), 1e-6)
        self.shapes[idx] = [float(v) for v in updated]
        self.days[idx] = self.days[idx] + 1
        return True

    def observe_day_quarters(
        self, when: datetime, quarter_prices: list[float]
    ) -> bool:
        """Fold one complete day of quarter prices into the quarter factors.

        Strictly additive beside ``observe_day``: the hourly shape carries
        the diurnal structure, and this carries only how each hour's price
        splits across its four quarters — the ramp structure the 15-minute
        MTU introduced, which an hourly prior smears flat.
        """
        values = _usable_day(quarter_prices, QUARTERS_PER_DAY)
        if values is None:
            return False

        by_hour = values.reshape(HOURS_PER_DAY, QUARTERS_PER_HOUR)
        hour_means = by_hour.mean(axis=1)
        factors = np.ones_like(by_hour)
        usable = hour_means > 1e-6
        factors[usable] = np.clip(
            by_hour[usable] / hour_means[usable, None],
            QUARTER_FACTOR_MIN,
            QUARTER_FACTOR_MAX,
        )

        idx = _profile_index(when)
        current = np.asarray(self.quarter_factors[idx], dtype=float).reshape(
            HOURS_PER_DAY, QUARTERS_PER_HOUR
        )
        if self.quarter_days[idx] == 0:
            updated = factors
        else:
            updated = (1.0 - QUARTER_ALPHA) * current + QUARTER_ALPHA * factors
        # Each hour's four factors keep mean 1.0 so the refinement never
        # shifts the hourly level, only how it splits inside the hour.
        updated = updated / np.maximum(updated.mean(axis=1, keepdims=True), 1e-6)
        self.quarter_factors[idx] = [float(v) for v in updated.reshape(-1)]
        self.quarter_days[idx] = self.quarter_days[idx] + 1
        return True

    # -- use ----------------------------------------------------------------

    def confidence(self, when: datetime) -> float:
        """How much to trust the shape, between 0 and 1."""
        idx = _profile_index(when)
        return min(1.0, self.days[idx] / SHAPE_CONFIDENCE_DAYS)

    def quarter_confidence(self, when: datetime) -> float:
        """How much to trust the intra-hour factors, between 0 and 1."""
        idx = _profile_index(when)
        return min(1.0, self.quarter_days[idx] / QUARTER_CONFIDENCE_DAYS)

    def shape_for(self, when: datetime) -> np.ndarray:
        """Shape for this day, blended towards flat while still uncertain."""
        idx = _profile_index(when)
        shape = np.asarray(self.shapes[idx], dtype=float)
        trust = self.confidence(when)
        return 1.0 + (shape - 1.0) * trust

    def quarter_factor(self, when: datetime) -> float:
        """Intra-hour factor at ``when``, damped towards 1.0 while uncertain."""
        idx = _profile_index(when)
        trust = self.quarter_confidence(when)
        if trust <= 0.0:
            return 1.0
        q = (when.hour % HOURS_PER_DAY) * QUARTERS_PER_HOUR + (
            when.minute // 15
        ) % QUARTERS_PER_HOUR
        factor = float(self.quarter_factors[idx][q])
        return 1.0 + (factor - 1.0) * trust

    def predict(self, when: datetime, level: float) -> float:
        """Expected price at ``when`` given a recent average price ``level``."""
        shape = self.shape_for(when)
        return float(
            level * shape[when.hour % HOURS_PER_DAY] * self.quarter_factor(when)
        )

    def expected_daily_min(
        self, day_types: list[int], level: float
    ) -> float | None:
        """Expected cheapest hourly price over the given day types (#47).

        The elastic legionella gate asks: is today's known minimum already
        as cheap as a typical day gets, or is a better day likely before
        the deadline? The answer is the level scaled by the LOWEST hourly
        shape factor across the day types the remaining interval spans.

        None — the gate's "no opinion, defer to the deadline" answer —
        when any requested day type is not yet fully trusted. This is
        load-bearing, not politeness: a damped young shape has its minimum
        pulled toward 1.0, making the "expected minimum" the daily MEAN,
        and every horizon's cheapest hour beats its mean. So a young
        model would run the cycle at the minimum interval every time, the
        exact opposite of deferring. Shopping is for models that know the
        shape of a day.
        """
        if not day_types or not np.isfinite(level) or level <= 0.0:
            return None
        factors = []
        for idx in day_types:
            idx = int(idx) % len(self.shapes)
            if self.days[idx] < SHAPE_CONFIDENCE_DAYS:
                return None
            shape = np.asarray(self.shapes[idx], dtype=float)
            factors.append(float(np.min(shape)))
        return float(level * min(factors))

    def sigma(self, when: datetime, level: float) -> float:
        """One-sigma dispersion of the prior's guess at ``when``, in SEK/kWh.

        Damped by the shape's own confidence: a young model has both a vague
        mean and a vague variance, and a risk premium built on the latter
        alone would swing the plan on two days of evidence.
        """
        idx = _profile_index(when)
        var = float(self.residual_var[idx][when.hour % HOURS_PER_DAY])
        if var <= 0.0:
            return 0.0
        return float(level * np.sqrt(var) * self.confidence(when))

    # -- persistence --------------------------------------------------------

    def as_dict(self) -> dict[str, Any]:
        return {
            "shapes": self.shapes,
            "days": self.days,
            "quarter_factors": self.quarter_factors,
            "quarter_days": self.quarter_days,
            "residual_var": self.residual_var,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "PriceShapeModel":
        model = cls()
        if not isinstance(data, dict):
            return model
        # Additive fields (#19, #34): absent from a pre-v4 store, and their
        # defaults mean "no effect", so an old payload loads into exactly the
        # behaviour it had. Each is brought into the domain its own update
        # path writes (D1-s5-02).
        shapes = _stored_rows(data.get("shapes"), HOURS_PER_DAY, "price shape")
        if shapes is not None:
            model.shapes = [_in_domain(s, SHAPE_MIN, SHAPE_MAX, "price shape") for s in shapes]
        quarters = _stored_rows(data.get("quarter_factors"), QUARTERS_PER_DAY, "quarter factors")
        if quarters is not None:
            model.quarter_factors = [
                [
                    f
                    for h in range(0, QUARTERS_PER_DAY, QUARTERS_PER_HOUR)
                    for f in _in_domain(
                        s[h : h + QUARTERS_PER_HOUR],
                        QUARTER_FACTOR_MIN,
                        QUARTER_FACTOR_MAX,
                        "quarter factors",
                    )
                ]
                for s in quarters
            ]
        var = _stored_rows(data.get("residual_var"), HOURS_PER_DAY, "price variance")
        if var is not None and max(max(s) for s in var) <= RESIDUAL_VAR_MAX:
            model.residual_var = [[max(0.0, v) for v in s] for s in var]
        elif var is not None:
            _LOGGER.warning("Persisted price variance exceeds what the learner writes; restarting at zero")
        model.days = _stored_counts(data.get("days")) or model.days
        model.quarter_days = _stored_counts(data.get("quarter_days")) or model.quarter_days
        return model

    def summary(self) -> PricePrior:
        return {
            "weekday_days": self.days[PROFILE_WEEKDAY],
            "weekend_days": self.days[PROFILE_WEEKEND],
            "weekday_shape": [round(v, 3) for v in self.shapes[PROFILE_WEEKDAY]],
            "weekend_shape": [round(v, 3) for v in self.shapes[PROFILE_WEEKEND]],
            "weekday_quarter_days": self.quarter_days[PROFILE_WEEKDAY],
            "weekend_quarter_days": self.quarter_days[PROFILE_WEEKEND],
            "weekday_sigma": [
                round(float(np.sqrt(max(0.0, v))), 4)
                for v in self.residual_var[PROFILE_WEEKDAY]
            ],
            "weekend_sigma": [
                round(float(np.sqrt(max(0.0, v))), 4)
                for v in self.residual_var[PROFILE_WEEKEND]
            ],
        }


@dataclass
class PriceShapeLearner:
    """The learned price shape and the days it has folded, which change together.

    A day is folded once: ``fold`` skips a day already seen, and marks one
    seen only when the model accepted it, so a partial or rejected day is
    retried when it arrives complete. The quarter refinement (#19) keeps its
    own record, because a day can arrive at hourly resolution first and at
    full 15-minute resolution later. One store holds all three.
    """

    model: PriceShapeModel = field(default_factory=PriceShapeModel)
    days_seen: set[str] = field(default_factory=set)
    quarter_days_seen: set[str] = field(default_factory=set)

    def fold(self, entries: list[dict[str, Any]]) -> bool:
        """Fold every new complete day in ``entries``; whether anything was learned."""
        learned = False
        by_day = _entries_by_day(entries)
        for day, hours in hourly_from_entries(entries, by_day).items():
            if day not in self.days_seen and (when := _noon(day)) is not None \
                    and self.model.observe_day(when, hours):
                self.days_seen.add(day)
                learned = True
        for day, quarters in quarters_from_entries(entries, by_day).items():
            if day not in self.quarter_days_seen and (when := _noon(day)) is not None \
                    and self.model.observe_day_quarters(when, quarters):
                self.quarter_days_seen.add(day)
                learned = True
        if learned:
            self.days_seen = _newest_days(self.days_seen)
            self.quarter_days_seen = _newest_days(self.quarter_days_seen)
        return learned

    def store_payload(self) -> dict[str, Any]:
        return {
            "model": self.model.as_dict(),
            "days_seen": sorted(_newest_days(self.days_seen)),
            "quarter_days_seen": sorted(_newest_days(self.quarter_days_seen)),
        }

    def restore(self, stored: dict[str, Any]) -> None:
        """Adopt a stored payload; a record that is not a list keeps the one in memory."""
        self.model = PriceShapeModel.from_dict(stored.get("model"))
        days = stored.get("days_seen")
        if isinstance(days, list):
            self.days_seen = _newest_days(d for d in days if is_iso_day(d))
        qdays = stored.get("quarter_days_seen")
        if isinstance(qdays, list):
            self.quarter_days_seen = _newest_days(d for d in qdays if is_iso_day(d))

    def adopt_model(self, payload: dict[str, Any]) -> None:
        """A snapshot's model (the drift rollback); the days already folded stay folded."""
        self.model = PriceShapeModel.from_dict(payload)


def is_iso_day(value: Any) -> bool:
    """Whether ``value`` is the ISO day a writer stores, ``date.isoformat``'s text.

    The seen-day loader and the store's ``day`` domain share this one rule:
    ``strptime("%Y-%m-%d")`` also reads a non-padded ``2026-1-5``, and
    ``date.fromisoformat`` an ISO week date ``2026-W01-1`` (Python 3.11+);
    either sorts after every real day and would evict one.
    """
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def _newest_days(days: Iterable[str]) -> set[str]:
    """The newest ``DAYS_SEEN_RETENTION`` ISO days: one bound for memory and store (#3795)."""
    return set(sorted(days)[-DAYS_SEEN_RETENTION:])


def _noon(day: str) -> datetime | None:
    try:
        return datetime.fromisoformat(f"{day}T12:00:00")
    except ValueError:
        return None


def extend_price_series(
    known: list[float],
    n_steps: int,
    step_start_times: list[datetime],
    model: PriceShapeModel | None,
    *,
    fallback: float = 0.5,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Extend a price series to ``n_steps``, marking which steps are guessed.

    Returns ``(prices, known_mask, sigma)``. ``known_mask[i]`` is True for
    steps backed by published prices. ``sigma`` (#34) is the prior's learned
    one-sigma dispersion per step, zero on every known step — published
    prices are facts — and zero everywhere while nothing has been learned,
    so a consumer adding ``λ·sigma`` prices exactly as before by default.
    """
    prices = list(known[:n_steps])
    known_count = len(prices)
    mask = np.zeros(n_steps, dtype=bool)
    mask[:known_count] = True
    sigma = np.zeros(n_steps, dtype=float)

    if known_count >= n_steps:
        return np.asarray(prices[:n_steps], dtype=float), mask, sigma

    if known_count == 0:
        return np.full(n_steps, fallback, dtype=float), mask, sigma

    # The level to scale the shape by comes from the known window — but the
    # shape is normalised to mean 1.0 over a whole *day*, and the known window
    # rarely is one. Known prices ending at the evening peak average ~1.4× the
    # daily level, and scaling by that raw mean overprices the entire guessed
    # tail by the same 40%. Dividing by the shape's own mean over the known
    # steps calibrates the level so shape × level reproduces the known window,
    # and reduces to the raw mean when the window covers whole days.
    level = float(np.mean(prices))
    last_known = float(prices[-1])
    if model is not None:
        shape_values = [
            float(
                model.shape_for(step_start_times[i])[
                    step_start_times[i].hour % HOURS_PER_DAY
                ]
            )
            for i in range(min(known_count, len(step_start_times)))
        ]
        shape_mean = float(np.mean(shape_values)) if shape_values else 1.0
        if shape_mean > 1e-6:
            level /= shape_mean

    for i in range(known_count, n_steps):
        when = (
            step_start_times[i]
            if i < len(step_start_times)
            else step_start_times[-1]
        )
        if model is None or model.confidence(when) <= 0.0:
            # No learned shape yet, so there is nothing better than the old
            # flat repeat. Being explicit about that is better than pretending.
            prices.append(last_known)
            continue
        prices.append(max(0.0, model.predict(when, level)))
        sigma[i] = model.sigma(when, level)

    return np.asarray(prices[:n_steps], dtype=float), mask, sigma


def _entries_by_day(entries: list[dict[str, Any]]) -> dict[str, dict[int, dict[int, float]]]:
    """Valid entries grouped as ``{day: {hour: {minute: value}}}``.

    Keyed by minute rather than kept as a list so quarter order never depends
    on the order the API happened to deliver entries in, and so a duplicated
    entry overwrites instead of double-counting.

    A local day whose entries change UTC offset mid-day — a DST transition —
    is dropped entirely, for every learner fed from here. The bucketing is
    positional (index == wall-clock hour). On the autumn fold the
    repeated local hour's second occurrence overwrites the first, so a
    25-hour day emerged as a well-formed 24-hour day and trained the shape,
    the quarter factors and the residual variance on a fabricated hour. The
    23-hour spring day was only ever rejected incidentally by the
    24-hour completeness gates. Two days a year, unbiased; the offset
    information exists only here — downstream the day is bare floats —
    which is why the predicate cannot live anywhere else. Naive timestamps
    carry one offset (``None``) and degrade safely to "kept".
    """
    by_day: dict[str, dict[int, dict[int, float]]] = {}
    offsets: dict[str, set[timedelta | None]] = {}
    for entry in entries or []:
        starts_at = entry.get("starts_at") or entry.get("startsAt")
        total = entry.get("total")
        if not starts_at or total is None:
            continue
        try:
            when = datetime.fromisoformat(str(starts_at))
            value = float(total)
        except (TypeError, ValueError, OverflowError):
            continue
        if not np.isfinite(value):
            continue
        day_key = when.date().isoformat()
        day = by_day.setdefault(day_key, {})
        day.setdefault(when.hour, {})[when.minute] = value
        offsets.setdefault(day_key, set()).add(when.utcoffset())
    for day_key, seen in offsets.items():
        if len(seen) > 1:
            del by_day[day_key]
    return by_day


def hourly_from_entries(
    entries: list[dict[str, Any]], by_day: dict[str, dict[int, dict[int, float]]] | None = None
) -> dict[str, list[float]]:
    """Group Tibber-style price entries into complete days by local date.

    Only days with all 24 hours present are returned, since a partial day would
    bias the learned shape. An hour delivered as several 15-minute entries is
    averaged — assigning the entries to one slot per hour, as this previously
    did, silently trained the hourly shape on whichever quarter arrived last,
    the :45 one.
    """
    complete: dict[str, list[float]] = {}
    for day, hours in (_entries_by_day(entries) if by_day is None else by_day).items():
        if len(hours) == HOURS_PER_DAY:
            complete[day] = [
                float(np.mean(list(hours[h].values())))
                for h in range(HOURS_PER_DAY)
            ]
    return complete


def quarters_from_entries(
    entries: list[dict[str, Any]], by_day: dict[str, dict[int, dict[int, float]]] | None = None
) -> dict[str, list[float]]:
    """Complete quarter-resolution days, ``{day: [96 values]}`` (#19).

    A day only qualifies when every hour delivered all four quarter marks —
    hourly data, or a day straddling the MTU switch, trains the hourly shape
    but says nothing about intra-hour structure.
    """
    quarter_marks = tuple(15 * q for q in range(QUARTERS_PER_HOUR))
    complete: dict[str, list[float]] = {}
    for day, hours in (_entries_by_day(entries) if by_day is None else by_day).items():
        if len(hours) == HOURS_PER_DAY and all(
            all(mark in hours[h] for mark in quarter_marks)
            for h in range(HOURS_PER_DAY)
        ):
            complete[day] = [
                hours[h][mark]
                for h in range(HOURS_PER_DAY)
                for mark in quarter_marks
            ]
    return complete


TIBBER_API_URL = "https://api.tibber.com/v1-beta/gql"
TIBBER_PRICE_QUERY = """
{
  viewer {
    homes {
      currentSubscription {
        priceInfo {
          current {
            total
            startsAt
            level
          }
          today {
            total
            startsAt
            level
          }
          tomorrow {
            total
            startsAt
            level
          }
        }
      }
    }
  }
}
"""
TIBBER_PRICE_QUERY_QUARTER = """
{
  viewer {
    homes {
      currentSubscription {
        priceInfo(resolution: QUARTER_HOURLY) {
          current {
            total
            startsAt
            level
          }
          today {
            total
            startsAt
            level
          }
          tomorrow {
            total
            startsAt
            level
          }
        }
      }
    }
  }
}
"""


#: The failure classes a translated message names in its own sentence; any
#: other failure is ``RAW``, its English text shown as technical detail (#3798).
NO_TOKEN, HTTP_STATUS, AUTH, NO_PRICES, NO_HOMES = (
    "no_token", "http_status", "auth", "no_prices", "no_homes"
)
NETWORK, ENTITY_EMPTY, ENTITY_NO_SERIES, RAW = (
    "network", "entity_empty", "entity_no_series", "raw"
)
SEVERAL_HOMES = "several_homes"


class PriceFailure(str):
    """A failed price fetch: its English text, which the log and the raised
    message keep byte for byte, plus the class a translation keys on."""

    kind: str
    status: str
    homes: str

    def __new__(cls, detail: str, kind: str = RAW, status: int | None = None, homes: str = "") -> PriceFailure:
        self = super().__new__(cls, detail)
        self.kind = kind
        self.status = "" if status is None else str(int(status))
        self.homes = homes
        return self

    @property
    def price_suffix(self) -> str:
        """A key family's suffix for this class: none for ``RAW``, the family's own key."""
        return "" if self.kind == RAW else f"_{self.kind}"

    def price_placeholders(self) -> dict[str, str]:
        """Digits for a known class, the marked English text for ``RAW``."""
        if self.kind == RAW:
            return {"error": str(self)}
        return {k: v for k, v in (("status", self.status), ("homes", self.homes)) if v}


def fetch_error(err: BaseException, detail: str) -> PriceFailure:
    """An exception out of a fetch: a network fault or timeout, else ``RAW``."""
    network = isinstance(err, (aiohttp.ClientError, TimeoutError))
    return PriceFailure(detail, NETWORK if network else RAW)


def tibber_query_body(query: str) -> str:
    return (
        '{"query": "'
        + query.replace("\n", " ").replace('"', '\\"')
        + '"}'
    )


def _keep_plausible_rows(
    rows: list[dict[str, Any]],
    bound: float,
    *,
    owner: Any = None,
    latch_key: str = "implausible_price_rows",
) -> list[dict[str, Any]]:
    """Keep rows whose total, a finite float from both callers, is within ``±bound`` per kWh (#4502)."""
    out: list[dict[str, Any]] = []
    dropped = 0
    worst = 0.0
    for entry in rows:
        if (mag := abs(entry["total"])) > bound:
            dropped += 1
            worst = max(worst, mag)
            continue
        out.append(entry)
    log_held(
        owner,
        latch_key,
        dropped > 0,
        "Dropped %d price row(s) exceeding %.0f per kWh (largest magnitude %.3g)",
        dropped, bound, worst,
    )
    return out


def known_prices_for(
    entries: list[dict[str, Any]],
    step_starts: list[datetime],
    local_fn: Any = None,
) -> list[float]:
    """Published prices covering a leading run of ``step_starts`` (#2236, #4489), each ingress's own ``total`` (#4687)."""
    rows = sorted((
        (utc_instant(ts).timestamp(), value)  # once a row, not once a row and step
        for entry in entries
        if step_starts
        and (ts := comparable_ts(entry.get("starts_at"), step_starts[0], local_fn=local_fn)) is not None
        and (value := finite_float(entry.get("total"))) is not None
    ), key=lambda item: item[0])
    starts = [at for at, _ in rows]
    known: list[float] = []
    for step_start in step_starts:
        idx = covering_index(starts, utc_instant(step_start).timestamp(), 3600.0)
        if idx is None:
            break
        known.append(rows[idx][1])
    return known


class PriceNow(TypedDict):
    current_price: float | None
    price_day_rank: float | None


def covers_now(
    entries: list[dict[str, Any]], now: datetime, local_fn: Any = None
) -> bool:
    """True when ``entries`` cover the plan step containing ``now`` (#4489)."""
    return bool(known_prices_for(entries, [plan_step_start(now)], local_fn))


def _tibber_subscription(data: dict[str, Any]) -> Any:
    """The first home's subscription, else the only one any home holds (#5188).

    Prices differ by area, so several others are named by position, never guessed.
    """
    homes = ((data.get("data") or {}).get("viewer") or {}).get("homes")
    if not homes:
        return PriceFailure("No homes found in Tibber data", NO_HOMES)
    held = {
        n: s for n, home in enumerate(homes, 1)
        if isinstance(home, dict) and (s := home.get("currentSubscription"))
    }
    if 1 not in held and len(held) > 1:
        seen = ", ".join(map(str, held))
        return PriceFailure(
            f"Tibber homes {seen} of the account have a subscription and "
            "the first has none; no home was chosen",
            SEVERAL_HOMES, homes=seen,
        )
    return next(iter(held.values()), None)


def prices_from_tibber_payload(
    data: dict[str, Any] | None,
    currency: Any = None,
    *,
    owner: Any = None,
    latch_key: str = "implausible_price_rows",
) -> list[dict[str, Any]] | PriceFailure:
    """Tibber JSON to `{total, starts_at, level}` rows, or a failure reason."""
    if not isinstance(data, dict):
        return PriceFailure("Tibber API returned no data", NO_PRICES)
    if "errors" in data:
        return PriceFailure(f"Tibber API errors: {data['errors']}")
    subscription = _tibber_subscription(data)
    if isinstance(subscription, PriceFailure):
        return subscription
    if not subscription:
        # The API answered and the account holds no contract: a successful
        # fetch of nothing, not an API error (pinned in tests/features.py).
        return []
    price_info = subscription.get("priceInfo") or {}
    # R5-D1-06 (#1297) and R10 D1-s3-02 (#2236): the entity path's
    # own validators (#1090's drop-whole shape). A total that is not
    # a finite float, or a start that is not a timestamp, drops the
    # row: a startless row was placed by list position, 95 of 96
    # quarters in the wrong slot. One rule for both ingress paths.
    prices = [
        {"total": total, "starts_at": start, "level": row.get("level", "NORMAL")}
        for period in ("today", "tomorrow")
        for row in price_info.get(period) or []
        if isinstance(row, dict)
        and (total := _raw_value(row)) is not None
        and (start := _raw_start(row)) is not None
    ]
    prices = _keep_plausible_rows(
        prices, price_bound(currency), owner=owner, latch_key=latch_key
    )
    # R10 D1-s3-01 (#2233): a subscription with no usable row is a failed
    # fetch, never an empty success -- an HTTP 200 with empty days used to
    # replace a good series.
    return prices or PriceFailure("Tibber returned no usable price rows", NO_PRICES)


def _raw_start(item: dict[str, Any]) -> str | None:
    """A row's start as ISO text, or None when it is absent or no timestamp."""
    start = item.get("start") or item.get("starts_at") or item.get("startsAt")
    if start is None:
        return None
    text = str(start.isoformat()) if hasattr(start, "isoformat") else str(start).strip()
    try:
        datetime.fromisoformat(text)
    except ValueError:
        return None
    return text


def _raw_value(item: dict[str, Any]) -> float | None:
    raw = item.get("value")
    if raw is None:
        raw = item.get("total")
    if raw is None:
        raw = item.get("price")
    return finite_float(raw)


def apply_price_adjustments(
    entries: list[dict[str, Any]],
    vat: float,
    surcharge: float,
    currency: Any = None,
    *,
    owner: Any = None,
    latch_key: str = "implausible_price_rows",
) -> list[dict[str, Any]]:
    factor = float(vat) if np.isfinite(vat) else 1.0
    extra = float(surcharge) if np.isfinite(surcharge) else 0.0
    out: list[dict[str, Any]] = []
    for entry in entries:
        try:
            total = float(entry.get("total", 0.0)) * factor + extra
        except (TypeError, ValueError, OverflowError):
            continue
        if not np.isfinite(total):
            continue
        out.append({**entry, "total": total})
    return _keep_plausible_rows(out, price_bound(currency), owner=owner, latch_key=latch_key)


def entity_rows(attrs: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The published series in whole currency units per kWh, before any adjustment or bound."""
    scale = normalize_price_per_kwh(1.0, attrs.get("unit_of_measurement")) or 1.0
    rows: list[dict[str, Any]] = []
    for key in ("raw_today", "raw_tomorrow", "today", "tomorrow"):
        block = attrs.get(key)
        if not isinstance(block, list):
            continue
        for item in block:
            if not isinstance(item, dict):
                continue
            start = _raw_start(item)
            value = _raw_value(item)
            if start is None or value is None:
                continue
            rows.append(
                {"total": value * scale, "starts_at": start, "level": "NORMAL"}
            )
    return rows


def prices_from_entity_attributes(
    attrs: dict[str, Any] | None,
    vat: float = 1.0,
    surcharge: float = 0.0,
    currency: Any = None,
    *,
    owner: Any = None,
    latch_key: str = "implausible_price_rows",
) -> list[dict[str, Any]] | PriceFailure:
    """Nord Pool / ENTSO-E-style `raw_today` / `raw_tomorrow` into price rows.

    Each value is read in the entity's own unit (#1513): an öre/kWh or
    EUR/MWh series is the same price as SEK/kWh or EUR/kWh, before VAT and
    the SEK/kWh surcharge are applied to it.
    """
    if not isinstance(attrs, dict) or not attrs:
        return PriceFailure("Price entity published no today/tomorrow series", ENTITY_NO_SERIES)
    adjusted = apply_price_adjustments(
        entity_rows(attrs), vat, surcharge, declared_currency(attrs.get("unit_of_measurement"), attrs) or currency,
        owner=owner, latch_key=latch_key,
    )
    if not adjusted:
        return PriceFailure("Price entity published no today/tomorrow series", ENTITY_NO_SERIES)
    return adjusted


def prices_from_entity_state(
    state: Any,
    vat: float = 1.0,
    surcharge: float = 0.0,
    currency: Any = None,
    *,
    owner: Any = None,
) -> list[dict[str, Any]] | PriceFailure:
    """Read one HA price sensor. Empty / missing is a failed fetch."""
    if state is None:
        return PriceFailure("Price entity is empty", ENTITY_EMPTY)
    raw = str(getattr(state, "state", "")).strip().lower()
    attrs = getattr(state, "attributes", None)
    if raw in {"unknown", "unavailable", ""} and not (
        isinstance(attrs, dict) and attrs
    ):
        return PriceFailure("Price entity is empty", ENTITY_EMPTY)
    return prices_from_entity_attributes(
        attrs if isinstance(attrs, dict) else {}, vat, surcharge, currency, owner=owner
    )


def series_error(state: Any, owner: Any, config: Mapping[str, Any] | None = None) -> str | None:
    """The form error for a price series the cycle's reader cannot read, keyed on its failure (#4463).

    ``config``, where the series is the plan's own price, holds the multiplier and the surcharge it would be read with."""
    cfg = EntryConfig.from_mapping(config or {})
    parsed = prices_from_entity_state(state, cfg.price_vat, cfg.price_surcharge, owner=owner)
    return f"price_{parsed.kind}" if isinstance(parsed, PriceFailure) else None


async def _tibber_post(session: Any, token: str, body: str) -> tuple[int, Any]:
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    async with session.post(
        TIBBER_API_URL,
        data=body,
        headers=headers,
        timeout=aiohttp.ClientTimeout(total=15),
    ) as resp:
        if resp.status != 200:
            return resp.status, None
        return resp.status, await resp.json()


def entity_priced(config: Mapping[str, Any]) -> bool:
    """Whether a Home Assistant price entity, not Tibber, prices the plan."""
    return EntryConfig.from_mapping(config).price_source == PRICE_SOURCE_ENTITY


def price_feed(config: Mapping[str, Any]) -> str | None:
    """The price entity whose numbers the plan is priced in, if one is."""
    cfg = EntryConfig.from_mapping(config)
    return (cfg.price_entity or None) if entity_priced(cfg) else None


async def pull_prices(
    session: Any,
    config: Mapping[str, Any],
    entity_state: Any = None,
    currency: Any = None,
    *,
    owner: Any = None,
) -> tuple[str, Any]:
    """`('ok', rows)` / `('fail', failure)` / `('reauth', failure)`, a :class:`PriceFailure`."""
    if entity_priced(config):
        if not config.get(CONF_PRICE_ENTITY):
            return "fail", PriceFailure("Price entity is empty", ENTITY_EMPTY)
        cfg = EntryConfig.from_mapping(config)
        parsed = prices_from_entity_state(entity_state, cfg.price_vat, cfg.price_surcharge, currency, owner=owner)
        if isinstance(parsed, str):
            return "fail", parsed
        return "ok", parsed

    token = config.get(CONF_TIBBER_TOKEN)
    if not token:
        return "fail", PriceFailure("No Tibber token configured", NO_TOKEN)
    status, payload = await _tibber_post(
        session, token, tibber_query_body(TIBBER_PRICE_QUERY_QUARTER)
    )
    if status in (401, 403):
        return "reauth", PriceFailure(
            f"Tibber refused the token (HTTP {status}); reauthentication started",
            AUTH, status,
        )
    if status != 200:
        return "fail", PriceFailure(f"Tibber API error: {status}", HTTP_STATUS, status)
    parsed = prices_from_tibber_payload(
        payload, currency, owner=owner, latch_key="implausible_price_rows_quarter"
    )
    if isinstance(parsed, str):
        status, payload = await _tibber_post(
            session, token, tibber_query_body(TIBBER_PRICE_QUERY)
        )
        if status in (401, 403):
            return "reauth", PriceFailure(
                f"Tibber refused the token (HTTP {status}); "
                "reauthentication started",
                AUTH, status,
            )
        if status != 200:
            # The first query's reason stays the text; the class is the status.
            return "fail", PriceFailure(parsed, HTTP_STATUS, status)
        parsed = prices_from_tibber_payload(payload, currency, owner=owner)
        if isinstance(parsed, str):
            return "fail", parsed
    else:
        log_held(owner, "implausible_price_rows", False)
    return "ok", parsed
