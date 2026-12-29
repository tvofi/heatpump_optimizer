"""The config entry's settings, parsed once per entry (#1745).

Home Assistant hands an entry its setup answers in ``data`` and its options in
``options``. Readers used to ``.get`` keys off the merged dict site by site,
each with a default and a coercion of its own, so two readers of one key could
disagree on a stored value one of them refused. ``EntryConfig`` parses every
key it declares once, with the one default and the one coercion declared beside
it, when the coordinator is built; an options save that changes anything
reloads the entry, so a coordinator never sees its configuration change.

A field's name is its stored key, so the declaration is the only place a key
is spelled at runtime. The object is still the read-only merged mapping, for
the parsers that take one whole (the thermal parameters, the grid-fee
schedule, the topology).
"""
from __future__ import annotations

import logging
import re
from collections.abc import Callable, Container, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, fields, replace
from types import MappingProxyType
from typing import Any

from . import mixing_valve
from . import const
from .const import FREQ_MODE_CONTROL, FREQ_MODE_OBSERVE, finite_float
from .plan_step import PLAN_STEP_MINUTES
from .zone_groups import ZONE_GROUPS_MAX, ZoneGroupSpec, is_valid_group_id, validate_zone_groups_payload

_LOGGER = logging.getLogger(__name__)

Parse = Callable[[Any, Any], Any]


def _refused_number(value: Any, default: float) -> float | None:
    """A finite float, or None for a stored value that is not one."""
    return finite_float(value)


def _nonzero_number(value: Any, default: float) -> float:
    return finite_float(value, default) or default


#: The longest span of minutes a plan option may name: past a day the plan
#: outlives the day-ahead prices it was solved against.
_MAX_PLAN_MINUTES = 24 * 60.0


def _interval_minutes(value: Any, default: float) -> float:
    """A re-solve interval in minutes inside ``(0, a day]``, else ``default``.

    Zero or a negative interval stamps a cycle's end at or before its start,
    and 1e12 minutes overflows the datetime it is added to (sweep-P1,
    ``early_cutoff.arm``): neither is an interval.
    """
    minutes = finite_float(value)
    if minutes is None or not 0.0 < minutes <= _MAX_PLAN_MINUTES:
        return default
    return minutes


def _lead_minutes(value: Any, default: float) -> float:
    """A lead in minutes inside ``[0, a day]``, else ``default``.

    A zero lead is "at the window's start"; a negative one names no instant
    before it, and 1e12 minutes overflows the datetime it is subtracted from (sweep-P1,
    ``wood_fuel.lighting_window``).
    """
    minutes = finite_float(value)
    if minutes is None or not 0.0 <= minutes <= _MAX_PLAN_MINUTES:
        return default
    return minutes


def _whole(value: Any, default: int | None) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return default


def _flag(value: Any, default: bool) -> bool:
    return bool(value)


def _text(value: Any, default: str) -> str:
    return str(value)


def _entity(value: Any, default: None) -> str | None:
    """An entity id, or None where the slot is empty."""
    return str(value) if value else None


def _entities(value: Any, default: tuple[str, ...]) -> tuple[str, ...]:
    """A list of entity ids as a tuple; absent, None and empty all read ()."""
    return tuple(str(item) for item in value if item) if isinstance(value, (list, tuple)) else ()


def _read_zone_groups(value: Any) -> tuple[tuple[ZoneGroupSpec, ...], str]:
    """The stored zone groups and why they are refused: () and "" where none is stored."""
    if value in (None, [], ()):
        return (), ""
    try:
        return validate_zone_groups_payload(value), ""
    except ValueError as err:
        return (), str(err)


def _zone_groups(value: Any, default: tuple[ZoneGroupSpec, ...]) -> tuple[ZoneGroupSpec, ...]:
    """The stored zone groups; () where none is stored, or where the list is refused.

    () is the house its other settings describe, one zone or two floors. The
    refused list stays in ``raw`` as stored, and setup names it
    (``warn_refused_zone_groups``): a parse runs far more often than that.
    """
    return _read_zone_groups(value)[0]


def warn_refused_zone_groups(stored: Mapping[str, Any]) -> None:
    """Log why ``stored``'s zone groups are not used, if they are refused. Setup calls it once."""
    reason = _read_zone_groups(stored.get(const.CONF_ZONE_GROUPS))[1]
    if reason:
        _LOGGER.warning("The stored zone groups are not used, the house is read from its other settings: %s", reason)


def _spec(value: Any, default: str) -> str:
    """A window spec as text, "" where none is stored: blank is unset."""
    return str(value) if value else ""


def _or_default(value: Any, default: Any) -> Any:
    return value or default


def _as_stored(value: Any, default: Any) -> Any:
    return value


def _leg_minutes(value: Any, default: float) -> float:
    """A minimum mode leg within one plan step, else the default (``duty_legs.leg_minimum`` clamps again)."""
    minutes = finite_float(value)
    return minutes if minutes is not None and 0.0 <= minutes <= PLAN_STEP_MINUTES else default


@dataclass(frozen=True)
class _OneOf:
    """The parse of a choice: one of ``allowed``, else the default."""
    allowed: Container[str]

    def __call__(self, value: Any, default: Any) -> Any:
        return value if isinstance(value, str) and value in self.allowed else default


def _key(default: Any, parse: Parse) -> Any:
    """A field whose default is its own parse, so absent and stored agree in type."""
    return field(default=parse(default, default), metadata={"parse": parse})


def _entity_slot() -> Any:
    return _key(None, _entity)


def _rs_kind_slot() -> Any:
    return _key(const.ROOM_SOURCE_KIND_NONE, _OneOf(frozenset(const.ROOM_SOURCE_KINDS)))


class _GroupIds:
    """Every well-formed zone name: any group's id, the floors' names and ``both`` among them."""

    def __contains__(self, value: object) -> bool:
        return is_valid_group_id(value)


_ZONE_NAME = _OneOf(_GroupIds())


def _rs_zone_slot() -> Any:
    return _key(const.ROOM_SOURCE_ZONE_BOTH, _ZONE_NAME)


