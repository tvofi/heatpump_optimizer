"""The one recorder reader, and the setup check's evidence from it."""
from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from functools import partial
from typing import Any

import numpy as np
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder import history as recorder_history
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from . import const, issues, mixing_valve, process_plant, pump_mode
from .entry_config import EntryConfig
from .inputs import is_flag_domain, normalize_temperature_c, parse_bool, plausible_c, state_power_kw, state_unit
from .presets import EMITTER_FLOOR
from .setup_check import ROLES, SAMPLE_H, Evidence, review, speak
from .thermal_model import ThermalParameters, on_threshold_kw

_LOGGER = logging.getLogger(__name__)

SPAN = timedelta(days=10)
_OTHERS = {
    "power": const.CONF_POWER_ENTITY, "duty": const.CONF_HEAT_PUMP_DUTY_ENTITY, "mode": const.CONF_HEAT_PUMP_MODE_ENTITY,
    "space_heater": const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, "tank_heater": const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
}
_ISSUE = "setup_check_"
#: This integration's own two entities that say hot water was not asked for: role -> (platform, unique key, the state that means so).
_OWN = {"away": ("binary_sensor", "away_mode", "on"), "optimizer": ("switch", "optimizer_switch", "off")}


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


def loop_is_floor(config: Mapping[str, Any], params: ThermalParameters) -> bool:
    """Whether the loop the return sensor sits in is floor heating: every zone group's, else the lower floor's, a one-zone house's only answer."""
    if params.zone_groups:
        return all(group.emitter_kind == "slab" for group in params.zone_groups)
    return bool(config.get(const.CONF_LOWER_EMITTER, EMITTER_FLOOR) == EMITTER_FLOOR)


def _duties(config: Mapping[str, Any], at: Mapping[str, Sequence[Any]]) -> tuple[np.ndarray | None, np.ndarray | None]:
    """The hot-water runs and the cooling hours, NaN where neither the duty nor the mode says."""
    word = [None if s is None else pump_mode.served_duty(s.state) for s in at.get("duty", ())]
    able = [pump_mode.capability(None if s is None else s.state) for s in at.get("mode", ())]
    hot_water = np.array([np.nan if w is None else float(w == "dhw") for w in word]) if word else None
    if able and not word and not any(m.known and m.dhw and m.space_heat for m in able):
        # A combined mode does not say which duty runs; a single-duty one does.
        hot_water = np.array([float(m.dhw) if m.known else np.nan for m in able])
    if not word and not able:
        return None, None
    cooling = np.full(len(word or able), np.nan)
    for i, mode in enumerate(able):
        if mode.known and not (mode.cooling and (mode.space_heat or mode.dhw)):
            cooling[i] = float(mode.cooling)
    if word:
        cooling[np.array([w is not None for w in word])] = 0.0
    if config.get(const.CONF_NO_COOLING_CIRCUIT):
        cooling[:] = 0.0
    return hot_water, cooling


def _kept(own: Mapping[str, str], rows: Mapping[str, Sequence[Any]]) -> np.ndarray | None:
    """The hours this integration asked for hot water; None unless both of its entities are recorded."""
    if len(own) < len(_OWN) or not all(any(rows.get(entity_id) or ()) for entity_id in own.values()):
        return None
    return np.all([[state is not None and state.state != _OWN[role][2] for state in rows[entity_id]] for role, entity_id in own.items()], axis=0)


def _evidence(config: Mapping[str, Any], params: ThermalParameters, rows: Mapping[str, Sequence[Any]], points: int, own: Mapping[str, str]) -> Evidence:
    """The arrays of ``rows``, each sensor's state at each grid instant, and what the user entered. A sensor with no row reads nothing."""
    keys = {role: key for key, role in ROLES.items()} | _OTHERS
    entity = {role: config[key] for role, key in keys.items() if config.get(key)}
    at = {role: rows.get(entity_id) or [None] * points for role, entity_id in entity.items()}
    hot_water, cooling = _duties(config, at)
    slots = ("space_heater", "tank_heater") if params.dhw_enabled else ("space_heater",)
    lit = [[_on(state) for state in at[slot]] for slot in slots if slot in at]
    power = [None if state is None else state_power_kw(state, sign="positive") for state in at.get("power", ())]
    return Evidence(
        c={role: np.array([_temperature(keys[role], state) for state in at[role]]) for role in ROLES.values() if role in at},
        entity=entity,
        kw=np.array([np.nan if value is None else value for value in power]) if power else None,
        hot_water=hot_water, cooling=cooling,
        heater=np.any(lit, axis=0) if lit else None,
        heater_unseen=len(lit) < len(slots),
        heater_metered=config.get(const.CONF_HEATER_ON_POWER_METER),
        dhw=params.dhw_enabled,
        loop_apart=mixing_valve.MODE_NONE != params.mixing_valve_mode
        or process_plant.buffer_presence(config, params) != process_plant.BUFFER_ABSENT,
        one_tank=params.combi_tank_active,
        tank_kept=_kept(own, rows),
        floor_loop=loop_is_floor(config, params),
        on_kw=on_threshold_kw(params),
        max_kw=params.max_electrical_power,
        hot_water_min_c=params.dhw_min_temp if params.dhw_enabled else None,
    )


async def async_evidence(hass: HomeAssistant, entry: Any) -> Evidence:
    """The last :data:`SPAN` of the configured sensors, read a day at a time and kept on the grid alone."""
    config = EntryConfig.from_mapping({**entry.data, **entry.options})
    params = ThermalParameters.from_config(config)
    end = dt_util.utcnow()
    registry = er.async_get(hass)
    own = {role: found for role, (platform, key, _out) in _OWN.items()
           if (found := registry.async_get_entity_id(platform, const.DOMAIN, f"{entry.entry_id}_{key}"))}
    entity_ids = sorted({config.get(key) for key in (*ROLES, *_OTHERS.values())} - {None, ""} | set(own.values()))
    day, rows = round(24 / SAMPLE_H), {entity_id: [] for entity_id in entity_ids}
    if "recorder" in hass.config.components:
        for back in range(SPAN.days, 0, -1):
            start = end - timedelta(days=back)
            grid = start.timestamp() + SAMPLE_H * 3600.0 * np.arange(day)
            try:
                history, _schema = await async_history(hass, start, start + timedelta(days=1), entity_ids)
            except Exception as err:  # noqa: BLE001 - the check is best-effort
                _LOGGER.debug("Setup check: history unread: %s", err)
                history = {}
            for entity_id in entity_ids:
                rows[entity_id] += _steps(history.get(entity_id, []), grid)
    return await hass.async_add_executor_job(_evidence, config, params, rows, SPAN.days * day, own)


async def async_repairs(hass: HomeAssistant, entry: Any) -> None:
    """Raise one repair per sensor asked about, and clear every raised one ``speak`` no longer keeps."""
    evidence = await async_evidence(hass, entry)
    prefix, suffix = _ISSUE, f"_{entry.entry_id}"
    raised = {
        issue_id[len(prefix):-len(suffix)] for domain, issue_id in ir.async_get(hass).issues
        if domain == const.DOMAIN and issue_id.startswith(prefix) and issue_id.endswith(suffix)}
    ask, clear = speak(raised, await hass.async_add_executor_job(review, evidence))
    for key in clear:
        issues.clear_issue(hass, f"{prefix}{key}{suffix}", entry.entry_id)
    for verdict in ask:
        issues.set_issue(
            hass, f"{prefix}{verdict.key}{suffix}", True, persistent=True, translation_key="setup_check", entry_id=entry.entry_id,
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
