"""The one recorder reader, and the setup check's evidence from it."""
from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence
from dataclasses import asdict
from datetime import date, datetime, timedelta
from functools import partial
from types import MappingProxyType, SimpleNamespace
from typing import TYPE_CHECKING, Any

import numpy as np
from homeassistant.components.recorder import get_instance
from homeassistant.components.recorder import history as recorder_history
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from . import const, dhw_schedule, heat_energy, issues, off_restore, power_switch, presets, process_plant, pump_mode
from .const import TEMPERATURE_UNIT_TO_C, finite_float
from .entry_config import EntryConfig
from .inputs import is_flag_domain, normalize_temperature_c, parse_bool, plausible_c, state_power_kw, state_unit, switch_reads, temperature_c
from .mixing_valve import is_throttling
from .setup_check import ROLES, SAMPLE_H, Evidence, LiveFigures, StopDevice, measured, review, sensors_note as sensors, speak
from .thermal_model import ThermalParameters, on_threshold_kw, probe_install

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)

SPAN = timedelta(days=10)
_OTHERS = {
    "power": const.CONF_POWER_ENTITY, "duty": const.CONF_HEAT_PUMP_DUTY_ENTITY, "mode": const.CONF_HEAT_PUMP_MODE_ENTITY,
    "set_point": const.CONF_DHW_SETPOINT_ENTITY,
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
    unit = state_unit(state)
    if str(unit).strip() not in TEMPERATURE_UNIT_TO_C:
        return np.nan
    value = temperature_c(state.state, unit)
    return value if value is not None and plausible_c(key, value, unit) else np.nan


def _on(state: Any) -> bool:
    return state is not None and parse_bool(state.state, strict=not is_flag_domain(state.entity_id)) is True


def loop_is_floor(config: Mapping[str, Any], params: ThermalParameters) -> bool:
    """Whether the loop the return sensor sits in is floor heating: every zone group's, else the lower floor's, a one-zone house's only answer."""
    if params.zone_groups:
        return all(group.emitter_kind == "slab" for group in params.zone_groups)
    return bool(config.get(const.CONF_LOWER_EMITTER, presets.EMITTER_FLOOR) == presets.EMITTER_FLOOR)


def _declared(state: Any, options: Any) -> str | None:
    """A recorded mode word as the product reads the live one (``pump_mode.validator_for``); None where it may be this minute's duty.

    The recorder drops a select's ``options``, so the declared list is the live entity's.
    """
    seen = None if state is None else SimpleNamespace(state=state.state, attributes={"options": options})
    return state.state if seen is not None and pump_mode.validator_for(seen)(state.state) else None


def _hot_water(word: Sequence[str | None], able: Sequence[pump_mode.ModeCapability]) -> np.ndarray | None:
    """The hot-water runs, NaN where not known: the duty sensor's word, else a mode that serves one duty at a time."""
    if word:
        return np.array([np.nan if w is None else float(w == "dhw") for w in word])
    if any(m.known for m in able) and not any(m.known and m.dhw and m.space_heat for m in able):
        # A combined mode does not say which duty runs; a single-duty one does.
        return np.array([float(m.dhw) if m.known else np.nan for m in able])
    return None


def _cooling(config: Mapping[str, Any], word: Sequence[str | None], able: Sequence[pump_mode.ModeCapability]) -> np.ndarray:
    """1 in the cooling hours, 0 in the heating ones, NaN where neither the duty nor the mode says."""
    if config.get(const.CONF_NO_COOLING_CIRCUIT):
        return np.zeros(len(word or able))
    said = [float(m.cooling) if m.known and not (m.cooling and (m.space_heat or m.dhw)) else np.nan for m in able]
    return np.array([0.0 if w is not None else mode for w, mode in zip(word, said or [np.nan] * len(word))] if word else said)


def _duties(config: Mapping[str, Any], at: Mapping[str, Sequence[Any]], options: Any) -> tuple[np.ndarray | None, np.ndarray | None]:
    """The hot-water runs and the cooling hours; None where neither a duty nor a mode is read."""
    word = [None if s is None else pump_mode.served_duty(s.state) for s in at.get("duty", ())]
    able = [pump_mode.capability(_declared(s, options)) for s in at.get("mode", ())]
    return (_hot_water(word, able), _cooling(config, word, able)) if word or able else (None, None)


def _kept(own: Mapping[str, str], rows: Mapping[str, Sequence[Any]]) -> np.ndarray | None:
    """The hours this integration asked for hot water; None unless both of its entities are recorded."""
    if len(own) < len(_OWN) or not all(any(rows.get(entity_id) or ()) for entity_id in own.values()):
        return None
    kept: np.ndarray = np.all([[state is not None and state.state != _OWN[role][2] for state in rows[entity_id]] for role, entity_id in own.items()], axis=0)
    return kept


def _asked(params: ThermalParameters, plan: Any, when: datetime) -> bool:
    """Whether the hot-water schedule asks at ``when``. Past holidays are not known, so an hour counts only where both readings ask."""
    day: date = when.date()
    return all(
        dhw_schedule.hour_in_windows(when.hour + when.minute / 60, dhw_schedule.windows_in_force(params, plan, when, holidays, binding=True))
        for holidays in ((), (day,)))


def _hours_known(params: ThermalParameters, live: Mapping[str, Any]) -> bool:
    """Whether the hot-water hours are entered, or learned and already said by a plan."""
    learned = params.dhw_schedule_enabled and not params.dhw_windows
    return not learned or bool((live.get("predictive_info") or {}).get("dhw_windows"))


def _tank_hours(
    params: ThermalParameters, own: Mapping[str, str], rows: Mapping[str, Sequence[Any]], when: Sequence[datetime],
    live: Mapping[str, Any], since: datetime | None,
) -> np.ndarray | None:
    """The hours the tank was held to the schedule and minimum in force; None where that is not known."""
    kept, plan = _kept(own, rows), SimpleNamespace(predictive_info=live.get("predictive_info"))
    if kept is None or not _hours_known(params, live):
        return None
    start = 0.0 if since is None else since.timestamp()
    return np.asarray(kept & np.array([at.timestamp() >= start and _asked(params, plan, at) for at in when]), dtype=bool)


def _power_series(at: Mapping[str, Sequence[Any]]) -> np.ndarray | None:
    """The meter in kW, NaN where unread; None without one."""
    read = [None if state is None else state_power_kw(state, sign="positive") for state in at.get("power", ())]
    return np.array([np.nan if value is None else value for value in read]) if read else None


def _set_points(states: Sequence[Any]) -> np.ndarray | None:
    """The set-point a recorded number held, by its unit. A thermostat or water heater states none, so it reads nothing."""
    read = [None if s is None else normalize_temperature_c(finite_float(s.state, np.nan), state_unit(s)) for s in states]
    known = np.array([np.nan if value is None else value for value in read])
    return known if np.isfinite(known).any() else None


def _mapped(config: Mapping[str, Any]) -> dict[str, str]:
    """The entity in each slot the rules read, by role."""
    keys = {role: key for key, role in ROLES.items()} | _OTHERS
    return {role: config[key] for role, key in keys.items() if config.get(key)}


def _heaters(params: ThermalParameters, at: Mapping[str, Sequence[Any]]) -> tuple[np.ndarray | None, bool]:
    """When an electric heater with a signal was on, and whether a heater slot has none."""
    slots = ("space_heater", "tank_heater") if params.dhw_enabled else ("space_heater",)
    lit = [[_on(state) for state in at[slot]] for slot in slots if slot in at]
    return np.any(lit, axis=0) if lit else None, len(lit) < len(slots)


def _loop_tempered(config: Mapping[str, Any], params: ThermalParameters) -> bool:
    """Whether the loop's water is made for it: a valve in front of it, or no tank at all."""
    untanked = process_plant.buffer_presence(config, params) == process_plant.BUFFER_ABSENT
    return not params.slab_fed_direct and (is_throttling(params.mixing_valve_mode) or untanked)


def _loss(config: Mapping[str, Any], params: ThermalParameters) -> tuple[bool, str]:
    """Whether the heat loss in force is the one the building answers give, and those answers."""
    preset = presets.preset_from_config(config, config)
    typed = config.get(const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT)
    return typed is not None and float(typed) == presets.derive(preset)["house_heat_loss_coefficient"], repr(preset)


def _evidence(
    config: Mapping[str, Any], params: ThermalParameters, rows: Mapping[str, Sequence[Any]], when: Sequence[datetime], own: Mapping[str, str],
    *, options: Any = None, live: Mapping[str, Any] = MappingProxyType({}), since: datetime | None = None,
    stop_devices: tuple[StopDevice, ...] = (),
) -> Evidence:
    """The arrays of ``rows``, each sensor's state at each instant of ``when`` (local time), and what the user entered.

    ``options`` is the mode entity's live list, ``live`` the coordinator's payload, ``since`` when the entry last changed: the
    tank was held to the schedule and minimum entered then only from that moment. A sensor with no row reads nothing.
    """
    points = len(when)
    entity = {**_mapped(config), **{d.key: d.entity_id for d in stop_devices}}
    at = {role: rows.get(entity_id) or [None] * points for role, entity_id in entity.items()}
    hot_water, cooling = _duties(config, at, options)
    heater, unseen = _heaters(params, at)
    apart = process_plant.waters_apart(config, params)
    answered, answers = _loss(config, params)
    return Evidence(
        c={role: np.array([_temperature(key, state) for state in at[role]]) for key, role in ROLES.items() if role in at},
        entity=entity,
        kw=_power_series(at),
        hot_water=hot_water, cooling=cooling,
        heater=heater, heater_unseen=unseen,
        heater_metered={const.HEATER_ON_METER_YES: True, const.HEATER_ON_METER_NO: False}.get(str(config.get(const.CONF_HEATER_ON_POWER_METER))),
        dhw=params.dhw_enabled,
        apart_supply=apart.supply, apart_return=apart.ret, one_circuit=not params.slab_fed_direct,
        loop_tempered=_loop_tempered(config, params),
        one_tank=params.one_store,
        tank_kept=_tank_hours(params, own, rows, when, live, since), tank_new=since is not None and bool(when) and since.timestamp() > when[0].timestamp(),
        schedule=repr((params.dhw_schedule_enabled, params.dhw_windows, params.dhw_weekly_windows, params.dhw_day_windows, params.dhw_holiday_windows)),
        loss_scale=live.get("house_heat_loss_scale") if live.get("house_heat_loss_learned") else None,
        loss_answered=answered, answers=answers,
        floor_loop=loop_is_floor(config, params),
        on_kw=on_threshold_kw(params),
        max_kw=params.max_electrical_power,
        set_point=_set_points(at.get("set_point", ())),
        max_outlet_c=params.pump_max_outlet_c,
        hot_water_min_c=params.dhw_min_temp if params.dhw_enabled else None,
        stop_devices=stop_devices,
    )


def _stop_device(
    entry: HeatPumpOptimizerConfigEntry, key: str, entity_id: str, *, minutes: float | None, status: Mapping[str, Any],
    switch_off: bool, heats_rooms: bool,
) -> StopDevice:
    if key == power_switch.SUPPLY:
        return StopDevice(
            key, entity_id, "switch", minutes=minutes, came_min=status["came_min"], came_date=status["came_date"],
            held_past=status["held_past"], not_back=status["not_back"], other_twice=status["other_twice"],
            other_min=status["other_min"], repeat_failed=status["repeat_failed"])
    if off_restore.TIMED in off_restore.HOLDS[key].exits:
        hold = off_restore.held_for(entry, key)
        plan_overwrote = switch_off and hold is not None and hold.written != hold.before
        return StopDevice(key, entity_id, "lent", minutes=minutes,
                          lend_ok=bool(status["lend"].get(key)) and not plan_overwrote, heats_rooms=heats_rooms)
    return StopDevice(key, entity_id, "circulation" if key == "circulation_space" else "last")


def _stop_devices(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: EntryConfig) -> tuple[StopDevice, ...]:
    """One :class:`StopDevice` per device this configuration commands by the ledger's own test, plus disinfection."""
    limit = power_switch.limit(config)
    minutes = None if limit is None else float(limit.total_seconds() / 60.0)
    status = power_switch.proof_status(entry, config, dt_util.now())
    switch_off = bool(config.heat_pump_switch_entity) and switch_reads(hass, config.heat_pump_switch_entity) is False
    heats_rooms = True
    if config.heat_pump_mode_entity:
        mode_hold = off_restore.held_for(entry, "pump_arbiter_mode")
        mode_key = mode_hold.before if mode_hold is not None else pump_mode.resolve(getattr(hass.states.get(config.heat_pump_mode_entity), "state", None))
        heats_rooms = mode_key in pump_mode.MODES and pump_mode.MODES[mode_key].space_heat
    out = [_stop_device(entry, key, r.entity_id, minutes=minutes, status=status, switch_off=switch_off, heats_rooms=heats_rooms)
           for key, r in off_restore.commanded(config).items()]
    if config.dhw_disinfection_switch_entity and config.dhw_disinfection_mode == const.FREQ_MODE_CONTROL:
        out.append(StopDevice("disinfection", config.dhw_disinfection_switch_entity, "disinfection"))
    return tuple(out)


def live_figures(
    config: Mapping[str, Any], params: ThermalParameters, live: Mapping[str, Any],
    *, heat_basis_earned: bool = False,
) -> LiveFigures:
    """Project ``coordinator.data`` and install facts into the pure :class:`LiveFigures` row."""
    raw_band = live.get("pump_max_power")
    band = raw_band if isinstance(raw_band, Mapping) else {}
    cap = probe_install(config)
    samples = finite_float(live.get("house_heat_loss_samples"))
    return LiveFigures(
        learned_max_kw=finite_float(band.get("learned_max_kw")),
        learned_min_kw=finite_float(band.get("learned_min_kw")),
        min_reason=str(band.get("min_reason") or ""),
        house_heat_loss_effective=finite_float(live.get("house_heat_loss_effective")),
        house_heat_loss_scale=finite_float(live.get("house_heat_loss_scale")),
        house_heat_loss_samples=0 if samples is None else int(samples),
        cop_observability=str(live.get("cop_observability") or ""),
        metered_heat_basis=cap.metered_heat_basis,
        heat_counter=cap.heat_counter,
        heat_basis_earned=bool(heat_basis_earned),
        plan_writes_power=cap.plan_writes_power(),
        single_zone=not params.two_zone_enabled,
    )


def _configured_ids(config: EntryConfig, own: Mapping[str, str]) -> list[str]:
    return sorted({v for key in (*ROLES, *_OTHERS.values()) if isinstance(v := config.get(key), str) and v} | set(own.values()))



async def async_check_inputs(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> tuple[Evidence, LiveFigures]:
    """The last :data:`SPAN` of configured sensors and one read of live coordinator figures."""
    config = EntryConfig.from_mapping({**entry.data, **entry.options})
    params = ThermalParameters.from_config(config)
    end = dt_util.utcnow()
    registry = er.async_get(hass)
    own = {role: found for role, (platform, key, _out) in _OWN.items()
           if (found := registry.async_get_entity_id(platform, const.DOMAIN, f"{entry.entry_id}_{key}"))}
    entity_ids = _configured_ids(config, own)
    day = round(24 / SAMPLE_H)
    rows: dict[str, list[Any]] = {entity_id: [] for entity_id in entity_ids}
    if "recorder" in hass.config.components:
        for back in range(SPAN.days, 0, -1):
            start = end - timedelta(days=back)
            grid = start.timestamp() + SAMPLE_H * 3600.0 * np.arange(day)
            try:
                history, _schema = await async_history(hass, start, start + timedelta(days=1), entity_ids)
            except Exception as err:  # noqa: BLE001 - the check is best-effort
                _LOGGER.warning("Setup check: history unread: %s", err)
                history = {}
            for entity_id in entity_ids:
                rows[entity_id] += _steps(history.get(entity_id, []), grid)
    when = [dt_util.as_local(end - SPAN + timedelta(hours=SAMPLE_H * i)) for i in range(SPAN.days * day)]
    mode_id = config.get(const.CONF_HEAT_PUMP_MODE_ENTITY)
    mode = hass.states.get(mode_id) if mode_id else None
    coord = getattr(entry, "runtime_data", None)
    live = getattr(coord, "data", None) or {}
    earned = bool(heat_energy.meter_of(coord).earned) if coord is not None and probe_install(config).heat_counter else False
    stop_devices = _stop_devices(hass, entry, config)
    evidence = await hass.async_add_executor_job(partial(
        _evidence, config, params, rows, when, own,
        options=None if mode is None else mode.attributes.get("options"),
        live=live, since=entry.modified_at, stop_devices=stop_devices))
    return evidence, live_figures(config, params, live, heat_basis_earned=earned)


async def async_evidence(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> Evidence:
    """The last :data:`SPAN` of the configured sensors, read a day at a time and kept on the grid alone."""
    return (await async_check_inputs(hass, entry))[0]


async def async_report(hass: HomeAssistant, entry_id: str) -> list[dict[str, Any]]:
    """Every verdict, for the debug report."""
    entry = hass.config_entries.async_get_entry(entry_id)
    return [asdict(verdict) for verdict in review(await async_evidence(hass, entry))] if entry else []


def _raised(hass: HomeAssistant, entry_id: str) -> set[str]:
    """The keys of the entry's repairs in Home Assistant's registry."""
    suffix = f"_{entry_id}"
    return {
        issue_id[len(_ISSUE):-len(suffix)] for domain, issue_id in ir.async_get(hass).issues
        if domain == const.DOMAIN and issue_id.startswith(_ISSUE) and issue_id.endswith(suffix)}


def forget(hass: HomeAssistant, entry_id: str) -> None:
    """Clear the entry's repairs: it is being deleted."""
    for key in _raised(hass, entry_id):
        issues.clear_issue(hass, f"{_ISSUE}{key}_{entry_id}")


async def async_repairs(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """Raise one repair per sensor asked about, and clear every raised one ``speak`` no longer keeps.

    Not persistent: every start asks again, and Home Assistant keeps an ignored id ignored. No holder is named
    either, since a reload's release would drop the id and the user's answer with it; :func:`forget` clears at removal.
    """
    evidence = await async_evidence(hass, entry)
    prefix, suffix = _ISSUE, f"_{entry.entry_id}"
    raised = _raised(hass, entry.entry_id)
    ask, clear = speak(raised, await hass.async_add_executor_job(review, evidence))
    for retired in ("combi_store_direct_slab", "floor_return_implausible", "return_sensor_shared"):
        issues.clear_issue(hass, retired)
    for key in clear:
        issues.clear_issue(hass, f"{prefix}{key}{suffix}")
    for verdict in ask:
        issues.set_issue(
            hass, f"{prefix}{verdict.key}{suffix}", True, translation_key=f"{_ISSUE}{verdict.rule}",
            placeholders={
                "sensors": sensors(evidence, verdict), "value": measured(verdict),
            })


def schedule(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry) -> None:
    """Run the check now, in the background, and weekly until the entry unloads."""
    @callback
    def run(_now: datetime | None = None) -> None:
        entry.async_create_background_task(hass, async_repairs(hass, entry), name="heatpump_optimizer_setup_check")

    run()
    entry.async_on_unload(async_track_time_interval(hass, run, timedelta(days=7)))
