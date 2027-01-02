"""Learn ``comfort_weight`` from what the user actually does.

``comfort_weight`` sets the exchange rate between money and degrees in the
objective. It is the most consequential number in the configuration and the
least knowable: it has no intuitive units, and nobody can reason about what 5.0
means.

But users reveal the answer constantly. Every manual override is the user
saying the plan went too far in one direction:

* overriding *upward* during an expensive coast means comfort was worth more
  than the plan assumed — ``comfort_weight`` is too low;
* never overriding while paying for a very flat temperature profile suggests it
  is too high, and money is being spent on comfort nobody asked for.

This deletes the hardest configuration question in the integration and replaces
it with something users already do without being asked.

**Overrides are noisy.** A party, an illness, an open window — plenty of them
have nothing to do with the plan. So evidence has to be consistent before the
value moves, the step is small, and the accumulated evidence decays so that a
year-old preference does not pin the model. The learned value is published and
resettable, because an invisible self-adjusting objective would be alarming.
"""
from __future__ import annotations

import logging
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import TYPE_CHECKING, Any

import numpy as np

from .const import CONF_COMFORT_WEIGHT, CONF_COMFORT_WEIGHT_OLD_SCALE, DEFAULT_COMFORT_WEIGHT, finite_float
from .drift import utc_elapsed_seconds
from .drift import stored_instant
from .payload import ComfortLearning
from .setting_ranges import option_range

if TYPE_CHECKING:
    from .entry_config import EntryConfig

_LOGGER = logging.getLogger(__name__)

#: Bounds on the learned value: what the settings offer, so turning learning on
#: leaves every weight the user may enter as it is (D7-s3-02).
COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX = option_range(CONF_COMFORT_WEIGHT)
#: The lowest the learner stored through v12.0.0, which raised a lower typed weight to it.
_FORMER_MIN = 1.0

# How fast the value moves per unit of net evidence. Deliberately small: this
# is a preference, not a measurement, and a wrong step is felt directly.
LEARNING_RATE = 0.06
# Evidence below this magnitude is treated as noise and ignored.
EVIDENCE_THRESHOLD = 2.0
# Per-day decay, so old behaviour fades rather than accumulating forever.
EVIDENCE_HALF_LIFE_DAYS = 21.0
# An override smaller than this is a rounding artefact, not an opinion.
MIN_OVERRIDE_DELTA = 0.3
# Below this fraction of the comfort band, a "flat profile" is not evidence of
# over-weighting; the house may simply have had no opportunity to coast.
FLAT_PROFILE_BAND_FRACTION = 0.25


@dataclass
class OverrideEvent:
    """One recorded manual setpoint override, with the context that explains it."""

    when: datetime
    #: Positive when the user asked for more heat than the plan wanted.
    delta_c: float
    indoor_temp: float
    #: What the plan's setpoint was at that moment.
    planned_setpoint: float
    #: Price at the time, relative to the horizon mean. Above 1 means the plan
    #: was coasting through an expensive period, which is the informative case.
    relative_price: float = 1.0

    @classmethod
    def from_setpoint(
        cls, requested: float, *, planned_setpoint: float, prices: list[dict[str, Any]],
        spot: float | None, indoor_temp: float, when: datetime,
    ) -> "OverrideEvent":
        """The override a user's ``requested`` target makes against the plan.

        Spot on BOTH sides of the price ratio: the denominator is a mean over
        raw price entries, so a fee-inclusive numerator would inflate every
        override's weight by the fee regardless of hour. No spot (#2229), or a
        near-zero or negative mean, gives no relative price, so the event is
        recorded neutral. A negative denominator would flip the sign, filing an
        expensive-hour override as a cheap-hour complaint. A tiny one would let
        a single override swamp the learner.
        """
        totals = [p.get("total", 0.0) for p in prices] or [1.0]
        mean_price = float(np.mean([finite_float(p, 0.0) for p in totals]))
        relative = spot / mean_price if spot is not None and mean_price > 1e-6 else 1.0
        return cls(when=when, delta_c=float(requested) - planned_setpoint, indoor_temp=indoor_temp,
                   planned_setpoint=planned_setpoint, relative_price=relative)

    def evidence(self) -> float:
        """Signed evidence contribution.

        Weighted by relative price because an override during a *cheap* hour
        says almost nothing: the plan should have been heating anyway, so the
        override is more likely about something else entirely.
        """
        if abs(self.delta_c) < MIN_OVERRIDE_DELTA:
            return 0.0
        weight = float(np.clip(self.relative_price, 0.5, 2.5))
        return float(np.sign(self.delta_c)) * min(abs(self.delta_c), 3.0) * weight


