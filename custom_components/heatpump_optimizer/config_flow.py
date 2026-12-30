"""Config flow for Heat Pump Cost Optimizer integration."""
from __future__ import annotations

import hashlib
import logging
import math
from collections.abc import Awaitable, Callable, Iterable, Mapping
from functools import partial
from typing import TYPE_CHECKING, Any, Final, NamedTuple, Protocol, TypedDict, cast

import aiohttp
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import AbortFlow, section
from homeassistant.helpers import entity_registry as er, selector
from homeassistant.helpers.aiohttp_client import async_get_clientsession

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlowResult

    from .coordinator import HeatPumpOptimizerConfigEntry


class _ShowFormParent(Protocol):
    hass: Any

    def async_show_form(
        self,
        *,
        step_id: str | None = None,
        data_schema: vol.Schema | None = None,
        errors: dict[str, str] | None = None,
        description_placeholders: Mapping[str, str] | None = None,
        last_step: bool | None = None,
        preview: str | None = None,
    ) -> ConfigFlowResult: ...

from .const import (
    finite_float, same_setting, typed_number, DEFAULT_DEVICE_NAME, FACTORY_RESET_SCOPES, DOMAIN, CONFIG_ENTRY_MINOR_VERSION, CONFIG_ENTRY_VERSION, CONF_TIBBER_TOKEN,
    CONF_PRICE_SOURCE, CONF_PRICE_ENTITY, CONF_PRICE_VAT, CONF_PRICE_SURCHARGE, DEFAULT_PRICE_SOURCE,
    DEFAULT_PRICE_VAT, DEFAULT_PRICE_SURCHARGE, PRICE_SOURCE_ENTITY, PRICE_SOURCES, CONF_WEATHER_ENTITY,
    CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_HEAT_PUMP_SWITCH_ENTITY, CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_DEFROST_ENTITY, CONF_HEAT_PUMP_ONLINE_ENTITY, CONF_HEAT_PUMP_FAULT_ENTITY,
    CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES, FAULT_TEXT_ENTITIES_MAX, CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, CONF_HEATER_ON_POWER_METER, HEATER_ON_METER_NO, HEATER_ON_METER_YES,
    CONF_HEAT_PUMP_DUTY_ENTITY, CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, CONF_SOLAR_RADIATION_ENTITY,
    CONF_SOLAR_FORECAST_SOURCE, CONF_SOLAR_LOCATION, DEFAULT_SOLAR_FORECAST_SOURCE, SOLAR_SOURCES,
    CONF_FLOOR_RETURN_TEMP_ENTITY, CONF_BUFFER_MAX_TEMP, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_ROOM_TEMPERATURE_ENTITIES,
    CONF_ROOM_LIFT_ENABLED, DEFAULT_ROOM_LIFT_ENABLED, CONF_MIXING_VALVE_MODE, CONF_MIXING_VALVE_TARGET,
    CONF_MIXING_VALVE_TARGET_ENTITY, CONF_MIXING_VALVE_WRITE_ENTITY, CONF_MIXING_VALVE_WRITE_TARGET_KIND,
    DEFAULT_BUFFER_MAX_TEMP, DEFAULT_TANK_ROOM_TEMP, DEFAULT_MIXING_VALVE_TARGET,
    DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND, CONF_FLOW_CURVE_COP_ENABLED, DEFAULT_FLOW_CURVE_COP_ENABLED,
    CONF_BUFFER_TANK_TEMP_ENTITY, CONF_DHW_TEMP_ENTITY, CONF_ECL110_COMMAND_TOPIC, CONF_ECL110_DISPLACE_SET_TOPIC,
    CONF_HEAT_CURVE_DISPLACE_ENTITY, CONF_HEAT_CURVE_OFFSET_BAND_K, CONF_HEAT_CURVE_PERSISTENT_BAND_K,
    CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY,
    CONF_HEAT_CURVE_TARGET_KIND, DEFAULT_HEAT_CURVE_OFFSET_BAND_K, DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K,
    DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY,
    DEFAULT_HEAT_CURVE_TARGET_KIND, HEAT_CURVE_KIND_PERSISTENT, HEAT_CURVE_OFFSET_BAND_RANGE_K,
    HEAT_CURVE_PERSISTENT_BAND_RANGE_K, HEAT_CURVE_PERSISTENT_MIN_DWELL_RANGE_MINUTES,
    HEAT_CURVE_PERSISTENT_WRITES_PER_DAY_RANGE, HEAT_CURVE_TARGET_KINDS, CONF_ECL110_STATE_TOPIC,
    CONF_ECL110_QOS, CONF_ECL110_RETAIN, CONF_ECL110_DISPLACE_MIN, CONF_ECL110_DISPLACE_MAX,
    CONF_ECL110_PID_TIME_CONSTANT, CONF_TARGET_TEMP, CONF_MIN_TEMP, CONF_NIGHT_MIN_OFFSET, CONF_MAX_TEMP, CONF_COMFORT_TEMP_DAY,
    CONF_COMFORT_TEMP_NIGHT, CONF_COMFORT_TEMP_DAY_WEEKEND, CONF_COMFORT_TEMP_NIGHT_WEEKEND,
    CONF_DAY_START_HOUR_WEEKEND, CONF_DAY_END_HOUR_WEEKEND, CONF_HOLIDAY_CALENDAR_ENTITY,
    CONF_HOLIDAY_DHW_WINDOWS, CONF_HOLIDAY_COMFORT_DAY, CONF_HOLIDAY_COMFORT_NIGHT,
    CONF_HOLIDAY_DAY_START_HOUR, CONF_HOLIDAY_DAY_END_HOUR, AFTER_SAVE_CLOSE, AFTER_SAVE_MENU,
    CONF_AFTER_SAVE, COMFORT_TEMP_DAY_SELECTOR_MAX, COMFORT_TEMP_DAY_SELECTOR_MIN,
    COMFORT_TEMP_NIGHT_SELECTOR_MAX, COMFORT_TEMP_NIGHT_SELECTOR_MIN, CONF_DAY_START_HOUR,
    CONF_DAY_END_HOUR, CONF_HOUSE_THERMAL_MASS, CONF_HOUSE_HEAT_LOSS_COEFFICIENT, CONF_SLAB_THERMAL_MASS,
    CONF_SLAB_HEAT_TRANSFER, CONF_HEAT_PUMP_COP_NOMINAL, CONF_COP_ENTITY, CONF_COP_LEARNING_ENABLED, CONF_COP_MAP,
    CONF_COP_SEES_DHW, CONF_COP_SOURCE, DEFAULT_COP_LEARNING_ENABLED, CONF_COP_MAP_INCLUDES_DEFROST,
    DEFAULT_COP_MAP, DEFAULT_COP_MAP_INCLUDES_DEFROST, CONF_HEAT_PUMP_MAX_POWER, CONF_HEAT_PUMP_MIN_POWER,
    CONF_HEAT_PUMP_COP_PARTLOAD_DERATE, CONF_UPPER_FLOOR_THERMAL_MASS, CONF_LOWER_FLOOR_THERMAL_MASS,
    CONF_UPPER_FLOOR_HEAT_LOSS, CONF_LOWER_FLOOR_HEAT_LOSS, CONF_INTER_ZONE_TRANSFER,
    CONF_RADIATOR_POWER_FRACTION, CONF_UPPER_FLOOR_AREA_RATIO, CONF_BUFFER_TANK_VOLUME, CONF_TANK_ROOM_TEMP,
    CONF_BUFFER_ROOM_TEMP_ENTITY, COMBI_TANK_CUSTOM, COMBI_TANK_PRESETS, CONF_COMBI_DHW_EFFECTIVENESS,
    COMBI_CHARGE_BELOW_UNIFORM, COMBI_STORE_MODES, COMBI_STORE_SEPARATE,
    COMBI_STORE_UNASKED, COMBI_STORE_UNIFORM, COMBI_STORE_VALUES, CONF_COMBI_CHARGE_BELOW,
    CONF_COMBI_POTABLE_VOLUME_L, CONF_COMBI_STORE, CONF_DHW_COMBI_LEGIONELLA_FORCE,
    CONF_DHW_COMBI_TANK_TYPE, DEFAULT_COMBI_DHW_EFFECTIVENESS, DEFAULT_COMBI_POTABLE_VOLUME_L,
    DEFAULT_DHW_COMBI_LEGIONELLA_FORCE, DEFAULT_DHW_COMBI_TANK_TYPE,
    CONF_WINDOW_AREA, POSITIVE_PARAM_FLOOR, CONF_SOLAR_ORIENTATION_FACTOR, CONF_SOLAR_HEAT_GAIN_COEFF,
    CONF_DHW_TANK_VOLUME, CONF_DHW_SETPOINT, CONF_DHW_SETPOINT_ENTITY, CONF_DHW_MIN_TEMP,
    CONF_DHW_DAILY_CONSUMPTION, CONF_DHW_COOLING_RATE, CONF_DHW_SCHEDULE_ENABLED, CONF_DHW_WINDOWS,
    CONF_DHW_WINDOWS_BY_DAY, CONF_DHW_WINDOWS_DAY, CONF_DHW_IDLE_MIN_TEMP, CONF_DHW_LEGIONELLA_ENABLED,
    CONF_HEAT_PUMP_MAX_OUTLET_TEMP,
    CONF_DHW_LEGIONELLA_TEMP,
    CONF_DHW_LEGIONELLA_INTERVAL_DAYS,
    CONF_DHW_INLET_TEMP,
    DEFAULT_DHW_INLET_TEMP,
    CONF_DHW_INLET_SEASONAL_AMPLITUDE,
    DEFAULT_DHW_INLET_SEASONAL_AMPLITUDE,
    CONF_DHW_INLET_ENTITY,
    CONF_GREYWATER_RECOVERY,
    DEFAULT_GREYWATER_RECOVERY,
    CONF_DHW_QUANTILE_TARGETS_ENABLED,
    DEFAULT_DHW_QUANTILE_TARGETS_ENABLED,
    CONF_DHW_FREE_DISINFECTION_ENABLED,
    DEFAULT_DHW_FREE_DISINFECTION_ENABLED,
    CONF_DHW_ELASTIC_LEGIONELLA_ENABLED,
    DEFAULT_DHW_ELASTIC_LEGIONELLA_ENABLED,
    CONF_DHW_LEGIONELLA_MIN_INTERVAL_DAYS,
    DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS,
    CONF_SHOWER_FLOW_LPM,
    DEFAULT_SHOWER_FLOW_LPM,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_DHW_DISINFECTION_MODE,
    DEFAULT_DHW_DISINFECTION_MODE,
    CONF_VVC_PUMP_ENTITY,
    CONF_VVC_LEAD_MINUTES,
    DEFAULT_VVC_LEAD_MINUTES,
    CONF_SPACE_PUMP_ENTITY,
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_SPACE_SETPOINT_UNIT,
    DEFAULT_SPACE_SETPOINT_UNIT,
    SPACE_SETPOINT_UNITS,
    SPACE_SETPOINT_WATER_UNITS,
    CONF_FLOW_HEAT_C,
    CONF_FROST_HOLD,
    CONF_FROST_HOLD_BELOW_C,
    DEFAULT_FLOW_HEAT_C,
    FLOW_HEAT_C_MAX,
    FLOW_LIMIT_C_MIN,
    CONF_FLOW_MIN_LIFT_K,
    CONF_SPACE_SETPOINT_HIGH_LIMIT_C,
    CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY,
    CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY,
    CONF_SPACE_SETPOINT_POWER_FEEDBACK,
    DEFAULT_FLOW_MIN_LIFT_K,
    DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK,
    DEFAULT_FROST_HOLD,
    DEFAULT_FROST_HOLD_BELOW_C,
    CONF_WIND_SENSITIVITY,
    CONF_RAIN_HEAT_LOSS_MULTIPLIER,
    CONF_OPTIMIZATION_INTERVAL,
    CONF_PRICE_WEIGHT,
    CONF_COMFORT_WEIGHT,
    DEFAULT_TARGET_TEMP,
    DEFAULT_MIN_TEMP,
    DEFAULT_NIGHT_MIN_OFFSET,
    DEFAULT_MAX_TEMP,
    DEFAULT_COMFORT_TEMP_DAY,
    DEFAULT_COMFORT_TEMP_NIGHT,
    DEFAULT_DAY_START_HOUR,
    DEFAULT_DAY_END_HOUR,
    DEFAULT_HOUSE_THERMAL_MASS,
    DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT,
    DEFAULT_SLAB_THERMAL_MASS,
    DEFAULT_SLAB_HEAT_TRANSFER,
    DEFAULT_HEAT_PUMP_COP_NOMINAL,
    DEFAULT_HEAT_PUMP_MAX_POWER,
    DEFAULT_HEAT_PUMP_MIN_POWER,
    MAX_HEAT_PUMP_COP_PARTLOAD_DERATE,
    DEFAULT_UPPER_FLOOR_THERMAL_MASS,
    DEFAULT_LOWER_FLOOR_THERMAL_MASS,
    DEFAULT_UPPER_FLOOR_HEAT_LOSS,
    DEFAULT_LOWER_FLOOR_HEAT_LOSS,
    DEFAULT_INTER_ZONE_TRANSFER,
    DEFAULT_RADIATOR_POWER_FRACTION,
    DEFAULT_UPPER_FLOOR_AREA_RATIO,
    DEFAULT_BUFFER_TANK_VOLUME,
    DEFAULT_WINDOW_AREA,
    DEFAULT_SOLAR_ORIENTATION_FACTOR,
    DEFAULT_SOLAR_HEAT_GAIN_COEFF,
    DEFAULT_DHW_TANK_VOLUME,
    DEFAULT_DHW_SETPOINT,
    DEFAULT_DHW_MIN_TEMP,
    DEFAULT_DHW_DAILY_CONSUMPTION,
    DEFAULT_DHW_COOLING_RATE,
    DEFAULT_DHW_SCHEDULE_ENABLED,
    DEFAULT_DHW_WINDOWS,
    DEFAULT_DHW_IDLE_MIN_TEMP,
    DEFAULT_DHW_LEGIONELLA_ENABLED,
    DEFAULT_DHW_LEGIONELLA_TEMP,
    DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS,
    DEFAULT_ECL110_QOS,
    DEFAULT_ECL110_RETAIN,
    DEFAULT_ECL110_DISPLACE_MIN,
    DEFAULT_ECL110_DISPLACE_MAX,
    DEFAULT_ECL110_PID_TIME_CONSTANT,
    DEFAULT_WIND_SENSITIVITY,
    DEFAULT_RAIN_HEAT_LOSS_MULTIPLIER,
    DEFAULT_OPTIMIZATION_INTERVAL,
    DEFAULT_PRICE_WEIGHT,
    DEFAULT_COMFORT_WEIGHT,
    # Added in v2.8.0
    CONF_POWER_ENTITY,
    CONF_ENERGY_ENTITY,
    CONF_HOUSE_POWER_ENTITY,
    CONF_STALENESS_ENABLED,
    CONF_STALENESS_SCALE,
    DEFAULT_STALENESS_ENABLED,
    DEFAULT_STALENESS_SCALE,
    STALENESS_SCALE_MIN,
    STALENESS_SCALE_MAX,
    CONF_EXTERNAL_HEAT_ENABLED,
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_EXTERNAL_HEAT_MIN_RISE,
    CONF_EXTERNAL_HEAT_DECAY_MINUTES,
    DEFAULT_EXTERNAL_HEAT_ENABLED,
    DEFAULT_EXTERNAL_HEAT_MIN_RISE,
    DEFAULT_EXTERNAL_HEAT_DECAY_MINUTES,
    CONF_VALVE_OUTLET_TEMP_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_VOLUME,
    DEFAULT_WOOD_TANK_VOLUME,
    CONF_DHW_WOOD_COIL_ENABLED,
    DEFAULT_DHW_WOOD_COIL_ENABLED,
    CONF_WOOD_FURNACE_ENABLED,
    CONF_WOOD_TYPE,
    CONF_WOOD_PACKING,
    CONF_WOOD_PRICE_SEK_M3,
    CONF_WOOD_FURNACE_EFFICIENCY,
    DEFAULT_WOOD_TYPE,
    DEFAULT_WOOD_PACKING,
    DEFAULT_WOOD_FURNACE_EFFICIENCY,
    CONF_WOOD_LIGHTING_LEAD_MINUTES,
    DEFAULT_WOOD_LIGHTING_LEAD_MINUTES,
    WOOD_TYPES,
    WOOD_PACKINGS,
    CONF_PRICE_PRIOR_ENABLED,
    DEFAULT_PRICE_PRIOR_ENABLED,
    CONF_PEAK_TARIFF_ENABLED,
    CONF_PEAK_TARIFF_PRICE,
    CONF_PEAK_TARIFF_COUNT,
    CONF_PEAK_TARIFF_WINDOW,
    DEFAULT_PEAK_TARIFF_ENABLED,
    DEFAULT_PEAK_TARIFF_PRICE,
    DEFAULT_PEAK_TARIFF_COUNT,
    DEFAULT_PEAK_TARIFF_WINDOW,
    CONF_CYCLING_COST,
    DEFAULT_CYCLING_COST,
    CONF_GRID_FEE_MODE,
    DEFAULT_GRID_FEE_MODE,
    CONF_GRID_FEE_RULES,
    DEFAULT_GRID_FEE_RULES,
    CONF_GRID_FEE_ENTITY,
    CONF_GRID_FEE_FIXED,
    DEFAULT_GRID_FEE_FIXED,
    CONF_DSO_PRODUCT,
    DEFAULT_DSO_PRODUCT,
    CONF_PEAK_TARIFF_MONTHS,
    DEFAULT_PEAK_TARIFF_MONTHS,
    CONF_PEAK_TARIFF_HOURS,
    DEFAULT_PEAK_TARIFF_HOURS,
    CONF_PEAK_TARIFF_WEEKDAYS_ONLY,
    DEFAULT_PEAK_TARIFF_WEEKDAYS_ONLY,
    CONF_PEAK_TARIFF_OFFPEAK_FACTOR,
    DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR,
    CONF_PEAK_TARIFF_DISTINCT_DAYS,
    DEFAULT_PEAK_TARIFF_DISTINCT_DAYS,
    CONF_PRICE_RISK_LAMBDA,
    DEFAULT_PRICE_RISK_LAMBDA,
    CONF_CONTRACT_FIXED_PRICE,
    DEFAULT_CONTRACT_FIXED_PRICE,
    CONF_MAIN_FUSE_A,
    DEFAULT_MAIN_FUSE_A,
    CONF_MAIN_FUSE_PHASES,
    DEFAULT_MAIN_FUSE_PHASES,
    CONF_FUSE_GUARD_ENABLED,
    DEFAULT_FUSE_GUARD_ENABLED,
    CONF_PEAK_GUARD_ENABLED,
    DEFAULT_PEAK_GUARD_ENABLED,
    CONF_PEAK_GUARD_MARGIN_KW,
    DEFAULT_PEAK_GUARD_MARGIN_KW,
    CAPACITY_FLOOR_FRACTION,
    CONF_SILENT_MODE_WINDOWS,
    CONF_MODBUS_PREFILL_PREFIX,
    DEFAULT_MODBUS_PREFILL_PREFIX,
    CONF_PREFILL_OFFER,
    DEFAULT_PREFILL_OFFER,
    DEFAULT_SILENT_MODE_WINDOWS,
    CONF_SILENT_MODE_FRACTION,
    DEFAULT_SILENT_MODE_FRACTION,
    CONF_OUTAGE_RECOVERY_ENABLED,
    DEFAULT_OUTAGE_RECOVERY_ENABLED,
    CONF_OPEN_WINDOW_RELAX_ENABLED,
    DEFAULT_OPEN_WINDOW_RELAX_ENABLED,
    CONF_IMMERSION_FEEDBACK_ENABLED,
    DEFAULT_IMMERSION_FEEDBACK_ENABLED,
    CONF_PRECIP_TYPE_ENABLED,
    DEFAULT_PRECIP_TYPE_ENABLED,
    CONF_SNOW_ROOF_FACTOR_ENABLED,
    DEFAULT_SNOW_ROOF_FACTOR_ENABLED,
    CONF_CAPACITY_CURVE_ENABLED,
    DEFAULT_CAPACITY_CURVE_ENABLED,
    CONF_SOLAR_APERTURE_LEARNING_ENABLED,
    DEFAULT_SOLAR_APERTURE_LEARNING_ENABLED,
    CONF_INTERNAL_GAINS_LEARNING_ENABLED,
    DEFAULT_INTERNAL_GAINS_LEARNING_ENABLED,
    CONF_CURVE_LEARNING_ENABLED,
    DEFAULT_CURVE_LEARNING_ENABLED,
    CONF_CONFIDENCE_MARGINS_ENABLED,
    DEFAULT_CONFIDENCE_MARGINS_ENABLED,
    CONF_COMPRESSOR_REPLACEMENT_COST,
    DEFAULT_COMPRESSOR_REPLACEMENT_COST,
    CONF_COMPRESSOR_RATED_STARTS,
    DEFAULT_COMPRESSOR_RATED_STARTS,
    CONF_WEAR_AUTOTUNE_ENABLED,
    DEFAULT_WEAR_AUTOTUNE_ENABLED,
    CONF_PRICE_TILES_ENABLED,
    DEFAULT_PRICE_TILES_ENABLED,
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_SENSOR,
    CONF_FLOW_METER_ENTITY,
    CONF_HOUSE_FLOW_METER_ENTITY,
    CONF_HOUSE_SUPPLY_TEMP_ENTITY,
    CONF_HOUSE_RETURN_TEMP_ENTITY,
    CONF_THERMAL_POWER_ENTITY,
    CONF_THERMAL_POWER_SOURCE,
    CONF_POWER_SOURCE,
    CONF_HEAT_METER_SEES_DHW,
    DEFAULT_HEAT_METER_SEES_DHW,
    DEFAULT_METER_SOURCE,
    METER_SOURCE_AUTO,
    METER_SOURCE_ESTIMATE,
    METER_SOURCE_METER, CONF_HEAT_ENERGY_ENTITY, CONF_COMPRESSOR_FREQ_MIN_HZ, CONF_COMPRESSOR_FREQ_MAX_HZ,
    DEFAULT_COMPRESSOR_FREQ_MIN_HZ, DEFAULT_COMPRESSOR_FREQ_MAX_HZ, CONF_FREQ_CONTROL_MODE, DEFAULT_FREQ_CONTROL_MODE,
    CONF_PUMP_DUTY_MODE, DEFAULT_PUMP_DUTY_MODE, CONF_FAULT_HOLD, DEFAULT_FAULT_HOLD,
    CONF_NO_COOLING_CIRCUIT, DEFAULT_NO_COOLING_CIRCUIT, PUMP_DUTY_MODES,
    CONF_MODE_LEG_HEAT_MIN_MINUTES, CONF_MODE_LEG_DHW_MIN_MINUTES, DEFAULT_MODE_LEG_MIN_MINUTES,
    CONF_SPACE_HYSTERESIS_ENTITY, CONF_DHW_HYSTERESIS_ENTITY, CONF_MOLD_GUARD_ENABLED, DEFAULT_MOLD_GUARD_ENABLED,
    CONF_INDOOR_HUMIDITY_ENTITY, CONF_THERMAL_BRIDGE_FRSI, DEFAULT_THERMAL_BRIDGE_FRSI,
    CONF_MOLD_FLOOR_BREACH_MARGIN, DEFAULT_MOLD_FLOOR_BREACH_MARGIN,
    CONF_PV_ENABLED, CONF_PV_PEAK_KW, CONF_PV_EFFICIENCY, CONF_PV_EXPORT_PRICE,
    CONF_PV_EXPORT_PRICE_ENTITY, CONF_PV_PRODUCTION_ENTITY, CONF_PV_FORECAST_ENTITIES,
    DEFAULT_PV_ENABLED, DEFAULT_PV_PEAK_KW, DEFAULT_PV_EFFICIENCY, DEFAULT_PV_EXPORT_PRICE,
    CONF_AWAY_PRESENCE_ENTITY, CONF_AWAY_TEMPERATURE, CONF_AWAY_DHW_MIN_TEMP,
    DEFAULT_AWAY_TEMPERATURE, DEFAULT_AWAY_DHW_MIN_TEMP, CONF_SYSID_ENABLED, DEFAULT_SYSID_ENABLED,
    CONF_DEBUG_COLLECT, DEFAULT_DEBUG_COLLECT, CONF_COMFORT_LEARNING_ENABLED, DEFAULT_COMFORT_LEARNING_ENABLED,
    CONF_COMPRESSOR_MODULATION, COMPRESSOR_MODULATIONS, COMPRESSOR_MODULATION_AUTO,
    CONF_TWO_ZONE_MODE, TWO_ZONE_MODES, TWO_ZONE_MODE_AUTO, TWO_ZONE_MODE_ON,
    CONF_DHW_ENABLED, CONF_BUILDING_PRESET_ENABLED, CONF_BUILDING_STRUCTURE, CONF_BUILDING_ERA,
    CONF_BUILDING_FOUNDATION, CONF_HEATED_AREA, CONF_UPPER_EMITTER, CONF_LOWER_EMITTER, CONF_UPPER_FAN_ENTITY, CONF_LOWER_FAN_ENTITY,
    DEFAULT_BUILDING_PRESET_ENABLED, DEFAULT_HEATED_AREA,
    ROOM_SOURCE_KINDS, ROOM_SOURCE_KIND_NONE, ROOM_SOURCE_SLOTS, ROOM_SOURCE_ZONES, ROOM_SOURCE_ZONE_BOTH,
    CONF_ROOM_SOURCE_A_SURFACE_ENTITY, CONF_ROOM_SOURCE_A_POWER_ENTITY, CONF_ROOM_SOURCE_A_FLAG_ENTITY,
    CONF_ROOM_SOURCE_B_SURFACE_ENTITY, CONF_ROOM_SOURCE_B_POWER_ENTITY, CONF_ROOM_SOURCE_B_FLAG_ENTITY,
    CONF_SCENARIO_SAVINGS_ENABLED, DEFAULT_SCENARIO_SAVINGS_ENABLED, CONF_SCENARIO_SOURCE,
    DEFAULT_SCENARIO_SOURCE, SCENARIO_SOURCES, CONF_SCENARIO_TEMPLATE, DEFAULT_SCENARIO_TEMPLATE,
    SCENARIO_TEMPLATES, CONF_SCENARIO_FLAT_PRICE, DEFAULT_SCENARIO_FLAT_PRICE, CONF_SCENARIO_SCALE,
    DEFAULT_SCENARIO_SCALE, CONF_SCENARIO_OFFSET, DEFAULT_SCENARIO_OFFSET, CONF_SCENARIO_ENTITY,
    CONF_SCENARIO_CURRENCY_FACTOR, DEFAULT_SCENARIO_CURRENCY_FACTOR,
)
from . import heat_curve
from .inputs import live_price_errors, newly_read, number_reading
from . import (
    assistant,
    assistant_flow,
    comfort_band,
    device_prefill,
    duty_legs,
    emitters,
    freq_control,
    grid_fee,
    mixing_valve,
    modbus_prefill,
    power_guard,
    prefill_offer,
    presets,
    quick_setup,
    rooms,
    settings_index,
    setup_slots,
    topology,
    zone_flow,
)
from .wood_fuel import wood_furnace_on
from . import hybrid_source as hy
from . import room_source as rs
from .const import (
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY,
    CONF_HYBRID_SOURCE_CAPACITY_KW,
    CONF_HYBRID_SOURCE_COST,
    CONF_HYBRID_SOURCE_COST_ENTITY,
    CONF_HYBRID_SOURCE_DESIGN_SPREAD,
    CONF_HYBRID_SOURCE_ENABLED,
    CONF_HYBRID_SOURCE_HOLD_TEMP,
    CONF_HYBRID_SOURCE_OWNS_DHW,
    DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K,
)
from .entry_config import placed
from . import cop_law, quiet_windows, silent_mode
from .flow_meter import cop_entity_needs_power, house_meter_page, house_meter_refusal, house_probe_suggestions, needs_probes
from .thermal_model import (
    store_short_of_tap,
    TWO_ZONE_FIELDS,
    ThermalParameters,
    dhw_enabled_from_config,
    dhw_windows_save_updates,
    partload_derate_limit,
    two_zone_from_config,
)
from .currency import ADOPTED_KEY, adopted_currency, figure_currency, money_scale
from .price_model import price_feed, series_error
from .dhw_schedule import (
    ERROR_TOO_SHORT as DHW_ERROR_TOO_SHORT,
    MIN_WINDOW_MINUTES,
    day_overrides_enabled,
    day_spec_problem,
    is_valid_spec,
    spec_problem as dhw_spec_problem,
)
from .freq_control import FREQ_MODE_CONTROL, FREQ_MODE_OBSERVE
from . import scenario_offer, setup_page

# What the hot-water pages' error text quotes (audit D4-08, #171): the
# shortest time frame the form accepts, which is one planning step.
_WINDOW_PLACEHOLDERS: Final = {"min_window_minutes": f"{MIN_WINDOW_MINUTES:g}"}

_LOGGER = logging.getLogger(__name__)

TIBBER_API_URL = "https://api.tibber.com/v1-beta/gql"


