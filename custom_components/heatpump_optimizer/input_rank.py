"""What a home loses by each sensor it has not added: the one list every surface reads, in the order they help.

The order is measured (``dev/audit/harnesses/r13_input_worth.py``): kinds of house run against a house the plan does
not know in full, with every sensor and with each taken away. What a missing one costs is electricity plus comfort at
the plan's own comfort price, so money and comfort stand in one order. ``MEASURED`` rows are placed by that run,
``ESTIMATED`` ones by what a switched-on feature relies on. Which settings are mandatory is ``setting_ranges``' to say.
"""
from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from typing import Any, Final, NamedTuple
from weakref import WeakKeyDictionary

from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_BUFFER_TANK_VOLUME,
    CONF_BUILDING_PRESET_ENABLED,
    CONF_COMPRESSOR_FREQ_SENSOR,
    CONF_DHW_ENABLED,
    CONF_DHW_TEMP_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_HOUSE_POWER_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_EMITTER,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_ROOM_TEMPERATURE_ENTITIES,
    CONF_TWO_ZONE_MODE,
    CONF_UPPER_EMITTER,
    CONF_ZONE_EMITTERS,
    EMITTER_FLOOR,
    TWO_ZONE_MODE_AUTO,
)
from .emitters import zone_entries
from .entry_config import EntryConfig
from .thermal_model import ThermalParameters, dhw_enabled_from_config, learner_unmetered, probe_install
from .wood_fuel import wood_furnace_on

NEEDED, MOST, SOME, LITTLE = "needed", "most", "some", "little"
GAINS: Final = (NEEDED, MOST, SOME, LITTLE)
MEASURED, ESTIMATED = "measured", "estimated"


class House(NamedTuple):
    """What a row's gate reads; ``deferred`` is true when later setup questions are still open."""

    config: Mapping[str, Any]
    params: ThermalParameters
    deferred: bool = False


def _always(house: House) -> bool:
    return True


def _house_meter_needed(house: House) -> bool:
    cfg = EntryConfig.from_mapping(house.config)
    return cfg.peak_tariff_enabled or (cfg.fuse_guard_enabled and cfg.fuse_kw() is not None)


def _buffer_needed(house: House) -> bool:
    return (
        wood_furnace_on(house.config)
        and not house.params.two_tank_modelled
        and not (house.params.one_store and bool(house.config.get(CONF_DHW_TEMP_ENTITY)))
    )


def _indoor_helps(house: House) -> bool:
    return not house.config.get(CONF_ROOM_TEMPERATURE_ENTITIES) and not (
        house.params.zone_groups and house.params.zone_groups[0].sensor_entity
    )


def _freq_helps(house: House) -> bool:
    return (
        learner_unmetered(house.config) is not None
        and learner_unmetered({**house.config, CONF_COMPRESSOR_FREQ_SENSOR: "sensor._"}) is None
    )


def _dhw_helps(house: House) -> bool:
    if house.params.one_store and house.config.get(CONF_BUFFER_TANK_TEMP_ENTITY):
        return False
    return dhw_enabled_from_config({**house.config, CONF_DHW_TEMP_ENTITY: None}) or (
        house.deferred and CONF_DHW_ENABLED not in house.config
    )


def _buffer_store_helps(house: House) -> bool:
    return house.params.buffer_is_store or (
        house.deferred
        and CONF_BUFFER_TANK_VOLUME not in house.config
        and not house.config.get(CONF_BUILDING_PRESET_ENABLED, False)
    )


def _lower_floor_helps(house: House) -> bool:
    return house.params.two_zone_enabled or (
        house.deferred and house.config.get(CONF_TWO_ZONE_MODE, TWO_ZONE_MODE_AUTO) == TWO_ZONE_MODE_AUTO
    )


def _floor_return_helps(house: House) -> bool:
    if any(one.kind == EMITTER_FLOOR for zone in zone_entries(house.params) for one in zone):
        return True
    return (
        house.deferred
        and not house.params.zone_groups
        and not house.config.get(CONF_BUILDING_PRESET_ENABLED, False)
        and not any(key in house.config for key in (CONF_UPPER_EMITTER, CONF_LOWER_EMITTER, CONF_ZONE_EMITTERS))
    )


def _unmetered_power_alone(house: House) -> bool:
    return learner_unmetered(house.config) is not None and not _freq_helps(house)


def _metered_power_no_cop(house: House) -> bool:
    return (
        learner_unmetered(house.config) is None
        and not probe_install(house.config).measured_power
        and not probe_install(house.config).cop_measured(False)
    )


def _metered_power_with_cop(house: House) -> bool:
    return (
        learner_unmetered(house.config) is None
        and not probe_install(house.config).measured_power
        and probe_install(house.config).cop_measured(False)
    )