@dataclass
class ComfortLearner:
    """Accumulates override evidence and nudges ``comfort_weight``."""

    configured_weight: float = 5.0
    learned_weight: float = 5.0
    evidence: float = 0.0
    overrides: int = 0
    last_update: datetime | None = None
    history: list[dict[str, Any]] = field(default_factory=list)
    #: The weights are on the currency's own scale (``currency.price_level``), not on the krona's.
    per_currency: bool = True

    # -- evidence -----------------------------------------------------------

    def _decay(self, now: datetime) -> None:
        if self.last_update is None:
            self.last_update = now
            return
        days = utc_elapsed_seconds(now, self.last_update) / 86400.0
        if days <= 0:
            return
        self.evidence *= 0.5 ** (days / EVIDENCE_HALF_LIFE_DAYS)
        self.last_update = now

    def record_override(self, event: OverrideEvent) -> None:
        """Fold a manual override into the accumulated evidence."""
        self._decay(event.when)
        contribution = event.evidence()
        if contribution == 0.0:
            return
        self.evidence += contribution
        self.overrides += 1
        self.history.append(
            {
                "t": event.when.isoformat(),
                "delta_c": round(event.delta_c, 2),
                "indoor_temp": round(event.indoor_temp, 2),
                "planned_setpoint": round(event.planned_setpoint, 2),
                "relative_price": round(event.relative_price, 2),
            }
        )
        del self.history[:-40]
        self._maybe_adjust(event.when)

    def record_quiet_period(
        self,
        now: datetime,
        temperature_span: float,
        comfort_band: float,
        days: float = 1.0,
    ) -> None:
        """Note a stretch with no overrides and a very flat temperature.

        This is the other half of the signal, and it is the half that lets the
        weight come *down*. Without it the learner could only ever ratchet
        upward, since only discomfort produces an override.
        """
        if comfort_band <= 0 or days <= 0:
            return
        if temperature_span > comfort_band * FLAT_PROFILE_BAND_FRACTION:
            return
        self._decay(now)
        # Weak negative evidence: paying to hold a flat profile that nobody
        # ever complained about suggests comfort is over-weighted. Kept much
        # smaller than an override so a fortnight of quiet cannot outweigh a
        # single clear complaint.
        self.evidence -= 0.35 * min(days, 7.0)
        self._maybe_adjust(now)

    def observe_quiet_period(
        self, now: datetime, *, prices: Any, power_schedule: Any, trajectory: Any,
        dt_hours: float, comfort_temp_day: float, min_temp: float, days: float,
    ) -> None:
        """Record a quiet interval only when swinging would have paid for itself."""
        arr = np.asarray(prices, dtype=float) if prices else None
        if arr is None or arr.size == 0:
            return
        mean_price = float(np.mean(arr))
        if mean_price <= 1e-6:
            return
        if float(np.max(arr) - np.min(arr)) / mean_price < 0.15:
            return
        heating_kwh = float(np.sum(np.asarray(power_schedule, dtype=float)) * dt_hours)
        if heating_kwh < 1.0:
            return
        temps = np.asarray(trajectory, dtype=float)
        span = float(np.max(temps) - np.min(temps))
        band = max(0.5, comfort_temp_day - min_temp)
        self.record_quiet_period(now, span, band, days=days)

    # -- adjustment ---------------------------------------------------------

    def _maybe_adjust(self, now: datetime) -> None:
        if abs(self.evidence) < EVIDENCE_THRESHOLD:
            return
        direction = float(np.sign(self.evidence))
        step = LEARNING_RATE * min(abs(self.evidence), 6.0)
        updated = self.learned_weight * (1.0 + direction * step)
        self.learned_weight = float(
            np.clip(updated, COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX)
        )
        # Consume the evidence that produced the move, so the same complaints
        # cannot be spent twice.
        self.evidence -= direction * EVIDENCE_THRESHOLD
        self.last_update = now
        _LOGGER.info(
            "Adjusted learned comfort weight to %.2f (configured %.2f) from "
            "%d recorded overrides",
            self.learned_weight,
            self.configured_weight,
            self.overrides,
        )

    def reset(self) -> None:
        """Return to the configured value and forget the evidence."""
        self.learned_weight = self.configured_weight
        self.evidence = 0.0
        self.overrides = 0
        self.history = []

    # -- reporting / persistence -------------------------------------------

    def weight_in_force(self, learning: bool) -> float:
        """What the plan prices comfort at: the learned weight only while learning is on."""
        return self.effective_weight if learning else self.configured_weight

    @property
    def effective_weight(self) -> float:
        return float(
            np.clip(self.learned_weight, COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX)
        )

    def summary(self) -> ComfortLearning:
        return {
            "configured": round(self.configured_weight, 2),
            "learned": round(self.learned_weight, 2),
            "evidence": round(self.evidence, 2),
            "overrides": self.overrides,
            "recent_overrides": self.history[-10:],
        }

    def as_dict(self) -> dict[str, Any]:
        return {
            "configured_weight": self.configured_weight,
            "learned_weight": self.learned_weight,
            "evidence": self.evidence,
            "overrides": self.overrides,
            "last_update": (
                self.last_update.isoformat() if self.last_update else None
            ),
            "history": self.history[-40:],
            "per_currency": self.per_currency,
        }

    @classmethod
    def from_dict(
        cls, data: dict[str, Any] | None, configured_weight: float, old_scale: bool = False
    ) -> "ComfortLearner":
        """The learner ``data`` holds. ``old_scale`` is the entry's mark on its own weight; a record of that weight outranks it."""
        learner = cls(
            configured_weight=configured_weight, learned_weight=configured_weight, per_currency=not old_scale
        )
        if not isinstance(data, dict):
            return learner
        # The override history and the decay clock are observations, not the
        # estimator: an estimator reset below keeps them, and a bad row costs
        # only itself.
        learner.last_update = stored_instant(data.get("last_update"))
        history = data.get("history")
        if isinstance(history, list):
            learner.history = [h for h in history if _readable_row(h)][-40:]
        raw_configured = data.get("configured_weight")
        stored_configured: float | None = None
        # Narrowing first is not the same function as converting and catching:
        # the two differ on EVERY object `float()` accepts that is not an
        # int/float/str -- buffer types, `Decimal`, `Fraction`, anything with
        # `__float__`, and every numpy scalar bar `np.float64`, which survives
        # only by subclassing `float` (`np.int32` does not subclass `int`).
        # That set is a rule, not a list; do not try to enumerate it.
        # Neither caller reaches it, for two different reasons. The stored one
        # comes back through `json.loads`, whose value domain is
        # dict/list/str/int/float/bool/None, and over that domain the two agree
        # member for member. The snapshot one hands `as_dict()` straight back
        # with no JSON round trip, and is covered instead by
        # `configured_weight` only ever being written from `finite_float` -- a
        # plain `float`. So the precondition that would make these two forms
        # diverge is a numpy scalar reaching that FIELD, not an in-memory
        # caller: that caller already exists and is fine.
        if isinstance(raw_configured, (int, float, str)):
            try:
                stored_configured = float(raw_configured)
            except (TypeError, ValueError, OverflowError):
                stored_configured = None
        # If the user has since changed the configured weight, everything
        # learned against the old one is about a different question.
        if stored_configured is None or abs(stored_configured - configured_weight) > 1e-6:
            return learner
        learner.per_currency = data.get("per_currency") is True
        try:
            weight = float(np.clip(  # the update path's own clip
                float(data.get("learned_weight", configured_weight)), COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX))
            evidence = float(data.get("evidence", 0.0))
            overrides = max(0, int(data.get("overrides", 0)))
        except (TypeError, ValueError, OverflowError):
            return learner
        if weight == _FORMER_MIN:  # under a lower typed weight it was raised by the former bound, not learned
            weight = min(weight, configured_weight)
        learner.learned_weight, learner.evidence, learner.overrides = weight, evidence, overrides
        return learner