async def validate_tibber_token(hass: HomeAssistant, token: str) -> str:
    """Check the Tibber API token: "ok", "invalid_auth" or "cannot_connect".

    The distinction matters at 03:00 with the router rebooting: a network
    failure must not tell the user their token is wrong — retyping a
    correct token fixes nothing, and the message sends them to the wrong
    place. Only Tibber's own verdict (an errors payload, or 401/403) may
    say "invalid"; everything else is a connectivity answer.
    """
    query = '{ "query": "{ viewer { name } }" }'
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    try:
        # Home Assistant's shared session — never closed here. A private
        # ClientSession per validation attempt leaked its connection pool.
        session = async_get_clientsession(hass)
        async with session.post(
            TIBBER_API_URL, data=query, headers=headers,
            timeout=aiohttp.ClientTimeout(total=10),
        ) as resp:
            if resp.status == 200:
                data = await resp.json()
                return "ok" if "errors" not in data else "invalid_auth"
            if resp.status in (401, 403):
                return "invalid_auth"
            _LOGGER.debug("Tibber token check answered HTTP %s", resp.status)
            return "cannot_connect"
    except Exception as err:  # noqa: BLE001 - every failure to ask is one form answer
        # The type alone: the message can quote the request, token included.
        _LOGGER.debug("Tibber token check failed: %s", type(err).__name__)
        return "cannot_connect"


async def tibber_token_error(hass: HomeAssistant, token: str | None) -> str | None:
    """The form error for a Tibber token Tibber refuses or cannot be asked about."""
    if not token:
        return "tibber_token_required"
    verdict = await validate_tibber_token(hass, token)
    return None if verdict == "ok" else "invalid_tibber_token" if verdict == "invalid_auth" else "cannot_connect"


def _reads_price_entity(config: Mapping[str, Any]) -> bool:
    """Whether ``config`` takes its prices from an entity; one left stored under Tibber is not read."""
    return bool(config.get(CONF_PRICE_SOURCE, DEFAULT_PRICE_SOURCE) == PRICE_SOURCE_ENTITY)


def price_entity_error(hass: HomeAssistant, view: Mapping[str, Any], current: Mapping[str, Any]) -> str | None:
    """The form error for a price entity setup's own reader cannot read, keyed on its failure (#4463)."""
    entity_id = view.get(CONF_PRICE_ENTITY)
    if not entity_id:
        return "price_entity_required"
    newly = newly_read(CONF_PRICE_ENTITY, view, current, _reads_price_entity)
    return series_error(hass.states.get(entity_id), hass) if newly else None


# The first-screen answers that identify the plant an entry describes
# (unique-config-entry, Bronze): the Tibber account, and every entity slot.
# Several entries are deliberate -- a second heat pump gets a second entry --
# so the duplicate to refuse is the same account pointed at the same entities
# in the same slots: one heat pump configured twice. A second heat pump has
# at least one entity of its own. The name, the solar forecast source and the
# location are configuration, not identity, and stay out.
_IDENTITY_ENTITY_KEYS: Final = (
    CONF_WEATHER_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_SOLAR_RADIATION_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_DEFROST_ENTITY,
    CONF_HEAT_PUMP_ONLINE_ENTITY,
    CONF_HEAT_PUMP_FAULT_ENTITY,
)


def entry_identity(user_input: Mapping[str, Any]) -> str:
    """The unique id for a first-screen answer: a digest, never the token.

    Sorted by key and hashed, so the same answers give the same id whatever
    order they arrive in, and the token -- which the id would otherwise
    expose in the entry registry and in diagnostics -- cannot be read back
    out of it. An empty slot and an absent one are the same slot.
    """
    parts = [f"{CONF_TIBBER_TOKEN}={user_input.get(CONF_TIBBER_TOKEN, '')}"]
    if user_input.get(CONF_PRICE_ENTITY):
        parts.append(f"{CONF_PRICE_ENTITY}={user_input[CONF_PRICE_ENTITY]}")
    parts.extend(
        f"{key}={user_input[key]}"
        for key in sorted(_IDENTITY_ENTITY_KEYS)
        if user_input.get(key)
    )
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:32]


# Typed per key, so a spread is checked against ``async_update_entry``.
_IdentityWrite = TypedDict("_IdentityWrite", {"unique_id": str}, total=False)


def _in_force(entry: HeatPumpOptimizerConfigEntry) -> dict[str, Any]:
    """An entry's configuration in force: setup data with saved options applied."""
    return {**entry.data, **entry.options}


def identity_update(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    *,
    data: Mapping[str, Any] | None = None,
    options: Mapping[str, Any] | None = None,
) -> _IdentityWrite:
    """The ``unique_id=`` keyword, spread into ``async_update_entry``, for a
    write of ``data``/``options`` changing an identity answer, re-derived as
    the reconfigure step does (D10-s1-01). Empty when no answer changes, so
    the entry keeps its setup id (a slot edited elsewhere used to keep the
    old id, and a fresh setup of the same plant was accepted). Raises
    ``AbortFlow`` when another entry holds the new id, as setup and
    reconfigure do, so nothing is stored (#4465). A keyword left out, not Home
    Assistant's "not given" sentinel, whose name 2026.12 deprecated (removed
    in 2027.12) and the 2025.6 floor lacks under its new name."""
    new = {
        **(entry.data if data is None else data),
        **(entry.options if options is None else options),
    }
    unique_id = entry_identity(new)
    if unique_id == entry_identity(_in_force(entry)):
        return {}
    held = hass.config_entries.async_entry_for_domain_unique_id(DOMAIN, unique_id)
    if held is not None and held is not entry:
        raise AbortFlow("already_configured")
    return {"unique_id": unique_id}


def _money(maximum: float, step: float, per: str = "", *, signed: bool = False) -> _ByHass:
    """A money row's widget: its SEK-sized maximum in the currency the figures
    are in (``figure_currency``: the feed's, else the instance's), scaled to it
    (#1657): 5 SEK/kWh left a 20 HUF/kWh fee unenterable."""
    def of(hass: HomeAssistant, current: Mapping[str, Any]) -> selector.NumberSelector:
        currency = figure_currency(hass, price_feed(current), current.get(ADOPTED_KEY))
        top = maximum * money_scale(currency)
        return _number(-top if signed else 0, top, step, f"{currency}{per}")
    return _ByHass(of)


def _room_source_preset_fill(cleaned: dict[str, Any], stored: Mapping[str, Any]) -> dict[str, Any]:
    """Fill preset parameters when a room-source slot's kind is selected or changed."""
    for s in ROOM_SOURCE_SLOTS:
        k_key = f"room_source_{s}_kind"
        kind = cleaned.get(k_key)
        preset = rs.preset_defaults(kind if isinstance(kind, str) else None)
        if not preset or kind == stored.get(k_key, ROOM_SOURCE_KIND_NONE):
            continue
        was_active = rs.slot_active(stored, s)
        for suffix, val in preset.items():
            key = f"room_source_{s}_{suffix}"
            if was_active or key not in cleaned:
                cleaned[key] = val
    return cleaned


def _combi_store_shown(cur: Mapping[str, Any]) -> str | None:
    """The combi store answer shown in Options: unasked stays unset until answered, absent shows separate."""
    val = cur.get(CONF_COMBI_STORE)
    if val == COMBI_STORE_UNASKED:
        return None
    return val if val in COMBI_STORE_MODES else COMBI_STORE_SEPARATE


def _combi_store_finish(cleaned: dict[str, Any]) -> dict[str, Any]:
    """Write combi_charge_below to match combi_store (F4b); separate is stripped on merge."""
    choice = cleaned.get(CONF_COMBI_STORE)
    if choice == COMBI_STORE_UNIFORM:
        cleaned[CONF_COMBI_CHARGE_BELOW] = COMBI_CHARGE_BELOW_UNIFORM
    elif choice in COMBI_STORE_MODES:
        cleaned[CONF_COMBI_CHARGE_BELOW] = 0.0
    return cleaned


def _combi_store_saved(submit: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, Any]:
    """What this save would leave stored, a newly chosen type's two preset numbers included."""
    return {**current, **(_combi_preset_fill(dict(submit), current) if CONF_DHW_COMBI_TANK_TYPE in submit else submit)}


def _combi_store_needs(params: ThermalParameters) -> float:
    """°C a combi store has to reach for the hot-water settings: the set-point, or more where the tap minimum takes it."""
    return max(params.dhw_setpoint, params.dhw_store.store_temp_for_tap(params.dhw_min_temp))


def _combi_store_fault(submit: Mapping[str, Any], current: Mapping[str, Any]) -> str | None:
    """The one rule on a combi store, for every page that can break it: the reason to refuse this save, else ``None``.

    Judged by the model's own predicate over what would be stored, and only for what the save makes worse: a house
    that already stands so, an upgraded one above all, can still save the rest of the page.
    """
    merged = _combi_store_saved(submit, current)
    before, after = ThermalParameters.from_config(current), ThermalParameters.from_config(merged)
    if not after.one_store:
        answer = merged.get(CONF_COMBI_STORE)
        broken = answer in COMBI_STORE_VALUES and (before.one_store or answer != current.get(CONF_COMBI_STORE))
        return "combi_needs_store" if broken else None
    short = [max(0.0, _combi_store_needs(p) - p.buffer_max_temp) if p.one_store else 0.0 for p in (before, after)]
    return "combi_store_max_below_dhw" if short[1] > short[0] else None


def _combi_store_placeholders(hass: Any, submit: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, str]:
    """The figures ``combi_store_max_below_dhw`` names, and the note on a store held too cool for the tap."""
    params = ThermalParameters.from_config(_combi_store_saved(submit, current))
    figures = {"store_needed": f"{math.ceil(_combi_store_needs(params) - 1e-6)}", "store_max": f"{params.buffer_max_temp:g}"}
    held, note = params.dhw_tank_setpoint, ""
    if params.one_store and store_short_of_tap(params, held):
        lang = (hass.config.language or "en").split("-")[0]
        note = COMBI_STORE_NOTE.get(lang, COMBI_STORE_NOTE["en"]).format(
            held=f"{held:g}", minimum=f"{params.dhw_min_temp:g}", tap=f"{params.dhw_store.tap_temp_for_store(held):.0f}",
            needed=math.ceil(params.dhw_store.store_temp_for_tap(params.dhw_min_temp) - 1e-6))
    return {**figures, "combi_note": note}


#: The pages holding a setting ``_combi_store_fault`` or its note reads.
_COMBI_STORE_PAGES: Final = frozenset({"building", "hot_water", "hot_water_tank", "thermal_model"})


def _merge_options(entry_options: Mapping[str, Any], user_input: Mapping[str, Any]) -> dict[str, Any]:
    """Merge a page save onto ``entry_options``, removing combi keys when switched back to separate."""
    options = {**entry_options, **user_input}
    if options.get(CONF_COMBI_STORE) == COMBI_STORE_SEPARATE:
        options.pop(CONF_COMBI_STORE, None)
        options.pop(CONF_COMBI_CHARGE_BELOW, None)
    return options


def _combi_preset_fill(cleaned: dict[str, Any], stored: Mapping[str, Any]) -> dict[str, Any]:
    """A combi type chosen in this save writes its preset's two numbers (#3225).

    Only a CHANGED type pre-fills, so numbers edited under a kept type stand,
    and "custom" pre-fills nothing: the type is the flow's shortcut to the
    two numbers the model reads, never a branch below it.
    """
    kind = cleaned.get(CONF_DHW_COMBI_TANK_TYPE, DEFAULT_DHW_COMBI_TANK_TYPE)
    preset = COMBI_TANK_PRESETS.get(kind) if isinstance(kind, str) else None
    if preset is not None and kind != stored.get(CONF_DHW_COMBI_TANK_TYPE, DEFAULT_DHW_COMBI_TANK_TYPE):
        cleaned[CONF_COMBI_DHW_EFFECTIVENESS] = preset.effectiveness
        cleaned[CONF_COMBI_POTABLE_VOLUME_L] = preset.potable_volume_l
    return cleaned


def _number(
    minimum: float,
    maximum: float,
    step: float,
    unit: str | None = None,
    *,
    slider: bool = False,
) -> selector.NumberSelector:
    """A numeric field.

    A box field takes ``"any"`` as its step (#1679): its increment pinned the
    frontend's validity check, so a default or a derived value off that
    increment — eight shipped defaults and four ``presets.derive`` outputs,
    which are arbitrary floats — rendered unselectable. A box is typed into,
    so the increment only belongs to a slider.
    """
    config: selector.NumberSelectorConfig = {
        "min": minimum,
        "max": maximum,
        "step": step if slider else "any",
        "mode": (
            selector.NumberSelectorMode.SLIDER
            if slider
            else selector.NumberSelectorMode.BOX
        ),
    }
    if unit is not None:
        config["unit_of_measurement"] = unit
    return selector.NumberSelector(selector.NumberSelectorConfig(**config))


# --- Nominal bounds for the thermal model ----------------------------------
#
# These are the ranges the expert page and the initial setup flow accept for
# the parameters ``presets.derive`` writes. They were originally guessed
# around one 140 m² house with floor heating, and the guess was narrower than
# the physics: ``derive`` scales everything by heated area, so the same
# archetype at 40 m² or 400 m² lands far outside a range chosen for the
# middle. A radiator-only house derives a ``slab_thermal_mass`` — the emitter
# loop's few litres of water and steel — of about 0.002 kWh/°C per m², i.e.
# 0.1 to 0.8 for any ordinary house, against a field that used to start at 1.
#
# So each pair below covers what ``derive`` can emit for a *plausible*
# building — 40 to 400 m² of heated area, every structure, era, foundation,
# emitter pair and zone split — with modest headroom, and no more. The
# extremes the questionnaire still allows (a 20 m² cabin, a 1000 m² block)
# are not covered here on purpose: a range wide enough for those would stop
# catching a mistyped number, and a stored value outside its field's range
# is admitted anyway by ``_fit_stored_values`` above, which relaxes only the
# one field that holds it. ``tests/entities.py`` pins both halves.
#
# kWh/°C. 0.72 is a 40 m² timber house on a crawlspace; 62.5 a 400 m² masonry
# house with a heated basement. Only the *fast* store — air, furnishings and
# light fabric — lives here; heavy floors are in the slab mass below.
RANGE_HOUSE_THERMAL_MASS: Final = (0.5, 80.0)
# kW/°C. 0.0140 is a 40 m² low-energy house (14 W/K), 0.7316 a 400 m²
# pre-1960 one with a heated basement. The ceiling is unchanged.
RANGE_HOUSE_HEAT_LOSS: Final = (0.01, 1.0)
# kWh/°C. 0.1 is the radiator loop of a small house, and it is where three
# things meet: ``derive`` floors its radiator-loop mass there, the whole
# 20–1000 m² sweep bottoms out there exactly, and ``ThermalParameters.clamp``
# raises anything below it to ``THERMAL_MASS_FLOOR`` anyway. A lower field
# minimum would only buy a window in which the page stores a number the model
# silently overrides. 53.0 is a 400 m² masonry house's heated slab.
RANGE_SLAB_THERMAL_MASS: Final = (0.1, 60.0)
# kW/°C. ``derive`` floors this at 0.05; a 400 m² floor circuit reaches 4.0.
# The ceiling is unchanged.
RANGE_SLAB_HEAT_TRANSFER: Final = (0.02, 5.0)
# kWh/°C per zone. ``derive`` floors both at 0.5; the heaviest zone of a
# 400 m² masonry house with a heated basement is 58.45. The two zones share
# one range because either can be the heavy one, depending on the emitters.
RANGE_ZONE_THERMAL_MASS: Final = (0.25, 60.0)
# kW/°C per zone. A tenth of a 40 m² low-energy house is 0.0014; nine tenths
# of a 400 m² pre-1960 one with a basement is 0.6584. A single zone cannot
# lose more than the whole house, so the ceiling matches RANGE_HOUSE_HEAT_LOSS.
RANGE_ZONE_HEAT_LOSS: Final = (0.001, 1.0)


# Shown on the expert page while the questionnaire is armed, English the
# fallback. hassfest rejects a free-standing sentence under a step (only
# title/description/data/data_description/menu_options/submit/sections), and
# the frontend substitutes a description *placeholder* verbatim: chosen here.
PRESET_WARNING: Final = {
    "en": "Deriving from the building type is switched on, so saving Building type and emitters recalculates the house thermal mass, heat loss, slab mass and slab transfer below (and the two-zone values) from the questionnaire, overwriting whatever is here. Changing any of those fields to a different value switches the derivation off, so your value stays; simply saving this page again does not.",
    "sv": "Härledning från hustypen är påslagen, så när sidan Hustyp och värmesystem sparas räknas husets värmekapacitet, värmeförlust, plattans termiska massa och värmeöverföring nedan (samt tvåzonsvärdena) om från formuläret och skriver över det som står här. Ändrar du något av de fälten till ett annat värde stängs härledningen av, så att ditt värde blir kvar; att bara spara sidan igen gör det inte.",
    "de": "Die Ableitung aus dem Gebäudetyp ist eingeschaltet. Beim Speichern der Seite „Gebäudetyp und Heizflächen“ werden deshalb die thermische Masse des Hauses, der Wärmeverlust sowie die thermische Masse und der Wärmeübergang des Estrichs unten (und die Zweizonenwerte) aus dem Fragebogen neu berechnet und überschreiben, was hier steht. Änderst du eines dieser Felder auf einen anderen Wert, wird die Ableitung ausgeschaltet und dein Wert bleibt erhalten; die Seite nur erneut zu speichern, genügt dafür nicht.",
    "fi": "Johtaminen rakennustyypistä on päällä, joten kun sivu Rakennustyyppi ja lämmönluovuttimet tallennetaan, talon lämpömassa, lämpöhäviö, laatan lämpömassa ja laatan lämmönsiirto alla (sekä kahden vyöhykkeen arvot) lasketaan kyselyn perusteella uudelleen ja ne korvaavat tässä olevat arvot. Jos muutat jonkin näistä kentistä eri arvoon, johtaminen kytkeytyy pois päältä ja arvosi säilyy; pelkkä tämän sivun tallentaminen uudelleen ei kytke sitä pois.",
    "nb": "Utledning fra bygningstypen er slått på, så når siden Bygningstype og varmeavgivere lagres, beregnes husets termiske masse, varmetap, platens termiske masse og platens varmeoverføring nedenfor (og verdiene for to soner) på nytt fra spørreskjemaet og overskriver det som står her. Endrer du ett av disse feltene til en annen verdi, slås utledningen av, slik at verdien din blir stående; å bare lagre denne siden på nytt gjør ikke det.",
    "da": "Udledning fra bygningstypen er slået til, så når siden Bygningstype og varmeafgivere gemmes, genberegnes husets termiske masse, varmetab, pladens termiske masse og pladens varmeoverførsel nedenfor (og værdierne for to zoner) ud fra spørgeskemaet og overskriver det, der står her. Ændrer du et af disse felter til en anden værdi, slås udledningen fra, så din værdi bevares; blot at gemme denne side igen gør det ikke.",
}

#: The note on the pages that can cause it: a combi store held cooler than its hot-water minimum takes, whichever
#: limit holds it. A placeholder for the reason ``PRESET_WARNING`` is one.
COMBI_STORE_NOTE: Final = {
    "en": "The combi store is held at {held} °C at most, by Maximum buffer tank temperature or by Heat pump maximum outlet temperature. That gives about {tap} °C at the tap; Hot water temperature you need, {minimum} °C, takes {needed} °C in the tank. Raise the limit that holds it, if your equipment allows, or lower the hot water temperature.",
    "sv": "Kombitanken hålls vid högst {held} °C, av Högsta temperatur i ackumulatortanken eller av Värmepumpens maximala framledningstemperatur. Det ger ungefär {tap} °C i kranen; Varmvattentemperatur du behöver, {minimum} °C, kräver {needed} °C i tanken. Höj gränsen som håller den, om din utrustning tillåter det, eller sänk varmvattentemperaturen.",
    "nb": "Kombitanken holdes på høyst {held} °C, av Maksimal temperatur i buffertanken eller av Varmepumpens maksimale turtemperatur. Det gir omtrent {tap} °C i kranen; Varmtvannstemperatur du trenger, {minimum} °C, krever {needed} °C i tanken. Hev grensen som holder den, hvis utstyret ditt tillater det, eller senk varmtvannstemperaturen.",
    "da": "Kombitanken holdes på højst {held} °C, af Maksimal temperatur i buffertanken eller af Varmepumpens maksimale fremløbstemperatur. Det giver omkring {tap} °C i hanen; Temperatur på varmt vand, du har brug for, {minimum} °C, kræver {needed} °C i tanken. Hæv den grænse, der holder den, hvis dit udstyr tillader det, eller sænk temperaturen på det varme vand.",
    "de": "Der Kombispeicher wird auf höchstens {held} °C gehalten, begrenzt durch „Maximale Pufferspeichertemperatur“ oder „Maximale Vorlauftemperatur der Wärmepumpe“. Das ergibt etwa {tap} °C am Hahn; „Benötigte Warmwassertemperatur“, {minimum} °C, erfordert {needed} °C im Speicher. Erhöhe die Grenze, die ihn hält, wenn deine Anlage das zulässt, oder senke die Warmwassertemperatur.",
    "fi": "Yhdistelmävaraaja pidetään enintään {held} °C:ssa; rajana on Puskurivaraajan enimmäislämpötila tai Lämpöpumpun suurin menoveden lämpötila. Se antaa hanaan noin {tap} °C; Tarvitsemasi lämpimän veden lämpötila, {minimum} °C, vaatii varaajaan {needed} °C. Nosta rajaa, joka sitä pitää, jos laitteistosi sallii, tai laske lämpimän veden lämpötilaa.",
}

# Everything ``presets.derive`` writes into the entry, in the order the
# expert page shows them. The last six only exist in two-zone mode.
# ``tests/entities.py`` checks this against ``derive`` itself, so a new
# derived parameter cannot quietly fall off the list.
DERIVED_THERMAL_KEYS: Final = (
    CONF_HOUSE_THERMAL_MASS,
    CONF_HOUSE_HEAT_LOSS_COEFFICIENT,
    CONF_SLAB_THERMAL_MASS,
    CONF_SLAB_HEAT_TRANSFER,
    CONF_UPPER_FLOOR_THERMAL_MASS,
    CONF_LOWER_FLOOR_THERMAL_MASS,
    CONF_UPPER_FLOOR_HEAT_LOSS,
    CONF_LOWER_FLOOR_HEAT_LOSS,
    CONF_UPPER_FLOOR_AREA_RATIO,
    CONF_RADIATOR_POWER_FRACTION,
)


# The error a page reports on a field whose stored value sits outside that
# field's nominal range. Raised when the form is *shown*, not when it is
# submitted: the value is already on disk, so the user has to be told before
# they press anything — and the whole point of a nominal range is that
# leaving it is worth noticing.
ERROR_STORED_VALUE_OUT_OF_RANGE: Final = "stored_value_out_of_range"


def _prefilled_values(marker: Any) -> list[Any]:
    """What the frontend will put in this field before the user touches it.

    Both mechanisms count. ``description={"suggested_value": x}`` pre-fills
    the box without defaulting the key, and ``default=x`` pre-fills it *and*
    substitutes itself when the key is absent from the submission. Either way
    the value comes back on submit and is validated by this field's own
    selector — so either way, a stored value the selector rejects makes the
    page impossible to save.
    """
    values: list[Any] = []
    description = getattr(marker, "description", None)
    if isinstance(description, dict) and "suggested_value" in description:
        values.append(description["suggested_value"])
    default = getattr(marker, "default", None)
    # A marker without a default carries voluptuous' UNDEFINED sentinel here,
    # which is not callable; only a real default is.
    if callable(default):
        try:
            values.append(default())
        except Exception:  # noqa: BLE001 - a broken default is not our business
            _LOGGER.debug("A field default raised; not prefilled", exc_info=True)
    return values


def _widen_to_fit(
    number: selector.NumberSelector, values: list[Any]
) -> selector.NumberSelector | None:
    """The same field with bounds stretched to admit ``values``, or None.

    Returns None when nothing needs to move, so an untouched page keeps the
    very selector object it declared.
    """
    low = number.config.get("min")
    high = number.config.get("max")
    if low is None and high is None:
        return None
    fitted_low, fitted_high = low, high
    for value in values:
        try:
            number_value = float(value)
        except (TypeError, ValueError):
            continue
        if not math.isfinite(number_value):
            continue
        if fitted_low is not None and number_value < fitted_low:
            fitted_low = number_value
        if fitted_high is not None and number_value > fitted_high:
            fitted_high = number_value
    if fitted_low == low and fitted_high == high:
        return None
    config: selector.NumberSelectorConfig = {**number.config}
    step = config.get("step")
    if fitted_low is not None:
        config["min"] = _on_grid(low, fitted_low, low, step, math.floor)
    if fitted_high is not None:
        config["max"] = _on_grid(low, fitted_high, high, step, math.ceil)
    return selector.NumberSelector(selector.NumberSelectorConfig(**config))


def _on_grid(
    base: Any, value: float, declared: Any, step: Any, rounding: Callable[[float], int]
) -> float:
    """A widened bound ``value`` moved outward onto the field's own ``base + k * step`` grid (D14-s1-01).

    A slider's and a number box's grid starts at ``min``: a min widened to a
    stored 14.7 on a 0.5 grid put every nominal value of the field, its
    default included, off the reachable set. ``rounding`` is ``math.floor``
    for a lower bound and ``math.ceil`` for an upper one. A bound left at its
    ``declared`` value, a step of ``"any"`` and a field with no ``min`` keep
    ``value``: only what the widening moved is snapped.
    """
    low, grain = finite_float(base), finite_float(typed_number(step))
    if value == declared or low is None or grain is None or grain <= 0:
        return value
    return round(low + rounding(round((value - low) / grain, 9)) * grain, 9)


def _fit_stored_values(schema: Any) -> tuple[Any, list[str]]:
    """Schema with every numeric field widened to admit what it displays.

    A bounded numeric field is validated on submit against its own min/max,
    and the frontend submits the whole form — including the fields nobody
    touched. So a *stored* value outside a field's range does not merely look
    odd: it makes the entire page un-submittable, silently, because
    voluptuous rejects the submission before any handler sees it and the
    dialog just re-renders. The user experiences a Submit button that does
    nothing.

    That is not hypothetical: ``presets.derive`` scales the thermal
    parameters by heated area and knows nothing about the bounds the expert
    page happens to declare, and a radiator-only house legitimately derives a
    ``slab_thermal_mass`` an order of magnitude below what that field used to
    accept.

    So whenever a value is already on disk, the field that displays it
    relaxes far enough to display it — and no further. Every other field
    keeps its nominal bounds, which is what makes them worth having. The
    caller gets back the list of fields that had to relax, so it can say so.
    """
    if schema is None or not hasattr(schema, "schema"):
        return schema, []
    fitted: dict[Any, Any] = {}
    widened: list[str] = []
    for marker, value in schema.schema.items():
        inner = _section_inner(value)
        if inner is not None:
            inner_fitted, inner_widened = _fit_stored_values(inner)
            if inner_widened:
                value = section(
                    inner_fitted,
                    {"collapsed": bool(value.options.get("collapsed", False))},
                )
                widened.extend(inner_widened)
        elif isinstance(value, selector.NumberSelector):
            replacement = _widen_to_fit(value, _prefilled_values(marker))
            if replacement is not None:
                value = replacement
                widened.append(str(getattr(marker, "schema", marker)))
        fitted[marker] = value
    if not widened:
        return schema, []
    return vol.Schema(fitted), widened


def _surface_section_errors(schema: vol.Schema, errors: dict[str, str]) -> tuple[vol.Schema, dict[str, str]]:
    """Expand each section holding a refused field and key its first code by the section's name too:
    ``ha-form`` shows only errors keyed by a top-level item, and ``ha-form-expandable`` passes
    none to its fields (R11-OWNER-COMFORT-HOLIDAY-BAND)."""
    fields: dict[Any, Any] = {}
    lifted = dict(errors)
    for marker, value in schema.schema.items():
        inner = _section_inner(value)
        codes = [] if inner is None else [errors[str(m)] for m in inner.schema if str(m) in errors]
        if inner is not None and codes:
            value = section(inner, {**value.options, "collapsed": False})
            lifted.setdefault(str(marker), codes[0])
        fields[marker] = value
    return (vol.Schema(fields), lifted) if lifted != errors else (schema, errors)


class _StoredValuesAlwaysFit:
    """Mixin: a page can never be blocked by a value already on disk.

    Applied to both flows rather than to one page, because the hazard is
    structural — any bounded numeric field fed from stored configuration can
    reach it, and the stored value need not have come from this integration's
    own forms (``apply_schedule`` and the climate entity both write config
    keys straight into the entry's options, with their own wider limits).

    The widening is deliberately paired with an error on the same field. A
    form that silently accepts an implausible number teaches the user
    nothing, and the failure this exists to end was invisible: the page
    simply did not save. Whatever else happens, the user must be told which
    field is odd and why.
    """

    @callback
    def async_show_form(
        self,
        *,
        step_id: str | None = None,
        data_schema: vol.Schema | None = None,
        errors: dict[str, str] | None = None,
        description_placeholders: Mapping[str, str] | None = None,
        last_step: bool | None = None,
        preview: str | None = None,
    ) -> ConfigFlowResult:
        """Show a form, first making sure it can be submitted at all."""
        # Forward only the arguments the caller passed. The test stub (and the
        # real manager) splat the kwargs into the result dict; a key whose
        # value is None is not the same as an omitted key.
        given = {"step_id": step_id, "data_schema": data_schema, "errors": errors, "last_step": last_step,
                 "description_placeholders": description_placeholders, "preview": preview}
        forwarded: dict[str, Any] = {key: value for key, value in given.items() if value is not None}
        fitted, widened = _fit_stored_values(data_schema)
        if widened:
            forwarded["data_schema"] = fitted
            shown = dict(forwarded.get("errors") or {})
            for field in widened:
                # A real validation error on the same field wins: it is about
                # what the user just typed, which is more urgent than a value
                # that has been sitting on disk for months.
                shown.setdefault(field, ERROR_STORED_VALUE_OUT_OF_RANGE)
            forwarded["errors"] = shown
        if forwarded.get("errors") and data_schema is not None:
            # Named from the declared schema: the form now carries a widened range.
            if named := settings_index.refused_fields(cast(Any, self), step_id, data_schema, forwarded["errors"]):
                forwarded["description_placeholders"] = {**(description_placeholders or {}), **named}
            forwarded["data_schema"], forwarded["errors"] = _surface_section_errors(
                forwarded["data_schema"], forwarded["errors"])
        parent = cast(_ShowFormParent, super())
        return parent.async_show_form(**forwarded)


