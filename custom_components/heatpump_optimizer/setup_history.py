"""The one recorder reader, and the setup check's evidence from it."""
from __future__ import annotations

import logging
from collections.abc import Sequence
from datetime import datetime, timedelta
from functools import partial
from typing import Any

import numpy as np
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder import history as recorder_history
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from . import const, issues, mixing_valve, process_plant, pump_mode
from .entry_config import EntryConfig
from .inputs import is_flag_domain, normalize_temperature_c, parse_bool, plausible_c, state_power_kw, state_unit
from .setup_check import FITS, QUESTION, SAMPLE_H, Evidence, review
from .thermal_model import ThermalParameters, declared_modulation

_LOGGER = logging.getLogger(__name__)

SPAN = timedelta(days=10)
_TEMPERATURES = {
    "pump_supply": const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    "pump_return": const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    "loop_supply": const.CONF_HOUSE_SUPPLY_TEMP_ENTITY,
    "loop_return": const.CONF_FLOOR_RETURN_TEMP_ENTITY,
    "buffer": const.CONF_BUFFER_TANK_TEMP_ENTITY,
    "hot_water": const.CONF_DHW_TEMP_ENTITY,
    "indoor": const.CONF_INDOOR_TEMP_ENTITY,
    "outdoor": const.CONF_OUTDOOR_TEMP_ENTITY,
}
_HEATERS = (const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY)
_OTHERS = (const.CONF_POWER_ENTITY, const.CONF_HEAT_PUMP_DUTY_ENTITY, const.CONF_HEAT_PUMP_MODE_ENTITY, *_HEATERS)


async def async_history(
    hass: HomeAssistant, start: datetime, end: datetime, entity_ids: Sequence[str]
) -> tuple[dict[str, Any], int]:
    """The recorded states of ``entity_ids`` over the span, and the recorder's schema version."""
    instance = get_instance(hass)
    # Nothing to read asks nothing: an empty list is not relied on upstream.
    history = await instance.async_add_executor_job(partial(
        recorder_history.get_significant_states, hass, start, end, list(entity_ids),
        include_start_time_state=True, significant_changes_only=False,
    )) if entity_ids else {}
    return history, instance.schema_version


def _steps(states: Sequence[Any], grid: np.ndarray) -> list[Any]:
    """The state standing at each grid instant; None before the first."""
    stamps = np.array([state.last_updated.timestamp() for state in states])
    return [states[i] if i >= 0 else None for i in np.searchsorted(stamps, grid, side="right") - 1]


def _temperature(key: str, state: Any) -> float:
    if state is None:
        return np.nan
    try:
        value = normalize_temperature_c(float(state.state), state_unit(state))
    except (TypeError, ValueError):
        return np.nan
    return value if value is not None and plausible_c(key, value, state_unit(state)) else np.nan


def _on(state: Any) -> bool:
    return state is not None and parse_bool(state.state, strict=not is_flag_domain(state.entity_id)) is True


