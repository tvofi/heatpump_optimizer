"""The slow mean of the moisture indoors, which the mold guard's floor is made from."""
from __future__ import annotations

import math
from typing import Any

from .const import CONF_INDOOR_HUMIDITY_ENTITY, finite_float
from .entry_config import EntryConfig
from .thermal_model import vapor_pressure

#: The time constant of the mean, h: a shower passes, a damp week does not.
MOISTURE_MEAN_HOURS = 24.0


def live_humidity(reader: Any, config: EntryConfig) -> float | None:
    """The measured indoor relative humidity, %, or None.

    A frozen sensor would hold a raised mold floor forever; with no live reading the floor vanishes instead.
    """
    if not config.indoor_humidity_entity:
        return None
    value = reader.read(CONF_INDOOR_HUMIDITY_ENTITY, entity_id=config.indoor_humidity_entity).ok_value
    return value if value is not None and 0.0 < value <= 100.0 else None


class MoistureMean:
    """The mean of the indoor vapour pressure, hPa: a plain one over the first day, a slow one after it."""

    def __init__(self) -> None:
        self.e_hpa: float | None = None
        self.at = self.hours = 0.0  # the last reading's time, epoch seconds, and the hours the mean is over

    def take_in(self, rh: float | None, room_c: float | None, at: float) -> None:
        """Take in a humidity and the temperature beside it; a steady reading leaves the mean as it is."""
        if rh is None or room_c is None or not math.isfinite(room_c):
            return
        e_hpa = vapor_pressure(float(room_c), rh)
        if self.e_hpa is None:
            self.e_hpa = e_hpa
        elif (gone := max(0.0, at - self.at) / 3600.0) > 0.0:
            self.hours = min(MOISTURE_MEAN_HOURS, self.hours + gone)
            self.e_hpa += min(1.0, gone / self.hours) * (e_hpa - self.e_hpa)
        self.at = at

    def kept(self) -> list[float] | None:
        return None if self.e_hpa is None else [self.e_hpa, self.at, self.hours]

    def restore(self, raw: object) -> None:
        """What a store holds; one written before the mean was kept leaves it to the next readings."""
        if isinstance(raw, list) and len(raw) == 3 and None not in (values := [finite_float(v) for v in raw]):
            self.e_hpa, self.at, self.hours = values