def _known_zones(parsed: dict[str, Any]) -> dict[str, Any]:
    """``parsed`` with each room source on a zone the entry has: a name no stored group carries is ``both``."""
    known = {*const.ROOM_SOURCE_ZONES, *(group.group_id for group in parsed.get("zone_groups", ()))}
    gone = [f.name for f in fields(EntryConfig)
            if f.metadata.get("parse") is _ZONE_NAME and parsed.get(f.name, f.default) not in known]
    return parsed | dict.fromkeys(gone, const.ROOM_SOURCE_ZONE_BOTH)


@dataclass(frozen=True, eq=False)
class EntryConfig(Mapping[str, Any]):
    """One entry's merged data and options, each declared key parsed once."""
    raw: Mapping[str, Any] = field(default_factory=lambda: MappingProxyType({}), repr=False)
    # Entity slots.
    away_presence_entity: str | None = _entity_slot()
    away_return_entity: str | None = _entity_slot()
    buffer_room_temp_entity: str | None = _entity_slot()
    buffer_tank_temp_entity: str | None = _entity_slot()
    compressor_freq_entity: str | None = _entity_slot()
    compressor_freq_sensor: str | None = _entity_slot()
    dhw_disinfection_switch_entity: str | None = _entity_slot()
    dhw_hysteresis_entity: str | None = _entity_slot()
    dhw_inlet_entity: str | None = _entity_slot()
    dhw_setpoint_entity: str | None = _entity_slot()
    dhw_temp_entity: str | None = _entity_slot()
    grid_fee_entity: str | None = _entity_slot()
    heat_pump_capacity_limited_entity: str | None = _entity_slot()
    heat_pump_defrost_entity: str | None = _entity_slot()
    heat_pump_dhw_booster_entity: str | None = _entity_slot()
    heat_pump_energy_entity: str | None = _entity_slot()
    heat_pump_fault_entity: str | None = _entity_slot()
    heat_pump_mode_entity: str | None = _entity_slot()
    heat_pump_power_entity: str | None = _entity_slot()
    heat_pump_supply_temp_entity: str | None = _entity_slot()
    heat_pump_switch_entity: str | None = _entity_slot()
    holiday_calendar_entity: str | None = _entity_slot()
    house_power_entity: str | None = _entity_slot()
    indoor_humidity_entity: str | None = _entity_slot()
    indoor_temp_entity: str | None = _entity_slot()
    lower_floor_temp_entity: str | None = _entity_slot()
    mixing_valve_write_entity: str | None = _entity_slot()
    outdoor_temp_entity: str | None = _entity_slot()
    heat_curve_displace_entity: str | None = _entity_slot()
    price_entity: str | None = _entity_slot()
    pv_export_price_entity: str | None = _entity_slot()
    pv_production_entity: str | None = _entity_slot()
    scenario_entity: str | None = _entity_slot()
    space_circulation_pump_entity: str | None = _entity_slot()
    space_hysteresis_entity: str | None = _entity_slot()
    space_setpoint_entity: str | None = _entity_slot()
    floor_return_temp_entity: str | None = _entity_slot()
    heat_pump_return_temp_entity: str | None = _entity_slot()
    vvc_pump_entity: str | None = _entity_slot()
    weather_entity: str | None = _entity_slot()
    room_source_a_surface_entity: str | None = _entity_slot()
    room_source_a_power_entity: str | None = _entity_slot()
    room_source_a_flag_entity: str | None = _entity_slot()
    room_source_b_surface_entity: str | None = _entity_slot()
    room_source_b_power_entity: str | None = _entity_slot()
    room_source_b_flag_entity: str | None = _entity_slot()
    # The room thermometers (#3616): an entity list, not a slot.
    room_temperature_entities: tuple[str, ...] = _key((), _entities)
    # The pump's fault-description entities (R11-OWNER-FAULT-TEXT), a list too.
    heat_pump_fault_text_entities: tuple[str, ...] = _key((), _entities)
    # User PV production forecast sensors (R11-OUTSIDE-SOLAR-FORECAST-SENSOR).
    pv_forecast_entities: tuple[str, ...] = _key((), _entities)
    zone_groups: tuple[ZoneGroupSpec, ...] = _key((), _zone_groups)

    # Switches.
    capacity_curve_enabled: bool = _key(const.DEFAULT_CAPACITY_CURVE_ENABLED, _flag)
    comfort_learning_enabled: bool = _key(const.DEFAULT_COMFORT_LEARNING_ENABLED, _flag)
    confidence_margins_enabled: bool = _key(const.DEFAULT_CONFIDENCE_MARGINS_ENABLED, _flag)
    curve_learning_enabled: bool = _key(const.DEFAULT_CURVE_LEARNING_ENABLED, _flag)
    dhw_free_disinfection_enabled: bool = _key(const.DEFAULT_DHW_FREE_DISINFECTION_ENABLED, _flag)
    dhw_quantile_targets_enabled: bool = _key(const.DEFAULT_DHW_QUANTILE_TARGETS_ENABLED, _flag)
    ecl110_mqtt_retain: bool = _key(const.DEFAULT_ECL110_RETAIN, _flag)
    external_heat_detection_enabled: bool = _key(const.DEFAULT_EXTERNAL_HEAT_ENABLED, _flag)
    fault_hold: bool = _key(const.DEFAULT_FAULT_HOLD, _flag)
    frost_hold: bool = _key(const.DEFAULT_FROST_HOLD, _flag)
    fuse_guard_enabled: bool = _key(const.DEFAULT_FUSE_GUARD_ENABLED, _flag)
    immersion_feedback_enabled: bool = _key(const.DEFAULT_IMMERSION_FEEDBACK_ENABLED, _flag)
    internal_gains_learning_enabled: bool = _key(const.DEFAULT_INTERNAL_GAINS_LEARNING_ENABLED, _flag)
    mold_guard_enabled: bool = _key(const.DEFAULT_MOLD_GUARD_ENABLED, _flag)
    no_cooling_circuit: bool = _key(const.DEFAULT_NO_COOLING_CIRCUIT, _flag)
    open_window_relax_enabled: bool = _key(const.DEFAULT_OPEN_WINDOW_RELAX_ENABLED, _flag)
    outage_recovery_enabled: bool = _key(const.DEFAULT_OUTAGE_RECOVERY_ENABLED, _flag)
    peak_guard_enabled: bool = _key(const.DEFAULT_PEAK_GUARD_ENABLED, _flag)
    peak_tariff_distinct_days: bool = _key(const.DEFAULT_PEAK_TARIFF_DISTINCT_DAYS, _flag)
    peak_tariff_enabled: bool = _key(const.DEFAULT_PEAK_TARIFF_ENABLED, _flag)
    peak_tariff_weekdays_only: bool = _key(const.DEFAULT_PEAK_TARIFF_WEEKDAYS_ONLY, _flag)
    precip_type_enabled: bool = _key(const.DEFAULT_PRECIP_TYPE_ENABLED, _flag)
    room_lift_enabled: bool = _key(const.DEFAULT_ROOM_LIFT_ENABLED, _flag)
    scenario_savings_enabled: bool = _key(const.DEFAULT_SCENARIO_SAVINGS_ENABLED, _flag)
    space_setpoint_power_feedback: bool = _key(const.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK, _flag)
    price_prior_enabled: bool = _key(const.DEFAULT_PRICE_PRIOR_ENABLED, _flag)
    price_tiles_enabled: bool = _key(const.DEFAULT_PRICE_TILES_ENABLED, _flag)
    pv_enabled: bool = _key(const.DEFAULT_PV_ENABLED, _flag)
    snow_roof_factor_enabled: bool = _key(const.DEFAULT_SNOW_ROOF_FACTOR_ENABLED, _flag)
    solar_aperture_learning_enabled: bool = _key(const.DEFAULT_SOLAR_APERTURE_LEARNING_ENABLED, _flag)
    staleness_watchdog_enabled: bool = _key(const.DEFAULT_STALENESS_ENABLED, _flag)
    system_identification_enabled: bool = _key(const.DEFAULT_SYSID_ENABLED, _flag)
    wear_autotune_enabled: bool = _key(const.DEFAULT_WEAR_AUTOTUNE_ENABLED, _flag)

    # Numbers.
    comfort_temp_day: float = _key(const.DEFAULT_COMFORT_TEMP_DAY, finite_float)
    comfort_temp_night: float = _key(const.DEFAULT_COMFORT_TEMP_NIGHT, finite_float)
    comfort_weight: float = _key(const.DEFAULT_COMFORT_WEIGHT, finite_float)
    compressor_cycling_cost: float = _key(const.DEFAULT_CYCLING_COST, finite_float)
    compressor_freq_max_hz: float = _key(const.DEFAULT_COMPRESSOR_FREQ_MAX_HZ, finite_float)
    compressor_freq_min_hz: float = _key(const.DEFAULT_COMPRESSOR_FREQ_MIN_HZ, finite_float)
    compressor_rated_starts: float = _key(const.DEFAULT_COMPRESSOR_RATED_STARTS, finite_float)
    compressor_replacement_cost: float = _key(const.DEFAULT_COMPRESSOR_REPLACEMENT_COST, finite_float)
    contract_fixed_price: float = _key(const.DEFAULT_CONTRACT_FIXED_PRICE, finite_float)
    cop_scale: float = _key(const.DEFAULT_COP_SCALE, finite_float)
    # A volume of 0 is an unset field, not an empty tank.
    dhw_tank_volume: float = _key(const.DEFAULT_DHW_TANK_VOLUME, _nonzero_number)
    ecl110_displace_max: float = _key(const.DEFAULT_ECL110_DISPLACE_MAX, finite_float)
    ecl110_displace_min: float = _key(const.DEFAULT_ECL110_DISPLACE_MIN, finite_float)
    heat_curve_offset_band_k: float = _key(const.DEFAULT_HEAT_CURVE_OFFSET_BAND_K, finite_float)
    heat_curve_persistent_band_k: float = _key(const.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K, finite_float)
    heat_curve_persistent_writes_per_day: float = _key(
        const.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY, finite_float)
    heat_curve_persistent_min_dwell_minutes: float = _key(
        const.DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, finite_float)
    frost_hold_below_c: float = _key(const.DEFAULT_FROST_HOLD_BELOW_C, finite_float)
    external_heat_decay_minutes: float = _key(const.DEFAULT_EXTERNAL_HEAT_DECAY_MINUTES, finite_float)
    external_heat_min_rise: float = _key(const.DEFAULT_EXTERNAL_HEAT_MIN_RISE, finite_float)
    main_fuse_amperes: float = _key(const.DEFAULT_MAIN_FUSE_A, finite_float)
    main_fuse_phases: float = _key(const.DEFAULT_MAIN_FUSE_PHASES, finite_float)
    max_temperature: float = _key(const.DEFAULT_MAX_TEMP, finite_float)
    min_temperature: float = _key(const.DEFAULT_MIN_TEMP, finite_float)
    night_min_offset: float = _key(const.DEFAULT_NIGHT_MIN_OFFSET, finite_float)
    mixing_valve_target: float = _key(const.DEFAULT_MIXING_VALVE_TARGET, finite_float)
    mold_floor_breach_margin: float = _key(const.DEFAULT_MOLD_FLOOR_BREACH_MARGIN, finite_float)
    optimization_interval: float = _key(const.DEFAULT_OPTIMIZATION_INTERVAL, _interval_minutes)
    peak_guard_margin_kw: float = _key(const.DEFAULT_PEAK_GUARD_MARGIN_KW, finite_float)
    peak_tariff_offpeak_factor: float = _key(const.DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR, finite_float)
    peak_tariff_peaks_averaged: float = _key(const.DEFAULT_PEAK_TARIFF_COUNT, finite_float)
    peak_tariff_price_per_kw: float = _key(const.DEFAULT_PEAK_TARIFF_PRICE, finite_float)
    # Whole minutes, as the grid page's save stores it: a float here would be
    # rendered by that page's select as text it does not offer.
    peak_tariff_window_minutes: int = _key(const.DEFAULT_PEAK_TARIFF_WINDOW, _whole)
    price_risk_lambda: float = _key(const.DEFAULT_PRICE_RISK_LAMBDA, finite_float)
    price_weight: float = _key(const.DEFAULT_PRICE_WEIGHT, finite_float)
    pv_export_price: float = _key(const.DEFAULT_PV_EXPORT_PRICE, finite_float)
    pv_peak_kw: float = _key(const.DEFAULT_PV_PEAK_KW, finite_float)
    pv_system_efficiency: float = _key(const.DEFAULT_PV_EFFICIENCY, finite_float)
    shower_flow_lpm: float = _key(const.DEFAULT_SHOWER_FLOW_LPM, finite_float)
    staleness_max_age_scale: float = _key(const.DEFAULT_STALENESS_SCALE, finite_float)
    target_temperature: float = _key(const.DEFAULT_TARGET_TEMP, finite_float)
    thermal_bridge_frsi: float = _key(const.DEFAULT_THERMAL_BRIDGE_FRSI, finite_float)
    vvc_lead_minutes: float = _key(const.DEFAULT_VVC_LEAD_MINUTES, finite_float)
    wood_lighting_lead_minutes: float = _key(const.DEFAULT_WOOD_LIGHTING_LEAD_MINUTES, _lead_minutes)
    wood_tank_volume: float = _key(const.DEFAULT_WOOD_TANK_VOLUME, _nonzero_number)

    # Numbers other readers take off the stored mapping. Declared so each has one parse,
    # and the migration repairs a non-number stored under it (D1-s2-05).
    away_dhw_min_temperature: float = _key(const.DEFAULT_AWAY_DHW_MIN_TEMP, finite_float)
    away_temperature: float = _key(const.DEFAULT_AWAY_TEMPERATURE, finite_float)
    buffer_cooling_rate: float = _key(const.DEFAULT_BUFFER_COOLING_RATE, finite_float)
    buffer_max_temperature: float = _key(const.DEFAULT_BUFFER_MAX_TEMP, finite_float)
    buffer_tank_heat_loss: float = _key(const.DEFAULT_BUFFER_TANK_LOSS, finite_float)
    buffer_tank_volume: float = _key(const.DEFAULT_BUFFER_TANK_VOLUME, finite_float)
    combi_charge_below: float = _key(0.0, finite_float)
    combi_dhw_effectiveness: float = _key(const.DEFAULT_COMBI_DHW_EFFECTIVENESS, finite_float)
    combi_potable_volume_l: float = _key(const.DEFAULT_COMBI_POTABLE_VOLUME_L, finite_float)
    dhw_cooling_rate: float = _key(const.DEFAULT_DHW_COOLING_RATE, finite_float)
    dhw_daily_consumption: float = _key(const.DEFAULT_DHW_DAILY_CONSUMPTION, finite_float)
    dhw_idle_min_temperature: float = _key(const.DEFAULT_DHW_IDLE_MIN_TEMP, finite_float)
    dhw_inlet_seasonal_amplitude: float = _key(const.DEFAULT_DHW_INLET_SEASONAL_AMPLITUDE, finite_float)
    dhw_inlet_temp: float = _key(const.DEFAULT_DHW_INLET_TEMP, finite_float)
    dhw_legionella_interval_days: float = _key(const.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS, finite_float)
    dhw_legionella_min_interval_days: float = _key(const.DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS, finite_float)
    dhw_legionella_temperature: float = _key(const.DEFAULT_DHW_LEGIONELLA_TEMP, finite_float)
    dhw_min_temperature: float = _key(const.DEFAULT_DHW_MIN_TEMP, finite_float)
    dhw_setpoint: float = _key(const.DEFAULT_DHW_SETPOINT, finite_float)
    tank_room_temperature: float = _key(const.DEFAULT_TANK_ROOM_TEMP, finite_float)
    ecl110_pid_time_constant_hours: float = _key(const.DEFAULT_ECL110_PID_TIME_CONSTANT, finite_float)
    flow_heat_c: float = _key(const.DEFAULT_FLOW_HEAT_C, finite_float)
    flow_min_lift_k: float = _key(const.DEFAULT_FLOW_MIN_LIFT_K, finite_float)
    greywater_recovery_effectiveness: float = _key(const.DEFAULT_GREYWATER_RECOVERY, finite_float)
    grid_fee_fixed: float = _key(const.DEFAULT_GRID_FEE_FIXED, finite_float)
    heat_pump_cop_nominal: float = _key(const.DEFAULT_HEAT_PUMP_COP_NOMINAL, _nonzero_number)
    heat_pump_cop_partload_derate: float = _key(const.DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE, finite_float)
    heat_pump_max_power: float = _key(const.DEFAULT_HEAT_PUMP_MAX_POWER, finite_float)
    heat_pump_max_outlet_temp: float | None = _key(None, finite_float)
    heat_pump_min_power: float = _key(const.DEFAULT_HEAT_PUMP_MIN_POWER, finite_float)
    heated_area_m2: float = _key(const.DEFAULT_HEATED_AREA, finite_float)
    house_heat_loss_coefficient: float = _key(const.DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT, finite_float)
    house_heat_loss_scale: float = _key(const.DEFAULT_HOUSE_HEAT_LOSS_SCALE, finite_float)
    house_thermal_mass: float = _key(const.DEFAULT_HOUSE_THERMAL_MASS, finite_float)
    inter_zone_heat_transfer: float = _key(const.DEFAULT_INTER_ZONE_TRANSFER, finite_float)
    lower_floor_heat_loss: float = _key(const.DEFAULT_LOWER_FLOOR_HEAT_LOSS, finite_float)
    lower_floor_loss_ratio: float = _key(const.DEFAULT_LOWER_FLOOR_LOSS_RATIO, finite_float)
    lower_floor_thermal_mass: float = _key(const.DEFAULT_LOWER_FLOOR_THERMAL_MASS, finite_float)
    price_surcharge: float = _key(const.DEFAULT_PRICE_SURCHARGE, finite_float)
    price_vat: float = _key(const.DEFAULT_PRICE_VAT, _nonzero_number)
    radiator_power_fraction: float = _key(const.DEFAULT_RADIATOR_POWER_FRACTION, finite_float)
    rain_heat_loss_multiplier: float = _key(const.DEFAULT_RAIN_HEAT_LOSS_MULTIPLIER, finite_float)
    slab_heat_transfer: float = _key(const.DEFAULT_SLAB_HEAT_TRANSFER, finite_float)
    slab_thermal_mass: float = _key(const.DEFAULT_SLAB_THERMAL_MASS, finite_float)
    solar_heat_gain_coefficient: float = _key(const.DEFAULT_SOLAR_HEAT_GAIN_COEFF, finite_float)
    solar_orientation_factor: float = _key(const.DEFAULT_SOLAR_ORIENTATION_FACTOR, finite_float)
    solar_upper_fraction: float = _key(const.DEFAULT_SOLAR_UPPER_FRACTION, finite_float)
    upper_floor_area_ratio: float = _key(const.DEFAULT_UPPER_FLOOR_AREA_RATIO, finite_float)
    upper_floor_heat_loss: float = _key(const.DEFAULT_UPPER_FLOOR_HEAT_LOSS, finite_float)
    upper_floor_thermal_mass: float = _key(const.DEFAULT_UPPER_FLOOR_THERMAL_MASS, finite_float)
    wind_sensitivity_factor: float = _key(const.DEFAULT_WIND_SENSITIVITY, finite_float)
    window_area: float = _key(const.DEFAULT_WINDOW_AREA, finite_float)
    wood_furnace_efficiency: float = _key(const.DEFAULT_WOOD_FURNACE_EFFICIENCY, finite_float)
    wood_price_sek_m3: float | None = _key(None, finite_float)
    hybrid_source_cost: float | None = _key(None, finite_float)
    hybrid_source_capacity_kw: float = _key(0.0, finite_float)
    hybrid_source_hold_temp: float = _key(0.0, finite_float)
    hybrid_source_design_spread: float = _key(const.DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K, _nonzero_number)
    room_source_a_surface_coeff: float | None = _key(None, finite_float)
    room_source_a_firing_kwh: float | None = _key(None, finite_float)
    room_source_a_burn_hours: float | None = _key(None, finite_float)
    room_source_a_decay_hours: float | None = _key(None, finite_float)
    room_source_a_factor: float | None = _key(None, finite_float)
    room_source_a_rated_kw: float | None = _key(None, finite_float)
    room_source_b_surface_coeff: float | None = _key(None, finite_float)
    room_source_b_firing_kwh: float | None = _key(None, finite_float)
    room_source_b_burn_hours: float | None = _key(None, finite_float)
    room_source_b_decay_hours: float | None = _key(None, finite_float)
    room_source_b_factor: float | None = _key(None, finite_float)
    room_source_b_rated_kw: float | None = _key(None, finite_float)
    scenario_flat_price: float = _key(const.DEFAULT_SCENARIO_FLAT_PRICE, finite_float)
    scenario_scale: float = _key(const.DEFAULT_SCENARIO_SCALE, finite_float)
    scenario_offset: float = _key(const.DEFAULT_SCENARIO_OFFSET, finite_float)
    scenario_currency_factor: float = _key(const.DEFAULT_SCENARIO_CURRENCY_FACTOR, _nonzero_number)
    # A fraction this version cannot read caps nothing: None, not the default.
    silent_mode_power_fraction: float | None = _key(const.DEFAULT_SILENT_MODE_FRACTION, _refused_number)
    space_setpoint_high_limit_c: float | None = _key(None, _refused_number)

    # Optional numbers: None keeps the weekday or ordinary-day value.
    comfort_temp_day_weekend: float | None = _key(None, finite_float)
    comfort_temp_night_weekend: float | None = _key(None, finite_float)
    holiday_comfort_temp_day: float | None = _key(None, finite_float)
    holiday_comfort_temp_night: float | None = _key(None, finite_float)

    # Whole numbers.
    day_end_hour: int = _key(const.DEFAULT_DAY_END_HOUR, _whole)
    day_start_hour: int = _key(const.DEFAULT_DAY_START_HOUR, _whole)
    day_end_hour_weekend: int | None = _key(None, _whole)
    day_start_hour_weekend: int | None = _key(None, _whole)
    ecl110_mqtt_qos: int = _key(const.DEFAULT_ECL110_QOS, _whole)
    holiday_day_end_hour: int | None = _key(None, _whole)
    holiday_day_start_hour: int | None = _key(None, _whole)

    # Choices and text. An ECL110 topic is exactly what the options flow
    # stored, "" when absent: the shipped default topics standing in for an
    # absent key had an install with no ECL110 publishing to them (R5-D12-01).
    ecl110_command_topic: str = _key("", _text)
    ecl110_displace_set_topic: str = _key("", _text)
    ecl110_state_topic: str = _key("", _text)
    dhw_disinfection_mode: str = _key(
        const.DEFAULT_DHW_DISINFECTION_MODE, _OneOf(frozenset((FREQ_MODE_OBSERVE, FREQ_MODE_CONTROL))))
    freq_control_mode: str = _key(const.DEFAULT_FREQ_CONTROL_MODE, _text)
    mixing_valve_write_target_kind: str = _key(
        const.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND, _OneOf(mixing_valve.WRITE_TARGET_KINDS))
    # A kind this version does not know falls back to offset.
    heat_curve_target_kind: str = _key(
        const.DEFAULT_HEAT_CURVE_TARGET_KIND, _OneOf(frozenset(const.HEAT_CURVE_TARGET_KINDS)))
    peak_tariff_hours: str = _key(const.DEFAULT_PEAK_TARIFF_HOURS, _text)
    peak_tariff_months: str = _key(const.DEFAULT_PEAK_TARIFF_MONTHS, _text)
    price_source: str = _key(const.DEFAULT_PRICE_SOURCE, _text)
    quiet_off_windows: str = _key("", _spec)
    quiet_silent_windows: str = _key("", _spec)
    pump_duty_mode: str = _key(const.DEFAULT_PUMP_DUTY_MODE, _OneOf(frozenset(const.PUMP_DUTY_MODES)))
    mode_leg_heat_min_minutes: float = _key(const.DEFAULT_MODE_LEG_MIN_MINUTES, _leg_minutes)
    mode_leg_dhw_min_minutes: float = _key(const.DEFAULT_MODE_LEG_MIN_MINUTES, _leg_minutes)
    silent_mode_windows: Any = _key(const.DEFAULT_SILENT_MODE_WINDOWS, _or_default)
    solar_forecast_source: str = _key(const.DEFAULT_SOLAR_FORECAST_SOURCE, _text)
    solar_location: Any = _key(None, _as_stored)
    space_setpoint_unit: str = _key(const.DEFAULT_SPACE_SETPOINT_UNIT, _OneOf(frozenset(const.SPACE_SETPOINT_UNITS)))
    room_source_a_kind: str = _rs_kind_slot()
    room_source_a_zone: str = _rs_zone_slot()
    room_source_b_kind: str = _rs_kind_slot()
    room_source_b_zone: str = _rs_zone_slot()
    scenario_source: str = _key(const.DEFAULT_SCENARIO_SOURCE, _OneOf(frozenset(const.SCENARIO_SOURCES)))
    scenario_template: str = _key(const.DEFAULT_SCENARIO_TEMPLATE, _OneOf(frozenset(const.SCENARIO_TEMPLATES)))
    combi_store: str = _key(const.COMBI_STORE_SEPARATE, _OneOf(frozenset((const.COMBI_STORE_SEPARATE, *const.COMBI_STORE_VALUES))))
    @classmethod
    def from_mapping(cls, merged: Mapping[str, Any]) -> EntryConfig:
        """Parse ``merged``: an absent key is its default, a present one its parse.

        An ``EntryConfig`` is returned as it is: it was parsed once already.
        """
        if isinstance(merged, EntryConfig):
            return merged
        parsed = {
            f.name: f.metadata["parse"](merged[f.name], f.default)
            for f in fields(cls)
            if f.metadata and f.name in merged
        }
        return cls(raw=MappingProxyType(dict(merged)), **_known_zones(parsed))

    def fuse_kw_at(self, amps: float) -> float:
        """A main fuse of ``amps`` A: its continuous capacity, kW, over the configured phases."""
        return amps * max(1, int(self.main_fuse_phases)) * 230.0 / 1000.0

    def fuse_kw(self) -> float | None:
        """The configured main fuse's continuous capacity, kW; None when no fuse is set."""
        amps = self.main_fuse_amperes
        return self.fuse_kw_at(amps) if amps > 0 else None

    def __reduce__(self) -> tuple[Any, ...]:
        """Copy and pickle by value: the read-only view of ``raw`` cannot be pickled.

        ``copy.deepcopy`` and ``pickle`` rebuild an equal, still frozen
        object from a plain dict of the stored values and the parsed fields,
        without parsing again.
        """
        parsed = {f.name: getattr(self, f.name) for f in fields(self) if f.metadata}
        return (_restore, (dict(self.raw), parsed))

    def __getitem__(self, key: str) -> Any:
        return self.raw[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self.raw)

    def __len__(self) -> int:
        return len(self.raw)