class Input(NamedTuple):
    """One optional sensor: where it stands in the order, and what a home that could use it loses without it."""

    key: str
    gain: str
    basis: str
    loses: str  # English, worded by topology's language tables
    helps: Callable[[House], bool] = _always


#: In the order they help. Each row is distinct by key after ``missing`` keeps the first matching row.
INPUTS: Final = (
    Input(
        CONF_HOUSE_POWER_ENTITY, NEEDED, ESTIMATED,
        "The plan does not see what the rest of the house draws.",
        _house_meter_needed,
    ),
    Input(
        CONF_BUFFER_TANK_TEMP_ENTITY, NEEDED, ESTIMATED,
        "With a wood furnace, a fire earns no credit in the plan without this probe.",
        _buffer_needed,
    ),
    Input(
        CONF_INDOOR_TEMP_ENTITY, MOST, MEASURED,
        "The plan cannot see whether the house is warm or cold.",
        _indoor_helps,
    ),
    Input(
        CONF_POWER_ENTITY, MOST, MEASURED,
        "How fast the house loses heat is not learned (a compressor frequency sensor is enough instead).",
        _freq_helps,
    ),
    Input(
        CONF_POWER_ENTITY, MOST, MEASURED,
        "How fast the house loses heat is not learned.",
        _unmetered_power_alone,
    ),
    Input(
        CONF_COMPRESSOR_FREQ_SENSOR, MOST, MEASURED,
        "How fast the house loses heat is not learned (a power meter is enough instead).",
        _freq_helps,
    ),
    Input(
        CONF_DHW_TEMP_ENTITY, MOST, MEASURED,
        "If the pump heats your hot water, the plan guesses how hot the tank is, and the hot water can run out.",
        _dhw_helps,
    ),
    Input(
        CONF_BUFFER_TANK_TEMP_ENTITY, SOME, MEASURED,
        "If you have a buffer tank used as a store, the heat held in it is guessed.",
        _buffer_store_helps,
    ),
    Input(
        CONF_OUTDOOR_TEMP_ENTITY, SOME, MEASURED,
        "The plan uses the forecast, which can be degrees off at your house.",
    ),
    Input(
        CONF_LOWER_FLOOR_TEMP_ENTITY, SOME, MEASURED,
        "If the house has two floors, the lower floor is planned at the main room's temperature.",
        _lower_floor_helps,
    ),
    Input(
        CONF_POWER_ENTITY, LITTLE, MEASURED,
        "The pump's efficiency is not learned, and no saving can be measured.",
        _metered_power_no_cop,
    ),
    Input(
        CONF_POWER_ENTITY, LITTLE, MEASURED,
        "No saving can be measured.",
        _metered_power_with_cop,
    ),
    Input(
        CONF_FLOOR_RETURN_TEMP_ENTITY, LITTLE, MEASURED,
        "If a zone has floor heating, the heat held in the floor is guessed (use the floor loop's own return, not the pump's).",
        _floor_return_helps,
    ),
)

_RANKED_KEYS: Final = frozenset(row.key for row in INPUTS)


def missing(
    config: Mapping[str, Any],
    params: ThermalParameters,
    page: Collection[str] = (),
    *,
    all_absent: bool = False,
) -> list[Input]:
    """The sensors this home could use and has not added, the one that helps most first.

    Keeps the first matching row per key (so ``needed`` supersedes ``some`` and ``most`` supersedes ``little``).
    With ``page``, filters to that page's fields and treats unanswered later setup questions as open.
    With ``all_absent``, evaluates every ranked sensor as if none were configured (for first-steps guidance).
    """
    check_cfg = {**config, **{key: None for key in _RANKED_KEYS}} if all_absent else config
    house = House(check_cfg, params, deferred=bool(page))
    seen: set[str] = set()
    out: list[Input] = []
    for row in INPUTS:
        if (page and row.key not in page) or row.key in seen:
            continue
        if (all_absent or not config.get(row.key)) and row.helps(house):
            seen.add(row.key)
            out.append(row)
    return out


_CACHE: WeakKeyDictionary[Any, tuple[tuple[Input, ...], ThermalParameters]] = WeakKeyDictionary()


def cache(owner: Any, config: Mapping[str, Any], params: ThermalParameters) -> tuple[Input, ...]:
    """Compute and store ``missing(config, params)`` once per coordinator load."""
    rows = tuple(missing(config, params))
    _CACHE[owner] = (rows, params)
    return rows


def cached(owner: Any) -> tuple[tuple[Input, ...], ThermalParameters]:
    """Return the cached ``(rows, params)`` for ``owner``."""
    return _CACHE[owner]
