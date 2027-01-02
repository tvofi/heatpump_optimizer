"""The slow mean of the moisture indoors, which the mold guard's floor is made from."""
from __future__ import annotations

import math
from typing import Any
from weakref import WeakKeyDictionary

from .const import CONF_INDOOR_HUMIDITY_ENTITY, CONF_INDOOR_HUMIDITY_TEMP_ENTITY, finite_float
from .entry_config import EntryConfig
from .thermal_model import vapor_pressure

#: The time constant of the mean, h: a shower passes, a damp week does not.
MOISTURE_MEAN_HOURS = 24.0


def live_air(reader: Any, config: EntryConfig, room_c: float | None) -> tuple[float, float] | None:
    """The measured indoor relative humidity, %, and the temperature where it is measured, °C; None without both.

    The temperature is ``indoor_humidity_temp_entity``'s, and ``room_c`` where none is set. A frozen sensor would
    hold a raised mold floor forever; with no live reading the floor vanishes instead.
    """
    if not config.indoor_humidity_entity:
        return None
    rh = reader.read(CONF_INDOOR_HUMIDITY_ENTITY, entity_id=config.indoor_humidity_entity).ok_value
    if config.indoor_humidity_temp_entity:
        room_c = reader.read(CONF_INDOOR_HUMIDITY_TEMP_ENTITY, entity_id=config.indoor_humidity_temp_entity).ok_value
    if rh is None or not 0.0 < rh <= 100.0 or room_c is None or not math.isfinite(room_c):
        return None
    return rh, float(room_c)


class MoistureMean:
    """The mean of the indoor vapour pressure, hPa: a plain one over the first day, a slow one after it."""

    def __init__(self) -> None:
        self.e_hpa: float | None = None
        self.at = self.hours = 0.0  # the last reading's time, epoch seconds, and the hours the mean is over

    def take_in(self, air: tuple[float, float] | None, at: float) -> None:
        """Take in a humidity and the temperature beside it (:func:`live_air`); a steady reading leaves the mean as it is."""
        if air is None:
            return
        rh, room_c = air
        e_hpa = vapor_pressure(room_c, rh)
        if self.e_hpa is None:
            self.e_hpa = e_hpa
        elif (gone := max(0.0, at - self.at) / 3600.0) > 0.0:
            self.hours = min(MOISTURE_MEAN_HOURS, self.hours + gone)
            self.e_hpa += min(1.0, gone / self.hours) * (e_hpa - self.e_hpa)
        self.at = at

    def while_read(self, air: tuple[float, float] | None) -> float | None:
        """The mean while the air is read (:func:`live_air`), hPa, the reading itself before a first one is taken in; None
        without a live reading, so no floor stands on an old one."""
        if air is None:
            return None
        return vapor_pressure(air[1], air[0]) if self.e_hpa is None else self.e_hpa

    def kept(self) -> list[float] | None:
        return None if self.e_hpa is None else [self.e_hpa, self.at, self.hours]

    def restore(self, raw: object, now: float) -> None:
        """What a store holds; one written before the mean was kept leaves it to the next readings.

        A time ahead of ``now`` is held to it, or the mean would stand still until the clock had caught up.
        """
        read = [finite_float(v) for v in raw] if isinstance(raw, list) else []
        values = [v for v in read if v is not None]
        if len(values) == len(read) == 3:
            self.e_hpa, self.at, self.hours = values[0], min(values[1], now), min(max(values[2], 0.0), MOISTURE_MEAN_HOURS)


_MEANS: WeakKeyDictionary[Any, MoistureMean] = WeakKeyDictionary()


def mean_of(coord: Any) -> MoistureMean:
    """This coordinator's mean, created on first use and kept in the learners' document."""
    return _MEANS.setdefault(coord, MoistureMean())
