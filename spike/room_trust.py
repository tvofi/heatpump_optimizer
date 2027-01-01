"""Whether a room reading is the room: one judgement, for the notice and for every learner (ADR-R13-008).

Pure. When the heat into a zone steps, its air can rise at once by a bounded amount per W/m2 of its floor, whatever the
house weighs or loses: the rest goes into surfaces (ISO 13790: 15.5 W/m2K of floor between them). A reading that jumps
further follows the emitter, a pipe or the air it blows, not the room. Measured per step as the change of the reading's own
trend over the change of the heat; two in three of the last :data:`KEPT` rises, and of as many falls, must pass.
An airing, a stove or the sun hits one direction, or some steps; a light house jumps less.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

SWINGS = "swings_with_heating"
CEILING = 0.14                 # K per W/m2 of floor over an hour: above every true room of the spike with radiators or a floor
CEILING_AIR = 0.21             # the same where the emitter gives all its heat to the air (a fan coil)
CLEAR = 0.85                   # of the ceiling: a standing verdict ends under it
STEP = 0.2                     # a step counts from this share of the zone's mean heat
KEPT, LEAST = 24, 12           # steps kept, and needed, each way
LONGEST_H = 1.05               # a look joins whole intervals up to one hour; a longer one is no look
MEAN_H = 72.0                  # the mean heat's memory


def lower_third(values: list[float]) -> float:
    """What two in three of them pass."""
    return sorted(values)[len(values) // 3]


@dataclass
class Reading:
    """One thermometer's evidence."""

    rises: list[float] = field(default_factory=list)
    falls: list[float] = field(default_factory=list)
    mean: float | None = None                          # W/m2, over MEAN_H
    hours: float = 0.0
    misplaced: bool = False
    looks: list[tuple[float, float, bool]] = field(default_factory=list)   # the last two (reading, heat, dark); not stored

    def jump(self) -> float | None:
        """K per W/m2, the smaller of the rises' and the falls'; None until both have :data:`LEAST`."""
        return min(lower_third(self.rises), lower_third(self.falls)) if min(len(self.rises), len(self.falls)) >= LEAST else None

    def look(self, temp_c: float, heat: float, hours: float, dark: bool, ceiling: float) -> None:
        self.hours = min(MEAN_H, self.hours + hours)
        self.mean = heat if self.mean is None else self.mean + (heat - self.mean) * hours / self.hours
        self.looks.append((temp_c, heat, dark))
        if len(self.looks) < 3:
            return
        (r0, _, d0), (r1, h1, d1), (r2, h2, d2) = self.looks[-3:]
        self.looks = self.looks[-2:]
        step = h2 - h1
        if self.hours < 24.0 or not (d0 and d1 and d2) or abs(step) <= STEP * self.mean:
            return
        kept = self.rises if step > 0 else self.falls
        kept.append((r2 - 2.0 * r1 + r0) / step)
        del kept[:-KEPT]
        seen = self.jump()
        if seen is not None:
            self.misplaced = seen > ceiling * (CLEAR if self.misplaced else 1.0)


@dataclass
class RoomTrust:
    """Every reading the learners take for a room, by entity; a sensor swapped for another starts anew."""

    readings: dict[str, Reading] = field(default_factory=dict)
    _open: dict[str, tuple[float, float]] = field(default_factory=dict)      # entity -> (hours, W h/m2) of the look not closed yet

    def close(self, hours: float | None, seen: Mapping[str, tuple[float | None, float | None]], dark: bool, ceiling: float = CEILING) -> None:
        """One closed interval: entity -> (reading, heat into its zone in W/m2). ``hours`` None, or a value that is None, breaks the run."""
        self.readings = {e: r for e, r in self.readings.items() if e in seen}
        for entity, (temp_c, heat) in seen.items():
            kept = self.readings.setdefault(entity, Reading())
            had, wh = self._open.pop(entity, (0.0, 0.0))
            if hours is None or temp_c is None or heat is None or had + hours > LONGEST_H:
                kept.looks.clear()
            elif had + 2.0 * hours <= LONGEST_H:
                self._open[entity] = had + hours, wh + heat * hours
            else:
                kept.look(temp_c, (wh + heat * hours) / (had + hours), had + hours, dark, ceiling)

    def misplaced(self, entities: Mapping[str, str | None]) -> dict[str, str]:
        """``learning_freeze.Facts.misplaced`` for settings key -> entity."""
        return {k: SWINGS for k, e in entities.items() if e in self.readings and self.readings[e].misplaced}

    def as_dict(self) -> dict[str, Any]:
        return {e: {"rises": r.rises, "falls": r.falls, "mean": r.mean, "hours": r.hours, "misplaced": r.misplaced} for e, r in self.readings.items()}
