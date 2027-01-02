"""What a home loses by each sensor it has not added: the one list every surface reads, in the order they help.

The order is measured (``dev/audit/harnesses/r13_input_worth.py``): kinds of house run against a house the plan does
not know in full, with every sensor and with each taken away. What a missing one costs is electricity plus comfort at
the plan's own comfort price, so money and comfort stand in one order. ``MEASURED`` rows are placed by that run,
``ESTIMATED`` ones by what the program does without them. Which settings are mandatory is ``setting_ranges``' to say.
"""
from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from typing import Any, Final, NamedTuple

from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_HOUSE_POWER_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_ROOM_TEMPERATURE_ENTITIES,
    EMITTER_FLOOR,
)
from .emitters import zone_entries
from .entry_config import EntryConfig
from .thermal_model import ThermalParameters, dhw_enabled_from_config, learner_unmetered, probe_install

MOST, SOME, LITTLE = "most", "some", "little"
MEASURED, ESTIMATED = "measured", "estimated"


class House(NamedTuple):
    """What a row's gate reads."""

    config: Mapping[str, Any]
    params: ThermalParameters


def _always(house: House) -> bool:
    return True


class Input(NamedTuple):
    """One optional sensor: where it stands in the order, and what a home that could use it loses without it."""

    key: str
    gain: str
    basis: str
    loses: str  # English, worded by topology's language tables
    helps: Callable[[House], bool] = _always


#: In the order they help. A sensor that helps more on one kind of plant than another has a row for each.
INPUTS: Final = (
    Input(CONF_INDOOR_TEMP_ENTITY, MOST, MEASURED, "The plan cannot see whether the house is warm or cold.",
          lambda h: not h.config.get(CONF_ROOM_TEMPERATURE_ENTITIES)),
    Input(CONF_POWER_ENTITY, MOST, MEASURED, "How fast the house loses heat is not learned.",
          lambda h: learner_unmetered(h.config) is not None),
    Input(CONF_DHW_TEMP_ENTITY, MOST, MEASURED, "The plan guesses how hot the tank is, and the hot water can run out.",
          lambda h: dhw_enabled_from_config({**h.config, CONF_DHW_TEMP_ENTITY: None})
          and not (h.params.one_store and h.config.get(CONF_BUFFER_TANK_TEMP_ENTITY))),
    Input(CONF_BUFFER_TANK_TEMP_ENTITY, SOME, MEASURED, "The heat held in the buffer tank is guessed.",
          lambda h: h.params.buffer_is_store),
    Input(CONF_OUTDOOR_TEMP_ENTITY, SOME, MEASURED, "The plan uses the forecast, which can be degrees off at your house."),
    Input(CONF_LOWER_FLOOR_TEMP_ENTITY, SOME, MEASURED, "The lower floor is planned at the main room's temperature.",
          lambda h: h.params.two_zone_enabled),
    Input(CONF_FLOOR_RETURN_TEMP_ENTITY, SOME, MEASURED, "The heat held in the floor is guessed.",
          lambda h: any(one.kind in (EMITTER_FLOOR,) for zone in zone_entries(h.params) for one in zone)),
    Input(CONF_HOUSE_POWER_ENTITY, SOME, ESTIMATED, "The plan cannot keep the house under its power peak.",
          lambda h: EntryConfig.from_mapping(h.config).peak_tariff_enabled),
    Input(CONF_POWER_ENTITY, LITTLE, MEASURED, "The pump's efficiency is not learned, and no saving can be measured.",
          lambda h: learner_unmetered(h.config) is None and not probe_install(h.config).measured_power),
)


def missing(config: Mapping[str, Any]) -> list[Input]:
    """The sensors this home could use and has not added, the one that helps most first."""
    house = House(config, ThermalParameters.from_config(dict(config)))
    return [row for row in INPUTS if not config.get(row.key) and row.helps(house)]


def offered(keys: Collection[str]) -> list[Input]:
    """The same order over a page's own fields, before the home is known: each sensor once, where it can help most."""
    return [row for at, row in enumerate(INPUTS) if row.key in keys and row.key not in {before.key for before in INPUTS[:at]}]