# Ordered (key, default) ranges. An inverted power floor inverts the solver's
# bounds (min == max: fixed speed); an empty Hz range leaves
# ``FrequencyMap.observe`` nothing to learn (#4417).
_POWER_RANGE = ((CONF_HEAT_PUMP_MIN_POWER, DEFAULT_HEAT_PUMP_MIN_POWER), (CONF_HEAT_PUMP_MAX_POWER, DEFAULT_HEAT_PUMP_MAX_POWER))
_FREQ_RANGE = ((CONF_COMPRESSOR_FREQ_MIN_HZ, DEFAULT_COMPRESSOR_FREQ_MIN_HZ), (CONF_COMPRESSOR_FREQ_MAX_HZ, DEFAULT_COMPRESSOR_FREQ_MAX_HZ))
_power_errors = partial(comfort_band.range_errors, fields=_POWER_RANGE, code="min_power_above_max")
_freq_range_errors = partial(comfort_band.range_errors, fields=_FREQ_RANGE, code="freq_min_not_below_max", strict=True)


def _partload_errors(
    candidate: dict[str, Any], current: dict[str, Any]
) -> dict[str, str]:
    """A part-load derate at or above its band's limit makes delivered heat
    fall with power at the top of the band (``partload_derate_limit``), and
    the model would refuse it to 0 unseen; the form says so on the field."""
    derate = comfort_band.effective(candidate, current, CONF_HEAT_PUMP_COP_PARTLOAD_DERATE, 0.0)
    limit = partload_derate_limit(*(comfort_band.effective(candidate, current, *field) for field in _POWER_RANGE))
    if derate >= limit:  # the limit is positive, so 0 always passes
        return {CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: "partload_derate_above_limit"}
    return {}


def _suggested_optional(current: dict[str, Any], key: str, fallback: Any = None) -> Any:
    """An optional key that suggests the stored value, else ``fallback``.

    Never a ``default``: voluptuous refills one for a key the submission left
    absent, so an emptied field would come back. #1258: the Configure quick
    setup shows an entry's wood probes, not pickers that read as unconfigured.
    """
    shown = current.get(key, fallback)
    return vol.Optional(key, description=None if shown is None else {"suggested_value": shown})


def _building_preset_warning(hass: Any, current: dict[str, Any]) -> str:
    """Preset-derived warning when the thermal model pages would overwrite it."""
    if not current.get(CONF_BUILDING_PRESET_ENABLED, DEFAULT_BUILDING_PRESET_ENABLED):
        return ""
    lang = (hass.config.language or "en").split("-")[0]
    return PRESET_WARNING.get(lang, PRESET_WARNING["en"])


def _disarm_preset_on_derived_edit(
    saved: dict[str, Any], stored: dict[str, Any]
) -> None:
    """Stop the questionnaire from overwriting a hand-edited derived value."""
    if any(
        key in saved and saved[key] != stored.get(key) for key in DERIVED_THERMAL_KEYS
    ):
        saved[CONF_BUILDING_PRESET_ENABLED] = False


def _dhw_day_field_errors(user_input: dict[str, Any]) -> dict[str, str]:
    """The per-day window fields' refusals, each on its own key (#1260).

    Only the posted fields are judged; the ones the toggle hides are absent
    from the submission, exactly the wood block's division between what
    renders and what the save may judge.
    """
    errors: dict[str, str] = {}
    for key in CONF_DHW_WINDOWS_DAY:
        day_spec = user_input.get(key, "")
        if day_spec:
            problem = day_spec_problem(day_spec)
            if problem is not None:
                errors[key] = problem
    return errors


def _dhw_min_too_close(candidate: dict[str, Any], current: dict[str, Any]) -> bool:
    """Whether the effective DHW minimum leaves no deadband below the setpoint.

    The apply_schedule service and the card already enforce this margin; a form
    that lets the same pair through would store the one configuration the
    solver cannot express — the tank limits are soft penalties, so an
    impossible minimum is not rejected downstream, the plan just sits in
    permanent slight violation.
    """
    minimum, _setpoint, ceiling = comfort_band.dhw_deadband(candidate, current)
    return minimum > ceiling


def _dhw_legionella_warning(
    candidate: dict[str, Any], current: dict[str, Any]
) -> dict[str, str] | None:
    """The disinfection cycle takes the tank above the charge limit — or not.

    A warning, never an error. Since v5.1.10 the charge limit is exactly what
    it says on the label: the plan does not take the tank above it on an
    ordinary day, and the disinfection temperature applies only while a cycle
    is running. That makes a 52/60 pair perfectly legitimate — it just means
    the tank goes 8 °C above the limit once an interval, which is worth
    saying out loud rather than blocking.

    Returns the placeholders for the ``dhw_legionella_above_setpoint`` notice
    (temperature, limit, and how often), or ``None`` when the pair says
    nothing surprising. Shaped like ``comfort_band.errors`` and ``_dhw_min_too_close``
    beside it: judged on the pair a save would LEAVE IN FORCE, not on the
    half of it this page happens to carry.
    """
    enabled = candidate.get(
        CONF_DHW_LEGIONELLA_ENABLED,
        current.get(CONF_DHW_LEGIONELLA_ENABLED, DEFAULT_DHW_LEGIONELLA_ENABLED),
    )
    if not bool(enabled):
        return None
    setpoint = comfort_band.effective(
        candidate, current, CONF_DHW_SETPOINT, DEFAULT_DHW_SETPOINT
    )
    legionella = comfort_band.effective(
        candidate, current, CONF_DHW_LEGIONELLA_TEMP, DEFAULT_DHW_LEGIONELLA_TEMP
    )
    if legionella <= setpoint:
        return None
    interval = comfort_band.effective(
        candidate,
        current,
        CONF_DHW_LEGIONELLA_INTERVAL_DAYS,
        DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS,
    )
    return {
        "legionella_temp": f"{legionella:.0f}",
        "setpoint": f"{setpoint:.0f}",
        "interval_days": f"{interval:.0f}",
    }


#: The picked domains that may carry a device class; ``input_*`` and ``climate`` carry none.
_DEVICE_CLASS_DOMAINS: Final = frozenset({"sensor", "binary_sensor", "number", "switch"})


def _entity_of(
    domain: str | list[str], device_class: str | None = None, *, multiple: bool = False
) -> selector.EntitySelector:
    """An entity picker; a device class narrows only ``_DEVICE_CLASS_DOMAINS``,
    any other domain is offered in a second filter, unnarrowed.

    The filter is expressed under ``filter`` rather than as top-level
    ``domain``/``device_class`` keys. Those top-level keys are the legacy form:
    Home Assistant still accepts them, but the frontend reads only ``filter``
    when it decides which entities match and which helper types the picker may
    offer to create. With the legacy form the "create helper" shortcut cannot
    resolve a single helper domain, and submits the creation without a name —
    which surfaces to the user as "required key not provided @ data['name']".
    """
    domains = [domain] if isinstance(domain, str) else list(domain)
    plain = [d for d in domains if device_class is not None and d not in _DEVICE_CLASS_DOMAINS]
    classed = [d for d in domains if d not in plain]
    filters: list[selector.EntityWithDeviceFilterSelectorConfig] = [{"domain": classed or plain}]
    if device_class is not None and classed:
        filters[0]["device_class"] = [device_class]
    config = selector.EntitySelectorConfig(filter=filters + ([{"domain": plain}] if plain and classed else []))
    return selector.EntitySelector({**config, "multiple": True} if multiple else config)


def _multiline_text() -> selector.TextSelector:
    """A free-text field of several lines: the grid-fee rules, the performance map."""
    return selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT, multiline=True))


def _select(options: list[str], translation_key: str) -> selector.SelectSelector:
    """A dropdown of fixed options with a translation key for its labels."""
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=options,
            translation_key=translation_key,
            mode=selector.SelectSelectorMode.DROPDOWN,
        )
    )


_METER_SOURCES = [METER_SOURCE_AUTO, METER_SOURCE_METER, METER_SOURCE_ESTIMATE]


def _solar_location_selector() -> selector.LocationSelector:
    """Map picker for the irradiance coordinate."""
    return selector.LocationSelector(selector.LocationSelectorConfig(radius=False))


def _options_schema(fields: dict[Any, Any]) -> vol.Schema:
    """One options-page schema, with the after-save choice appended (#100).

    Every saving page in the options flow carries the same last field: what
    the dialog should do after this save. A Home Assistant form renders
    exactly one submit button, so a schema field is the only mechanism that
    can express two outcomes from one submit. Optional with a default, so
    it can never make a page unsubmittable, and the value is stripped by
    ``_save_or_menu`` before anything persists.
    """
    return vol.Schema({
        **fields,
        vol.Optional(CONF_AFTER_SAVE, default=AFTER_SAVE_MENU): _select(
            [AFTER_SAVE_MENU, AFTER_SAVE_CLOSE], "after_save"
        ),
    })


def _default_location(hass: HomeAssistant, current: dict[str, Any]) -> dict[str, float]:
    """Pre-fill the map with the configured point, else the HA home location."""
    existing = current.get(CONF_SOLAR_LOCATION)
    if isinstance(existing, dict) and "latitude" in existing:
        return existing
    return {
        "latitude": hass.config.latitude,
        "longitude": hass.config.longitude,
    }


#: What the questionnaire shows for an unanswered question.
_QUESTIONNAIRE_DEFAULTS: Final[dict[str, Any]] = {
    CONF_BUILDING_STRUCTURE: presets.STRUCTURE_TIMBER_SLAB,
    CONF_BUILDING_ERA: presets.ERA_1980_2005,
    CONF_BUILDING_FOUNDATION: presets.FOUNDATION_NONE,
    CONF_HEATED_AREA: DEFAULT_HEATED_AREA,
    CONF_UPPER_EMITTER: presets.EMITTER_RADIATORS,
    CONF_LOWER_EMITTER: presets.EMITTER_FLOOR,
}


def _questionnaire_fields(
    current: dict[str, Any], suggested: Mapping[str, Any] | None = None
) -> dict[Any, Any]:
    """The building questionnaire, shared by initial setup and options.

    One field list, two flows: the initial ``building_describe`` step and the
    options ``building_preset`` page must ask the identical questions, or the
    two paths would derive different physics for the same answers. Anything
    either page adds around these (the enable flag, the structural extras)
    stays that page's own.
    """
    widgets = {
        CONF_BUILDING_STRUCTURE: _select(list(presets.STRUCTURES), "building_structure"),
        CONF_BUILDING_ERA: _select(list(presets.ERAS), "building_era"),
        CONF_BUILDING_FOUNDATION: _select(list(presets.FOUNDATIONS), "building_foundation"),
        CONF_HEATED_AREA: _number(20, 1000, 5, "m²"),
        CONF_UPPER_EMITTER: _select(list(presets.EMITTERS), "emitter"),
        CONF_LOWER_EMITTER: _select(list(presets.EMITTERS), "emitter"),
    }
    return {
        (
            vol.Optional(key, description={"suggested_value": suggested[key]})
            if suggested is not None and key in suggested
            else vol.Optional(key, default=current.get(key, default))
        ): widgets[key]
        for key, default in _QUESTIONNAIRE_DEFAULTS.items()
    }


def _emitter_fields(current: dict[str, Any]) -> dict[Any, Any]:
    """Each floor's kinds of emitter and their sizes, each optional: none picked, the one answer above stands."""
    kinds = selector.SelectSelector(selector.SelectSelectorConfig(options=list(emitters.LAWS), translation_key="emitter", multiple=True, mode=selector.SelectSelectorMode.DROPDOWN))
    units, shown = emitters.emitter_form(current, two_zone_from_config(current))
    return {_suggested_optional(shown, field): _number(0, 1000, 0.1, unit) if unit else kinds for field, unit in units.items()}


def _derive_preset(answers: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    """Turn questionnaire answers into thermal-parameter starting values.

    A fresh setup has no zone keys, so the questionnaire derives a
    single-zone model and never writes the keys whose presence would flip
    two-zone on (``presets.preset_from_config``).
    """
    derived = presets.derive(presets.preset_from_config(answers, current))
    # The derived response time is informational; it is not a thermal
    # parameter and would be rejected by the model.
    derived.pop("heating_response_hours", None)
    return derived


def _quick_setup_schema(
    current: dict[str, Any],
    *,
    suggest_stored: bool = False,
    suggested: Mapping[str, Any] | None = None,
) -> vol.Schema:
    """The quick-setup page: the house in five yes/no answers plus the questionnaire.

    The five toggles are transient questions, named and mapped in
    ``quick_setup``, so the page writes no key the options flow would have to
    un-write. The questionnaire is the field list the ``building_describe`` and
    ``building_preset`` pages use, so a house answered here derives the
    identical physics. The two wood-tank probe pickers ride along because the
    toggle alone changes nothing the model reads; the plan uses the two-tank
    model only on a throttling mixing valve, set in Options (D17-s2-03). A
    stored probe is suggested back rather than shown empty (#1258).

    ``suggest_stored`` is the Configure page's arm (#1273): the five questions
    suggest ``quick_setup.suggested_answers`` and carry no ``default``, which
    voluptuous would refill for a key a bare post left out: an answer nobody
    gave. An absent key stays absent, which ``quick_setup.reanswer`` reads.
    """
    questions = dict.fromkeys(f for f in quick_setup.FIELD_QUESTIONS if not (suggest_stored and zone_flow.superseded(f, current)))
    if suggest_stored:
        stored_q = quick_setup.suggested_answers(current)
        question_fields = {
            vol.Optional(field, description={"suggested_value": stored_q[field]}): selector.BooleanSelector()
            for field in questions
        }
    else:
        question_fields = {
            (
                vol.Optional(field, description={"suggested_value": suggested[field]})
                if suggested is not None and field in suggested
                else vol.Optional(field, default=quick_setup.SHIPPED_ANSWERS[field])
            ): selector.BooleanSelector()
            for field in questions
        }
    return vol.Schema(
        {
            **question_fields,
            _suggested_optional(current, CONF_WOOD_TANK_TOP_ENTITY): _prefill_row(CONF_WOOD_TANK_TOP_ENTITY).widget,
            _suggested_optional(
                current, CONF_WOOD_TANK_BOTTOM_ENTITY
            ): _prefill_row(CONF_WOOD_TANK_BOTTOM_ENTITY).widget,
            **_questionnaire_fields(current, suggested),
        }
    )


def _user_credentials_fields() -> dict[Any, Any]:
    """Name, price source and weather; the source's own field is the next page's (#4424)."""
    return {
        vol.Required(CONF_NAME, default=DEFAULT_DEVICE_NAME): str,
        **_wizard_fields(vol.Optional, {CONF_PRICE_SOURCE: DEFAULT_PRICE_SOURCE}, {}),
        vol.Required(CONF_WEATHER_ENTITY): _prefill_row(CONF_WEATHER_ENTITY).widget,
    }


def _house_power_candidates(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Power-shaped states the Pulse matcher can see (#703)."""
    states = getattr(hass, "states", None)
    if states is None or not hasattr(states, "keys"):
        return []
    candidates: list[dict[str, Any]] = []
    for entity_id in list(states.keys()):
        state = states.get(entity_id)
        if state is None:
            continue
        attrs = getattr(state, "attributes", None) or {}
        domain = str(entity_id).split(".", 1)[0]
        candidates.append(
            {
                "entity_id": str(entity_id),
                "name": str(attrs.get("friendly_name") or ""),
                "unique_id": str(attrs.get("unique_id") or ""),
                "manufacturer": str(attrs.get("manufacturer") or ""),
                "device_class": attrs.get("device_class"),
                "domain": domain,
            }
        )
    return candidates


def _user_sensors_fields(hass: HomeAssistant) -> dict[Any, Any]:
    """Optional telemetry pickers, separated from credentials (#198).

    Flat, and deliberately so: this is the reconfigure path's key source and
    ``_first_screen_schema`` merges it, both of which want the bare markers.
    ``_user_sensors_sections`` is what the setup page renders (#824). The keys
    are ``_USER_SENSORS_GROUPS``'s, each rendered by its registry row; two
    carry a default.
    """
    defaults = {
        CONF_SOLAR_FORECAST_SOURCE: DEFAULT_SOLAR_FORECAST_SOURCE,
        CONF_SOLAR_LOCATION: _default_location(hass, {}),
    }
    return {
        (vol.Optional(key, default=defaults[key]) if key in defaults else vol.Optional(key)):
            _prefill_row(key).widget
        for _group, keys in _USER_SENSORS_GROUPS for key in keys
    }


#: #824: setup rendered these fourteen pickers flat while the options flow
#: split the very same keys into sections -- 0 groupings against 34 over the
#: same ground. The groups here are the ones the registry already uses, so a
#: user meets one vocabulary in both places: ``indoor`` and ``plant`` from the
#: ``entities`` page, ``solar`` from ``entities_metering``.
#:
#: Nothing is collapsed. ``_page_schema`` collapses every section after the
#: first, which is right for an options page a user navigates to on purpose
#: and wrong for a setup screen, where a collapsed section is a field the user
#: never sees. All fourteen are optional, so none of this is a gate -- but
#: hiding an optional field behind a closed disclosure on the mandatory path
#: is how a sensor goes unconfigured.
_USER_SENSORS_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("indoor", (CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY)),
    (
        "solar",
        (CONF_SOLAR_RADIATION_ENTITY, CONF_SOLAR_FORECAST_SOURCE, CONF_SOLAR_LOCATION),
    ),
    (
        "plant",
        (
            CONF_HEAT_PUMP_SWITCH_ENTITY,
            CONF_FLOOR_RETURN_TEMP_ENTITY,
            CONF_LOWER_FLOOR_TEMP_ENTITY,
            CONF_DHW_TEMP_ENTITY,
            CONF_BUFFER_TANK_TEMP_ENTITY,
            CONF_HEAT_PUMP_MODE_ENTITY,
            CONF_HEAT_PUMP_DEFROST_ENTITY,
            CONF_HEAT_PUMP_ONLINE_ENTITY,
            CONF_HEAT_PUMP_FAULT_ENTITY,
        ),
    ),
)


def _user_sensors_sections(hass: HomeAssistant) -> dict[Any, Any]:
    """The setup page's fourteen pickers, grouped as the options flow groups them.

    ``_user_sensors_fields`` is built from the same table, so no picker can be
    left out of a section: the grouping cannot drop one (the defect #824's
    flat-field fallback guarded against while the two were separate lists).
    """
    flat = _user_sensors_fields(hass)
    by_key = {str(getattr(marker, "schema", marker)): marker for marker in flat}
    return {
        group: section(vol.Schema({by_key[k]: flat[by_key[k]] for k in keys}), {"collapsed": False})
        for group, keys in _USER_SENSORS_GROUPS
    }


def _first_screen_schema(hass: HomeAssistant) -> vol.Schema:
    """The first screens merged, price pages included — for reconfigure key iteration only."""
    price = {vol.Optional(key): _prefill_row(key).widget for key in (CONF_TIBBER_TOKEN, CONF_PRICE_ENTITY)}
    return vol.Schema({**_user_credentials_fields(), **price, **_user_sensors_fields(hass)})


# ---------------------------------------------------------------------------
# The options-flow settings registry (#223)
#
# Two tables -- one of pages, one of fields -- and every option page is a
# query over them: which fields does this step declare, and which menu does
# this step appear in. No page hand-lists its markers, defaults or clearable
# keys: three hand-kept copies of one fact let a page null a key its schema
# never presented (#542).
#
# What is deliberately NOT in the tables: validation, error text and the
# after-save routing. Those differ per page for reasons the page owns, and a
# table column for each would be a worse home than the handler.
# ---------------------------------------------------------------------------


class _Rule:
    """A default that is a rule rather than a value."""

    __slots__ = ("name",)

    def __init__(self, name: str) -> None:
        self.name = name

    def __repr__(self) -> str:  # pragma: no cover - diagnostics only
        return self.name


#: Two-armed: suggest the stored value when there is one, and render a bare
#: ``vol.Optional`` when there is not. Both arms are load-bearing, and NEITHER
#: may carry a ``default``.
#:
#: A ``default`` pre-fills the field the same way a ``suggested_value`` does,
#: but Home Assistant's flow manager validates every submitted form through
#: this schema before the handler sees it (``data_entry_flow.py``,
#: ``user_input = data_schema(user_input)`` in ``_async_configure``), and
#: voluptuous refills a ``default`` for a key the form left ABSENT -- which is
#: what a cleared picker posts. A stored value offered as a ``default``
#: therefore came back as "set" on every clear, ``_clear_absent`` never saw an
#: empty slot, and clearing a signal could not stick. A ``suggested_value``
#: pre-fills the same field and leaves a cleared post empty.
#:
#: The second arm must stay bare for the same reason from the other side: a
#: default on an UNCONFIGURED slot would be refilled for an untouched page and
#: stored as a choice nobody made.
_STORED: Final = _Rule("_STORED")

#: The row is a whole field block a callable builds from the effective config.
_DYNAMIC: Final = _Rule("_DYNAMIC")


class _Computed(NamedTuple):
    """A default derived from the effective config and hass."""

    of: Callable[[dict[str, Any], HomeAssistant], Any]


class _Suggested(NamedTuple):
    """Suggest the stored value, falling back to ``fallback`` when unset.

    ``emptied`` is what a save stores for a field the user emptied: ``""`` for a
    text, ``None`` for a number; at ``_STORED`` the stored value stands."""

    fallback: Any
    emptied: Any = _STORED


#: Suggest the stored value and render nothing when the key is absent, never a
#: default: ``two_zone_enabled`` and ``dhw_enabled`` are inferred from whether
#: their keys exist, so one written on an untouched save would flip the entry.
_SUGGESTED: Final = _Suggested(None)
#: The same for a number the user can empty.
_OPTIONAL_NUMBER: Final = _Suggested(None, None)


class _ByHass(NamedTuple):
    """A widget that cannot be built until hass and the entry are known (the
    currency: the price feed's, read from the instance's states)."""

    of: Callable[[HomeAssistant, Mapping[str, Any]], Any]


class _EntityByHass(NamedTuple):
    """An entity-selector widget built dynamically from hass and the current config."""

    of: Callable[[HomeAssistant, Mapping[str, Any]], Any]


class _P(NamedTuple):
    """One option page: its fallback menu label, and which menu shows it."""

    step: str
    label: str
    menu: str


class _F(NamedTuple):
    """One option-flow field.

    ``widget`` is the voluptuous validator the marker maps to -- a selector,
    a bare builtin, or a ``_ByHass`` that builds one. Selectors are built once
    here rather than per render: nothing mutates them (``_widen_to_fit``
    returns a new one), so sharing is safe and the fingerprint reads the same
    ``config`` either way. ``group`` is the ``section()`` the field renders
    inside; ``None`` leaves it at the page's top level.
    """

    step: str
    key: str
    default: Any
    widget: Any
    required: bool = False
    when: Callable[[dict[str, Any]], bool] | None = None
    group: str | None = None
    suggest: bool = False


#: The options menus and their pages, each under the menu listing it, in
#: display order: at most seven entries on ``init``, each a question a
#: household has; a third level only where a submenu would crowd. Every menu
#: is a query over ``menu``, so an unreachable page cannot be written. A
#: submenu, not ``section()``, which groups fields inside one page (the
#: ``group`` column). A step key never changes with its place: renaming one
#: orphans the stored options of every entry that answered the page.
_M = settings_index.Menu
_INIT: Final = settings_index.INIT_STEP
_OVERVIEW, _COMFORT, _HOT_WATER_KIT = "menu_overview_setup", "menu_comfort_hot_water", "menu_hot_water_hardware"
_SAVINGS, _GRID, _HEATING = "menu_savings_energy", "menu_grid", "menu_heating_building"
_THERMAL, _SENSORS, _LEARNING = "menu_thermal_model", "menu_sensors", "menu_learning_system"

_MENU_NODES: Final[tuple[_P | settings_index.Menu, ...]] = (
    _M(_OVERVIEW, "System overview & setup", _INIT),
    # #4244: a setting found without knowing its page, one click from the top.
    _P("find_setting", "Find a setting", _INIT),
    _M(_COMFORT, "Comfort & hot water", _INIT),
    _M(_SAVINGS, "Savings, grid & solar", _INIT),
    _M(_HEATING, "Heating system & building", _INIT),
    _M(_SENSORS, "Sensors & heat pump", _INIT),
    _M(_LEARNING, "Learning, diagnostics & reset", _INIT),
    _P("setup_overview", "Your system, as configured", _OVERVIEW),
    # #1258: the one-page house questions, a deliberate re-answer of the
    # whole questionnaire rather than a setting to revisit.
    _P("setup_check", "Set-up check", _OVERVIEW),
    _P("quick_setup", "Quick setup", _OVERVIEW),
    _P("modbus_prefill", "Pre-fill from a heat pump device", _OVERVIEW),
    _P("assistant", "AI setup assistant", _OVERVIEW),
    _P("all_settings", "All settings as text", _OVERVIEW),
    _P("comfort", "Comfort and temperatures", _COMFORT),
    _P("away", "Away and holiday mode", _COMFORT),
    _P("rooms", "Room thermometers", _COMFORT),
    _P("hot_water", "Hot water", _COMFORT),
    _M(_HOT_WATER_KIT, "Hot water tank & circulation", _COMFORT),
    _P("hot_water_tank", "Hot water tank and inlet", _HOT_WATER_KIT),
    _P("hot_water_pumps", "Hot water circulation", _HOT_WATER_KIT),
    _P("tuning", "Savings vs comfort", _SAVINGS),
    _M(_GRID, "Grid tariffs & fuse protection", _SAVINGS),
    _P("grid", "Grid peak tariff", _GRID),
    _P("grid_fees", "Transfer fees and contract", _GRID),
    _P("grid_connection", "Fuse and peak guards", _GRID),
    _P("solar_pv", "Solar panels", _SAVINGS),
    _P("scenario_savings", "Scenario savings", _SAVINGS),
    _P("building", "Heating system and heat storage", _HEATING),
    _P("building_preset", "Building type and emitters", _HEATING),
    _P("heat_curve", "Heat curve control", _HEATING),
    _M(_THERMAL, "Thermal model & zones (expert)", _HEATING),
    _P("thermal_model", "Thermal model (expert)", _THERMAL),
    _P("thermal_model_zones", "Two-zone model", _THERMAL),
    _P("zone_groups", "Zone groups", _THERMAL),
    _P("entities", "Sensors and entities", _SENSORS),
    _P("entities_metering", "Power and solar sensors", _SENSORS),
    _P("entities_pump", "Heat pump telemetry", _SENSORS),
    _P("learning", "Self-learning and diagnostics", _LEARNING),
    _P("learning_features", "Advanced learning features", _LEARNING),
    # R10-FACTORY-RESET: an action behind a confirmation, not a settings page;
    # last, so no one meets it on the way to a setting.
    _P("factory_reset", "Reset to factory defaults", _LEARNING),
)
_OPTION_PAGES: Final = settings_index.pages_of(_MENU_NODES)


def _heat_curve_persistent(config: Mapping[str, Any]) -> bool:
    """Kind persistent's rows: shown once the stored kind is persistent."""
    return config.get(CONF_HEAT_CURVE_TARGET_KIND) == HEAT_CURVE_KIND_PERSISTENT


def _single_zone(config: Mapping[str, Any]) -> bool:
    """Whether the model runs one zone, the only one reading the whole-house
    loss and mass.

    On two zones every reader takes the zones' loss and masses instead
    (``ThermalParameters.house_heat_loss_base``, ``sysid.HousePlant.of_params``),
    so the thermal page offers neither whole-house figure there
    (R10-TWO-ZONE-HHL, D17-s1-03). The model's own resolution of the mode, so an "auto"
    entry follows the zone keys exactly as the solve does.
    """
    return not two_zone_from_config(config)


def _power_switch(config: Mapping[str, Any]) -> bool:
    """A power switch is configured: the frost hold's one actuator (``frost_hold``)."""
    return bool(config.get(CONF_HEAT_PUMP_SWITCH_ENTITY))


def _water_space_setpoint(config: Mapping[str, Any]) -> bool:
    """Whether the space set-point is declared a water temperature (a flow or
    a return target), the only unit the pump-duty arbiter writes a heating
    flow for, so the only one its lift and ceiling mean anything on. Keyed
    on the unit alone, as the wood block is on its toggle: the unit select
    renders beside the entity picker whatever it holds. An unknown stored
    unit is not a water unit here, as it is not to ``EntryConfig``, which
    parses it to the indoor default.
    """
    return config.get(CONF_SPACE_SETPOINT_UNIT, DEFAULT_SPACE_SETPOINT_UNIT) in SPACE_SETPOINT_WATER_UNITS


def _valve_without_wood(config: Mapping[str, Any]) -> bool:
    return mixing_valve.is_throttling(config.get(CONF_MIXING_VALVE_MODE)) and not wood_furnace_on(config)  # wood: its own block asks


_KIND_SELECT = _select(list(ROOM_SOURCE_KINDS), "room_source_kind")
_ZONE_SELECT = _select(list(ROOM_SOURCE_ZONES), "room_source_zone")


def _rs_when(slot: str, pred: Callable[[str | None], bool], tag: str) -> Callable[[dict[str, Any]], bool]:
    key = f"room_source_{slot}_kind"

    def _gate(config: Mapping[str, Any]) -> bool:
        return pred(config.get(key))

    _gate.__name__ = f"_rs_{tag}_{slot}"
    return _gate


def _flag_entity() -> selector.EntitySelector:
    return selector.EntitySelector(selector.EntitySelectorConfig(filter=[{"domain": list(setup_slots.FLAG_DOMAINS)}]))


def _room_source_fields() -> tuple[_F, ...]:
    num_spec = (
        ("surface_coeff", _OPTIONAL_NUMBER, _number(0.0, 2.0, 0.01, "kW/°C"), "stored"),
        ("firing_kwh", _OPTIONAL_NUMBER, _number(0.5, 200.0, 0.5, "kWh"), "stored"),
        ("burn_hours", _OPTIONAL_NUMBER, _number(0.1, 12.0, 0.1, "h"), "stored"),
        ("decay_hours", _OPTIONAL_NUMBER, _number(0.1, 48.0, 0.5, "h"), "stored"),
        ("factor", _OPTIONAL_NUMBER, _number(0.1, 10.0, 0.1), "instant"),
        ("rated_kw", _OPTIONAL_NUMBER, _number(0.0, 50.0, 0.1, "kW"), "active"),
    )
    preds = {"active": lambda k: rs.kind_is_stored(k) or rs.kind_is_instant(k), "stored": rs.kind_is_stored, "instant": rs.kind_is_instant}
    gates = {s: {tag: _rs_when(s, fn, tag) for tag, fn in preds.items()} for s in ROOM_SOURCE_SLOTS}
    def _slot(s: str, surf: _F, pwr: _F, flg: _F) -> tuple[_F, ...]:
        return (_F("building", f"room_source_{s}_kind", ROOM_SOURCE_KIND_NONE, _KIND_SELECT, group="room_source"),
                _F("building", f"room_source_{s}_zone", ROOM_SOURCE_ZONE_BOTH, _ZONE_SELECT, when=gates[s]["active"], group="room_source"),
                surf, pwr, flg,
                *(_F("building", f"room_source_{s}_{sfx}", d, w, when=gates[s][g], group="room_source") for sfx, d, w, g in num_spec))
    return (
        *_slot("a", _F("building", CONF_ROOM_SOURCE_A_SURFACE_ENTITY, _STORED, _entity_of("sensor", "temperature"), when=gates["a"]["stored"], group="room_source"),
               _F("building", CONF_ROOM_SOURCE_A_POWER_ENTITY, _STORED, _entity_of("sensor", "power"), when=gates["a"]["instant"], group="room_source"),
               _F("building", CONF_ROOM_SOURCE_A_FLAG_ENTITY, _STORED, _flag_entity(), when=gates["a"]["active"], group="room_source")),
        *_slot("b", _F("building", CONF_ROOM_SOURCE_B_SURFACE_ENTITY, _STORED, _entity_of("sensor", "temperature"), when=gates["b"]["stored"], group="room_source"),
               _F("building", CONF_ROOM_SOURCE_B_POWER_ENTITY, _STORED, _entity_of("sensor", "power"), when=gates["b"]["instant"], group="room_source"),
               _F("building", CONF_ROOM_SOURCE_B_FLAG_ENTITY, _STORED, _flag_entity(), when=gates["b"]["active"], group="room_source")),
    )


#: The heating ceiling and the manual high limit: one water set-point range, °C.
_WATER_LIMIT_C: Final = _number(FLOW_LIMIT_C_MIN, FLOW_HEAT_C_MAX, 0.5, '°C')


#: The fields only setup, reconfigure and reauth ask: stored in ``entry.data``, on no options page.
_SETUP_FIELDS: Final[tuple[_F, ...]] = (
    _F("user", CONF_PRICE_SOURCE, DEFAULT_PRICE_SOURCE, _select(list(PRICE_SOURCES), "price_source")),
    _F("user", CONF_TIBBER_TOKEN, '', selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))),
    _F("user", CONF_WEATHER_ENTITY, '', _entity_of('weather'), required=True),
)


