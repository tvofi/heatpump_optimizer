"""Whether a room reading is the room: one judgement, for the notice and for every learner (ADR-R13-008).

Pure. When the heat into a zone steps, its air can rise within the hour by a bounded amount per W/m2 of its floor, whatever
the house weighs or loses: the rest goes into the surfaces (ISO 13790: 15.5 W/m2K of floor between them). A reading that
jumps further follows the emitter, a pipe or the air it blows, not the room. Two in three of the last :data:`KEPT` rises,
and of as many falls, must pass: an airing, a stove or the sun spoils some steps or one direction, a light house jumps less.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

SWINGS = "swings_with_heating"
CEILING = 0.14                 # K per W/m2 of floor in an hour; the highest true room of the spike with radiators or a floor 0.13
CEILING_AIR = 0.21             # the same where the emitter gives all its heat to the air (a fan coil): 0.174
CLEAR = 0.85                   # of the ceiling: a standing verdict ends under it
KEPT, LEAST = 24, 12           # steps kept, and needed, each way
BIG, STEADY = 0.5, 0.25        # of the mean heat: a heat step that counts, and how still the heat stands for the hour on each side
BIG_WATER = 0.2                # a buffer spreads the steps: two reads of its water an hour apart
SHORTEST_H, LONGEST_H = 0.75, 1.05   # the hour on each side is a whole number of intervals between these
MEAN_H, FIRST_H = 72.0, 24.0   # the mean heat's memory; no step is read before the second


@dataclass(frozen=True)
class Look:
    """One closed interval: what the reading ended at and the heat into its zone, W/m2."""

    hours: float
    temp_c: float
    heat: float                # the interval's mean; of ``water``, what the water at its end gives by the mean heat
    dark: bool
    water: bool = False


def lower_third(values: list[float]) -> float:
    """What two in three of them pass."""
    return sorted(values)[len(values) // 3]


@dataclass
class Reading:
    """One thermometer's evidence."""

    rises: list[float] = field(default_factory=list)
    falls: list[float] = field(default_factory=list)
    mean: float = 0.0
    hours: float = 0.0
    misplaced: bool = False
    looks: list[Look] = field(default_factory=list)      # the last two hours; not stored

    def jump(self) -> float | None:
        """K per W/m2, the smaller of the rises' and the falls'; None until both have :data:`LEAST`."""
        return min(lower_third(self.rises), lower_third(self.falls)) if min(len(self.rises), len(self.falls)) >= LEAST else None

    def see(self, look: Look | None, ceiling: float) -> None:
        if look is None:                                 # an interval that is no evidence breaks the run
            self.looks.clear()
            return
        self.hours = min(MEAN_H, self.hours + look.hours)
        self.mean += (look.heat - self.mean) * look.hours / self.hours
        n = max(1, round(1.0 / look.hours))
        self.looks = [*self.looks, look][-(2 * n + 1):]
        if n < 2 or len(self.looks) <= 2 * n or self.hours < FIRST_H:   # one interval an hour cannot show that the heat stood still
            return
        first, before, after = self.looks[0], self.looks[1:n + 1], self.looks[n + 1:]
        spans = [sum(x.hours for x in side) for side in (before, after)]
        if not (SHORTEST_H <= min(spans) and max(spans) <= LONGEST_H and first.dark and before[-1].dark and after[-1].dark):
            return
        if look.water:
            step, counts = after[-1].heat - before[-1].heat, BIG_WATER * self.mean
        else:
            step, counts = (sum(x.heat for x in after) - sum(x.heat for x in before)) / n, BIG * self.mean
            if max(max(x.heat for x in side) - min(x.heat for x in side) for side in (before, after)) > STEADY * self.mean:
                return
        if abs(step) <= counts or self.mean <= 0.0:
            return
        kept = self.rises if step > 0 else self.falls
        kept.append((after[-1].temp_c - 2.0 * before[-1].temp_c + first.temp_c) / step / spans[1])
        del kept[:-KEPT]
        if look.water:
            self.looks = self.looks[n:]                  # one step an hour, not one an interval
        seen = self.jump()
        if seen is not None:
            self.misplaced = seen > ceiling * (CLEAR if self.misplaced else 1.0)


@dataclass
class RoomTrust:
    """Every reading the learners take for a room, by entity; a sensor swapped for another starts anew."""

    readings: dict[str, Reading] = field(default_factory=dict)

    def close(self, seen: Mapping[str, tuple[Look | None, float]]) -> bool:
        """One closed interval, entity -> (its look, its zone's ceiling). Whether a verdict began: what such a reading taught goes."""
        self.readings = {e: self.readings.get(e, Reading()) for e in seen}
        stood = {e for e, r in self.readings.items() if r.misplaced}
        for entity, (look, ceiling) in seen.items():
            self.readings[entity].see(look, ceiling)
        return any(r.misplaced and e not in stood for e, r in self.readings.items())

    def misplaced(self, entities: Mapping[str, str | None]) -> dict[str, str]:
        """``learning_freeze.Facts.misplaced`` for settings key -> entity."""
        return {k: SWINGS for k, e in entities.items() if e in self.readings and self.readings[e].misplaced}

    def as_dict(self) -> dict[str, Any]:
        return {e: {"rises": r.rises, "falls": r.falls, "mean": r.mean, "hours": r.hours, "misplaced": r.misplaced} for e, r in self.readings.items()}

    def load(self, stored: Any) -> None:
        """The stored form; absent (a home from v12.0.0) or damaged is no evidence yet."""
        try:
            self.readings = {str(e): Reading([float(x) for x in v["rises"]][-KEPT:], [float(x) for x in v["falls"]][-KEPT:], float(v["mean"]), float(v["hours"]), v["misplaced"] is True)
                             for e, v in (stored or {}).items()}
        except (AttributeError, KeyError, TypeError, ValueError):
            self.readings = {}