#: The parses that read a value they refuse as the key's default, so a refused
#: stored value and an absent key parse alike.
_DEFAULTED_NUMBERS: tuple[Parse, ...] = (
    finite_float, _nonzero_number, _interval_minutes, _lead_minutes, _leg_minutes, _whole,
)


def number_repairs(stored: Mapping[str, Any]) -> dict[str, float | int | None]:
    """Each defaulted numeric key ``stored`` holds a non-number for: its parse, or None.

    An earlier release could store text, a list, a dict or ``None`` under a
    numeric option (D1-s2-05). The parse reads numeric text as its number and
    anything else as the default, but the thermal table and the comfort band
    read the stored value and raised on it at setup or on every cycle.
    Storing what the parse reads changes no parsed field, every raw reader
    then reads what the parse does, and a key whose presence a reader takes (a
    zone, the hot-water tank) stays present. A stored None is no value (v4.0.0
    T3) and is dropped, as is a key whose default is None.
    """
    return {
        f.name: None if value is None else f.metadata["parse"](value, f.default)
        for f in fields(EntryConfig)
        if f.metadata
        and f.metadata["parse"] in _DEFAULTED_NUMBERS
        and f.name in stored
        and (isinstance(value := stored[f.name], bool) or not isinstance(value, (int, float)))
    }