#: Every field the options flow presents, in the order each page renders them.
_OPTION_FIELDS: Final[tuple[_F, ...]] = (
    # -- entities
    _F("entities", CONF_PRICE_ENTITY, _STORED, _entity_of('sensor'), group="credentials"),
    _F("entities", CONF_PRICE_VAT, DEFAULT_PRICE_VAT, _number(0.0, 2.0, 0.01), group="credentials"),
    _F("entities", CONF_PRICE_SURCHARGE, DEFAULT_PRICE_SURCHARGE, _money(2, 0.01, "/kWh"), group="credentials"),
    _F("entities", CONF_INDOOR_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_INDOOR_TEMP_ENTITY]), 'temperature'), group="indoor"),
    _F("entities", CONF_OUTDOOR_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_OUTDOOR_TEMP_ENTITY]), 'temperature'), group="indoor"),
    _F("entities", CONF_HEAT_PUMP_SWITCH_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_SWITCH_ENTITY])), group="plant"),
    _F("entities", CONF_DHW_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_DHW_TEMP_ENTITY]), 'temperature'), group="plant"),
    _F("entities", CONF_BUFFER_TANK_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_BUFFER_TANK_TEMP_ENTITY]), 'temperature'), group="plant"),
    _F("entities", CONF_FLOOR_RETURN_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_FLOOR_RETURN_TEMP_ENTITY]), 'temperature'), group="plant"),
    _F("entities", CONF_LOWER_FLOOR_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_LOWER_FLOOR_TEMP_ENTITY]), 'temperature'), group="plant"),
    _F("entities", CONF_SPACE_SETPOINT_ENTITY, _STORED, _entity_of(['number', 'input_number', 'climate']), group="indoor"),
    _F("entities", CONF_SPACE_SETPOINT_UNIT, DEFAULT_SPACE_SETPOINT_UNIT, _select(list(SPACE_SETPOINT_UNITS), 'space_setpoint_unit'), group="indoor"),
    # The two ends of the heating flow the arbiter writes (#1955,
    # R10-SETPOINT-POWER), revealed once the entity is a water set-point:
    # the lift over the measured inlet at the modulation floor, and the
    # ceiling at full power. Their defaults are today's constants, so an
    # untouched page stores neither (``_ABSENT_FALLBACKS``).
    _F("entities", CONF_FLOW_MIN_LIFT_K, DEFAULT_FLOW_MIN_LIFT_K, _number(0.5, 15, 0.5, 'K'), when=_water_space_setpoint, group="indoor"),
    # The ceiling's minimum sits above pump_arbiter.FLOW_GATE_C (25 °C): a
    # ceiling at the gate would write "off" on every heating step.
    _F("entities", CONF_FLOW_HEAT_C, DEFAULT_FLOW_HEAT_C, _WATER_LIMIT_C, when=_water_space_setpoint, group="indoor"),
    _F("entities", CONF_FROST_HOLD, DEFAULT_FROST_HOLD, selector.BooleanSelector(), when=_power_switch, group="frost"),
    _F("entities", CONF_FROST_HOLD_BELOW_C, DEFAULT_FROST_HOLD_BELOW_C, _number(-15, 10, 0.5, '°C'), when=_power_switch, group="frost"),
    # Closing that flow on the measured draw (R10-WATER-SETPOINT-FEEDBACK):
    # on by default, and it acts only where a power meter is configured too.
    _F("entities", CONF_SPACE_SETPOINT_POWER_FEEDBACK, DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK, selector.BooleanSelector(), when=_water_space_setpoint, group="indoor"),
    # The controller's limits on that set-point where it publishes them (a Smart Home Interface's
    # inputs 10104 and 10103), and the upper one typed by hand: space writes stay inside (flow_limit).
    _F("entities", CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY, _STORED, _entity_of('sensor', 'temperature'), when=_water_space_setpoint, group="indoor"),
    _F("entities", CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY, _STORED, _entity_of('sensor', 'temperature'), when=_water_space_setpoint, group="indoor"),
    _F("entities", CONF_SPACE_SETPOINT_HIGH_LIMIT_C, _STORED, _WATER_LIMIT_C, when=_water_space_setpoint, group="indoor"),
    # -- entities_metering
    _F("entities_metering", CONF_SOLAR_RADIATION_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_SOLAR_RADIATION_ENTITY])), group="solar"),
    # An explicit source, never "Open-Meteo when no sensor": an external call is the user's decision.
    _F("entities_metering", CONF_SOLAR_FORECAST_SOURCE, DEFAULT_SOLAR_FORECAST_SOURCE, _select(list(SOLAR_SOURCES), "solar_forecast_source"), group="solar"),
    _F("entities_metering", CONF_SOLAR_LOCATION, _Computed(lambda cur, hass: _default_location(hass, cur)), _solar_location_selector(), group="solar"),
    _F("entities_metering", CONF_POWER_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_POWER_ENTITY]), 'power'), group="meters"),
    # Meter, vendor estimate, or read from the entity's id (R10-HOTFIX-COP-UNMEASURED).
    _F("entities_metering", CONF_POWER_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), group="meters"),
    _F("entities_metering", CONF_THERMAL_POWER_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_THERMAL_POWER_ENTITY]), 'power'), group="meters"),
    _F("entities_metering", CONF_THERMAL_POWER_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), group="meters"),
    _F("entities_metering", CONF_ENERGY_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_ENERGY_ENTITY]), 'energy'), group="meters"),
    _F("entities_metering", CONF_HEAT_ENERGY_ENTITY, _STORED, _entity_of('sensor', 'energy'), group="meters"),
    _F("entities_metering", CONF_HEAT_METER_SEES_DHW, DEFAULT_HEAT_METER_SEES_DHW, selector.BooleanSelector(), group="meters"),
    _F("entities_metering", CONF_COP_ENTITY, _STORED, _entity_of('sensor'), group="meters"),  # #4002: the COP evidence alone
    _F("entities_metering", CONF_COP_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), when=lambda c: bool(c.get(CONF_COP_ENTITY)), group="meters"),
    _F("entities_metering", CONF_COP_SEES_DHW, _Computed(lambda cur, hass: cur.get(CONF_HEAT_METER_SEES_DHW, DEFAULT_HEAT_METER_SEES_DHW)), selector.BooleanSelector(), when=lambda c: bool(c.get(CONF_COP_ENTITY)), group="meters"),
    _F("entities_metering", CONF_HOUSE_POWER_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HOUSE_POWER_ENTITY]), 'power'), group="meters"),
    _F("entities_metering", CONF_COMPRESSOR_FREQ_ENTITY, _STORED, _entity_of('number'), group="compressor"),
    _F("entities_metering", CONF_COMPRESSOR_FREQ_SENSOR, _STORED, _entity_of('sensor', 'frequency'), group="compressor"),
    # Two words, not a toggle: "control" is the moment actuation begins (T7 #61).
    _F("entities_metering", CONF_FREQ_CONTROL_MODE, DEFAULT_FREQ_CONTROL_MODE, _select([FREQ_MODE_OBSERVE, FREQ_MODE_CONTROL], "freq_control_mode"), group="compressor"),
    _F("entities_metering", CONF_COMPRESSOR_FREQ_MIN_HZ, DEFAULT_COMPRESSOR_FREQ_MIN_HZ, _number(1, 250, 1, 'Hz'), group="compressor"),
    _F("entities_metering", CONF_COMPRESSOR_FREQ_MAX_HZ, DEFAULT_COMPRESSOR_FREQ_MAX_HZ, _number(1, 250, 1, 'Hz'), group="compressor"),
    _F("entities_metering", CONF_FLOW_METER_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_FLOW_METER_ENTITY])), group="flow"),
    # The house circuit's meter, on the emitters' water; its probes pre-fill from that water's (flow_meter).
    _F("entities_metering", CONF_HOUSE_FLOW_METER_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HOUSE_FLOW_METER_ENTITY])), group="flow"),
    _F("entities_metering", CONF_HOUSE_SUPPLY_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HOUSE_SUPPLY_TEMP_ENTITY]), 'temperature'), group="flow"),
    _F("entities_metering", CONF_HOUSE_RETURN_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HOUSE_RETURN_TEMP_ENTITY]), 'temperature'), group="flow"),
    # -- entities_pump
    _F("entities_pump", CONF_HEAT_PUMP_MODE_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_MODE_ENTITY]))),
    _F("entities_pump", CONF_NO_COOLING_CIRCUIT, DEFAULT_NO_COOLING_CIRCUIT, selector.BooleanSelector(), when=lambda c: bool(c.get(CONF_HEAT_PUMP_MODE_ENTITY))),
    _F("entities_pump", CONF_PUMP_DUTY_MODE, DEFAULT_PUMP_DUTY_MODE, _select(list(PUMP_DUTY_MODES), 'pump_duty_mode')),
    *(_F("entities_pump", key, DEFAULT_MODE_LEG_MIN_MINUTES, _number(0, duty_legs.LEG_MIN_MAX_MINUTES, 1, 'min'))
      for key in (CONF_MODE_LEG_HEAT_MIN_MINUTES, CONF_MODE_LEG_DHW_MIN_MINUTES)),
    # The pump's own start hysteresis per duty: one picker each, a number or a sensor.
    *(
        _F("entities_pump", key, _STORED, _entity_of(['sensor', 'number', 'input_number']))
        for key in (CONF_SPACE_HYSTERESIS_ENTITY, CONF_DHW_HYSTERESIS_ENTITY)
    ),
    _F("entities_pump", CONF_HEAT_PUMP_DEFROST_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_DEFROST_ENTITY]))),
    _F("entities_pump", CONF_HEAT_PUMP_ONLINE_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_ONLINE_ENTITY]))),
    _F("entities_pump", CONF_HEAT_PUMP_FAULT_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_FAULT_ENTITY]))),
    # The fault's own code text, 1 to FAULT_TEXT_ENTITIES_MAX entities, read only
    # by ``fault_log``; options-only like the flags below.
    _F("entities_pump", CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES, _STORED, _entity_of(['sensor', 'text', 'input_text'], multiple=True)),
    _F("entities_pump", CONF_FAULT_HOLD, DEFAULT_FAULT_HOLD, selector.BooleanSelector()),
    # The pump's own electric heat, tank booster and capacity limit: flag-domain slot rows.
    _F("entities_pump", CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, _STORED, _flag_entity()),
    _F("entities_pump", CONF_HEAT_PUMP_DUTY_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_DUTY_ENTITY]))),
    _F("entities_pump", CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, _STORED, _flag_entity()),
    _F("entities_pump", CONF_HEATER_ON_POWER_METER, _STORED, _select([HEATER_ON_METER_YES, HEATER_ON_METER_NO], "heater_on_power_meter")),
    _F("entities_pump", CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, _STORED, _flag_entity()),
    # The water the pump is moving (#1067): card slots at the heat pump, so
    # the domains are the slot's, narrowed to thermometers like every other
    # water temperature on the plant.
    _F("entities_pump", CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY]), 'temperature')),
    _F("entities_pump", CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_RETURN_TEMP_ENTITY]), 'temperature')),
    # -- rooms: a list, cleared to None like an entity slot when emptied.
    _F("rooms", CONF_ROOM_TEMPERATURE_ENTITIES, _STORED, _entity_of(["sensor", "climate"], "temperature", multiple=True)),  # #3616
    _F("rooms", CONF_ROOM_LIFT_ENABLED, DEFAULT_ROOM_LIFT_ENABLED, bool),
    # -- comfort
    _F("comfort", CONF_TARGET_TEMP, DEFAULT_TARGET_TEMP, _number(15, 28, 0.5, '°C', slider=True), required=True, group="band"),
    _F("comfort", CONF_MIN_TEMP, DEFAULT_MIN_TEMP, _number(14, 25, 0.5, '°C', slider=True), required=True, group="band"),
    _F("comfort", CONF_NIGHT_MIN_OFFSET, DEFAULT_NIGHT_MIN_OFFSET, _number(0, 3, 0.1, 'K', slider=True), required=True, group="band"),
    _F("comfort", CONF_MAX_TEMP, DEFAULT_MAX_TEMP, _number(18, 28, 0.5, '°C', slider=True), required=True, group="band"),
    _F("comfort", CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY, _number(COMFORT_TEMP_DAY_SELECTOR_MIN, COMFORT_TEMP_DAY_SELECTOR_MAX, 0.5, '°C', slider=True), required=True, group="schedule"),
    _F("comfort", CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT, _number(COMFORT_TEMP_NIGHT_SELECTOR_MIN, COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, '°C', slider=True), required=True, group="schedule"),
    _F("comfort", CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR, _number(0, 23, 1, slider=True), required=True, group="schedule"),
    _F("comfort", CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR, _number(1, 24, 1, slider=True), required=True, group="schedule"),
    _F("comfort", CONF_COMFORT_TEMP_DAY_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_COMFORT_TEMP_DAY_WEEKEND, cur.get(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY))), _number(COMFORT_TEMP_DAY_SELECTOR_MIN, COMFORT_TEMP_DAY_SELECTOR_MAX, 0.5, '°C', slider=True), group="weekend"),
    _F("comfort", CONF_COMFORT_TEMP_NIGHT_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_COMFORT_TEMP_NIGHT_WEEKEND, cur.get(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT))), _number(COMFORT_TEMP_NIGHT_SELECTOR_MIN, COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, '°C', slider=True), group="weekend"),
    _F("comfort", CONF_DAY_START_HOUR_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_DAY_START_HOUR_WEEKEND, cur.get(CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR))), _number(0, 23, 1, slider=True), group="weekend"),
    _F("comfort", CONF_DAY_END_HOUR_WEEKEND, _Computed(lambda cur, hass: cur.get(CONF_DAY_END_HOUR_WEEKEND, cur.get(CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR))), _number(1, 24, 1, slider=True), group="weekend"),
    _F("comfort", CONF_HOLIDAY_COMFORT_DAY, _Computed(lambda cur, hass: cur.get(CONF_HOLIDAY_COMFORT_DAY, cur.get(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY))), _number(COMFORT_TEMP_DAY_SELECTOR_MIN, COMFORT_TEMP_DAY_SELECTOR_MAX, 0.5, '°C', slider=True), group="holiday"),
    _F("comfort", CONF_HOLIDAY_COMFORT_NIGHT, _Computed(lambda cur, hass: cur.get(CONF_HOLIDAY_COMFORT_NIGHT, cur.get(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT))), _number(COMFORT_TEMP_NIGHT_SELECTOR_MIN, COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, '°C', slider=True), group="holiday"),
    _F("comfort", CONF_HOLIDAY_DAY_START_HOUR, _Computed(lambda cur, hass: cur.get(CONF_HOLIDAY_DAY_START_HOUR, cur.get(CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR))), _number(0, 23, 1, slider=True), group="holiday"),
    _F("comfort", CONF_HOLIDAY_DAY_END_HOUR, _Computed(lambda cur, hass: cur.get(CONF_HOLIDAY_DAY_END_HOUR, cur.get(CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR))), _number(1, 24, 1, slider=True), group="holiday"),
    _F("comfort", CONF_MOLD_GUARD_ENABLED, DEFAULT_MOLD_GUARD_ENABLED, bool, group="mold"),
    _F("comfort", CONF_INDOOR_HUMIDITY_ENTITY, _STORED, _entity_of('sensor', 'humidity'), group="mold"),
    _F("comfort", CONF_THERMAL_BRIDGE_FRSI, DEFAULT_THERMAL_BRIDGE_FRSI, _number(0.3, 0.98, 0.01), group="mold"),
    _F("comfort", CONF_MOLD_FLOOR_BREACH_MARGIN, DEFAULT_MOLD_FLOOR_BREACH_MARGIN, _number(0.0, 5.0, 0.1, '°C'), group="mold"),
    # -- hot_water
    _F("hot_water", CONF_DHW_SCHEDULE_ENABLED, DEFAULT_DHW_SCHEDULE_ENABLED, selector.BooleanSelector(), group="schedule"),
    _F("hot_water", CONF_DHW_WINDOWS, _Suggested(DEFAULT_DHW_WINDOWS, ""), selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT)), group="schedule"),
    _F("hot_water", CONF_HOLIDAY_DHW_WINDOWS, _Suggested('', ""), selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT)), group="schedule"),
    # #1260: the toggle reveals the seven per-day rows below (the wood
    # block's ``when`` mechanism), and its default is computed from those
    # rows -- on iff any holds a spec -- which is the same rule
    # ``dhw_schedule.day_overrides_enabled`` applies at load, so the form
    # and the optimizer cannot disagree about what "on" is.
    _F("hot_water", CONF_DHW_WINDOWS_BY_DAY, _Computed(lambda cur, _hass: day_overrides_enabled(cur)), selector.BooleanSelector(), group="schedule"),
    *(
        _F("hot_water", key, _Suggested('', ''), selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT)), when=day_overrides_enabled, group="by_day")
        for key in CONF_DHW_WINDOWS_DAY
    ),
    _F("hot_water", CONF_DHW_MIN_TEMP, DEFAULT_DHW_MIN_TEMP, _number(35, 55, 1, '°C', slider=True), group="temperatures"),
    _F("hot_water", CONF_DHW_IDLE_MIN_TEMP, DEFAULT_DHW_IDLE_MIN_TEMP, _number(10, 55, 1, '°C', slider=True), group="temperatures"),
    _F("hot_water", CONF_DHW_SETPOINT, DEFAULT_DHW_SETPOINT, _number(40, 65, 1, '°C', slider=True), group="temperatures"),
    _F("hot_water", CONF_DHW_SETPOINT_ENTITY, _STORED, _entity_of(['number', 'input_number', 'climate', 'water_heater']), group="temperatures"),
    _F("hot_water", CONF_DHW_LEGIONELLA_ENABLED, DEFAULT_DHW_LEGIONELLA_ENABLED, selector.BooleanSelector(), group="legionella"),
    _F("hot_water", CONF_DHW_LEGIONELLA_TEMP, DEFAULT_DHW_LEGIONELLA_TEMP, _number(55, 70, 1, '°C', slider=True), group="legionella"),
    _F("hot_water", CONF_DHW_LEGIONELLA_INTERVAL_DAYS, DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS, _number(1, 30, 1, 'days', slider=True), group="legionella"),
    # -- hot_water_tank
    _F("hot_water_tank", CONF_DHW_TANK_VOLUME, DEFAULT_DHW_TANK_VOLUME, _number(50, 1500, 10, 'L'), group="tank"),
    _F("hot_water_tank", CONF_DHW_DAILY_CONSUMPTION, DEFAULT_DHW_DAILY_CONSUMPTION, _number(50, 1500, 10, 'L/day'), group="tank", suggest=True),
    _F("hot_water_tank", CONF_DHW_COOLING_RATE, DEFAULT_DHW_COOLING_RATE, _number(0.05, 3.0, 0.05, '°C/h'), group="tank", suggest=True),
    _F("hot_water_tank", CONF_DHW_INLET_TEMP, DEFAULT_DHW_INLET_TEMP, _number(2, 25, 0.5, '°C'), group="inlet", suggest=True),
    _F("hot_water_tank", CONF_DHW_INLET_SEASONAL_AMPLITUDE, DEFAULT_DHW_INLET_SEASONAL_AMPLITUDE, _number(0, 8, 0.5, '°C'), group="inlet", suggest=True),
    _F("hot_water_tank", CONF_DHW_INLET_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="inlet"),
    _F("hot_water_tank", CONF_GREYWATER_RECOVERY, DEFAULT_GREYWATER_RECOVERY, _number(0, 0.9, 0.05, None, slider=True), group="recovery", suggest=True),
    _F("hot_water_tank", CONF_DHW_QUANTILE_TARGETS_ENABLED, DEFAULT_DHW_QUANTILE_TARGETS_ENABLED, selector.BooleanSelector(), group="heavy_days"),
    _F("hot_water_tank", CONF_DHW_FREE_DISINFECTION_ENABLED, DEFAULT_DHW_FREE_DISINFECTION_ENABLED, selector.BooleanSelector(), group="disinfection"),
    _F("hot_water_tank", CONF_DHW_ELASTIC_LEGIONELLA_ENABLED, DEFAULT_DHW_ELASTIC_LEGIONELLA_ENABLED, selector.BooleanSelector(), group="disinfection"),
    _F("hot_water_tank", CONF_DHW_LEGIONELLA_MIN_INTERVAL_DAYS, DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS, _number(1, 14, 1, 'days', slider=True), group="disinfection"),
    _F("hot_water_tank", CONF_DHW_DISINFECTION_SWITCH_ENTITY, _STORED, _entity_of(['switch', 'input_boolean']), group="disinfection"),
    _F("hot_water_tank", CONF_DHW_DISINFECTION_MODE, DEFAULT_DHW_DISINFECTION_MODE, _select([FREQ_MODE_OBSERVE, FREQ_MODE_CONTROL], 'dhw_disinfection_mode'), group="disinfection"),
    _F("hot_water_tank", CONF_SHOWER_FLOW_LPM, DEFAULT_SHOWER_FLOW_LPM, _number(4, 20, 0.5, 'L/min'), group="tank", suggest=True),
    # -- hot_water_pumps
    _F("hot_water_pumps", CONF_VVC_PUMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_VVC_PUMP_ENTITY]))),
    _F("hot_water_pumps", CONF_VVC_LEAD_MINUTES, DEFAULT_VVC_LEAD_MINUTES, _number(0, 120, 5, 'min', slider=True), suggest=True),
    # -- building
    _F("building", CONF_MIXING_VALVE_MODE, mixing_valve.MODE_NONE, _select(list(mixing_valve.SELECTABLE_MODES), 'mixing_valve_mode'), group="valve"),
    _F("building", CONF_MIXING_VALVE_TARGET, DEFAULT_MIXING_VALVE_TARGET, _number(0, 30, 0.5, '°C'), group="valve"),
    _F("building", CONF_MIXING_VALVE_TARGET_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_MIXING_VALVE_TARGET_ENTITY]), 'temperature'), group="valve"),
    _F("building", CONF_MIXING_VALVE_WRITE_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_MIXING_VALVE_WRITE_ENTITY])), group="valve"),
    _F("building", CONF_MIXING_VALVE_WRITE_TARGET_KIND, DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND, _select(list(mixing_valve.WRITE_TARGET_KINDS), 'mixing_valve_write_target_kind'), group="valve"),
    _F("building", CONF_FLOW_CURVE_COP_ENABLED, DEFAULT_FLOW_CURVE_COP_ENABLED, selector.BooleanSelector(), group="valve", suggest=True),
    _F("building", CONF_VALVE_OUTLET_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_VALVE_OUTLET_TEMP_ENTITY])), when=_valve_without_wood, group="valve"),
    _F("building", CONF_BUFFER_TANK_VOLUME, DEFAULT_BUFFER_TANK_VOLUME, _number(10, 1500, 5, 'L'), group="buffer"),
    _F("building", CONF_BUFFER_MAX_TEMP, DEFAULT_BUFFER_MAX_TEMP, _number(40, 90, 1, '°C', slider=True), group="buffer"),
    _F("building", CONF_TANK_ROOM_TEMP, DEFAULT_TANK_ROOM_TEMP, _number(-10, 35, 0.5, '°C'), group="plant_room", suggest=True),
    _F("building", CONF_BUFFER_ROOM_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="plant_room"),
    _F("building", CONF_COMBI_STORE, _Computed(lambda cur, hass: _combi_store_shown(cur)), _select([COMBI_STORE_SEPARATE, *COMBI_STORE_MODES], "combi_store"), group="combi"),
    _F("building", CONF_DHW_COMBI_TANK_TYPE, DEFAULT_DHW_COMBI_TANK_TYPE, _select([*COMBI_TANK_PRESETS, COMBI_TANK_CUSTOM], 'dhw_combi_tank_type'), group="combi"),
    _F("building", CONF_COMBI_DHW_EFFECTIVENESS, DEFAULT_COMBI_DHW_EFFECTIVENESS, _number(0.1, 1.0, 0.01), group="combi", suggest=True),
    _F("building", CONF_COMBI_POTABLE_VOLUME_L, DEFAULT_COMBI_POTABLE_VOLUME_L, _number(0, 500, 1, 'L'), group="combi"),
    _F("building", CONF_DHW_COMBI_LEGIONELLA_FORCE, DEFAULT_DHW_COMBI_LEGIONELLA_FORCE, selector.BooleanSelector(), group="combi"),
    _F("building", CONF_WOOD_FURNACE_ENABLED, _Computed(lambda cur, hass: wood_furnace_on(cur)), bool, group="wood"),
    _F("building", CONF_VALVE_OUTLET_TEMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_VALVE_OUTLET_TEMP_ENTITY])), when=wood_furnace_on, group="wood"),
    _F("building", CONF_WOOD_TANK_TOP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_WOOD_TANK_TOP_ENTITY])), when=wood_furnace_on, group="wood"),
    _F("building", CONF_WOOD_TANK_BOTTOM_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_WOOD_TANK_BOTTOM_ENTITY])), when=wood_furnace_on, group="wood"),
    _F("building", CONF_WOOD_TANK_VOLUME, DEFAULT_WOOD_TANK_VOLUME, _number(50, 3000, 50, 'L', slider=True), when=wood_furnace_on, group="wood"),
    _F("building", CONF_DHW_WOOD_COIL_ENABLED, DEFAULT_DHW_WOOD_COIL_ENABLED, bool, when=wood_furnace_on, group="wood"),
    _F("building", CONF_EXTERNAL_HEAT_ENABLED, DEFAULT_EXTERNAL_HEAT_ENABLED, bool, when=wood_furnace_on, group="wood"),
    _F("building", CONF_EXTERNAL_HEAT_ENTITY, _STORED, _entity_of(['binary_sensor', 'switch', 'input_boolean', 'sensor']), when=wood_furnace_on, group="wood"),
    _F("building", CONF_EXTERNAL_HEAT_MIN_RISE, DEFAULT_EXTERNAL_HEAT_MIN_RISE, _number(0.5, 10, 0.1, '°C/h'), when=wood_furnace_on, group="wood", suggest=True),
    _F("building", CONF_EXTERNAL_HEAT_DECAY_MINUTES, DEFAULT_EXTERNAL_HEAT_DECAY_MINUTES, _number(15, 360, 15, 'min', slider=True), when=wood_furnace_on, group="wood", suggest=True),
    _F("building", CONF_WOOD_TYPE, DEFAULT_WOOD_TYPE, _select(list(WOOD_TYPES), 'wood_type'), when=wood_furnace_on, group="wood"),
    _F("building", CONF_WOOD_PACKING, DEFAULT_WOOD_PACKING, _select(list(WOOD_PACKINGS), 'wood_packing'), when=wood_furnace_on, group="wood"),
    _F("building", CONF_WOOD_PRICE_SEK_M3, _OPTIONAL_NUMBER, _money(10000, 10, "/m³"), when=wood_furnace_on, group="wood"),
    _F("building", CONF_WOOD_FURNACE_EFFICIENCY, DEFAULT_WOOD_FURNACE_EFFICIENCY, _number(10, 95, 1, '%', slider=True), when=wood_furnace_on, group="wood", suggest=True),
    _F("building", CONF_WOOD_LIGHTING_LEAD_MINUTES, DEFAULT_WOOD_LIGHTING_LEAD_MINUTES, _number(0, 240, 15, 'min', slider=True), when=wood_furnace_on, group="wood", suggest=True),
    _F("building", CONF_HYBRID_SOURCE_ENABLED, False, bool, group="hybrid"),
    _F("building", CONF_HYBRID_SOURCE_COST, _OPTIONAL_NUMBER, _money(10, 0.01, "/kWh"), when=hy.configured, group="hybrid"),
    _F("building", CONF_HYBRID_SOURCE_COST_ENTITY, _STORED, _entity_of(['sensor', 'input_number']), when=hy.configured, group="hybrid"),
    _F("building", CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, _STORED, _entity_of(['binary_sensor', 'switch', 'input_boolean']), when=hy.configured, group="hybrid"),
    _F("building", CONF_HYBRID_SOURCE_CAPACITY_KW, 0.0, _number(0, 100, 0.5, 'kW'), when=hy.configured, group="hybrid"),
    _F("building", CONF_HYBRID_SOURCE_HOLD_TEMP, 0.0, _number(0, 90, 1, '°C'), when=hy.configured, group="hybrid"),
    _F("building", CONF_HYBRID_SOURCE_DESIGN_SPREAD, DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K, _number(2, 30, 0.5, 'K'), when=hy.configured, group="hybrid"),
    _F("building", CONF_HYBRID_SOURCE_OWNS_DHW, False, bool, when=hy.configured, group="hybrid"),
    *_room_source_fields(),
    _F("building", CONF_SPACE_PUMP_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_SPACE_PUMP_ENTITY])), group="circulation"),
    _F("building", CONF_UPPER_FAN_ENTITY, _STORED, _flag_entity(), when=emitters.lists_upper_fan, group="circulation"),
    _F("building", CONF_LOWER_FAN_ENTITY, _STORED, _flag_entity(), when=emitters.lists_lower_fan, group="circulation"),
    # -- thermal_model
    _F("thermal_model", CONF_HOUSE_THERMAL_MASS, _SUGGESTED, _number(*RANGE_HOUSE_THERMAL_MASS, 0.5, 'kWh/°C'), when=_single_zone, suggest=True),
    _F("thermal_model", CONF_HOUSE_HEAT_LOSS_COEFFICIENT, _SUGGESTED, _number(*RANGE_HOUSE_HEAT_LOSS, 0.01, 'kW/°C'), when=_single_zone, suggest=True),
    _F("thermal_model", CONF_SLAB_THERMAL_MASS, _SUGGESTED, _number(*RANGE_SLAB_THERMAL_MASS, 0.5, 'kWh/°C'), suggest=True),
    _F("thermal_model", CONF_SLAB_HEAT_TRANSFER, _SUGGESTED, _number(*RANGE_SLAB_HEAT_TRANSFER, 0.1, 'kW/°C'), suggest=True),
    _F("thermal_model", CONF_HEAT_PUMP_COP_NOMINAL, _SUGGESTED, _number(1.5, 6.0, 0.1)),
    _F("thermal_model", CONF_HEAT_PUMP_MAX_POWER, _SUGGESTED, _number(1, 20, 0.5, 'kW')),
    _F("thermal_model", CONF_HEAT_PUMP_MIN_POWER, _SUGGESTED, _number(0, 10, 0.5, 'kW')),
    _F("thermal_model", CONF_HEAT_PUMP_MAX_OUTLET_TEMP, _SUGGESTED, _number(40, 85, 1, '°C')),
    _F("thermal_model", CONF_COMPRESSOR_MODULATION, _Suggested(COMPRESSOR_MODULATION_AUTO), _select(list(COMPRESSOR_MODULATIONS), 'compressor_modulation')),
    _F("thermal_model", CONF_HEAT_PUMP_COP_PARTLOAD_DERATE, _SUGGESTED, _number(0, MAX_HEAT_PUMP_COP_PARTLOAD_DERATE, 0.01)),
    _F("thermal_model", CONF_COP_MAP, _Suggested(DEFAULT_COP_MAP, ""), _multiline_text()),
    _F("thermal_model", CONF_COP_MAP_INCLUDES_DEFROST, _Suggested(DEFAULT_COP_MAP_INCLUDES_DEFROST), selector.BooleanSelector()),
    _F("thermal_model", CONF_COP_LEARNING_ENABLED, _Suggested(DEFAULT_COP_LEARNING_ENABLED), selector.BooleanSelector()),
    # -- thermal_model_zones
    _F("thermal_model_zones", CONF_TWO_ZONE_MODE, _Suggested(TWO_ZONE_MODE_AUTO), _select(list(TWO_ZONE_MODES), 'two_zone_mode'), group="mode"),
    _F("thermal_model_zones", CONF_UPPER_FLOOR_THERMAL_MASS, _SUGGESTED, _number(*RANGE_ZONE_THERMAL_MASS, 0.5, 'kWh/°C'), group="zones", suggest=True),
    _F("thermal_model_zones", CONF_LOWER_FLOOR_THERMAL_MASS, _SUGGESTED, _number(*RANGE_ZONE_THERMAL_MASS, 0.5, 'kWh/°C'), group="zones", suggest=True),
    _F("thermal_model_zones", CONF_UPPER_FLOOR_HEAT_LOSS, _SUGGESTED, _number(*RANGE_ZONE_HEAT_LOSS, 0.01, 'kW/°C'), group="zones", suggest=True),
    _F("thermal_model_zones", CONF_LOWER_FLOOR_HEAT_LOSS, _SUGGESTED, _number(*RANGE_ZONE_HEAT_LOSS, 0.01, 'kW/°C'), group="zones", suggest=True),
    _F("thermal_model_zones", CONF_INTER_ZONE_TRANSFER, _SUGGESTED, _number(POSITIVE_PARAM_FLOOR, 3.0, 0.1, 'kW/°C'), group="zones", suggest=True),
    _F("thermal_model_zones", CONF_RADIATOR_POWER_FRACTION, _SUGGESTED, _number(0.0, 1.0, 0.05, slider=True), group="split", suggest=True),
    _F("thermal_model_zones", CONF_UPPER_FLOOR_AREA_RATIO, _SUGGESTED, _number(0.1, 0.9, 0.05, slider=True), group="split", suggest=True),
    _F("thermal_model_zones", CONF_SOLAR_ORIENTATION_FACTOR, _SUGGESTED, _number(0.0, 1.0, 0.05, slider=True), group="split", suggest=True),
    # -- tuning
    _F("tuning", CONF_PRICE_WEIGHT, DEFAULT_PRICE_WEIGHT, _number(0.1, 10, 0.1), required=True, group="weights", suggest=True),
    _F("tuning", CONF_COMFORT_WEIGHT, DEFAULT_COMFORT_WEIGHT, _number(0.1, 20, 0.1), required=True, group="weights", suggest=True),
    _F("tuning", CONF_OPTIMIZATION_INTERVAL, DEFAULT_OPTIMIZATION_INTERVAL, _number(10, 120, 5, 'min', slider=True), required=True, group="weights", suggest=True),
    _F("tuning", CONF_CYCLING_COST, DEFAULT_CYCLING_COST, _money(10, 0.05), group="wear"),
    _F("tuning", CONF_PRICE_RISK_LAMBDA, DEFAULT_PRICE_RISK_LAMBDA, _number(0.0, 2.0, 0.05), group="risk", suggest=True),
    _F("tuning", CONF_CONFIDENCE_MARGINS_ENABLED, DEFAULT_CONFIDENCE_MARGINS_ENABLED, bool, group="risk", suggest=True),
    _F("tuning", CONF_COMPRESSOR_REPLACEMENT_COST, DEFAULT_COMPRESSOR_REPLACEMENT_COST, _money(100000, 100), group="wear"),
    _F("tuning", CONF_COMPRESSOR_RATED_STARTS, DEFAULT_COMPRESSOR_RATED_STARTS, _number(1000, 1000000, 1000), group="wear"),
    _F("tuning", CONF_WEAR_AUTOTUNE_ENABLED, DEFAULT_WEAR_AUTOTUNE_ENABLED, bool, group="wear", suggest=True),
    _F("tuning", CONF_PRICE_TILES_ENABLED, DEFAULT_PRICE_TILES_ENABLED, bool, group="risk", suggest=True),
    # -- heat_curve
    # R5-D12-01: the topic fields suggest EMPTY, never the shipped default
    # topics -- with no topic stored the coordinator runs no MQTT surface at
    # all, so the form's suggestion and the key's absence must agree, and an
    # untouched heat_curve save stays the no-op #100 promised. A user with
    # an ECL110 types their topics; ``EntryConfig`` defaults all three empty,
    # and ``heat_curve`` publishes nothing while both command topics are empty.
    _F("heat_curve", CONF_ECL110_DISPLACE_SET_TOPIC, _Suggested("", ""), str),
    _F("heat_curve", CONF_ECL110_COMMAND_TOPIC, _Suggested("", ""), str),
    _F("heat_curve", CONF_ECL110_STATE_TOPIC, _Suggested("", ""), str),
    _F("heat_curve", CONF_ECL110_QOS, DEFAULT_ECL110_QOS, _number(0, 2, 1, slider=True)),
    _F("heat_curve", CONF_ECL110_RETAIN, DEFAULT_ECL110_RETAIN, bool),
    _F("heat_curve", CONF_ECL110_DISPLACE_MIN, DEFAULT_ECL110_DISPLACE_MIN, _number(-30, 0, 0.5, '°C')),
    _F("heat_curve", CONF_ECL110_DISPLACE_MAX, DEFAULT_ECL110_DISPLACE_MAX, _number(0, 30, 0.5, '°C')),
    _F("heat_curve", CONF_ECL110_PID_TIME_CONSTANT, DEFAULT_ECL110_PID_TIME_CONSTANT, _number(0.25, 6.0, 0.25, 'h')),
    # R10-GENERIC-HEAT-CURVE: the same displace through a number entity. Not
    # climate: its target is absolute, and a whole-curve offset is a difference.
    _F("heat_curve", CONF_HEAT_CURVE_DISPLACE_ENTITY, _STORED, _entity_of(['number', 'input_number'])),
    _F("heat_curve", CONF_HEAT_CURVE_TARGET_KIND, DEFAULT_HEAT_CURVE_TARGET_KIND, _select(list(HEAT_CURVE_TARGET_KINDS), 'heat_curve_target_kind')),
    _F("heat_curve", CONF_HEAT_CURVE_OFFSET_BAND_K, DEFAULT_HEAT_CURVE_OFFSET_BAND_K, _number(*HEAT_CURVE_OFFSET_BAND_RANGE_K, 0.5, 'K')),
    _F("heat_curve", CONF_HEAT_CURVE_PERSISTENT_BAND_K, DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K, _number(*HEAT_CURVE_PERSISTENT_BAND_RANGE_K, 0.5, 'K'), when=_heat_curve_persistent),
    _F("heat_curve", CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY, DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY, _number(*HEAT_CURVE_PERSISTENT_WRITES_PER_DAY_RANGE, 1, slider=True), when=_heat_curve_persistent),
    _F("heat_curve", CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, _number(*HEAT_CURVE_PERSISTENT_MIN_DWELL_RANGE_MINUTES, 15, 'min', slider=True), when=_heat_curve_persistent),
    # -- building_preset
    _F("building_preset", "", _DYNAMIC, _questionnaire_fields, group="questionnaire"),
    _F("building_preset", "", _DYNAMIC, _emitter_fields, group="emitters"),
    _F("building_preset", CONF_BUILDING_PRESET_ENABLED, DEFAULT_BUILDING_PRESET_ENABLED, bool, group="derivation"),
    _F("building_preset", CONF_WINDOW_AREA, DEFAULT_WINDOW_AREA, _number(POSITIVE_PARAM_FLOOR, 50, 0.5, 'm²'), group="climate", suggest=True),
    _F("building_preset", CONF_SOLAR_HEAT_GAIN_COEFF, DEFAULT_SOLAR_HEAT_GAIN_COEFF, _number(0.1, 1.0, 0.05, slider=True), group="climate", suggest=True),
    _F("building_preset", CONF_WIND_SENSITIVITY, DEFAULT_WIND_SENSITIVITY, _number(0.0, 0.5, 0.01), group="climate", suggest=True),
    _F("building_preset", CONF_RAIN_HEAT_LOSS_MULTIPLIER, DEFAULT_RAIN_HEAT_LOSS_MULTIPLIER, _number(1.0, 1.5, 0.01), group="climate", suggest=True),
    # -- grid
    _F("grid", CONF_PEAK_TARIFF_ENABLED, DEFAULT_PEAK_TARIFF_ENABLED, bool),
    _F("grid", CONF_PEAK_TARIFF_PRICE, DEFAULT_PEAK_TARIFF_PRICE, _money(500, 1, "/kW")),
    _F("grid", CONF_PEAK_TARIFF_COUNT, DEFAULT_PEAK_TARIFF_COUNT, _number(1, 10, 1, slider=True)),
    _F("grid", CONF_PEAK_TARIFF_WINDOW, _Computed(lambda cur, hass: grid_fee.peak_window_shown(cur)), _select(list(grid_fee.PEAK_WINDOW_OPTIONS), 'peak_window')),
    _F("grid", CONF_PEAK_TARIFF_MONTHS, _Suggested(DEFAULT_PEAK_TARIFF_MONTHS, ""), selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT))),
    _F("grid", CONF_PEAK_TARIFF_HOURS, _Suggested(DEFAULT_PEAK_TARIFF_HOURS, ""), selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT))),
    _F("grid", CONF_PEAK_TARIFF_WEEKDAYS_ONLY, DEFAULT_PEAK_TARIFF_WEEKDAYS_ONLY, bool),
    _F("grid", CONF_PEAK_TARIFF_OFFPEAK_FACTOR, DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR, _number(0.0, 1.0, 0.05, slider=True)),
    _F("grid", CONF_PEAK_TARIFF_DISTINCT_DAYS, DEFAULT_PEAK_TARIFF_DISTINCT_DAYS, bool),
    # -- grid_connection
    _F("grid_connection", CONF_MAIN_FUSE_A, DEFAULT_MAIN_FUSE_A, _number(0, 125, 1, 'A')),
    _F("grid_connection", CONF_MAIN_FUSE_PHASES, DEFAULT_MAIN_FUSE_PHASES, _number(1, 3, 1, slider=True)),
    _F("grid_connection", CONF_FUSE_GUARD_ENABLED, DEFAULT_FUSE_GUARD_ENABLED, bool),
    _F("grid_connection", CONF_PEAK_GUARD_ENABLED, DEFAULT_PEAK_GUARD_ENABLED, bool, when=power_guard.has_lever),
    _F("grid_connection", CONF_PEAK_GUARD_MARGIN_KW, DEFAULT_PEAK_GUARD_MARGIN_KW, _number(0.0, 3.0, 0.1, 'kW', slider=True), when=power_guard.has_lever),
    _F("grid_connection", CONF_SILENT_MODE_WINDOWS, _Suggested(DEFAULT_SILENT_MODE_WINDOWS, ""), selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT))),
    _F("grid_connection", CONF_SILENT_MODE_FRACTION, DEFAULT_SILENT_MODE_FRACTION, _number(CAPACITY_FLOOR_FRACTION, 1.0, 0.05, slider=True)),
    # -- grid_fees
    _F("grid_fees", CONF_DSO_PRODUCT, DEFAULT_DSO_PRODUCT, _select(grid_fee.catalog_choices(), 'dso_product')),
    _F("grid_fees", CONF_GRID_FEE_MODE, DEFAULT_GRID_FEE_MODE, _select(list(grid_fee.MODES), 'grid_fee_mode')),
    _F("grid_fees", CONF_GRID_FEE_FIXED, DEFAULT_GRID_FEE_FIXED, _money(5, 0.01, "/kWh")),
    _F("grid_fees", CONF_GRID_FEE_RULES, _Suggested(DEFAULT_GRID_FEE_RULES, ""), _multiline_text()),
    _F("grid_fees", CONF_GRID_FEE_ENTITY, _STORED, _entity_of('sensor')),
    _F("grid_fees", CONF_CONTRACT_FIXED_PRICE, DEFAULT_CONTRACT_FIXED_PRICE, _money(10, 0.01, "/kWh")),
    # -- scenario_savings
    _F("scenario_savings", CONF_SCENARIO_SAVINGS_ENABLED, DEFAULT_SCENARIO_SAVINGS_ENABLED, bool),
    _F("scenario_savings", CONF_SCENARIO_SOURCE, DEFAULT_SCENARIO_SOURCE, _select(list(SCENARIO_SOURCES), "scenario_source")),
    _F("scenario_savings", CONF_SCENARIO_TEMPLATE, DEFAULT_SCENARIO_TEMPLATE, _select(list(SCENARIO_TEMPLATES), "scenario_template")),
    _F("scenario_savings", CONF_SCENARIO_FLAT_PRICE, DEFAULT_SCENARIO_FLAT_PRICE, _money(10, 0.01, "/kWh")),
    _F("scenario_savings", CONF_SCENARIO_SCALE, DEFAULT_SCENARIO_SCALE, _number(0, 10, 0.05)),
    _F("scenario_savings", CONF_SCENARIO_OFFSET, DEFAULT_SCENARIO_OFFSET, _money(10, 0.01, "/kWh", signed=True)),
    _F("scenario_savings", CONF_SCENARIO_ENTITY, _STORED, _EntityByHass(lambda hass, cur: scenario_offer.entity_selector(hass, cur))),
    _F("scenario_savings", CONF_SCENARIO_CURRENCY_FACTOR, DEFAULT_SCENARIO_CURRENCY_FACTOR, _number(0.001, 1000, 0.01)),
    # -- solar_pv
    _F("solar_pv", CONF_PV_ENABLED, DEFAULT_PV_ENABLED, bool),
    _F("solar_pv", CONF_PV_PEAK_KW, DEFAULT_PV_PEAK_KW, _number(0, 100, 0.1, 'kWp')),
    _F("solar_pv", CONF_PV_EFFICIENCY, DEFAULT_PV_EFFICIENCY, _number(0.3, 1.0, 0.01, slider=True), suggest=True),
    _F("solar_pv", CONF_PV_EXPORT_PRICE, DEFAULT_PV_EXPORT_PRICE, _money(10, 0.01, "/kWh")),
    _F("solar_pv", CONF_PV_EXPORT_PRICE_ENTITY, _STORED, _entity_of('sensor')),
    _F("solar_pv", CONF_PV_PRODUCTION_ENTITY, _STORED, _entity_of(list(setup_slots.ASSIGNABLE_KEYS[CONF_PV_PRODUCTION_ENTITY]), 'power')),
    _F("solar_pv", CONF_PV_FORECAST_ENTITIES, _STORED, _entity_of('sensor', multiple=True)),
    # -- away
    _F("away", CONF_AWAY_PRESENCE_ENTITY, _STORED, _entity_of(['person', 'device_tracker', 'calendar', 'binary_sensor'])),
    _F("away", CONF_HOLIDAY_CALENDAR_ENTITY, _STORED, _entity_of('calendar')),
    _F("away", CONF_AWAY_TEMPERATURE, DEFAULT_AWAY_TEMPERATURE, _number(5, 21, 0.5, '°C', slider=True)),
    _F("away", CONF_AWAY_DHW_MIN_TEMP, DEFAULT_AWAY_DHW_MIN_TEMP, _number(10, 55, 1, '°C', slider=True)),
    # -- learning
    _F("learning", CONF_STALENESS_ENABLED, DEFAULT_STALENESS_ENABLED, bool),
    _F("learning", CONF_STALENESS_SCALE, DEFAULT_STALENESS_SCALE, _number(STALENESS_SCALE_MIN, STALENESS_SCALE_MAX, 0.5, slider=True)),
    _F("learning", CONF_COMFORT_LEARNING_ENABLED, DEFAULT_COMFORT_LEARNING_ENABLED, bool, suggest=True),
    _F("learning", CONF_SYSID_ENABLED, DEFAULT_SYSID_ENABLED, bool, suggest=True),
    _F("learning", CONF_PRICE_PRIOR_ENABLED, DEFAULT_PRICE_PRIOR_ENABLED, bool, suggest=True),
    _F("learning", CONF_DEBUG_COLLECT, DEFAULT_DEBUG_COLLECT, bool),
    # -- learning_features
    _F("learning_features", CONF_OUTAGE_RECOVERY_ENABLED, DEFAULT_OUTAGE_RECOVERY_ENABLED, bool, group="weather", suggest=True),
    _F("learning_features", CONF_OPEN_WINDOW_RELAX_ENABLED, DEFAULT_OPEN_WINDOW_RELAX_ENABLED, bool, group="weather", suggest=True),
    _F("learning_features", CONF_IMMERSION_FEEDBACK_ENABLED, DEFAULT_IMMERSION_FEEDBACK_ENABLED, bool, group="plant", suggest=True),
    _F("learning_features", CONF_PRECIP_TYPE_ENABLED, DEFAULT_PRECIP_TYPE_ENABLED, bool, group="weather", suggest=True),
    _F("learning_features", CONF_SNOW_ROOF_FACTOR_ENABLED, DEFAULT_SNOW_ROOF_FACTOR_ENABLED, bool, group="weather", suggest=True),
    _F("learning_features", CONF_CAPACITY_CURVE_ENABLED, DEFAULT_CAPACITY_CURVE_ENABLED, bool, group="model", suggest=True),
    _F("learning_features", CONF_SOLAR_APERTURE_LEARNING_ENABLED, DEFAULT_SOLAR_APERTURE_LEARNING_ENABLED, bool, group="model", suggest=True),
    _F("learning_features", CONF_INTERNAL_GAINS_LEARNING_ENABLED, DEFAULT_INTERNAL_GAINS_LEARNING_ENABLED, bool, group="model", suggest=True),
    _F("learning_features", CONF_CURVE_LEARNING_ENABLED, DEFAULT_CURVE_LEARNING_ENABLED, bool, when=heat_curve.commanded, group="model", suggest=True),
    # -- modbus_prefill: only the prefix is a row; the preview it opens is
    # built from the rows of the keys it suggests (``_prefill_schema``).
    _F("modbus_prefill", CONF_MODBUS_PREFILL_PREFIX, DEFAULT_MODBUS_PREFILL_PREFIX, selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT))),
    # #1067 W1067-POST1: the offer switch, on the pre-fill's own page because
    # that is where the pre-fill is met -- "offer this at setup" belongs beside
    # the page it offers. Off by default, and stored rather than transient:
    # the initial flow reads it from the entries' options, so it survives a
    # restart and applies install-wide.
    _F("modbus_prefill", CONF_PREFILL_OFFER, DEFAULT_PREFILL_OFFER, selector.BooleanSelector()),
)
assistant.assert_registry_marks(
    _OPTION_FIELDS,
    two_zone_fields=TWO_ZONE_FIELDS,
    page_gates=assistant_flow.page_gates(),
    by_hass_type=_ByHass,
    computed_type=_Computed,
    zone_gate_fn=two_zone_from_config,
)
_FLOW_OPTIONAL_ENTITY_KEYS: Final = tuple(dict.fromkeys(row.key for row in _OPTION_FIELDS if row.default is _STORED))