def _on_scale(weight: float, level: float) -> float:
    """The weight that costs at ``level`` (``currency.price_level``) what ``weight`` did on the krona's, no further from it than the default."""
    return weight if level == 1.0 else sorted((weight, round(weight / level, 1), DEFAULT_COMFORT_WEIGHT))[1]


def restated(learner: ComfortLearner, level: float) -> ComfortLearner:
    """``learner`` with its weights of before the currency's own scale put on it (#5184)."""
    if learner.per_currency:
        return learner
    return replace(learner, configured_weight=_on_scale(learner.configured_weight, level),
                   learned_weight=_on_scale(learner.learned_weight, level), per_currency=True)


def rolled_back(learner: ComfortLearner, data: dict[str, Any], level: float) -> ComfortLearner:
    """The learner a snapshot's ``data`` holds, over ``learner``'s own configured weight, which a rollback never moves.

    A record of before the currency's own scale is put on it first, so that the
    weight it is matched by means what the one in force does. While ``learner``
    itself is from before, both still wait for :func:`restated`.
    """
    if learner.per_currency and data.get("per_currency") is not True:
        weights = {k: _on_scale(w, level) for k in ("configured_weight", "learned_weight") if (w := finite_float(data.get(k))) is not None}
        data = {**data, **weights, "per_currency": True}
    return ComfortLearner.from_dict(data, learner.configured_weight, not learner.per_currency)


def restated_options(
    options: Mapping[str, Any], config: EntryConfig, weight: float, level: float
) -> dict[str, Any] | None:
    """``options``, which ``config`` is read from, with the restated ``weight`` and without the mark; None where they stand, as at the krona's level."""
    if level == 1.0 or (weight == config.comfort_weight and not config.comfort_weight_old_scale):
        return None
    return {**{k: v for k, v in options.items() if k != CONF_COMFORT_WEIGHT_OLD_SCALE}, CONF_COMFORT_WEIGHT: weight}


#: The fields ``record_override`` writes into one history row, beside its stamp.
_ROW_NUMBERS = ("delta_c", "indoor_temp", "planned_setpoint", "relative_price")


def _readable_row(row: Any) -> bool:
    """Whether a stored history row is one ``record_override`` could have written."""
    if not isinstance(row, dict) or stored_instant(row.get("t")) is None:
        return False
    return all(
        isinstance(v := row.get(k), (int, float)) and not isinstance(v, bool) and np.isfinite(v)
        for k in _ROW_NUMBERS
    )
