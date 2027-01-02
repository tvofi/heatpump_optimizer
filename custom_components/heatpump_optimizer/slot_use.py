"""When anything stands on an optional sensor slot.

A setup keeps the entities of a function that is switched off, or that the house
does not have, and the answer to "does a dead one matter" used to be given at each
read, by some and not by others: a house without hot water was told its tank sensor
was missing. :data:`SLOT_IN_USE` is the one answer, by slot; the reader's problem
record, the price-unit notices and the export price ask it.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, Final

from . import grid_fee, mixing_valve
from .const import (
    CONF_BUFFER_ROOM_TEMP_ENTITY,
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_DHW_INLET_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_GRID_FEE_ENTITY,
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY,
    CONF_HYBRID_SOURCE_COST_ENTITY,
    CONF_HYBRID_SOURCE_ENABLED,
    CONF_INDOOR_HUMIDITY_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_MIXING_VALVE_TARGET_ENTITY,
    CONF_PRICE_ENTITY,
    CONF_PV_EXPORT_PRICE_ENTITY,
    CONF_PV_FORECAST_ENTITIES,
    CONF_PV_PRODUCTION_ENTITY,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    PRICE_SOURCE_ENTITY,
)
from .entry_config import EntryConfig, declared_modulation, dhw_enabled_from_config, two_zone_from_config
from .wood_fuel import wood_furnace_on



def _fire_watched(c: EntryConfig) -> bool:
    """Whether the detector of an outside fire runs: its own switch, in a house with a furnace."""
    return wood_furnace_on(c) and c.external_heat_detection_enabled


#: When a failing reading of an optional slot is a fault of the house: while something stands on it. A slot
#: absent here always counts. The reading itself is delivered whatever this says, so a wrong row can hide a
#: notice and never a sensor: a probe of a switched-off function goes on feeding the value it shows.
SLOT_IN_USE: Final[Mapping[str, Callable[[EntryConfig], bool]]] = {
    CONF_PRICE_ENTITY: lambda c: c.price_source == PRICE_SOURCE_ENTITY,
    CONF_PV_EXPORT_PRICE_ENTITY: lambda c: c.pv_enabled,
    CONF_PV_PRODUCTION_ENTITY: lambda c: c.pv_enabled,
    CONF_PV_FORECAST_ENTITIES: lambda c: c.pv_enabled,
    CONF_GRID_FEE_ENTITY: grid_fee.reads_entity,
    CONF_HYBRID_SOURCE_COST_ENTITY: lambda c: bool(c.get(CONF_HYBRID_SOURCE_ENABLED)),
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: lambda c: bool(c.get(CONF_HYBRID_SOURCE_ENABLED)),
    CONF_DHW_INLET_ENTITY: dhw_enabled_from_config,
    # The tank's own rise is evidence of a fire, hot water planned or not.
    CONF_DHW_TEMP_ENTITY: lambda c: dhw_enabled_from_config(c) or _fire_watched(c),
    CONF_EXTERNAL_HEAT_ENTITY: _fire_watched,
    CONF_WOOD_TANK_TOP_ENTITY: wood_furnace_on,
    CONF_WOOD_TANK_BOTTOM_ENTITY: wood_furnace_on,
    # The tank is modelled for two floors, for several zone groups and behind a valve, and loses its heat to this room.
    CONF_BUFFER_ROOM_TEMP_ENTITY: lambda c: bool(c.buffer_tank_temp_entity) or mixing_valve.buffer_modelled(
        len(c.zone_groups) > 1 if c.zone_groups else two_zone_from_config(c), c.get(CONF_MIXING_VALVE_MODE)),
    CONF_INDOOR_HUMIDITY_ENTITY: lambda c: c.mold_guard_enabled,
    CONF_MIXING_VALVE_TARGET_ENTITY: lambda c: mixing_valve.is_throttling(c.get(CONF_MIXING_VALVE_MODE)),
    CONF_LOWER_FLOOR_TEMP_ENTITY: two_zone_from_config,
    # The number is the one a modulating pump is driven on; what the pump reports has a slot of its own.
    CONF_COMPRESSOR_FREQ_ENTITY: lambda c: declared_modulation(c) is not False,
}


def slot_in_use(config: Mapping[str, Any], key: str) -> bool:
    """Whether anything in the configured house stands on the optional slot ``key`` (:data:`SLOT_IN_USE`)."""
    row = SLOT_IN_USE.get(key)
    return row is None or row(EntryConfig.from_mapping(config))
