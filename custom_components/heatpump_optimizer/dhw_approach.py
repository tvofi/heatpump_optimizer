"""The hot-water approach learned per install: minutes from a hot-water entry to supply above the tank.

R11-OUTSIDE-DHW-APPROACH-LEARNER (design note d3 of the hot-water short-charge
group; Bankaifan's 60 s series, #3529). On a pump entering hot water with its
supply below the tank, the charge heats the tank sensor only once the supply
passes it, so a hot-water leg served for the configured minimum can end
before it does. The learned approach **raises** the hot-water leg minimum
(``duty_legs.entry_rule``), never lowers it, and is capped at one plan step.
It measures the approach to the tank sensor, not to delivered heat.

Pure: no Home Assistant object. ``duty_switch`` hears the mode writes and
passes, opens an :class:`Episode` and books its :class:`Approach` sample.

**Estimate.** The product-limit (Kaplan-Meier) median over the last
:data:`WINDOW` kept samples. A passed leg is an event at its approach. A leg
left before the pass is right-censored at its duration. It is kept only where
it ran at least the minimum served at its entry; a shorter one ended for
another reason, and is tallied. The estimate needs :data:`GATE_KEPT` kept
samples, and one pass until the install has once raised
(:attr:`Approach.raised`, persisted). So censored evidence alone never raises
a fresh install. Once raised, a window of legs cut at the learned minimum
before the pass is the evidence the learner exists for. The window adapts: evicting a long pass lowers the
estimate, so it is not monotone over time. A supply sensor that stops
reporting below the tank reads as a long approach, bounded by the cap.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from datetime import datetime, timedelta
from typing import Any, NamedTuple

from .drift import utc_elapsed_seconds, utc_instant, utc_shift
from .duty_legs import LEG_MIN_MAX_MINUTES

#: Kept samples the estimate reads: the newest, the oldest evicted first.
WINDOW = 10
#: Kept samples below which the estimate is 0.
GATE_KEPT = 3
#: Load bounds: a duration or a tally past these was not written here.
_MINUTES_MAX = 1440.0
_TALLY_MAX = 10**9


class Sample(NamedTuple):
    """One kept leg: its minutes, whether the supply passed the tank, whether it was entered from a stop."""

    minutes: float
    passed: bool
    from_stop: bool


def km_median(samples: tuple[Sample, ...]) -> float:
    """The product-limit median of ``samples``, passes as events, the rest right-censored.

    The first pass time with survival below 0.5; at exactly 0.5 with a later
    pass, the midpoint of the two; where survival never falls below 0.5, the
    largest kept duration, a lower bound. No sample reads 0.
    """
    times = sorted({s.minutes for s in samples if s.passed})
    survival, half = Fraction(1), Fraction(1, 2)  # exact: a count ratio meets 0.5 without rounding
    for i, t in enumerate(times):
        events = sum(1 for s in samples if s.passed and s.minutes == t)
        survival *= 1 - Fraction(events, sum(1 for s in samples if s.minutes >= t))
        if survival < half:
            return t
        if survival == half and i + 1 < len(times):
            return (t + times[i + 1]) / 2.0
    return max((s.minutes for s in samples), default=0.0)


def estimate(samples: tuple[Sample, ...], raised: bool) -> float:
    """The learned approach in ``[0, LEG_MIN_MAX_MINUTES]``; 0 below the gate."""
    if len(samples) < GATE_KEPT or not (raised or any(s.passed for s in samples)):
        return 0.0
    return float(min(km_median(samples), LEG_MIN_MAX_MINUTES))


@dataclass
class Approach:
    """One install's kept samples, its raised flag and the tally of legs ended short of their minimum."""

    samples: tuple[Sample, ...] = ()
    raised: bool = False
    short: int = 0

    @property
    def minutes(self) -> float:
        return estimate(self.samples, self.raised)

    @property
    def empty(self) -> bool:
        return not (self.samples or self.raised or self.short)

    def book_leg(self, minutes: float, passed: bool, from_stop: bool, served: float) -> None:
        """Book one closed leg: a kept sample, or the tally of legs ended short of their minimum."""
        if not passed and minutes < served:
            self.short += 1
            return
        self.samples = (*self.samples, Sample(float(minutes), passed, from_stop))[-WINDOW:]
        self.raised = self.raised or self.minutes > 0.0

    def stored(self) -> dict[str, Any]:
        return {"samples": [list(s) for s in self.samples], "raised": self.raised, "short": self.short}

    @classmethod
    def from_stored(cls, raw: Any) -> "Approach":
        """The stored record, or an empty one on any shape or bound it could not have written."""
        if raw is None or not (
                isinstance(raw, dict) and set(raw) == {"samples", "raised", "short"}
                and isinstance(raw["raised"], bool) and _tally(raw["short"])
                and isinstance(raw["samples"], list) and len(raw["samples"]) <= WINDOW
                and all(_sample(s) for s in raw["samples"])):
            return cls()
        return cls(tuple(Sample(float(m), p, f) for m, p, f in raw["samples"]), raw["raised"], raw["short"])


def _tally(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= _TALLY_MAX


def _sample(row: Any) -> bool:
    return (isinstance(row, list) and len(row) == 3 and isinstance(row[0], (int, float))
            and not isinstance(row[0], bool) and math.isfinite(row[0]) and 0.0 < row[0] <= _MINUTES_MAX
            and isinstance(row[1], bool) and isinstance(row[2], bool))


@dataclass(frozen=True)
class Episode:
    """An open hot-water leg: its entry, whether from a stop, and the minimum it was served."""

    at: datetime
    from_stop: bool
    served: float


def source_stamp(when: datetime, age_minutes: float | None, polls: bool) -> datetime | None:
    """When a reading was taken: a polling source's report, an on-change source's held value now.

    A source never seen re-reporting sends only changes, so its held value is
    current at ``when``. An age ahead of the reading clock is unknowable.
    """
    if not polls:
        return when
    if age_minutes is None or not math.isfinite(age_minutes) or age_minutes < 0.0:
        return None
    return utc_shift(when, -timedelta(minutes=age_minutes))


def passed_minutes(ep: Episode, when: datetime, supply: tuple[float | None, float | None, bool],
                   tank: tuple[float | None, float | None, bool]) -> float | None:
    """Minutes from the entry to the comparison closing ``ep`` passed, or ``None``.

    ``supply`` and ``tank`` are each ``(°C, age minutes, seen polling)``. The
    comparison is stamped at the later of the two readings' stamps; one
    stamped at or before the entry is not a close, whatever its values.
    """
    supply_c, tank_c = supply[0], tank[0]
    if supply_c is None or tank_c is None or supply_c <= tank_c:
        return None
    supply_at, tank_at = source_stamp(when, supply[1], supply[2]), source_stamp(when, tank[1], tank[2])
    if supply_at is None or tank_at is None:
        return None
    minutes = utc_elapsed_seconds(max(supply_at, tank_at, key=utc_instant), ep.at) / 60.0
    return minutes if minutes > 0.0 else None