def choice_repairs(stored: Mapping[str, Any]) -> dict[str, str | None]:
    """Each choice key ``stored`` holds a non-string for: None drops None, else its default."""
    return {
        f.name: None if value is None else f.metadata["parse"](value, f.default)
        for f in fields(EntryConfig)
        if f.metadata
        and isinstance(f.metadata["parse"], _OneOf)
        and f.name in stored
        and not isinstance(value := stored[f.name], str)
    }


def repaired_numbers(stored: Mapping[str, Any], repairs: Mapping[str, float | int | str | None]) -> dict[str, Any]:
    """``stored`` with ``repairs`` applied: a number replaces its non-number, None drops the key."""
    return {
        key: repairs.get(key, value)
        for key, value in stored.items()
        if key not in repairs or repairs[key] is not None
    }


def _restore(raw: dict[str, Any], parsed: dict[str, Any]) -> EntryConfig:
    """``EntryConfig.__reduce__``'s constructor: the stored values and their parse."""
    return EntryConfig(raw=MappingProxyType(raw), **parsed)


# -- the factory reset (R10-FACTORY-RESET) ------------------------------------

#: What a factory reset keeps: the wiring that connects the entry to the house,
#: each with the reason. Every other stored key is a setting and is dropped.
_WIRING: dict[str, str] = {
    "name": "the entry's name (Home Assistant's CONF_NAME), not a setting",
    const.CONF_COMPRESSOR_FREQ_SENSOR: "an entity assignment",
    const.CONF_ZONE_GROUPS: "zone topology: which rooms, emitter and sensor each group is",
    const.CONF_PRICE_SOURCE: "the price source",
    const.CONF_TIBBER_TOKEN: "the price source's credential",
    const.CONF_SOLAR_FORECAST_SOURCE: "the solar feed, the price source's sibling: "
    "its default would leave an assigned radiation sensor unread",
    const.CONF_TWO_ZONE_MODE: "zone topology, written as the settings in force derive it",
    const.CONF_UPPER_EMITTER: "emitter topology",
    const.CONF_LOWER_EMITTER: "emitter topology",
    const.CONF_ZONE_EMITTERS: "emitter topology: each floor's kinds and sizes",
    const.CONF_DHW_ENABLED: "tank topology, written as the settings in force derive it",
    const.CONF_COMBI_STORE: "tank plumbing: whether the two tanks are zones of one combi store",
    const.CONF_COMBI_CHARGE_BELOW: "tank plumbing: share of a combi hot-water charge warming the lower zone",
    const.CONF_DHW_COMBI_TANK_TYPE: "tank plumbing: the combi tank's construction",
    const.CONF_BUFFER_TANK_VOLUME: "tank plumbing: a combi store needs its buffer volume to stay active",
    const.CONF_TANK_COUPLING: "tank plumbing: whether the two tanks are joined",
    const.CONF_PUMP_INLET: "tank plumbing: where the pump draws from",
    const.CONF_DHW_EXCHANGER: "tank plumbing: the separate hot-water tank's coil or jacket",
    const.CONF_WOOD_FURNACE_ENABLED: "furnace topology, written as the settings in force derive it",
    const.CONF_DHW_WOOD_COIL_ENABLED: "tank plumbing: a coil the furnace heats",
    const.CONF_ROOM_SOURCE_A_KIND: "what room source A's assigned entities are",
    const.CONF_ROOM_SOURCE_A_ZONE: "which zone room source A heats",
    const.CONF_ROOM_SOURCE_B_KIND: "what room source B's assigned entities are",
    const.CONF_ROOM_SOURCE_B_ZONE: "which zone room source B heats",
    const.CONF_MIXING_VALVE_MODE: "valve topology",
    const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "what the valve's write entity is",
    const.CONF_SPACE_SETPOINT_UNIT: "what the setpoint entity's number means",
    const.CONF_TOPOLOGY_LAYOUT: "the plant layout",
    const.CONF_TOPOLOGY_POSITIONS: "the plant diagram's sensor positions",
    const.CONF_ECL110_COMMAND_TOPIC: "the controller's MQTT wiring",
    const.CONF_ECL110_DISPLACE_SET_TOPIC: "the controller's MQTT wiring",
    const.CONF_ECL110_STATE_TOPIC: "the controller's MQTT wiring",
    const.CONF_ECL110_QOS: "the controller's MQTT wiring",
    const.CONF_ECL110_RETAIN: "the controller's MQTT wiring",
    # ghc-d03: FACTORY_KEPT keeps the _entity key; without its kind a reset
    # would keep the entity and drop what it is.
    const.CONF_HEAT_CURVE_TARGET_KIND: "what the heat-curve entity is",
    const.CONF_MODBUS_PREFILL_PREFIX: "the heat pump device the entities came from",
    const.CONF_MAIN_FUSE_A: "the house's main fuse: a default arms the fuse guard "
    "against a fuse the house does not have",
    const.CONF_MAIN_FUSE_PHASES: "the house's main fuse",
}
FACTORY_KEPT: Mapping[str, str] = MappingProxyType({
    **{
        key: "an entity assignment"
        for name, key in vars(const).items()
        if name.startswith("CONF_") and isinstance(key, str) and key.endswith(("_entity", "_entities"))
    },
    **_WIRING,
})