def option_range(key: str) -> tuple[float, float]:
    """The ``(min, max)`` the options flow's number field for ``key`` offers.

    The options table owns a setting's editable range; a service pricing the
    same setting reads it here rather than carrying a copy that can drift.
    """
    for row in _OPTION_FIELDS:
        if row.key == key and isinstance(row.widget, selector.NumberSelector):
            return row.widget.config["min"], row.widget.config["max"]
    raise KeyError(key)


def _field_marker(row: _F, current: dict[str, Any], hass: HomeAssistant) -> Any:
    """The voluptuous marker one registry row renders for this configuration."""
    default = row.default
    if default is _STORED:
        return _suggested_optional({}, row.key, current.get(row.key) or (
            topology.suggest_house_power_entity(None, _house_power_candidates(hass))
            if row.key == CONF_HOUSE_POWER_ENTITY else house_probe_suggestions(current).get(row.key)) or None)
    if isinstance(default, _Suggested):
        return _suggested_optional(current, row.key, default.fallback)
    value = (
        default.of(current, hass)
        if isinstance(default, _Computed)
        # ``None`` is a cleared answer (``quick_setup.changed_answers``), which no
        # number field accepts back.
        else default if (stored := current.get(row.key)) is None else stored
    )
    marker = vol.Required if row.required else vol.Optional
    return marker(row.key) if value is None else marker(row.key, default=value)


def _page_rows(step: str, current: dict[str, Any]) -> list[_F]:
    """The registry rows one page renders for this configuration.

    ``when`` is what makes a revealed block part of the table rather than an
    exception to it: the wood-furnace fields are rows like any other, and the
    predicate decides both what renders and what the save may clear.
    """
    return [
        row
        for row in _OPTION_FIELDS
        if row.step == step and (row.when is None or row.when(current)) and not zone_flow.superseded(row.key, current)
    ]


def _section_inner(value: Any) -> vol.Schema | None:
    """The inner ``vol.Schema`` of a ``section()``, or ``None`` for a leaf.

    Keyed on the nesting itself rather than on ``isinstance(value, section)``,
    matching ``tests.golden._nested_schema``: what hides a field from a
    one-level walk is an inner schema, whatever the class holding it is called.
    """
    inner = getattr(value, "schema", None)
    return inner if isinstance(inner, vol.Schema) else None


#: A page's refusal: the flow, the submit (flattened, cleared rows nulled) and
#: the stored config in, the per-field errors out (empty to save).
_PageCheck = Callable[[Any, dict[str, Any], dict[str, Any]], Awaitable[dict[str, str]]]
#: What a page saves, from the accepted submit, the submit merged over the
#: stored config (before any cleared row is nulled) and the stored config.
_PageFinish = Callable[[dict[str, Any], dict[str, Any], dict[str, Any]], dict[str, Any]]
#: One page's save, judged and shaped but never written: ``(flow, step, flat
#: submit, stored config) -> (errors, what to save)``. On a refusal the second
#: item is what the re-rendered form shows.
_Prepare = Callable[[Any, str, dict[str, Any], dict[str, Any]], Awaitable[tuple[dict[str, str], dict[str, Any]]]]


def _warn_legionella_ceiling(submit: dict[str, Any], merged: dict[str, Any], _stored: Any) -> dict[str, Any]:
    """Warned, never blocked -- see the setup flow's DHW step."""
    warning = _dhw_legionella_warning(submit, merged)
    if warning is not None:
        _LOGGER.warning(
            "Hot water: the anti-legionella cycle at %s °C is "
            "above the %s °C charge limit, so the tank is taken "
            "above that limit every %s days",
            warning["legionella_temp"],
            warning["setpoint"],
            warning["interval_days"],
        )
    return submit


def _peak_window_as_int(submit: dict[str, Any], _merged: dict[str, Any], _stored: Any) -> dict[str, Any]:
    cleaned = dict(submit)
    window = cleaned.get(CONF_PEAK_TARIFF_WINDOW)
    if window is not None:
        try:
            cleaned[CONF_PEAK_TARIFF_WINDOW] = int(window)
        except (TypeError, ValueError):
            cleaned[CONF_PEAK_TARIFF_WINDOW] = DEFAULT_PEAK_TARIFF_WINDOW
    return cleaned