def _evidence(config: Any, params: Any, history: dict[str, Any], grid: np.ndarray) -> Evidence:
    """The grid's arrays from ``history``, and what the user entered."""
    def steps(key: str) -> list[Any] | None:
        entity_id = config.get(key)
        return _steps(history.get(entity_id, []), grid) if entity_id else None

    c, entity = {}, {}
    for role, key in _TEMPERATURES.items():
        if (states := steps(key)) is not None:
            entity[role] = config.get(key)
            c[role] = np.array([_temperature(key, state) for state in states])
    kw = None
    if (states := steps(const.CONF_POWER_ENTITY)) is not None:
        drawn = (None if state is None else state_power_kw(state, sign="positive") for state in states)
        kw = np.array([np.nan if value is None else value for value in drawn])
    heaters = [states for key in _HEATERS if (states := steps(key)) is not None]
    heater = np.any([[_on(state) for state in states] for states in heaters], axis=0) if heaters else None
    modes = steps(const.CONF_HEAT_PUMP_MODE_ENTITY)
    able = None if modes is None else [pump_mode.capability(None if s is None else s.state) for s in modes]
    cooling = None if able is None else np.array([mode.known and mode.cooling for mode in able])
    hot_water = None
    if (duties := steps(const.CONF_HEAT_PUMP_DUTY_ENTITY)) is not None:
        hot_water = np.array([s is not None and pump_mode.served_duty(s.state) == "dhw" for s in duties])
    elif able is not None and not any(mode.known and mode.dhw and mode.space_heat for mode in able):
        # A combined mode does not say which duty runs; a single-duty one does.
        hot_water = np.array([mode.known and mode.dhw for mode in able])
    return Evidence(
        c=c, entity=entity, kw=kw, hot_water=hot_water, cooling=cooling, heater=heater,
        heater_metered=config.get(const.CONF_HEATER_ON_POWER_METER),
        loop_apart=mixing_valve.MODE_NONE != params.mixing_valve_mode
        or process_plant.buffer_presence(config, params) != process_plant.BUFFER_ABSENT,
        one_tank=params.combi_tank_active,
        tank_kept=None,
        floor_heating=any(
            config.get(key, "floor") == "floor" for key in (const.CONF_LOWER_EMITTER, const.CONF_UPPER_EMITTER)
        ) or any(group.emitter_kind == "slab" for group in params.zone_groups),
        may_cool=bool(config.get(const.CONF_HEAT_PUMP_MODE_ENTITY) and not config.get(const.CONF_NO_COOLING_CIRCUIT)),
        min_kw=params.min_electrical_power,
        max_kw=params.max_electrical_power,
        on_off=declared_modulation(config) is False,
        hot_water_min_c=params.dhw_min_temp if params.dhw_enabled else None,
    )


async def async_evidence(hass: HomeAssistant, entry: Any) -> Evidence | None:
    """The last :data:`SPAN` of the configured sensors; None without a readable recorder."""
    if "recorder" not in hass.config.components:
        return None
    config = EntryConfig.from_mapping({**entry.data, **entry.options})
    params = ThermalParameters.from_config(config)
    end = dt_util.utcnow()
    start = end - SPAN
    entity_ids = sorted({config.get(key) for key in (*_TEMPERATURES.values(), *_OTHERS)} - {None, ""})
    try:
        history, _schema = await async_history(hass, start, end, entity_ids)
    except Exception as err:  # noqa: BLE001 - the check is best-effort
        _LOGGER.debug("Setup check: history unread: %s", err)
        return None
    grid = np.arange(start.timestamp(), end.timestamp(), SAMPLE_H * 3600.0)
    return await hass.async_add_executor_job(_evidence, config, params, history, grid)


async def async_repairs(hass: HomeAssistant, entry: Any) -> None:
    """Raise a repair for each questioned answer and clear it once it fits; an unchecked one is left."""
    if (evidence := await async_evidence(hass, entry)) is None:
        return
    for verdict in await hass.async_add_executor_job(review, evidence):
        issue_id = f"setup_check_{verdict.rule}_{'_'.join(verdict.roles)}"
        if verdict.state == FITS:
            issues.clear_issue(hass, issue_id, entry.entry_id)
        elif verdict.state == QUESTION:
            issues.set_issue(
                hass, issue_id, True, persistent=True, translation_key="setup_check", entry_id=entry.entry_id,
                placeholders={
                    "rule": verdict.rule,
                    "sensors": ", ".join(evidence.entity.get(role, role) for role in verdict.roles),
                    "value": "-" if verdict.value is None else f"{verdict.value:.1f}",
                })


def schedule(hass: HomeAssistant, entry: Any) -> None:
    """Run the check now, in the background, and weekly until the entry unloads."""
    @callback
    def run(_now: datetime | None = None) -> None:
        entry.async_create_background_task(hass, async_repairs(hass, entry), name="heatpump_optimizer_setup_check")

    run()
    entry.async_on_unload(async_track_time_interval(hass, run, timedelta(days=7)))