Settings = tuple[Mapping[str, Any], Mapping[str, Any]]

#: The keys ``entry.data`` stores: the first-screen answers no options page
#: edits. Every other key is stored in ``entry.options``, so a key has one
#: place and every writer agrees with the reader, ``{**data, **options}``
#: (R11-SEAM-config, #4505). ``tests/config_flow_steps.py`` derives the set from
#: the first screen and the options registry and fails when it moves.
DATA_ONLY: frozenset[str] = frozenset({
    "name",
    const.CONF_PRICE_SOURCE,
    const.CONF_TIBBER_TOKEN,
    const.CONF_WEATHER_ENTITY,
})


def placed(effective: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """``effective`` -- an entry's ``{**data, **options}`` -- as the (data, options)
    pair storing each key in its one place: ``DATA_ONLY`` in data, the rest in options."""
    return ({k: v for k, v in effective.items() if k in DATA_ONLY},
            {k: v for k, v in effective.items() if k not in DATA_ONLY})


def settings_of(data: Mapping[str, Any], options: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """The (data, options) keys a factory reset drops: what its undo point keeps."""
    return ({k: v for k, v in data.items() if k not in FACTORY_KEPT},
            {k: v for k, v in options.items() if k not in FACTORY_KEPT})


def with_settings(wiring: Settings, settings: Settings) -> tuple[dict[str, Any], dict[str, Any]]:
    """``wiring``'s ``FACTORY_KEPT`` keys over ``settings``' others, per (data, options)."""
    kept = [{k: v for k, v in side.items() if k in FACTORY_KEPT} for side in wiring]
    rest = settings_of(*settings)
    return {**rest[0], **kept[0]}, {**rest[1], **kept[1]}


#: The kept keys a settings reset writes, in ``factory_settings``' order: the
#: topology the dropped keys implied, so its undo point records them as they were.
FACTORY_PINNED: Mapping[str, str] = MappingProxyType({
    const.CONF_TWO_ZONE_MODE: "an auto-mode house is two-zone by the zone masses the reset drops",
    const.CONF_DHW_ENABLED: "the tank's presence, implied by its settings",
    const.CONF_WOOD_FURNACE_ENABLED: "the furnace's presence, implied by its settings",
})


def undo_point(scope: str, data: Mapping[str, Any], options: Mapping[str, Any]) -> dict[str, Any]:
    """A reset's ``before_reset`` record: its scope, the settings it drops and,
    per (data, options), the ``FACTORY_PINNED`` keys it writes as they were."""
    if scope == const.FACTORY_RESET_SCOPES[1]:
        return {"scope": scope}
    pinned = [{k: side[k] for k in FACTORY_PINNED if k in side} for side in (data, options)]
    return {"scope": scope, "settings": list(settings_of(data, options)), "pinned": pinned}


def _side_pair(raw: Any) -> tuple[dict[str, Any], dict[str, Any]] | None:
    """A stored (data, options) pair, as the snapshot store writes one, or None."""
    if isinstance(raw, list) and len(raw) == 2 and all(isinstance(side, dict) for side in raw):
        return raw[0], raw[1]
    return None


def undone_settings(
    data: Mapping[str, Any], options: Mapping[str, Any], undo: Mapping[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]] | None:
    """The (data, options) undoing a reset's ``undo_point`` over the wiring in force,
    or None where the reset kept the settings (or the record is malformed)."""
    settings, pinned = _side_pair(undo.get("settings")), _side_pair(undo.get("pinned"))
    if settings is None or pinned is None:
        return None
    unpinned = [{k: v for k, v in side.items() if k not in FACTORY_PINNED} for side in (data, options)]
    wiring = ({**unpinned[0], **pinned[0]}, {**unpinned[1], **pinned[1]})
    # A record written before the placement migration holds settings in data:
    # placing the restored pair stores each where the entry now keeps it.
    data_side, options_side = with_settings(wiring, (settings[0], settings[1]))
    return placed({**data_side, **options_side})


def factory_settings(
    data: Mapping[str, Any], options: Mapping[str, Any], *, two_zone: bool, dhw: bool, wood: bool,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """The entry's (data, options) after a factory reset: ``FACTORY_KEPT`` alone.

    A dropped key reads as its default through the parse that reads it absent,
    so the defaults have one home. The topology a dropped key implied -- the
    caller's parsed parameters, ``two_zone`` ``dhw`` ``wood`` -- is pinned
    first: an auto-mode house is two-zone by its zone masses, and dropping
    those would make it single-zone; the DHW and wood flags likewise.
    """
    pinned = dict(zip(FACTORY_PINNED, (const.TWO_ZONE_MODE_ON if two_zone else const.TWO_ZONE_MODE_OFF, dhw, wood)))
    data_side, options_side = with_settings((data, {**options, **pinned}), ({}, {}))
    return placed({**data_side, **options_side})


def _room_group_id(entity_id: str, used: set[str]) -> str:
    """Unique valid zone group slug derived from ``entity_id``."""
    raw = re.sub(r"[^a-z0-9_-]+", "_", entity_id.split(".", 1)[-1].lower()).strip("_-")
    base = (raw if raw and raw[0].isalnum() else f"room_{raw}" if raw else "room")[:32]
    candidate = base
    suffix = 2
    while candidate in used:
        tail = f"-{suffix}"
        candidate = f"{base[:32 - len(tail)]}{tail}"
        suffix += 1
    used.add(candidate)
    return candidate


def _group_for_room(entity_id: str, used: set[str], default_mass_kwh_per_k: float) -> ZoneGroupSpec:
    label = entity_id.split(".", 1)[-1].replace("_", " ").strip().title() or entity_id
    return ZoneGroupSpec(
        group_id=_room_group_id(entity_id, used),
        label=label,
        rooms=(entity_id,),
        thermal_mass_kwh_per_k=default_mass_kwh_per_k,
        sensor_entity=entity_id,
    )


def _kept_rooms(existing: Sequence[ZoneGroupSpec], wanted: set[str]) -> tuple[dict[str, ZoneGroupSpec], set[str]]:
    kept: dict[str, ZoneGroupSpec] = {}
    used: set[str] = set()
    for group in existing:
        matched = [r for r in group.rooms if r in wanted and r not in kept]
        if matched:
            first = matched[0]
            kept[first] = group if group.rooms == (first,) else replace(group, rooms=(first,))
            used.add(group.group_id)
    return kept, used


def _prune_adjacency(group: ZoneGroupSpec, live_ids: set[str]) -> ZoneGroupSpec:
    if all(peer in live_ids for peer, _ in group.adjacency):
        return group
    return replace(group, adjacency=tuple(pair for pair in group.adjacency if pair[0] in live_ids))


def rooms_to_zone_groups(
    room_entities: Sequence[str],
    *,
    existing: Sequence[ZoneGroupSpec] = (),
    default_mass_kwh_per_k: float = 2.0,
) -> tuple[ZoneGroupSpec, ...]:
    """Build 1-room-per-group ``ZoneGroupSpec`` entries, preserving existing slots.

    Single-room groups matching ``room_entities`` are kept verbatim (including
    ``actuation_slot``). A multi-room group keeps its first matching room under
    its original ``group_id`` and history; remaining rooms receive fresh specs.
    Adjacency links targeting removed groups are pruned so the result stays valid.
    """
    if default_mass_kwh_per_k <= 0.0:
        raise ValueError("default_mass_kwh_per_k is not above 0")
    ordered = list(dict.fromkeys(room_entities))[:ZONE_GROUPS_MAX]
    if not ordered:
        return ()
    kept, used = _kept_rooms(existing, set(ordered))
    built = [kept[r] if r in kept else _group_for_room(r, used, default_mass_kwh_per_k) for r in ordered]
    live_ids = {g.group_id for g in built}
    return tuple(_prune_adjacency(g, live_ids) for g in built)


#: The fields only one topology reads. On two zones every reader takes the
#: floors' masses and losses instead of the whole house's (D17-s1-03,
#: D17-s3-02). The two-zone keys' presence is what makes an "auto" config
#: two-zone. On one zone nothing reads them (R11-LATE-P2-ZONE-GATE) but
#: the solar orientation, which weighs the sun on a house forced to one zone
#: too. They are the two-zone page's whole set (R12 D17-s1-03).
SINGLE_ZONE_HOUSE_FIELDS: tuple[str, ...] = (
    const.CONF_HOUSE_THERMAL_MASS,
    const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT,
)
TWO_ZONE_FIELDS: tuple[str, ...] = (
    const.CONF_UPPER_FLOOR_THERMAL_MASS, const.CONF_LOWER_FLOOR_THERMAL_MASS,
    const.CONF_UPPER_FLOOR_HEAT_LOSS, const.CONF_LOWER_FLOOR_HEAT_LOSS,
    const.CONF_INTER_ZONE_TRANSFER, const.CONF_RADIATOR_POWER_FRACTION,
    const.CONF_UPPER_FLOOR_AREA_RATIO, const.CONF_SOLAR_ORIENTATION_FACTOR,
)


def two_zone_from_config(config: Mapping[str, Any]) -> bool:
    """Whether the model runs two zones: the one answer every reader takes.

    Two-zone and DHW are inferred from whether their settings are present
    at all, rather than from a flag, so an entry written before either
    existed keeps working. The mode key (v4.0.0) is an explicit override
    on top: presence alone can never turn the model *off*, because an
    options page saves a value and never removes a zone key. "auto" — the
    default, so every entry without the key — is the presence rule
    unchanged; an unknown value is
    treated as "auto" rather than silently disabling a running model.
    """
    two_zone_mode = str(
        config.get(const.CONF_TWO_ZONE_MODE, const.DEFAULT_TWO_ZONE_MODE)
    )
    if two_zone_mode == const.TWO_ZONE_MODE_ON:
        return True
    if two_zone_mode == const.TWO_ZONE_MODE_OFF:
        return False
    return any(key in config for key in TWO_ZONE_FIELDS)