def _apply_dso_catalog(cleaned: dict[str, Any], _merged: dict[str, Any], stored: Any) -> dict[str, Any]:
    if cleaned.get(CONF_DSO_PRODUCT) == stored.get(CONF_DSO_PRODUCT, DEFAULT_DSO_PRODUCT):
        return cleaned
    applied = grid_fee.apply_catalog(cleaned.get(CONF_DSO_PRODUCT))
    if applied:
        cleaned.update(applied)
    return cleaned


def _fee_placeholders(hass: HomeAssistant, current: Mapping[str, Any]) -> dict[str, str]:
    currency = figure_currency(hass, price_feed(current), current.get(ADOPTED_KEY))
    return {"currency": currency, "fee_bound": f"{grid_fee.fee_bound(currency):g}"}


def _flatten_section_input(user_input: dict[str, Any]) -> dict[str, Any]:
    """Lift ``section()`` payloads to option keys.

    The form nests; stored options do not. A payload that is already flat
    (tests, and any page with no groups) is unchanged. Dict-valued option
    keys such as ``solar_location`` are not section names -- only registry
    ``group`` values are lifted. Setup's ``_USER_SENSORS_GROUPS`` names are
    included so a fresh ``user_sensors`` submit flattens the same way.
    """
    groups = {row.group for row in _OPTION_FIELDS if row.group}
    groups.update(group for group, _keys in _USER_SENSORS_GROUPS)
    flat: dict[str, Any] = {}
    for key, value in user_input.items():
        if key in groups and isinstance(value, dict):
            flat.update(value)
        else:
            flat[key] = value
    return flat


def _page_schema(
    step: str, current: dict[str, Any], hass: HomeAssistant, *, include_after_save: bool = True
) -> vol.Schema:
    """One option page's schema, queried from the registry.

    Rows that share a ``group`` become one ``section()``, even when they
    are not adjacent in the table -- a second write to the same section
    key would otherwise drop the fields already collected. A page whose
    rows carry no group stays flat. ``after_save`` is appended outside
    every section so it is never nested. Sections emit in first-seen
    group order; fields inside a section keep table order.
    """
    buckets: dict[str | None, dict[Any, Any]] = {}
    for row in _page_rows(step, current):
        bucket = buckets.setdefault(row.group, {})
        if row.default is _DYNAMIC:
            bucket.update(row.widget(current))
            continue
        widget = row.widget.of(hass, current) if isinstance(row.widget, (_ByHass, _EntityByHass)) else row.widget
        bucket[_field_marker(row, current, hass)] = widget
    fields: dict[Any, Any] = {}
    emitted_group = False
    for group, bucket in buckets.items():
        if group is None:
            fields.update(bucket)
            continue
        fields[group] = section(
            vol.Schema(bucket),
            {"collapsed": emitted_group},
        )
        emitted_group = True
    return _options_schema(fields) if include_after_save else vol.Schema(fields)


def _prefill_row(key: str) -> _F:
    """The first registry row presenting ``key``; its widget renders the suggestion."""
    return next(row for row in (*_OPTION_FIELDS, *_SETUP_FIELDS) if row.key == key)


def _wizard_fields(
    marker: Callable[..., Any], defaults: Mapping[str, Any], held: Mapping[str, Any]
) -> dict[Any, Any]:
    """Setup-wizard fields, each rendered by its options-registry widget.

    A setting's selector -- bounds, step, unit, slider -- is declared once, on
    its ``_OPTION_FIELDS`` row. The wizard asks the same question earlier and
    with its own default and marker, so it takes the widget from that row
    rather than spelling a second one: the two flows cannot then offer a
    different range for one setting, which is the disagreement
    ``_StoredValuesAlwaysFit`` would otherwise be left to paper over. The
    fields come out in registry order, so related ones sit together (#4422).

    ``held`` is what the wizard already knows, a refused submit included: a
    field presents it, and its ``defaults`` entry only where nothing is held,
    so a page submitted untouched keeps every earlier answer (#4447).
    """
    return {
        marker(key, default=defaults[key] if held.get(key) is None else held[key]): _prefill_row(key).widget
        for key in dict.fromkeys(row.key for row in (*_SETUP_FIELDS, *_OPTION_FIELDS) if row.key in defaults)
    }


#: The heat pump's nameplate, asked on both wizard paths (``building_extras``
#: after the questionnaire, ``thermal`` on the expert path).
_NAMEPLATE_DEFAULTS: Final = {
    CONF_HEAT_PUMP_COP_NOMINAL: DEFAULT_HEAT_PUMP_COP_NOMINAL,
    CONF_HEAT_PUMP_MAX_POWER: DEFAULT_HEAT_PUMP_MAX_POWER,
    CONF_HEAT_PUMP_MIN_POWER: DEFAULT_HEAT_PUMP_MIN_POWER,
}


def _prefill_fits(key: str, value: Any) -> bool:
    """A suggestion its own field would accept: a number inside its range.

    A register can hold what a field refuses -- the pump's economic hot water
    setpoint reaches 63 degrees, the hot water minimum stops at 55 -- and a
    suggestion outside the range would reach the form as a widened field with
    an error on it, for a value nobody typed.
    """
    widget = _prefill_row(key).widget
    if not isinstance(widget, selector.NumberSelector):
        return True
    return bool(widget.config["min"] <= value <= widget.config["max"])


#: A suggested key's companion field, shown beside it on a pre-fill page: a
#: night-mode schedule caps the pump only through its power fraction, and a
#: schedule kept at the fraction's 1.0 default plans exactly as none (D17-s2-04).
_PREFILL_PAIRED: Final = {CONF_SILENT_MODE_WINDOWS: CONF_SILENT_MODE_FRACTION}


def _prefill_fields(
    keys: Iterable[str], values: Mapping[str, Any], current: Mapping[str, Any]
) -> dict[Any, Any]:
    """The pre-fill preview's fields: one flat, suggested field per key.

    Flat, because a suggested value does not reach a field inside a
    ``section()``; suggested rather than defaulted, so a field the user
    clears is absent from the submit and nothing is written for it. A
    ``_PREFILL_PAIRED`` companion follows its key, suggested from ``values``
    or else the value in force.
    """
    keys = tuple(keys)
    shown = dict.fromkeys(
        name for key in keys for name in (key, _PREFILL_PAIRED.get(key)) if name is not None
    )
    in_force = {**_ABSENT_FALLBACKS, **current, **values}
    return {
        (
            vol.Optional(key, description={"suggested_value": in_force[key]})
            if key in values or (key not in keys and key in in_force)
            else vol.Optional(key)
        ): _prefill_row(key).widget
        for key in shown
    }


def _prefill_schema(
    keys: Iterable[str], values: Mapping[str, Any], current: Mapping[str, Any]
) -> vol.Schema:
    """The options flow's pre-fill preview, with its after-save choice; the
    setup wizard's page posts none, its navigation being always ``finish_setup``."""
    return _options_schema(_prefill_fields(keys, values, current))


def _prefill_page(
    flow: _StoredValuesAlwaysFit,
    step_id: str,
    schema: vol.Schema,
    notes: dict[str, str],
    errors: dict[str, str],
) -> ConfigFlowResult:
    """A pre-fill page -- the setup wizard's and the options flow's -- with every
    placeholder its description and fields read.

    ``device_prefill.disclaimer()`` with no resolution is the empty form, so
    the pick and a refusal carry the keys the device route overrides; the
    window placeholders are the night-mode and hot-water fields' own. A
    refusal passes the preview's ``notes``, so it renders what the preview did.
    """
    return flow.async_show_form(
        step_id=step_id,
        errors=errors,
        description_placeholders={
            **_WINDOW_PLACEHOLDERS, **device_prefill.disclaimer(), **notes,
        },
        data_schema=schema,
    )


#: The pre-fill page's device pick. Transient: it names where to read the
#: suggestions from for this one visit and is never stored, so it carries no
#: ``_F`` row, no default and nothing in ``_ABSENT_FALLBACKS`` -- reopening
#: the page asks again. The selector is deliberately not filtered by
#: integration: W1067-G7b-3's fallback serves a device no source table knows.
_PREFILL_DEVICE: Final = "prefill_device"


def _prefill_device_schema() -> dict[Any, Any]:
    """The pre-fill's own field: which device's entities to read.

    The pick is the options page's first form beside the Modbus prefix row
    (that page's other fields are registry rows), and it is the whole of the
    offer page W1067-POST1 shows during setup -- the prefix route stays on the
    options page, because a package's entities are already in the states
    rather than behind a device the user has just added.
    """
    return {
        vol.Optional(_PREFILL_DEVICE): selector.DeviceSelector(
            selector.DeviceSelectorConfig()
        )
    }


def _device_record(entry: er.RegistryEntry) -> device_prefill.EntityRecord:
    """One entity-registry entry as the plain record the resolvers read."""
    return device_prefill.EntityRecord(
        platform=entry.platform or "",
        unique_id=entry.unique_id,
        entity_id=entry.entity_id,
        original_name=entry.original_name,
        translation_key=entry.translation_key,
        device_class=entry.device_class or entry.original_device_class,
        unit=entry.unit_of_measurement,
        state_class=None,
    )


def _device_records(hass: HomeAssistant, device_id: str) -> list[device_prefill.EntityRecord]:
    """One device's entity-registry entries, as plain records.

    The registry read lives here rather than in ``device_prefill``, which
    stays free of Home Assistant imports like ``modbus_prefill``.
    """
    registry = er.async_get(hass)
    return [
        _device_record(entry)
        for entry in er.async_entries_for_device(registry, device_id)
    ]


def _device_source(hass: HomeAssistant, device_id: str) -> tuple[device_prefill.Resolution, dict[str, str]]:
    """What a picked device's entities resolve to, and the page's account of
    which roles were read by name, each under the name the rest of Home
    Assistant shows (#1262)."""
    records = _device_records(hass, device_id)
    resolution = device_prefill.resolve_with_fallback(records)
    return resolution, device_prefill.disclaimer(resolution, _display_names(hass, records))


def _suggestions(snap: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, Any]:
    """The option values a snapshot suggests over ``current``, each one its field accepts."""
    inferred = modbus_prefill.infer(snap, {**_ABSENT_FALLBACKS, **current})
    return {key: value for key, value in inferred.items() if _prefill_fits(key, value)}


def _records_by_device(hass: HomeAssistant) -> dict[str, list[device_prefill.EntityRecord]]:
    """Every device's records at once, in one pass over the entity registry.

    The offer's input (``prefill_offer.offered``): which device a record
    belongs to is the registry's own answer, and asking per device would be
    one scan of the registry per device in the install. Entities belonging to
    no device are left out -- there is no device to offer.
    """
    grouped: dict[str, list[device_prefill.EntityRecord]] = {}
    for entry in er.async_get(hass).entities.values():
        if entry.device_id is not None:
            grouped.setdefault(entry.device_id, []).append(_device_record(entry))
    return grouped


def _display_names(
    hass: HomeAssistant, records: Iterable[device_prefill.EntityRecord]
) -> dict[str, str]:
    """``entity_id -> the friendliest name the pre-fill pages can see`` (#1262).

    The page's account of a name-matched role used to print the raw
    ``entity_id``, which is a registry key rather than a name. The friendliest
    name available to the page itself is the state's ``friendly_name``
    attribute -- the same attribute Home Assistant shows everywhere else --
    falling back to the entity-registry record's ``original_name``, the name
    the owning integration gave it. A record with neither (an entity matched
    purely on the words of its id) is simply absent from the map, and the page
    then degrades to the bare id rather than dropping the role it read.
    """
    names: dict[str, str] = {}
    for record in records:
        attrs = getattr(hass.states.get(record.entity_id), "attributes", None) or {}
        friendly = str(attrs.get("friendly_name") or "").strip()
        if not friendly:
            friendly = str(record.original_name or "").strip()
        if friendly and friendly != record.entity_id:
            names[record.entity_id] = friendly
    return names


def _prefill_offer_stored(hass: HomeAssistant) -> bool:
    """Whether any entry of this domain has the pre-fill offer switched on.

    The switch is global, so it is read across the install's entries rather
    than from one of them: a user who turned it on has turned it on. An
    install with no entry yet reads the default, which is off -- the offer is
    opt-in, and that is what its absence means.
    """
    return any(
        entry.options.get(CONF_PREFILL_OFFER, DEFAULT_PREFILL_OFFER)
        for entry in hass.config_entries.async_entries(DOMAIN)
    )


async def _heat_curve_errors(hass: Any, submit: dict[str, Any], current: dict[str, Any]) -> dict[str, str]:
    """T2: an offset entity whose own range excludes 0 is no offset.

    A plausibility check, not proof: an absolute curve point is caught only
    where its integration declares a range without 0. An entity with no state
    at save time is not judged here (ghc-r08); the arm refuses it at every
    write by the same rule (``heat_curve.range_excludes_zero``). Kind
    persistent instead (P7, a check that stores nothing): the entity must
    read a value inside its own range, the baseline its first write captures.
    """
    merged = {**current, **submit}
    entity_id = merged.get(CONF_HEAT_CURVE_DISPLACE_ENTITY)
    reading = number_reading(hass, entity_id) if entity_id else None
    if entity_id and merged.get(CONF_HEAT_CURVE_TARGET_KIND) == HEAT_CURVE_KIND_PERSISTENT:
        if reading is None or reading.value is None:
            return {CONF_HEAT_CURVE_DISPLACE_ENTITY: "heat_curve_unreadable"}
        if heat_curve.outside_own_range(reading):
            return {CONF_HEAT_CURVE_DISPLACE_ENTITY: "heat_curve_out_of_range"}
        return {}
    if reading is not None and heat_curve.range_excludes_zero(reading):
        return {CONF_HEAT_CURVE_DISPLACE_ENTITY: "heat_curve_not_offset"}
    return {}


#: The entities the optimizer writes besides the heat-curve one (ghc-r03).
_WRITTEN_ENTITY_KEYS = (
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_DHW_SETPOINT_ENTITY,
    CONF_MIXING_VALVE_WRITE_ENTITY,
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
)


def _written_entity_collision(merged: Mapping[str, Any]) -> dict[str, str]:
    """The heat-curve entity may not be one the optimizer writes for another purpose.

    Judged over the save merged onto the stored config, on every page that
    saves either half (``_page``) and on the pre-fill save, so the refusal holds
    whichever half was saved last (ghc-r03).
    """
    entity_id = merged.get(CONF_HEAT_CURVE_DISPLACE_ENTITY)
    if entity_id and any(merged.get(key) == entity_id for key in _WRITTEN_ENTITY_KEYS):
        return {"base": "heat_curve_entity_in_use"}
    return {}


def _silent_schedule_errors(saved: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, str]:
    """A kept night-mode schedule whose power fraction in force is 1.0 caps
    nothing (D17-s2-04); one that caps under an on/off compressor's floor
    leaves it nothing (``_silent_floor_errors``). The pre-fill page shows the
    fraction beside it (``_PREFILL_PAIRED``), so either refusal lands there."""
    fraction = comfort_band.effective(
        saved, current, CONF_SILENT_MODE_FRACTION, DEFAULT_SILENT_MODE_FRACTION
    )
    if saved.get(CONF_SILENT_MODE_WINDOWS) and fraction >= 1.0:
        return {CONF_SILENT_MODE_FRACTION: "silent_mode_fraction_uncapped"}
    return _silent_floor_errors(saved, current, CONF_SILENT_MODE_FRACTION)


def _silent_floor_errors(saved: Mapping[str, Any], current: Mapping[str, Any], field: str) -> dict[str, str]:
    """``silent_mode.no_level_left`` on what a save touching either half of the
    pair would store (the compressor's mode rides the floor's page), refused on ``field``."""
    pair = {CONF_SILENT_MODE_WINDOWS, CONF_SILENT_MODE_FRACTION, CONF_HEAT_PUMP_MIN_POWER, CONF_HEAT_PUMP_MAX_POWER}
    if saved.keys() & pair and silent_mode.no_level_left({**current, **saved}):
        return {field: "silent_mode_under_floor"}
    return {}


def _off_window_errors(saved: dict[str, Any], current: dict[str, Any], *, explicit: bool = False) -> dict[str, str]:
    """``quiet_windows.save_overlap``, the services' rule, on what the save stores and the hot water it turns on."""
    kept = _omit_unstored_defaults(saved, current)
    after = {**kept, **dhw_windows_save_updates(saved if explicit else kept, current, explicit=explicit)}
    return {CONF_DHW_WINDOWS: "dhw_windows_overlap_off"} if quiet_windows.save_overlap(current, after) else {}


def _prefill_errors(saved: dict[str, Any], current: dict[str, Any]) -> dict[str, str]:
    """The refusals of the pages the suggested keys live on, for this save.

    A pair rule is judged only when the save carries half of that pair, so a
    stored pair the pre-fill never touched cannot block it.
    """
    errors: dict[str, str] = _off_window_errors(saved, current, explicit=True)
    # D12-01: the pre-fill save never passes through the guarded building page,
    # and a GCHV pump under water control offers a flow write target, so the
    # building page's two-zone rule must fire here too -- a flow target saved on
    # a single-zone install would otherwise be silently no-op'd every cycle.
    if (
        saved.get(CONF_MIXING_VALVE_WRITE_TARGET_KIND)
        == mixing_valve.WRITE_TARGET_FLOW
        and not ThermalParameters.from_config({**current, **saved}).two_zone_enabled
    ):
        errors[CONF_MIXING_VALVE_WRITE_TARGET_KIND] = "flow_target_needs_two_zone"
    for key in (CONF_DHW_WINDOWS, CONF_SILENT_MODE_WINDOWS):
        problem = dhw_spec_problem(saved[key]) if key in saved else None
        if problem == DHW_ERROR_TOO_SHORT and key == CONF_SILENT_MODE_WINDOWS:
            problem = "silent_mode_window_too_short"
        if problem is not None:
            errors[key] = problem
    if CONF_SILENT_MODE_WINDOWS not in errors:
        errors.update(_silent_schedule_errors(saved, current))
    if {CONF_DHW_SETPOINT, CONF_DHW_MIN_TEMP} & saved.keys() and _dhw_min_too_close(
        saved, current
    ):
        errors["base"] = "dhw_min_too_close"
    if "base" not in errors and (fault := _combi_store_fault(saved, current)):
        errors["base"] = fault
    # Either half of the band moves the derate's limit, and the form shows
    # neither the floor nor the derate, so each refusal lands on ``base``.
    if {CONF_HEAT_PUMP_MIN_POWER, CONF_HEAT_PUMP_MAX_POWER} & saved.keys():
        for problem in (
            _power_errors(saved, current) or _partload_errors(saved, current)
        ).values():
            errors["base"] = problem
    return errors or _written_entity_collision({**current, **saved})


def _omit_unstored_computed(
    user_input: dict[str, Any],
    current: dict[str, Any],
    hass: HomeAssistant,
) -> dict[str, Any]:
    """Drop ``_Computed`` defaults the entry never stored.

    ``section()`` fills ``Optional(..., default=)`` on an empty group.
    Weekend/holiday comfort and ``wood_furnace_enabled`` are derived, not
    answers; writing them on a no-op options walk moves the stored bytes
    (A5) the same way a default on ``two_zone_enabled`` would. A key that
    is already stored, or whose posted value differs from the computed
    default, is kept.

    A posted value that equals the stored one keeps the stored type:
    voluptuous ``_number`` widgets coerce ``7`` to ``7.0``, and a
    ``_select(['15', '60'])`` on real Home Assistant retypes ``'60'``
    to ``60``. Options win the effective merge, so either rewrite moves
    JSON bytes without changing the setting.
    """
    cleaned = dict(user_input)
    computed_rows = [row for row in _OPTION_FIELDS if isinstance(row.default, _Computed)]
    # A computed default is the one the saved configuration would derive: the
    # weekday this save sets, not the one it replaces (D17-s1-02). Over the
    # stored one, a weekend value shown and kept equals the OLD weekday's
    # default, is dropped as unstored, and follows the new weekday instead.
    computed_keys = {row.key for row in computed_rows}
    saving = {**current, **{k: v for k, v in cleaned.items() if k not in computed_keys}}
    for row in computed_rows:
        if row.key in current or row.key not in cleaned:
            continue
        try:
            computed = row.default.of(saving, hass)
        except Exception:  # noqa: BLE001 - leave a value we cannot recompute
            _LOGGER.debug("Computed default %s not recomputed; value kept", row.key, exc_info=True)
            continue
        if same_setting(computed, cleaned[row.key]):
            del cleaned[row.key]
    for key, value in list(cleaned.items()):
        if key in current and same_setting(current[key], value):
            cleaned[key] = current[key]
    return cleaned


#: Registry keys whose form default is NOT interchangeable with the key being
#: absent, so an unstored one is written even when it equals that default.
#: The DHW pair is presence-inferred (either key switches hot-water planning
#: on); the wood trio and the wood-valve probe publish ``None`` while absent;
#: the Tibber token could not be shown equivalent, and the initial flow
#: always stores it; the set-point limit sensors are read only in a running
#: feedback loop, which no idle refresh reaches; the emitter answers reach the
#: setup diagram only when given; the hybrid source's two entities and its
#: hot-water flag are read only with that mode on, a fan's entity only on a floor
#: listed with fans. ``tests/config_flow_steps.py`` derives this set and fails when it moves.
_ABSENT_IS_NOT_DEFAULT: Final = frozenset({
    CONF_DHW_WINDOWS, CONF_DHW_TANK_VOLUME,
    CONF_WOOD_TYPE, CONF_WOOD_PACKING,
    CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY, CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY,
    CONF_UPPER_EMITTER, CONF_LOWER_EMITTER, CONF_UPPER_FAN_ENTITY, CONF_LOWER_FAN_ENTITY,
    CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, CONF_HYBRID_SOURCE_COST_ENTITY, CONF_HYBRID_SOURCE_OWNS_DHW,
})


def _absent_fallback(row: _F) -> Any:
    """What the form shows for an absent ``row.key``; ``_STORED`` when none."""
    if row.default is _STORED:
        return None
    if isinstance(row.default, _Suggested):
        return _STORED if row.default.fallback is None else row.default.fallback
    if isinstance(row.default, (_Rule, _Computed)):
        return _STORED
    return row.default


#: Every unstored key an untouched page may post, with the value the integration already runs with.
_ABSENT_FALLBACKS: Final[dict[str, Any]] = {
    key: fallback
    for key, fallback in [
        *((row.key, _absent_fallback(row)) for row in _OPTION_FIELDS),
        *_QUESTIONNAIRE_DEFAULTS.items(),
    ]
    if fallback is not _STORED and key not in _ABSENT_IS_NOT_DEFAULT
}


#: The DHW presence pair's form defaults (R9 D12-s1-02, merged into D12-s3-01).
#: Either key's mere presence configures hot water, so an untouched page post
#: of these defaults, or an emptied field, over an entry with no hot water at
#: all is dropped below rather than stored as presence.
_DHW_PRESENCE_PAIR_DEFAULTS: Final = {
    CONF_DHW_WINDOWS: DEFAULT_DHW_WINDOWS,
    CONF_DHW_TANK_VOLUME: DEFAULT_DHW_TANK_VOLUME,
}


def _omit_unstored_defaults(
    user_input: dict[str, Any], current: dict[str, Any]
) -> dict[str, Any]:
    """Drop the defaults and cleared slots an untouched page posts for keys
    the entry never stored.

    The form shows its default for an absent key, and a cleared entity slot
    comes back as ``None`` (``_clear_absent``), so an untouched submit used
    to write every such key and turn an unchanged configuration into an
    options change -- and, through ``async_update_options``, a reload.
    Dropped only for ``_ABSENT_FALLBACKS``; a stored key is always kept, and
    a key stored as ``None`` reads as absent.

    The DHW presence pair is additionally dropped at its own defaults over an
    entry with no hot water at all (no explicit ``dhw_enabled`` and nothing
    the canonical presence rule sees): the pair is presence-inferred, and an
    untouched submit of the Hot water or Hot water tank page used to plan a
    tank the entry never had. A stored key is kept, and a value that differs
    from the default is a deliberate answer, so a hot-water entry — and an
    edited page — behave exactly as before.
    """
    no_dhw_entry = not dhw_enabled_from_config(current)
    return {
        key: value
        for key, value in user_input.items()
        if not (no_dhw_entry and key not in current and key in _DHW_PRESENCE_PAIR_DEFAULTS
                and (value == "" or same_setting(_DHW_PRESENCE_PAIR_DEFAULTS[key], value)))
        and (current.get(key) is not None or key not in _ABSENT_FALLBACKS
             or not same_setting(_ABSENT_FALLBACKS[key], value))
    }


def _clear_absent(
    user_input: dict[str, Any], step: str, current: dict[str, Any]
) -> dict[str, Any]:
    """``user_input`` with this page's cleared entity slots written back as None.

    A cleared selector is simply absent from ``user_input``, and options merge
    on top of setup data, so an absent key would silently restore the old
    entity. The keys come from the registry, so a page only nulls its own (#542).
    """
    cleaned = dict(_flatten_section_input(user_input))
    for row in _page_rows(step, current):
        if row.default is _STORED and not cleaned.get(row.key):
            cleaned[row.key] = None
    return cleaned


def _store_emptied(
    flat: dict[str, Any], step: str, stored: dict[str, Any], rendered: dict[str, Any]
) -> dict[str, Any]:
    """``flat`` with each field the user emptied at the value its row declares.

    Emptied: it had a value, the last form, drawn from ``rendered``, held it, and
    this submit still shows its row. A slot whose switch flips is judged by that
    form; one already cleared in ``rendered`` stays ``None`` while hidden.
    """
    held = {row.key for row in _page_rows(step, rendered)}
    shown = _page_rows(step, {**stored, **flat})
    shown_keys = {row.key for row in shown}
    page_slots = {row.key for row in _OPTION_FIELDS if row.step == step and row.default is _STORED}
    slots = {k: None if k in held else rendered.get(k) for k in page_slots & (held ^ shown_keys)}
    cleared = {k: None for k in page_slots - held - shown_keys if rendered.get(k, False) is None and stored.get(k)}
    emptied = {row.key: row.default.emptied for row in shown if row.key in held and isinstance(row.default, _Suggested)
               and row.default.emptied not in (_STORED, stored.get(row.key, row.default.fallback))}
    return {**cleared, **slots, **emptied, **flat}


async def _fault_text_errors(_flow: Any, submit: dict[str, Any], _current: dict[str, Any]) -> dict[str, str]:
    """A fault-text list is at most ``FAULT_TEXT_ENTITIES_MAX`` entities: the selector caps nothing."""
    too_many = len(submit.get(CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES) or ()) > FAULT_TEXT_ENTITIES_MAX
    return {CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: "too_many_fault_text_entities"} if too_many else {}


async def _room_list_errors(_flow: Any, submit: dict[str, Any], _current: dict[str, Any]) -> dict[str, str]:
    """A room list is at most ``rooms.ROOMS_MAX`` entities."""
    too_many = len(submit.get(CONF_ROOM_TEMPERATURE_ENTITIES) or ()) > rooms.ROOMS_MAX
    return {CONF_ROOM_TEMPERATURE_ENTITIES: "too_many_rooms"} if too_many else {}


async def _registry_save(flow: Any, step: str, flat: dict[str, Any], stored: dict[str, Any], *,
                         check: _PageCheck | None = None, finish: _PageFinish | None = None
                         ) -> tuple[dict[str, str], dict[str, Any]]:
    """Sequence (a), a registry page's (#597): null the emptied entity rows the
    submit still shows (``_clear_absent``), refuse with ``check`` and the four
    shared refusals, shape what is saved with ``finish``."""
    merged = {**stored, **flat}
    cleaned = _clear_absent(flat, step, merged)
    errors = await check(flow, cleaned, stored) if check is not None else {}
    if errors := errors or _written_entity_collision(merged) or needs_probes(cleaned, stored) or house_meter_refusal(
            cleaned, stored) or cop_entity_needs_power(cleaned, stored):
        return errors, cleaned
    return {}, house_meter_page(cleaned if finish is None else finish(cleaned, merged, stored), stored)


def _thermal_check(flat: dict[str, Any], stored: dict[str, Any]) -> tuple[dict[str, str], dict[str, Any]]:
    """Sequence (b), pure: power, part-load, COP-map, silent-floor checks and preset disarm."""
    if errors := (_power_errors(flat, stored) or _partload_errors(flat, stored)
                  or freq_control.modulation_errors(flat, stored)
                  or cop_law.map_errors(flat.get(CONF_COP_MAP), CONF_COP_MAP)
                  or _silent_floor_errors(flat, stored, CONF_HEAT_PUMP_MIN_POWER)):
        return errors, flat
    saved = dict(flat)
    _disarm_preset_on_derived_edit(saved, stored)
    return {}, saved

async def _thermal_save(_flow: Any, _step: str, flat: dict[str, Any], stored: dict[str, Any]) -> tuple[dict[str, str], dict[str, Any]]:
    errors, saved = _thermal_check(flat, stored)
    if errors: return errors, saved
    return {}, saved


