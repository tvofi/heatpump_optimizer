"""Each zone's own share of the house's heat loss, learned from its own thermometer.

``house_heat_loss_scale`` owns the level and is fitted on the first zone, the
one the indoor thermometer reads. Every other zone with a thermometer fits one
ratio on its configured loss: two measurements, two unknowns, so neither takes
the other's error. The conductance between zones is declared and never fitted.

Pure: values in, values out. The coordinator asks the freeze question, replays
the interval, applies and saves.
"""
from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from typing import Any, NamedTuple

import numpy as np

from .const import (
    CONF_LOWER_FLOOR_TEMP_ENTITY, DEFAULT_LOWER_FLOOR_LOSS_RATIO, LOWER_FLOOR_LOSS_RATIO_MAX, LOWER_FLOOR_LOSS_RATIO_MIN,
)
from .fabric_learning import HOUSE_LOSS_ALPHA, HOUSE_LOSS_MIN_DELTA, LEARNER_TRUST_REGION, loss_residual_rejected
from .thermal_model import ThermalParameters, ThermalState, is_sunlit_interval, learner_newton_step

#: The second zone's id on a house without configured groups (``zone_groups.legacy_zone_groups``).
LOWER = "lower"


class Split(NamedTuple):
    """One zone's learned ratio on its configured loss, and the samples behind it."""

    ratio: float = DEFAULT_LOWER_FLOOR_LOSS_RATIO
    samples: int = 0


class SplitZone(NamedTuple):
    """A zone whose ratio can be measured: its loss, its mass and its temperature's place in a state."""

    zone_id: str
    base_u: float
    capacity: float
    sensor_key: str

    def air_c(self, state: ThermalState) -> float:
        return state.lower_floor_temperature


def split_zones(params: ThermalParameters, config: Any) -> tuple[SplitZone, ...]:
    """The zones after the first that have their own thermometer: none, or the lower floor."""
    if not params.two_zone_enabled or not config.lower_floor_temp_entity:
        return ()
    return (SplitZone(LOWER, params.lower_floor_heat_loss, params.lower_floor_thermal_mass, CONF_LOWER_FLOOR_TEMP_ENTITY),)


def clipped(ratio: float) -> float:
    return float(np.clip(ratio, LOWER_FLOOR_LOSS_RATIO_MIN, LOWER_FLOOR_LOSS_RATIO_MAX))


def measurable(zones: Sequence[SplitZone], opening: ThermalState) -> tuple[SplitZone, ...]:
    """The zones a dark interval opened far enough above the outdoor temperature to fit."""
    if is_sunlit_interval(opening.solar_radiation):
        return ()
    return tuple(z for z in zones if not z.air_c(opening) - opening.outdoor_temperature < HOUSE_LOSS_MIN_DELTA)


def fold_splits(
    zones: Sequence[SplitZone], held: Mapping[str, Split], scale: float,
    opening: ThermalState, observed: ThermalState, predicted: ThermalState, dt_h: float,
) -> Iterator[tuple[str, Split, float, float]]:
    """``(zone, new split, residual, target ratio)`` of each zone the interval teaches."""
    for zone in zones:
        residual = zone.air_c(observed) - zone.air_c(predicted)
        if not np.isfinite(residual) or loss_residual_rejected(residual, f"{zone.zone_id} floor loss"):
            continue
        was = held.get(zone.zone_id, Split())
        step = learner_newton_step(
            was.ratio, zone.base_u * scale, zone.capacity, residual,
            zone.air_c(opening) - opening.outdoor_temperature, dt_h,
            trust_region=LEARNER_TRUST_REGION, alpha=HOUSE_LOSS_ALPHA)
        if step is not None:
            yield zone.zone_id, Split(clipped(step[1]), was.samples + 1), residual, step[0]