async def _preset_save(_flow: Any, _step: str, flat: dict[str, Any], stored: dict[str, Any]
                       ) -> tuple[dict[str, str], dict[str, Any]]:
    """Sequence (c), the questionnaire's: switched on, it derives the physics."""
    errors, saved = emitters.answered_emitters(dict(flat), stored, two_zone_from_config(stored))
    if errors:
        return errors, flat
    if saved.get(CONF_BUILDING_PRESET_ENABLED):
        saved.update(_derive_preset(saved, stored))
    return {}, saved


async def _setup_overview_form(
    flow: _ShowFormParent,
    data: Mapping[str, Any],
    *,
    last_step: bool | None = None,
) -> ConfigFlowResult:
    """Read-only picture of ``data``, the same text on setup and Options.

    ``describe_setup`` draws the slots of the plant's parts; an entity assigned
    to any other setting is listed after them, under its options label (#4449).
    """
    setup = topology.describe_setup(dict(data), flow.hass.config.language)
    drawn = {slot["key"] for slot in setup["slots"]}
    labels = await settings_index.load_translations(flow.hass, "options")
    undrawn = {
        row.key: (settings_index.field_label(labels, row.step, row.group, row.key), data[row.key])
        for row in _OPTION_FIELDS
        if isinstance(row.widget, (selector.EntitySelector, _EntityByHass))
        and row.key not in drawn and data.get(row.key)
        and not (row.key == CONF_VALVE_OUTLET_TEMP_ENTITY and row.group == "wood" and _valve_without_wood(data))
    }
    return flow.async_show_form(
        step_id="setup_overview",
        data_schema=vol.Schema({}),
        description_placeholders={
            "setup_summary": topology.render_text_summary(setup, undrawn.values())
        },
        last_step=last_step,
    )


#: The factory reset's one form: which scope, and the explicit confirmation.
_FACTORY_RESET_SCHEMA: Final = vol.Schema({
    vol.Required("scope", default=FACTORY_RESET_SCOPES[2]): _select(list(FACTORY_RESET_SCOPES), "factory_reset_scope"),
    vol.Required("confirm", default=False): selector.BooleanSelector(),
})


class HeatPumpOptimizerConfigFlow(assistant_flow.ConfigAssistantMixin, _StoredValuesAlwaysFit, config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Heat Pump Optimizer."""

    VERSION = CONFIG_ENTRY_VERSION
    MINOR_VERSION = CONFIG_ENTRY_MINOR_VERSION

    #: The suggested keys the offer page is showing and the preview's notes,
    #: between its two submits (#1067 W1067-POST1). None means the page is
    #: being opened; a pair means the preview was computed and the next submit
    #: is the one that keeps or drops what it offered -- the options flow's
    #: ``_prefill`` shape, with the wizard's own data as the target, so a
    #: refusal re-renders the notes the preview showed.
    _device_prefill: tuple[tuple[str, ...], dict[str, str]] | None = None
    #: What the device page read, its notes, and every key it has offered.
    _device_read: tuple[Mapping[str, Any], dict[str, str]] = ({}, {})
    _device_offered: frozenset[str] = frozenset()
    #: The quick path is under way: its house questions follow the device page.
    _quick_path = False
    #: The questions the quick page has already shown a proposal for.
    _proposed: frozenset[str] = frozenset()
    _assistant_multiline = staticmethod(_multiline_text)
    _zone_rooms_widget = _prefill_row(CONF_ROOM_TEMPERATURE_ENTITIES).widget
    async_step_zone_groups = zone_flow.groups_step
    async_step_zone_group = zone_flow.zone_group_step

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._data: dict[str, Any] = {}
        # The first page's answers, until the price source's page is accepted.
        self._first_screen: dict[str, Any] = {}
        # Set by async_step_reconfigure (D10-14): the entry being
        # reconfigured, or None while this is a plain setup flow.
        self._reconfigure_entry: HeatPumpOptimizerConfigEntry | None = None
        self._reauth_entry: HeatPumpOptimizerConfigEntry | None = None

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a reconfigure flow initialized by the user (D10-14).

        Home Assistant
        (2024.4+) starts the step from the entry's own page -- the manager
        stamps ``context={"source": "reconfigure", "entry_id": ...}`` and
        the entry's ``supports_reconfigure`` is what offers the button --
        and the step itself reopens the first screen over the entry's
        current answers, the 2024.6 pattern the shelly and tado flows set
        (resolve the entry, suggest its values, save back to it) rather
        than re-walking the whole wizard, whose pages 2-9 would clobber
        settings the first screen never asks about.
        """
        self._reconfigure_entry = self._entry_from_context()
        assert self._reconfigure_entry is not None
        return await self.async_step_user(user_input)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Name, price source and weather; the source's own field is the next page."""
        if user_input is not None:
            self._first_screen = dict(user_input)
            if _reads_price_entity(user_input):
                return await self.async_step_price_sensor()
            return await self.async_step_price_tibber()
        fields = _user_credentials_fields()
        if self._reconfigure_entry is None:
            fields[vol.Optional(CONF_SCENARIO_SAVINGS_ENABLED, default=False)] = bool
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(vol.Schema(fields), self._reconfigured),
        )

    @property
    def _reconfigured(self) -> dict[str, Any]:
        """The configuration of the entry being reconfigured, empty on a fresh setup."""
        return _in_force(self._reconfigure_entry) if self._reconfigure_entry else {}

    async def async_step_price_tibber(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The Tibber source's own field: the token, which Tibber must accept."""
        error = None if user_input is None else await tibber_token_error(self.hass, user_input.get(CONF_TIBBER_TOKEN))
        return await self._price_page("price_tibber", CONF_TIBBER_TOKEN, CONF_PRICE_ENTITY, user_input, error)

    async def async_step_price_sensor(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The sensor source's own field: a price entity setup can read (#4463)."""
        error = None if user_input is None else price_entity_error(
            self.hass, {**self._first_screen, **user_input}, self._reconfigured)
        return await self._price_page("price_sensor", CONF_PRICE_ENTITY, CONF_TIBBER_TOKEN, user_input, error)

    async def _price_page(
        self, step_id: str, own: str, other: str, user_input: dict[str, Any] | None, error: str | None
    ) -> ConfigFlowResult:
        """One price source's page: its ``own`` field, required (#4424).

        On Reconfigure an entry still holding the ``other`` source's value
        shows it too: left alone it is kept, cleared it is removed. A refused
        page shows the submit as typed, so a cleared field stays blank.
        """
        if user_input is not None and error is None:
            return cast("ConfigFlowResult", await scenario_offer.after_user_step(self, {**self._first_screen, **user_input}))
        fields: dict[Any, Any] = {vol.Required(own): _prefill_row(own).widget}
        if self._reconfigured.get(other):
            fields[vol.Optional(other)] = _prefill_row(other).widget
        return self.async_show_form(
            step_id=step_id,
            errors={own: error} if error else {},
            data_schema=self.add_suggested_values_to_schema(
                vol.Schema(fields), self._reconfigured if user_input is None else user_input),
        )

    async def async_step_scenario_savings(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Optional setup wizard step for counterfactual Scenario savings."""
        return cast("ConfigFlowResult", await scenario_offer.run_config_scenario_step(self, user_input, _flatten_section_input, _page_schema))

    async def async_step_user_sensors(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Optional entity pickers, after credentials (#198)."""
        if user_input is not None:
            self._data.update(_flatten_section_input(dict(user_input)))
            await self.async_set_unique_id(entry_identity(self._data))
            if (
                self._reconfigure_entry is None
                or self.unique_id != self._reconfigure_entry.unique_id
            ):
                self._abort_if_unique_id_configured()
            if self._reconfigure_entry is not None:
                return await self._async_save_reconfigure(self._data)
            if _prefill_offer_stored(self.hass) and prefill_offer.offered(
                _records_by_device(self.hass)
            ):
                # #1067 W1067-POST1: the device the user has just added is in
                # the registry, and this is the moment the pre-fill is worth
                # offering -- before the wizard moves past the entity screens.
                return await self.async_step_device_prefill()
            return await self.async_step_finish_setup()

        # Grouped on a FRESH setup only. On reconfigure the page is prefilled
        # through add_suggested_values_to_schema, which fills by top-level key:
        # against a sectioned schema every sensor came back None, so a user
        # reconfiguring would silently lose the pickers they had set. Measured,
        # not feared -- tests/config_flow_steps.py's reconfigure-prefill check
        # fails on the grouped schema and passes on the flat one (#824).
        if self._reconfigure_entry is not None:
            schema = self.add_suggested_values_to_schema(
                vol.Schema(_user_sensors_fields(self.hass)),
                _in_force(self._reconfigure_entry),
            )
        else:
            schema = vol.Schema(_user_sensors_sections(self.hass))
        return self.async_show_form(
            step_id="user_sensors",
            data_schema=schema,
        )

    def _device_prefill_form(
        self, schema: vol.Schema, notes: dict[str, str], errors: dict[str, str]
    ) -> ConfigFlowResult:
        """The setup wizard's pre-fill page (``_prefill_page``)."""
        return _prefill_page(self, "device_prefill", schema, notes, errors)

    async def async_step_device_prefill(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Offer the device pre-fill for a pump added to this install (#1067 POST1).

        Reached from the second screen's submit with the offer on and a device
        that resolves (G7b), and first on the quick path. One page, submitted
        twice, as the options flow's: the first says which device to read, the
        second keeps what the user left in the form. An empty pick declines; a
        device with too few roles is refused on the page.

        What is kept lands in the wizard's own data, under the options page's
        omission rules (#1107): accepting cannot rewrite a setting as itself.
        """
        if user_input is None:
            # The page opened, or reopened after a refusal: which device to read.
            return self._device_prefill_form(
                vol.Schema(_prefill_device_schema()),
                modbus_prefill.notes({}),
                {},
            )
        if self._device_prefill is None:
            device_id = user_input.get(_PREFILL_DEVICE)
            if not device_id:
                return await self._after_device_page()
            resolution, sourced = _device_source(self.hass, str(device_id))
            snapshot = (
                modbus_prefill.snapshot(self.hass.states.get, resolution.roles)
                if prefill_offer.qualifies(resolution)
                else {}
            )
            suggested = _suggestions(snapshot, self._data)
            if not suggested:
                # Nothing to suggest: say so rather than open an empty form.
                return self._device_prefill_form(
                    vol.Schema(_prefill_device_schema()),
                    modbus_prefill.notes({}),
                    {"base": "prefill_device_unreadable"},
                )
            notes = {**modbus_prefill.notes(snapshot), **sourced}
            self._device_read = (snapshot, notes)
            return self._offer(suggested, notes)
        keys, notes = self._device_prefill
        saved = {
            key: value
            for key, value in _flatten_section_input(user_input).items()
            if value not in (None, "")
        }
        errors = _prefill_errors(saved, {**_ABSENT_FALLBACKS, **self._data})
        if errors:
            return _prefill_page(
                self, "device_prefill", vol.Schema(_prefill_fields(keys, saved, self._data)), notes, errors
            )
        self._device_prefill = None
        # Hot water windows kept here switch the planning on, as the options
        # page's do (#4433); on the quick path the questions, asked last, decide (D17-s2-02).
        saved.update(dhw_windows_save_updates(saved, self._data, explicit=True))
        self._data.update(
            _omit_unstored_defaults(
                _omit_unstored_computed(saved, self._data, self.hass),
                self._data,
            )
        )
        return await self._after_device_page()

    def _offer(self, suggested: dict[str, Any], notes: dict[str, str]) -> ConfigFlowResult:
        """Show the device's suggestions; the next submit keeps or drops them."""
        self._device_prefill = (tuple(suggested), notes)
        self._device_offered |= suggested.keys()
        return self._device_prefill_form(vol.Schema(_prefill_fields(suggested, suggested, self._data)), notes, {})

    async def _after_device_page(self) -> ConfigFlowResult:
        return await (self.async_step_quick_setup() if self._quick_path else self.async_step_finish_setup())

    async def _async_save_reconfigure(
        self, user_input: dict[str, Any]
    ) -> ConfigFlowResult:
        """Write the first screen's answers back onto the entry they came from."""
        entry = self._reconfigure_entry
        assert entry is not None
        effective = _in_force(entry)
        for key in (
            str(getattr(marker, "schema", marker))
            for marker in _first_screen_schema(self.hass).schema
        ):
            # A first-screen slot the user cleared is a sensor they stopped
            # using; the user step's own description promises exactly that,
            # so the cleared value must not survive the update.
            if key in user_input:
                effective[key] = user_input[key]
            else:
                effective.pop(key, None)
        # Both sides in one write, each key in its one place: an answer
        # written to data under an options value would be shadowed by it.
        data, options = placed(effective)
        self.hass.config_entries.async_update_entry(
            entry,
            data=data,
            options=options,
            unique_id=self.unique_id,
            title=effective.get(CONF_NAME, entry.title),
        )
        await self.hass.config_entries.async_reload(entry.entry_id)
        return self.async_abort(reason="reconfigure_successful")

    async def async_step_finish_setup(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Continue the wizard, or finish now with shipped defaults (UX E2).

        The first two screens are the only required answers. Everything
        after them already has a coordinator fallback, so a user who
        stops here still gets an entry they can refine in Options.

        The quick-setup entry re-offers only a path not yet taken (#1685):
        the menu used to offer it again to a user who had just walked it,
        identical to the menu they chose from. The questionnaire's own
        answers store the same key, so a user who described their house
        that way is not offered a second questionnaire either.
        """
        qs = {} if CONF_BUILDING_STRUCTURE in self._data else {"quick_setup": "Quick setup (recommended)", "assistant_setup": "AI setup assistant", **({"assistant_setup_ai_task": "AI setup assistant with an AI Task entity"} if assistant_flow.ai_task_available(self.hass) else {})}
        return self.async_show_menu(step_id="finish_setup", menu_options=await settings_index.translated_menu(
            self.hass, "config", "finish_setup", {**qs, "temperature": "Continue setup", "finish_now": "Finish setup now"},
        ))

    async def async_step_finish_now(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the overview of the first two screens, then create."""
        return await self.async_step_setup_overview()

    async def async_step_setup_overview(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Last config-flow step: show what will be created, then persist."""
        if user_input is not None:
            return self._create_setup_entry()
        return await _setup_overview_form(self, self._data, last_step=True)

    def _create_setup_entry(self) -> ConfigFlowResult:
        """Persist whatever the wizard has collected so far, each key in its one place."""
        data, options = placed(self._data)
        return self.async_create_entry(
            title=self._data.get(CONF_NAME, DEFAULT_DEVICE_NAME),
            data=data,
            options=options,
        )

    async def async_step_quick_setup(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The recommended path: the entity pre-fill, then five house questions.

        The device page runs first, whatever the ``CONF_PREFILL_OFFER`` switch
        says, so a sensor of a tank or a second floor proposes its answer
        (``quick_setup.proposed_answers``). A probe picked on this page can
        speak for an answer given as "no": the page returns once with that
        answer switched on; one already proposed is the user's to switch off.
        """
        if user_input is None and not self._quick_path:
            self._quick_path = True
            return await self.async_step_device_prefill()
        given = user_input or {}
        proposed = quick_setup.proposed_answers({**self._data, **given})
        fresh = {field for field in proposed.keys() - self._proposed if not given.get(field)}
        if user_input is not None and not fresh:
            return await self._keep_answers(user_input)
        self._proposed |= proposed.keys()
        return self.async_show_form(
            step_id="quick_setup",
            data_schema=_quick_setup_schema(
                {**self._data, **given},
                suggested={**(self._assistant_setup_suggestions or {}), **given, **dict.fromkeys(fresh, True)}),
            description_placeholders={"proposed": await setup_page.proposals(self.hass, proposed)},
        )

    async def _keep_answers(self, answers: dict[str, Any]) -> ConfigFlowResult:
        """Store the house answers, then offer what only they made fit, as the valve's write target needs two zones."""
        self._quick_path, self._assistant_setup_suggestions = False, None
        self._data.update(quick_setup.derive(answers, self._data))
        snapshot, notes = self._device_read
        late = {key: value for key, value in _suggestions(snapshot, self._data).items() if key not in self._device_offered}
        return self._offer(late, notes) if late else await self.async_step_finish_setup()

    async def async_step_temperature(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle temperature configuration step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = comfort_band.errors(user_input, self._data)
            if not errors:
                self._data.update(user_input)
                return await self.async_step_building()

        return self.async_show_form(
            step_id="temperature",
            errors=errors,
            data_schema=vol.Schema(
                _wizard_fields(
                    vol.Required,
                    {
                        CONF_TARGET_TEMP: DEFAULT_TARGET_TEMP,
                        CONF_MIN_TEMP: DEFAULT_MIN_TEMP,
                        CONF_NIGHT_MIN_OFFSET: DEFAULT_NIGHT_MIN_OFFSET,
                        CONF_MAX_TEMP: DEFAULT_MAX_TEMP,
                        CONF_COMFORT_TEMP_DAY: DEFAULT_COMFORT_TEMP_DAY,
                        CONF_COMFORT_TEMP_NIGHT: DEFAULT_COMFORT_TEMP_NIGHT,
                        CONF_DAY_START_HOUR: DEFAULT_DAY_START_HOUR,
                        CONF_DAY_END_HOUR: DEFAULT_DAY_END_HOUR,
                    },
                    {**self._data, **(user_input or {})},
                )
            ),
        )

    async def async_step_building(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Choose how the thermal model gets its starting values.

        The raw ``thermal`` page asks for kWh/°C, which nobody knows; the
        questionnaire asks what the house is made of and derives the physics
        (presets.py). Both paths exist because both users exist — someone
        holding a real energy declaration should not be forced through an
        approximation of it.
        """
        return self.async_show_menu(
            step_id="building",
            menu_options=await settings_index.translated_menu(
                self.hass,
                "config",
                "building",
                {
                    "building_describe": "Describe my building (recommended)",
                    "thermal": "Enter thermal values directly",
                },
            ),
        )

    async def async_step_building_describe(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The questionnaire path: answerable questions instead of kWh/°C.

        Stores the answers themselves (so the options page shows them back),
        marks the preset enabled, and writes the derived physics where the
        ``thermal`` step would have written hand-typed numbers. The ``zones``
        step is skipped entirely: its voluptuous defaults would write the
        two-zone presence keys on every fresh install, which is exactly the
        one-specific-house prior presets.py exists to end.
        """
        if user_input is not None:
            self._data.update(user_input)
            self._data[CONF_BUILDING_PRESET_ENABLED] = True
            self._data.update(_derive_preset(user_input, self._data))
            return await self.async_step_building_extras()

        return self.async_show_form(
            step_id="building_describe",
            data_schema=vol.Schema(_questionnaire_fields(self._data)),
        )

    async def async_step_building_extras(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """What the questionnaire cannot derive: the heat pump itself.

        Three numbers off the nameplate. Everything else the skipped
        ``thermal``/``zones`` pages asked (weights, interval, window and
        solar factors) has a shipped default every reader falls back to,
        and lives in the options pages for anyone who needs it.
        """
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _power_errors(user_input, self._data)
            if not errors:
                self._data.update(user_input)
                return await self.async_step_dhw()

        return self.async_show_form(
            step_id="building_extras",
            errors=errors,
            data_schema=vol.Schema(_wizard_fields(vol.Required, _NAMEPLATE_DEFAULTS, {**self._data, **(user_input or {})})),
        )

    async def async_step_thermal(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle thermal model configuration step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _power_errors(user_input, self._data)
            if not errors:
                self._data.update(user_input)
                return await self.async_step_zones()

        return self.async_show_form(
            step_id="thermal",
            errors=errors,
            data_schema=vol.Schema(
                _wizard_fields(
                    vol.Required,
                    {
                        CONF_HOUSE_THERMAL_MASS: DEFAULT_HOUSE_THERMAL_MASS,
                        CONF_HOUSE_HEAT_LOSS_COEFFICIENT: DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT,
                        CONF_SLAB_THERMAL_MASS: DEFAULT_SLAB_THERMAL_MASS,
                        CONF_SLAB_HEAT_TRANSFER: DEFAULT_SLAB_HEAT_TRANSFER,
                        **_NAMEPLATE_DEFAULTS,
                        CONF_BUFFER_TANK_VOLUME: DEFAULT_BUFFER_TANK_VOLUME,
                        CONF_OPTIMIZATION_INTERVAL: DEFAULT_OPTIMIZATION_INTERVAL,
                        CONF_PRICE_WEIGHT: DEFAULT_PRICE_WEIGHT,
                        CONF_COMFORT_WEIGHT: DEFAULT_COMFORT_WEIGHT,
                    },
                    {**self._data, **(user_input or {})},
                )
            ),
        )

    async def async_step_zones(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle two-zone and solar configuration (optional step).

        The page asks whether the house HAS two zones and stores the explicit
        ``two_zone_mode`` answer (R9 D12-s3-01): the zone fields below are
        vol.Optional-with-default, so an untouched submit posts them, and key
        presence alone used to flip the model to two-zone — the trap
        ``quick_setup.derive`` documents. An untouched page answers "no".
        """
        if user_input is not None:
            return await zone_flow.zones_submitted(self, user_input)

        mode = self._data.get(CONF_TWO_ZONE_MODE, TWO_ZONE_MODE_AUTO)
        return self.async_show_form(
            step_id="zones",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        quick_setup.FIELD_TWO_ZONE,
                        description={
                            "suggested_value": mode == TWO_ZONE_MODE_ON
                        },
                    ): selector.BooleanSelector(),
                    vol.Optional(zone_flow.FIELD_EDITOR, description={"suggested_value": False}): selector.BooleanSelector(),
                    **_wizard_fields(
                        vol.Optional,
                        {
                            CONF_UPPER_FLOOR_THERMAL_MASS: DEFAULT_UPPER_FLOOR_THERMAL_MASS,
                            CONF_LOWER_FLOOR_THERMAL_MASS: DEFAULT_LOWER_FLOOR_THERMAL_MASS,
                            CONF_UPPER_FLOOR_HEAT_LOSS: DEFAULT_UPPER_FLOOR_HEAT_LOSS,
                            CONF_LOWER_FLOOR_HEAT_LOSS: DEFAULT_LOWER_FLOOR_HEAT_LOSS,
                            CONF_INTER_ZONE_TRANSFER: DEFAULT_INTER_ZONE_TRANSFER,
                            CONF_RADIATOR_POWER_FRACTION: DEFAULT_RADIATOR_POWER_FRACTION,
                            CONF_UPPER_FLOOR_AREA_RATIO: DEFAULT_UPPER_FLOOR_AREA_RATIO,
                            CONF_WINDOW_AREA: DEFAULT_WINDOW_AREA,
                            CONF_SOLAR_ORIENTATION_FACTOR: DEFAULT_SOLAR_ORIENTATION_FACTOR,
                            CONF_SOLAR_HEAT_GAIN_COEFF: DEFAULT_SOLAR_HEAT_GAIN_COEFF,
                        },
                        self._data,
                    ),
                }
            ),
        )

    async def async_step_dhw(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle DHW (Domestic Hot Water) configuration step.

        The page asks whether the house HAS hot water and stores the explicit
        ``dhw_enabled`` answer (R9 D12-s3-01): every other field is defaulted
        and optional, so an untouched submit stores tank volume and windows,
        whose presence alone used to configure the tank. An untouched page
        answers "no"; a quick-setup "yes" earlier on the path is suggested
        back rather than flipped off.
        """
        errors: dict[str, str] = {}
        if user_input is not None:
            window_problem = dhw_spec_problem(user_input.get(CONF_DHW_WINDOWS, ""))
            if window_problem is not None:
                errors[CONF_DHW_WINDOWS] = window_problem
            elif _dhw_min_too_close(user_input, self._data):
                errors[CONF_DHW_MIN_TEMP] = "dhw_min_too_close"
            else:
                # A warning, not a block: the pair is legitimate, it just has
                # a consequence worth naming. The coordinator turns the same
                # judgement into the repair notice the user actually reads,
                # from the parameters that end up in force — which also
                # covers the set_thermal_parameters service, a path no form
                # validator can see.
                _warn_legionella_ceiling(user_input, self._data, None)
                self._data.update(user_input)
                return await self.async_step_weather_sensitivity()

        held = {**self._data, **(user_input or {})}
        return self.async_show_form(
            step_id="dhw",
            errors=errors,
            description_placeholders=_WINDOW_PLACEHOLDERS,
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_DHW_ENABLED,
                        description={
                            "suggested_value": bool(held.get(CONF_DHW_ENABLED, False))
                        },
                    ): selector.BooleanSelector(),
                    **_wizard_fields(
                        vol.Optional,
                        {
                            CONF_DHW_TANK_VOLUME: DEFAULT_DHW_TANK_VOLUME,
                            CONF_DHW_SETPOINT: DEFAULT_DHW_SETPOINT,
                            CONF_DHW_MIN_TEMP: DEFAULT_DHW_MIN_TEMP,
                            CONF_DHW_DAILY_CONSUMPTION: DEFAULT_DHW_DAILY_CONSUMPTION,
                            CONF_DHW_COOLING_RATE: DEFAULT_DHW_COOLING_RATE,
                            CONF_DHW_SCHEDULE_ENABLED: DEFAULT_DHW_SCHEDULE_ENABLED,
                            CONF_DHW_WINDOWS: DEFAULT_DHW_WINDOWS,
                            CONF_DHW_IDLE_MIN_TEMP: DEFAULT_DHW_IDLE_MIN_TEMP,
                            CONF_DHW_LEGIONELLA_ENABLED: DEFAULT_DHW_LEGIONELLA_ENABLED,
                            CONF_DHW_LEGIONELLA_TEMP: DEFAULT_DHW_LEGIONELLA_TEMP,
                            CONF_DHW_LEGIONELLA_INTERVAL_DAYS: DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS,
                        },
                        held,
                    ),
                }
            ),
        )

    async def async_step_weather_sensitivity(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle weather sensitivity configuration step."""
        if user_input is not None:
            self._data.update(user_input)
            return await self.async_step_setup_overview()

        return self.async_show_form(
            step_id="weather_sensitivity",
            data_schema=vol.Schema(
                _wizard_fields(
                    vol.Optional,
                    {
                        CONF_WIND_SENSITIVITY: DEFAULT_WIND_SENSITIVITY,
                        CONF_RAIN_HEAT_LOSS_MULTIPLIER: DEFAULT_RAIN_HEAT_LOSS_MULTIPLIER,
                    },
                    self._data,
                )
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: HeatPumpOptimizerConfigEntry,
    ) -> HeatPumpOptimizerOptionsFlow:
        """Get the options flow for this handler."""
        return HeatPumpOptimizerOptionsFlow(config_entry)

    async def async_step_reauth(
        self, entry_data: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Reauthentication entry point (D10-08).

        The coordinator starts this flow when Tibber refuses the token
        (HTTP 401/403) -- a credential a retry cannot fix. Without it, a
        rotated or revoked token meant deleting and recreating the entry;
        with it, Repairs walks the user straight to a single token field.
        """
        getter = getattr(self, "_get_reauth_entry", None)
        self._reauth_entry = getter() if getter else self._entry_from_context()
        return await self.async_step_reauth_confirm()

    def _entry_from_context(self) -> HeatPumpOptimizerConfigEntry | None:
        """The entry a sourced flow (reauth, reconfigure) is here to change.

        The manager stamps the entry's id into the flow's context; this
        resolves it without assuming a manager did, the way the reauth step
        has had to since D10-08.
        """
        context = getattr(self, "context", None) or {}
        entry_id = context.get("entry_id")
        entries = self.hass.config_entries.async_entries(DOMAIN)
        for entry in entries:
            if entry.entry_id == entry_id:
                return entry
        return entries[0] if entries else None

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the one credential that can have gone bad."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if not (error := await tibber_token_error(self.hass, user_input[CONF_TIBBER_TOKEN])):
                entry = self._reauth_entry
                assert entry is not None
                data, options = placed(
                    {**_in_force(entry), CONF_TIBBER_TOKEN: user_input[CONF_TIBBER_TOKEN]}
                )
                # The token is identity: a unique id left on the old one let
                # a fresh setup with the new token add the plant twice.
                self.hass.config_entries.async_update_entry(
                    entry,
                    data=data,
                    options=options,
                    **identity_update(self.hass, entry, data=data, options=options),
                )
                await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_abort(reason="reauth_successful")
            errors[CONF_TIBBER_TOKEN] = error
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {vol.Required(CONF_TIBBER_TOKEN): _prefill_row(CONF_TIBBER_TOKEN).widget}
            ),
            errors=errors,
        )


def _registry_step(
    step_id: str, placeholders: Callable[[HomeAssistant, dict[str, Any]], Mapping[str, str]] | None = None
) -> Callable[[HeatPumpOptimizerOptionsFlow, dict[str, Any] | None], Awaitable[ConfigFlowResult]]:
    """The step method of a page that is ``_page`` alone. What the page shows
    and says is the registry's (``_OPTION_PAGES``, ``_OPTION_FIELDS``), its
    translations' and ``placeholders``' (from ``hass`` and the stored config);
    how it saves is its row of ``_SAVES``."""

    async def step(
        flow: HeatPumpOptimizerOptionsFlow, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        return await flow._page(step_id, user_input, placeholders=placeholders and placeholders(flow.hass, flow._shown(flow._current)))

    return step


class HeatPumpOptimizerOptionsFlow(assistant_flow.OptionsAssistantMixin, _StoredValuesAlwaysFit, config_entries.OptionsFlow):
    """Handle options flow for Heat Pump Optimizer.

    The options are split into a menu of focused pages rather than one very
    long form, so that changing a single setting does not mean scrolling past
    forty unrelated fields. Which fields a page presents, how each one
    defaults and which menu the page appears in all come from the registry
    above (#223); what stays here is what a table cannot hold -- each page's
    own validation, its error text and where it returns after a save.
    """

    def __init__(self, config_entry: HeatPumpOptimizerConfigEntry) -> None:
        """Initialize options flow."""
        # Assigning to ``self.config_entry`` goes through a property setter that
        # Home Assistant deprecated in 2024.11 and removed in 2025.12, which makes
        # the options flow raise and the frontend report a 500 error. Keep our own
        # reference instead so the flow works on every supported version.
        self._entry = config_entry

    @property
    def _current(self) -> dict[str, Any]:
        """Effective configuration: setup data with saved options applied."""
        return _in_force(self._entry)

    def _save(self, user_input: dict[str, Any]) -> ConfigFlowResult:
        """Persist one page without discarding settings from the other pages."""
        options = _merge_options(self._entry.options, user_input)
        # The identity half of ``_save_or_menu``'s write (D10-s1-01); the
        # options themselves are written by the flow manager, as always.
        if identity := identity_update(self.hass, self._entry, options=options):
            self.hass.config_entries.async_update_entry(self._entry, **identity)
        return self.async_create_entry(title="", data=options)

    async def _save_or_menu(
        self, user_input: dict[str, Any], step_id: str | None = None, *, answered: Mapping[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Persist one page, then stay in the dialog or close it (#100).

        The default is the section menu: changing settings in two sections
        used to mean opening the dialog, saving, watching it close, and
        opening it again. The write goes through immediately -- an
        ``async_update_entry`` the whole integration reacts to at once,
        exactly as a save-and-close always did -- and never a deferral
        keyed on flow liveness, whose leaked flow ids would suppress
        reloads permanently (the silent-save failure this project has
        been bitten by once already; see the issue for the design that
        was rejected).

        The after-save choice is read here and stripped before the merge,
        so it can never persist. The page returns to the menu listing it:
        ``step_id``, else ``cur_step`` -- set by ``async_show_form`` on
        every render -- names the page. ``answered`` is stored as it is:
        an answer that equals the shipped default is still an answer.
        """
        user_input = _omit_unstored_defaults(
            _omit_unstored_computed(
                _flatten_section_input(dict(user_input)),
                self._current,
                self.hass,
            ),
            self._current,
        )
        user_input.update(answered or {})
        choice = user_input.pop(CONF_AFTER_SAVE, AFTER_SAVE_MENU)
        if choice == AFTER_SAVE_CLOSE:
            return self._save(user_input)
        options = _merge_options(self._entry.options, user_input)
        # An identity slot edited here is the plant's identity too
        # (D10-s1-01), exactly as the reconfigure step re-derives it.
        self.hass.config_entries.async_update_entry(
            self._entry,
            options=options,
            **identity_update(self.hass, self._entry, options=options),
        )
        return await settings_index.parent_menu(
            self, _MENU_NODES, step_id or (getattr(self, "cur_step", None) or {}).get("step_id"))

    #: What each page's last form was drawn from: after a refusal, not the stored config.
    _rendered: Mapping[str, dict[str, Any]] = {}

    async def _page(
        self, step_id: str, user_input: dict[str, Any] | None, *, placeholders: Mapping[str, str] | None = None
    ) -> ConfigFlowResult:
        """One options page: save the submit, or show the form.

        The submit, ``section()`` groups lifted, runs the page's row of
        ``_SAVES``; a refusal re-renders the form with what was typed rather
        than with the stored values the user was changing.
        """
        errors: dict[str, str] = {}
        current = stored = self._current
        saved: dict[str, Any] = {}
        if user_input is not None:
            flat = _store_emptied(_flatten_section_input(user_input), step_id, current, self._rendered.get(step_id, current))
            errors, saved = await _SAVES[step_id](self, step_id, flat, current)
            if not errors:
                return await self._save_or_menu(saved, step_id)
            current = {**current, **saved}
        self._rendered = {**self._rendered, step_id: current}
        if step_id in _COMBI_STORE_PAGES:
            placeholders = {**(placeholders or {}), **_combi_store_placeholders(self.hass, saved, stored)}
        if step_id in settings_index.LEARNED_PAGES:
            placeholders = {**(placeholders or {}), "learned_note": settings_index.learned_note(self.hass, self._entry, step_id, two_zone=two_zone_from_config(current))}
        return self.async_show_form(
            step_id=step_id,
            errors=errors,
            description_placeholders=placeholders,
            data_schema=_page_schema(step_id, self._shown(current), self.hass),
        )

    async def _thermal_model_page(
        self, step_id: str, user_input: dict[str, Any] | None
    ) -> ConfigFlowResult:
        """One of the split thermal_model pages, with the building-preset
        warning; neither page carries the questionnaire's switch, so the
        stored config answers it."""
        return await self._page(step_id, user_input, placeholders={
            "preset_warning": _building_preset_warning(self.hass, self._current)})

    @property
    def _assistant_ctx(self) -> assistant_flow.FlowContext:
        return assistant_runtime()

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the top-level options menu, or open a staged assistant proposal."""
        if user_input is None and (staged := self._pop_staged()) is not None:
            return await self._open_staged_assistant(staged)
        return await settings_index.show_menu(self, _MENU_NODES, _INIT)

    async def _parent_menu(self, step_id: str) -> ConfigFlowResult:
        """The menu listing ``step_id``: where a page left unsaved returns."""
        return await settings_index.parent_menu(self, _MENU_NODES, step_id)

    # One step per submenu of ``_MENU_NODES``, and the Back entry they end with.
    async_step_menu_overview_setup = settings_index.menu_step(_MENU_NODES, _OVERVIEW)
    async_step_menu_comfort_hot_water = settings_index.menu_step(_MENU_NODES, _COMFORT)
    async_step_menu_hot_water_hardware = settings_index.menu_step(_MENU_NODES, _HOT_WATER_KIT)
    async_step_menu_savings_energy = settings_index.menu_step(_MENU_NODES, _SAVINGS)
    async_step_menu_grid = settings_index.menu_step(_MENU_NODES, _GRID)
    async_step_menu_heating_building = settings_index.menu_step(_MENU_NODES, _HEATING)
    async_step_menu_thermal_model = settings_index.menu_step(_MENU_NODES, _THERMAL)
    async_step_menu_sensors = settings_index.menu_step(_MENU_NODES, _SENSORS)
    async_step_menu_learning_system = settings_index.menu_step(_MENU_NODES, _LEARNING)
    async_step_back = settings_index.back_step(_MENU_NODES)

    # #4244: the cross-page view of these pages is ``settings_index``'s.
    async_step_find_setting = settings_index.find_step(_OPTION_PAGES, _page_schema)
    async_step_all_settings = settings_index.text_step(_MENU_NODES, _page_schema)
    async_step_zone_groups = zone_flow.groups_step
    async_step_zone_group = zone_flow.zone_group_step

    async def async_step_setup_overview(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Item 32: a read-only picture of the configured system, from the
        ``describe_setup`` the card's setup page draws, empty slots included.
        """
        if user_input is not None:
            return await self._parent_menu("setup_overview")
        # Read-only: no after-save choice, because this page saves nothing
        # -- offering the choice here would be a button that lies. It carries
        # no registry rows for the same reason.
        return await _setup_overview_form(self, self._current)

    async def async_step_factory_reset(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """R10-FACTORY-RESET: unconfirmed, back to the menu with nothing changed;
        confirmed, the reset runs and closes the dialog, saying whether it applied."""
        if user_input is None:
            return self.async_show_form(step_id="factory_reset", data_schema=_FACTORY_RESET_SCHEMA)
        if not user_input.get("confirm"):
            return await self._parent_menu("factory_reset")
        if (coord := getattr(self._entry, "runtime_data", None)) is None:
            return self.async_abort(reason="factory_reset_not_loaded")
        from .coordinator import async_factory_reset

        done = await async_factory_reset(coord, user_input["scope"])
        return self.async_abort(reason="factory_reset_done" if done else "factory_reset_not_applied")

    async def async_step_quick_setup(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The quick-setup questions over an existing entry (#1258).

        The page the initial flow shows after its second screen, through the
        same mapping onto the entry's existing option keys. What a submit
        writes, and when it writes nothing, is ``quick_setup.reanswer``'s.

        The device pre-fill does not run here: the entry's entity slots are
        already answered, so it could only suggest over deliberate
        configuration. It has its own page on the first menu.
        """
        if user_input is not None:
            # ``after_save`` is a routing choice, not a question: it is taken out
            # before the answers reach the mapping and handed back to the save.
            answers = {key: value for key, value in user_input.items() if key != CONF_AFTER_SAVE}
            routing = {key: value for key, value in user_input.items() if key == CONF_AFTER_SAVE}
            if (written := quick_setup.reanswer(answers, self._current, _QUESTIONNAIRE_DEFAULTS, same_setting)) is not None:
                derived, answered = written
                _, derived = emitters.answered_emitters(derived, self._current, two_zone_from_config({**self._current, **derived}))
                return await self._save_or_menu({**derived, **routing}, answered=answered)
            if routing.get(CONF_AFTER_SAVE) == AFTER_SAVE_CLOSE:
                return self._save({})
            return await self._parent_menu("quick_setup")
        return self.async_show_form(
            step_id="quick_setup",
            data_schema=_options_schema(dict(_quick_setup_schema(self._current, suggest_stored=True).schema)),
        )

    # Which Home Assistant entities the optimizer reads.
    async_step_entities = _registry_step("entities")

    async def _entities_errors(
        self, submit: dict[str, Any], current: dict[str, Any]
    ) -> dict[str, str]:
        """The price entity must be named, and a newly chosen one must read.

        Judged over what would be stored: a cleared entity reaches here as
        ``None`` (``_clear_absent``).
        """
        view = {**current, **submit}
        error = price_entity_error(self.hass, view, current) if _reads_price_entity(view) else None
        return {CONF_PRICE_ENTITY: error} if error else {}

    # Solar, power and compressor frequency sensors.
    async_step_entities_metering = _registry_step("entities_metering")

    async def _metering_errors(self, submit: dict[str, Any], current: dict[str, Any]) -> dict[str, str]:
        return {**_freq_range_errors(submit, current), **freq_control.mode_errors(submit, current)}

    async_step_entities_pump = _registry_step("entities_pump")

    async_step_rooms = _registry_step("rooms")

    # How warm the house should be, and when.
    async_step_comfort = _registry_step("comfort")

    async def _comfort_errors(
        self, submit: dict[str, Any], current: dict[str, Any]
    ) -> dict[str, str]:
        return comfort_band.errors(submit, current)

    # When hot water is needed and how hot it has to be.
    async_step_hot_water = _registry_step("hot_water", lambda _hass, _stored: _WINDOW_PLACEHOLDERS)

    async def _hot_water_errors(
        self, submit: dict[str, Any], current: dict[str, Any]
    ) -> dict[str, str]:
        errors: dict[str, str] = {}
        for key in (CONF_DHW_WINDOWS, CONF_HOLIDAY_DHW_WINDOWS):
            problem = dhw_spec_problem(submit.get(key) or "")
            if problem is not None:
                errors[key] = problem
        # #1260: each revealed per-day field gets the ordinary verdicts
        # plus the selector refusal, on its own key.
        errors.update(_dhw_day_field_errors(submit))
        if not errors and _dhw_min_too_close(submit, current):
            errors[CONF_DHW_MIN_TEMP] = "dhw_min_too_close"
        if not errors and (fault := _combi_store_fault(submit, current)):
            params = ThermalParameters.from_config({**current, **submit})
            errors[CONF_DHW_MIN_TEMP if _combi_store_needs(params) > params.dhw_setpoint else CONF_DHW_SETPOINT] = fault
        return errors or _off_window_errors(submit, current)

    # Tank size, inlet water, advanced DHW learning and the pump's switch.
    async_step_hot_water_tank = _registry_step("hot_water_tank")

    async def _disinfection_errors(
        self, submit: dict[str, Any], current: dict[str, Any]
    ) -> dict[str, str]:
        """#1067: control writes the pump's disinfection switch, so it is refused
        without one -- judged over what would be stored, so clearing the switch
        under a stored control mode is refused too."""
        errors: dict[str, str] = {}
        merged = {**current, **submit}
        if merged.get(CONF_DHW_DISINFECTION_MODE) == FREQ_MODE_CONTROL and not merged.get(
            CONF_DHW_DISINFECTION_SWITCH_ENTITY
        ):
            errors[CONF_DHW_DISINFECTION_MODE] = "disinfection_control_needs_entity"
        if fault := _combi_store_fault(submit, current):
            errors[CONF_DHW_TANK_VOLUME if fault == "combi_needs_store" else CONF_DHW_INLET_TEMP] = fault
        return errors

    async_step_hot_water_pumps = _registry_step("hot_water_pumps")

    # The heating system's plumbing: everything between the heat sources and
    # the emitters -- the mixing valve, the buffer tank as a store, and the
    # wood-furnace tank with its probes. Windows, wind and rain live on
    # *Building type and emitters* instead.
    async_step_building = _registry_step("building")

    async def _plumbing_errors(
        self, submit: dict[str, Any], current: dict[str, Any]
    ) -> dict[str, str]:
        """The write-target kind (#398), the flow-curve lift (#1067) and the hybrid source's layout (D7), validated
        rather than trusted: "flow" asks for the flow curve `_command_valve_target`
        reuses from the two-zone model, so selecting it without that model is an
        error instead of a save silently skipped every write cycle."""
        errors: dict[str, str] = {}
        merged = {**current, **submit}
        params = ThermalParameters.from_config(merged)
        if (submit.get(CONF_MIXING_VALVE_WRITE_TARGET_KIND) == mixing_valve.WRITE_TARGET_FLOW
                and not params.two_zone_enabled):
            errors[CONF_MIXING_VALVE_WRITE_TARGET_KIND] = "flow_target_needs_two_zone"
        elif submit.get(CONF_FLOW_CURVE_COP_ENABLED) and mixing_valve.is_throttling(merged.get(CONF_MIXING_VALVE_MODE)):
            # #1067: behind a throttling valve the tank temperature is already
            # the priced flow; the model refuses the curve lift there too, so
            # saving it would be a switch that does nothing.
            errors[CONF_FLOW_CURVE_COP_ENABLED] = "flow_curve_needs_direct_plant"
        if fault := _combi_store_fault(submit, current):
            errors[CONF_COMBI_STORE if fault == "combi_needs_store" else CONF_BUFFER_MAX_TEMP] = fault
        if refused := hy.refusal(merged):
            errors[CONF_HYBRID_SOURCE_ENABLED] = refused  # D7 (#4001)
        errors.update(rs.refusal(merged))
        return errors

    @staticmethod
    def _building_finish(cleaned: dict[str, Any], merged: dict[str, Any], stored: dict[str, Any]) -> dict[str, Any]:
        """The wood flag, then the combi and room-source preset pre-fills."""
        filled = _combi_store_finish(_combi_preset_fill(HeatPumpOptimizerOptionsFlow._building_wood_flag(cleaned, merged), stored))
        return _room_source_preset_fill(filled, stored)

    @staticmethod
    def _building_wood_flag(cleaned: dict[str, Any], merged: dict[str, Any]) -> dict[str, Any]:
        """The wood block's rows carry ``when=wood_furnace_on``, so one predicate
        decides both what the page rendered and what its save may clear, over
        the submission merged onto the stored config."""
        if wood_furnace_on(merged):
            cleaned[CONF_WOOD_FURNACE_ENABLED] = True
        elif CONF_WOOD_FURNACE_ENABLED in cleaned:
            cleaned[CONF_WOOD_FURNACE_ENABLED] = bool(cleaned[CONF_WOOD_FURNACE_ENABLED])
        return cleaned

    async def async_step_thermal_model(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The raw numeric thermal model, previously settable only at setup.

        A wrong ``heat_pump_max_power`` or zone split could until now only be
        fixed by deleting the integration and starting over — losing every
        learned parameter with it. This page surfaces those numbers.

        The presence hazard: ``two_zone_enabled`` and ``dhw_enabled`` are not
        flags but *inferences* from whether their keys exist at all
        (``ThermalParameters.from_config``), so a ``vol.Optional`` with a
        default would write that default on any untouched save and silently
        flip a legacy single-zone entry to two-zone. Every row on this page is
        therefore ``_SUGGESTED``: a stored value is offered back but not
        defaulted — writing the same value again is a no-op — and a field
        without one renders empty; an empty box is omitted from
        ``user_input`` and never saved.
        """
        return await self._thermal_model_page("thermal_model", user_input)

    async def async_step_thermal_model_zones(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Two-zone split and solar orientation."""
        return await self._thermal_model_page("thermal_model_zones", user_input)

    async_step_tuning = _registry_step("tuning")

    # Heat-curve offset control: ECL110 over MQTT, or a number entity.
    async_step_heat_curve = _registry_step("heat_curve")

    # The building in terms a homeowner can answer: what the house is made of,
    # roughly when it was built and what the heat comes out of, from which
    # ``_preset_save`` derives the kWh/°C nobody knows. Enabled, it overwrites
    # the numbers on *House and heating system*, which stays available for
    # anyone with a real energy declaration.
    async_step_building_preset = _registry_step("building_preset")

    # Peak capacity tariff hours and pricing.
    async_step_grid = _registry_step("grid", _fee_placeholders)

    async def _peak_tariff_errors(
        self, submit: dict[str, Any], _current: dict[str, Any]
    ) -> dict[str, str]:
        errors: dict[str, str] = {}
        if not grid_fee.valid_months_spec(submit.get(CONF_PEAK_TARIFF_MONTHS, "")):
            errors[CONF_PEAK_TARIFF_MONTHS] = "invalid_peak_months"
        if not is_valid_spec(submit.get(CONF_PEAK_TARIFF_HOURS, "")):
            errors[CONF_PEAK_TARIFF_HOURS] = "invalid_peak_hours"
        return errors

    # Main fuse, peak guards and the pump's silent-mode window.
    async_step_grid_connection = _registry_step("grid_connection", lambda _hass, _current: _WINDOW_PLACEHOLDERS)

    async def _silent_window_errors(
        self, submit: dict[str, Any], _current: dict[str, Any]
    ) -> dict[str, str]:
        problem = dhw_spec_problem(submit.get(CONF_SILENT_MODE_WINDOWS, ""))
        if problem == DHW_ERROR_TOO_SHORT:
            problem = "silent_mode_window_too_short"
        return {CONF_SILENT_MODE_WINDOWS: problem} if problem else _silent_floor_errors(submit, _current, CONF_SILENT_MODE_FRACTION)

    # Transfer fees and contract shadow price.
    async_step_grid_fees = _registry_step("grid_fees", _fee_placeholders)

    async def _grid_fee_errors(self, submit: dict[str, Any], current: dict[str, Any]) -> dict[str, str]:
        errors = live_price_errors(self.hass, submit, current, CONF_GRID_FEE_ENTITY, grid_fee.reads_entity)
        currency = figure_currency(self.hass, price_feed(current), adopted_currency(getattr(self, "_entry", None)))
        if (fee_problem := grid_fee.spec_problem(submit.get(CONF_GRID_FEE_RULES, ""), currency)) is not None:
            errors[CONF_GRID_FEE_RULES] = fee_problem
        return errors

    async def async_step_scenario_savings(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show and persist the counterfactual Scenario savings options page."""
        return cast("ConfigFlowResult", await scenario_offer.run_options_scenario_step(self, user_input, _flatten_section_input))

    async_step_solar_pv = _registry_step("solar_pv")

    async_step_away = _registry_step("away")

    # Watchdogs and the opt-in learning features. This page declares no
    # ``_STORED`` row, so ``_clear_absent`` nulls nothing here: a clearing loop
    # once left on it wrote ``None`` over the building page's external-heat
    # entity on every save (#542).
    async_step_learning = _registry_step("learning")

    async_step_learning_features = _registry_step("learning_features")

    #: The preview a first submit of the pre-fill page computed: the prefix to
    #: store with the save (None when it found nothing, so nothing is written),
    #: the suggested keys the preview shows, and what the page says about them.
    _prefill: tuple[str | None, tuple[str, ...], dict[str, str]] | None = None

    #: The offer switch as the first submit posted it (#1067 W1067-POST1).
    #: It renders on that first form, beside the prefix row, and the preview
    #: that follows shows only suggested keys -- so the choice is carried here
    #: rather than through a schema that does not present it. None means the
    #: page is being opened afresh; the save then writes what the switch was
    #: set to, and omits it as an unchanged default when it was left off.
    _prefill_offer: bool | None = None

    def _shown(self, current: dict[str, Any]) -> dict[str, Any]:
        """``current`` for rendering only, never saved: money fields read the adopted code."""
        return {**current, ADOPTED_KEY: adopted_currency(self._entry)}

    def _prefill_phase_one(self, current: dict[str, Any]) -> vol.Schema:
        """The page's first form: the device pick above the Modbus prefix row."""
        return vol.Schema({
            **_prefill_device_schema(),
            **_page_schema("modbus_prefill", current, self.hass, include_after_save=False).schema,
        })

    def _prefill_form(
        self, schema: vol.Schema, notes: dict[str, str], errors: dict[str, str]
    ) -> ConfigFlowResult:
        """The options flow's pre-fill page (``_prefill_page``)."""
        return _prefill_page(self, "modbus_prefill", schema, notes, errors)

    async def _prefill_refused(
        self, user_input: dict[str, Any], current: dict[str, Any], notes: dict[str, str], error: str
    ) -> ConfigFlowResult:
        """A first submit whose source suggests nothing: refused on the page
        rather than opened as an empty form (D4-s2-02).

        The offer switch is on this form alone, so a submit that names no
        source and changed the switch is saved; otherwise it stays as posted.
        """
        posted = {key: value for key, value in user_input.items() if key != _PREFILL_DEVICE}
        shown = {CONF_MODBUS_PREFILL_PREFIX: DEFAULT_MODBUS_PREFILL_PREFIX, CONF_PREFILL_OFFER: DEFAULT_PREFILL_OFFER, **current}
        changed = {key for key in (CONF_MODBUS_PREFILL_PREFIX, CONF_PREFILL_OFFER) if posted.get(key, shown[key]) != shown[key]}
        if changed == {CONF_PREFILL_OFFER} and not user_input.get(_PREFILL_DEVICE):
            return await self._save_or_menu(posted)
        return self._prefill_form(self._prefill_phase_one({**current, **posted}), notes, {"base": error})

    async def async_step_modbus_prefill(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Suggest option values from a GCHV heat pump's Modbus package (#1067).

        One page, submitted twice. The first submit says where to read the
        pump from -- a heat-pump device, or the Modbus package's entity-id
        prefix -- and opens a preview of what that source suggests
        (``modbus_prefill.infer``, fed by ``device_prefill.resolve`` or
        ``modbus_prefill.candidates``); the second saves what the user kept
        of it, dropping every field left blank, under the refusals of the
        pages those keys live on. Opening the page again starts over.

        A picked device wins over a typed prefix. Both routes stay: a
        Modbus YAML package's sensors have a unique id and no device, so no
        device route ever reaches them (#1067 W1067-G7b-1). A device no
        source table proves is read by entity name, and the page says so
        (#1067 W1067-G7b-3): the description lists every role that came from
        a name rather than from published definitions, and asks the user to
        check them before saving.
        """
        current = self._current
        if user_input is None:
            self._prefill = None
            self._prefill_offer = None
            return self._prefill_form(self._prefill_phase_one(current), modbus_prefill.notes({}), {})
        if self._prefill is None:
            # The offer switch is posted here, on the same form as the device
            # pick, and saved by the second submit below -- this one only
            # opens the preview, and nothing on this page is written yet.
            self._prefill_offer = user_input.get(CONF_PREFILL_OFFER)
            device_id = user_input.get(_PREFILL_DEVICE)
            sourced: dict[str, str] = {}
            if device_id:
                # The device route (#1067 W1067-G7b-1): a source table for the
                # integration that owns the device's entities replaces the
                # prefix resolver, and W1067-G7b-3's fallback fills the roles
                # that table left empty. Nothing after this differs, and the
                # page is told which of the two answered for each role.
                prefix = None
                resolution, sourced = _device_source(self.hass, str(device_id))
                resolved = resolution.roles
            else:
                prefix = str(
                    user_input.get(CONF_MODBUS_PREFILL_PREFIX)
                    or DEFAULT_MODBUS_PREFILL_PREFIX
                )
                resolved = modbus_prefill.candidates(prefix)
            snap = modbus_prefill.snapshot(self.hass.states.get, resolved)
            suggested = _suggestions(snap, current)
            notes = {**modbus_prefill.notes(snap), **sourced}
            if not suggested:
                return await self._prefill_refused(
                    user_input, current, notes,
                    "prefill_nothing_suggested" if snap or not device_id else "prefill_device_unreadable")
            self._prefill = (prefix if snap else None, tuple(suggested), notes)
            return self._prefill_form(_prefill_schema(suggested, suggested, current), notes, {})
        matched_prefix, keys, notes = self._prefill
        saved = {
            key: value
            for key, value in _flatten_section_input(user_input).items()
            if value not in (None, "")
        }
        errors = _prefill_errors(saved, current)
        if errors:
            figures = _combi_store_placeholders(self.hass, saved, current)
            return self._prefill_form(_prefill_schema(keys, saved, current), {**notes, **figures}, errors)
        if self._prefill_offer is not None:
            # Carried from the first submit, and written with the rest of what
            # the page keeps: an off switch left off is an unchanged default
            # and is dropped by ``_omit_unstored_defaults`` (#1107).
            saved[CONF_PREFILL_OFFER] = self._prefill_offer
        self._prefill = None
        self._prefill_offer = None
        if matched_prefix is not None:
            saved[CONF_MODBUS_PREFILL_PREFIX] = matched_prefix
        saved.update(dhw_windows_save_updates(saved, current, explicit=True))
        return await self._save_or_menu(saved)


setup_page.bind_steps(HeatPumpOptimizerOptionsFlow, _MENU_NODES, _OPTION_FIELDS, _thermal_check)

def _hot_water_finish(cleaned: dict[str, Any], merged: dict[str, Any], stored: dict[str, Any]) -> dict[str, Any]:
    """Warn on legionella ceiling and enable DHW when windows change (#4433)."""
    _warn_legionella_ceiling(cleaned, merged, stored)
    cleaned.update(dhw_windows_save_updates(_omit_unstored_defaults(cleaned, stored), stored))
    return cleaned


async def _pv_forecast_errors(flow: Any, submit: dict[str, Any], stored: dict[str, Any]) -> dict[str, str]:
    from . import pv_forecast
    return live_price_errors(
        flow.hass, submit, stored, CONF_PV_EXPORT_PRICE_ENTITY, lambda cfg: bool(cfg.get(CONF_PV_ENABLED, DEFAULT_PV_ENABLED)),
    ) or await pv_forecast.save_errors(flow.hass, submit[CONF_PV_FORECAST_ENTITIES] if CONF_PV_FORECAST_ENTITIES in submit else stored.get(CONF_PV_FORECAST_ENTITIES))

#: Every option page's save sequence (``_Prepare``): the registry sequence
#: with the page's own check and finish, the two thermal pages', the
#: questionnaire's. A page's save runs through its row here and nothing else;
#: ``HeatPumpOptimizerOptionsFlow._page`` reads it.
_SAVES: Final[dict[str, _Prepare]] = {
    "entities": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._entities_errors),
    "entities_metering": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._metering_errors),
    "entities_pump": partial(_registry_save, check=_fault_text_errors),
    "rooms": partial(_registry_save, check=_room_list_errors),
    "comfort": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._comfort_errors),
    "hot_water": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._hot_water_errors, finish=_hot_water_finish),
    "hot_water_tank": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._disinfection_errors),
    "hot_water_pumps": _registry_save,
    "building": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._plumbing_errors, finish=HeatPumpOptimizerOptionsFlow._building_finish),
    "thermal_model": _thermal_save,
    "thermal_model_zones": _thermal_save,
    "zone_groups": zone_flow.save_suggested,
    "tuning": _registry_save,
    "heat_curve": partial(_registry_save, check=lambda flow, submit, stored: _heat_curve_errors(flow.hass, submit, stored)),
    "building_preset": _preset_save,
    "grid": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._peak_tariff_errors, finish=_peak_window_as_int),
    "grid_connection": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._silent_window_errors),
    "grid_fees": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._grid_fee_errors, finish=_apply_dso_catalog),
    "scenario_savings": partial(_registry_save, check=lambda flow, submit, stored: scenario_offer.async_validate_scenario_input(flow, submit, stored)),
    "solar_pv": partial(_registry_save, check=_pv_forecast_errors),
    "away": _registry_save,
    "learning": _registry_save,
    "learning_features": _registry_save,
}


def assistant_runtime() -> assistant_flow.FlowContext:
    """Flow tables and schema builders passed to ``assistant_flow`` and ``services``."""
    return assistant_flow.FlowContext(
        option_pages=_OPTION_PAGES, option_fields=_OPTION_FIELDS, page_rows=_page_rows,
        page_schema=_page_schema, prefill_fields=_prefill_fields, options_schema=_options_schema,
        saves=_SAVES, optional_entity_keys=_FLOW_OPTIONAL_ENTITY_KEYS, in_force=_in_force,
        flatten_input=_flatten_section_input, same_setting=same_setting,
        dynamic_marker=_DYNAMIC, multiline_text=_multiline_text, refusal_figures=_combi_store_placeholders,
    )
