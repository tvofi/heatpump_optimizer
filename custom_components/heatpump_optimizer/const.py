"""Constants for Heat Pump Cost Optimizer."""
from __future__ import annotations

import math
import sys
import re
from numbers import Real
from typing import Any, Final, NamedTuple, overload

DOMAIN: Final = "heatpump_optimizer"
#: Entity ids that name a household member (a person, or a device_tracker,
#: which away.py reads as one) or a household calendar, anywhere in a string:
#: the away presence and holiday options hold them, and an input problem echoes
#: them. Diagnostics redacts them (R9-UX-7, #1795), the replay half too (#2271).
PRIVATE_ENTITY_ID: Final = re.compile(r"\b(?:person|device_tracker|calendar)\.[a-z0-9_]+")

# Schema version of the config entry. Bump when stored keys change in a way
# that needs migrating, and handle it in ``async_migrate_entry``.
CONFIG_ENTRY_VERSION: Final = 7
# The minor version: 2 stores each key in its one place (``entry_config.placed``).
# 3 moves price_source, tibber_token and weather_entity into entry.data (#4505).
# 4 migrates dhw_combi_tank_enabled to combi_store as two ordinary tanks (R12-OWNER-COMBI-LAYERED).
# 5 marks a comfort weight set before comfort was priced per currency (#5184).
# Minor, so a release that knows only 7.1 still loads the entry: it refuses only
# a newer major, and reads ``{**data, **options}``, which placing leaves equal.
CONFIG_ENTRY_MINOR_VERSION: Final = 5

# How many intervals the forecast-accuracy ring keeps, and the cap on the
# tariff's whole-house samples and the store's accuracy domain. At the default
# 30-minute optimization interval this is a fortnight, which is long enough to
# see a seasonal bias emerge without keeping an unbounded amount of state in
# memory.
HISTORY_LENGTH: Final = 672

# Configuration keys
CONF_TIBBER_TOKEN: Final = "tibber_token"
#: A digest of the Tibber user the prices came from: no setting, the cycle writes it (``tibber.account_of``).
CONF_TIBBER_ACCOUNT: Final = "tibber_account"
CONF_PRICE_SOURCE: Final = "price_source"
PRICE_SOURCE_TIBBER: Final = "tibber"
PRICE_SOURCE_ENTITY: Final = "entity"
PRICE_SOURCES: Final = (PRICE_SOURCE_TIBBER, PRICE_SOURCE_ENTITY)
DEFAULT_PRICE_SOURCE: Final = PRICE_SOURCE_TIBBER
CONF_PRICE_ENTITY: Final = "price_entity"
CONF_PRICE_VAT: Final = "price_vat"
DEFAULT_PRICE_VAT: Final = 1.0
CONF_PRICE_SURCHARGE: Final = "price_surcharge"
DEFAULT_PRICE_SURCHARGE: Final = 0.0
CONF_WEATHER_ENTITY: Final = "weather_entity"
CONF_INDOOR_TEMP_ENTITY: Final = "indoor_temp_entity"
CONF_OUTDOOR_TEMP_ENTITY: Final = "outdoor_temp_entity"
CONF_HEAT_PUMP_SWITCH_ENTITY: Final = "heat_pump_switch_entity"

# Two-zone sensor configuration
CONF_SOLAR_RADIATION_ENTITY: Final = "solar_radiation_entity"
CONF_FLOOR_RETURN_TEMP_ENTITY: Final = "floor_return_temp_entity"
# A real thermometer in the lower zone, if the house has one.
#
# Without it the lower zone's *room* temperature is inferred as the floor return
# temperature plus 0.5 K -- a water temperature standing in for an air
# temperature, typically 3-9 K too warm. That value is judged against the same
# comfort bounds as the upper floor, so the zone reads as permanently
# overshooting and the optimizer under-heats the one room it cannot see.
CONF_LOWER_FLOOR_TEMP_ENTITY: Final = "lower_floor_temp_entity"
# A list of room thermometers, climate or sensor entities (#3616); optional.
CONF_ROOM_TEMPERATURE_ENTITIES: Final = "room_temperature_entities"
# The house as indexed zone groups (``zone_groups``); absent, one zone or two floors.
CONF_ZONE_GROUPS: Final = "zone_groups"
# Opt-in: a room short of its own target raises the planned comfort floor.
CONF_ROOM_LIFT_ENABLED: Final = "room_lift_enabled"
DEFAULT_ROOM_LIFT_ENABLED: Final = False

# Solar irradiance forecast source.
#
# Most Home Assistant weather integrations do not publish irradiance at all, so
# the default path leaves the model with no solar gain to plan against. Open-
# Meteo exposes a free global horizontal irradiance forecast that needs only a
# coordinate, so it can be used instead of (or alongside) a local sensor.
CONF_SOLAR_FORECAST_SOURCE: Final = "solar_forecast_source"
CONF_SOLAR_LOCATION: Final = "solar_location"
#: The keys that carry a home location, at any depth: the solar-forecast
#: location whole, and a coordinate anywhere else. No part of one leaves the
#: instance in a diagnostics download, its debug bundle's replay half included.
LOCATION_KEYS: Final = frozenset({CONF_SOLAR_LOCATION, "latitude", "longitude"})

SOLAR_SOURCE_WEATHER: Final = "weather"
SOLAR_SOURCE_OPEN_METEO: Final = "open_meteo"
SOLAR_SOURCES: Final = (SOLAR_SOURCE_WEATHER, SOLAR_SOURCE_OPEN_METEO)
DEFAULT_SOLAR_FORECAST_SOURCE: Final = SOLAR_SOURCE_WEATHER

# Forward-looking irradiance. The satellite API is archive-only, so a forecast
# horizon can only come from the regular forecast endpoint.
OPEN_METEO_FORECAST_URL: Final = "https://api.open-meteo.com/v1/forecast"
# Observed (satellite-derived) irradiance for the recent past, which is more
# accurate than the modelled forecast for "what is the sun doing right now".
OPEN_METEO_SATELLITE_URL: Final = "https://satellite-api.open-meteo.com/v1/archive"
OPEN_METEO_SATELLITE_MODEL: Final = "satellite_radiation_seamless"
# Open-Meteo publishes new forecast runs hourly; refreshing faster than this
# spends API quota re-fetching identical numbers.
OPEN_METEO_MIN_REFRESH_MINUTES: Final = 20
OPEN_METEO_TIMEOUT_SECONDS: Final = 15
# How stale an observed satellite sample may be and still count as "now".
OPEN_METEO_OBSERVED_MAX_AGE_MINUTES: Final = 90

# DHW sensor configuration
CONF_DHW_TEMP_ENTITY: Final = "dhw_temp_entity"

# --- Measured electrical draw (item 6) -------------------------------------
#
# ``CONF_HEAT_PUMP_MAX_POWER`` / ``CONF_HEAT_PUMP_MIN_POWER`` are nameplate limits, and the
# "Recommended Power" sensor publishes what the optimizer is *commanding*.
# Neither is a measurement. An optional real power entity closes that gap: it
# makes COP observable, lets predicted cost be checked against reality, and
# gives the external-heat-source detector its cleanest signal ("the tank is
# heating while the compressor draws nothing").
CONF_POWER_ENTITY: Final = "heat_pump_power_entity"
# Optional cumulative energy meter (kWh). Integrating power over a coarse
# polling interval loses short compressor runs entirely, so a real meter is
# preferred for cost accounting when one exists.
CONF_ENERGY_ENTITY: Final = "heat_pump_energy_entity"
# Optional cumulative delivered-heat meter (kWh, #2261): the heat over a span,
# cycling included, where a thermal power entity is one instant's reading.
# It outranks that entity and the flow meter (``flow_meter.read_heat_output_kw``),
# and with the energy meter beside it makes COP heat over electricity.
CONF_HEAT_ENERGY_ENTITY: Final = "heat_pump_heat_energy_entity"
# Whole-house load, needed for a capacity tariff (the peak is metered at the
# house connection, not at the heat pump) and for PV surplus.
CONF_HOUSE_POWER_ENTITY: Final = "house_power_entity"

# --- What the pump itself says it is doing (v5.3.0) ------------------------
#
# Four optional signals published by heat-pump integrations — the Tuya
# `tuya_heat_pump` custom integration is the one this was built against, but
# nothing here is Tuya-specific: any integration exposing the same four ideas
# fits, and each slot is filled independently.
#
# All four are READ ONLY. The optimizer never writes the operating mode; the
# mode is evidence about what the pump can currently deliver, not a lever.
#
#   * Operating mode. A pump in a cooling or hot-water-only mode cannot serve
#     space heating however good the price is, and one in a heating-only mode
#     cannot make hot water. Planning either is planning heat that will not
#     arrive. See `pump_mode.py` for the vocabulary.
#   * Defrosting. A reversing cycle spends compressor power putting heat INTO
#     the outdoor coil; the interval's electricity bought no room heat at all.
#   * Online. The one signal that closes a real gap in cloud mode — see the
#     horizon comment below.
#   * Fault. Non-zero means the unit is reporting a problem. This slot is
#     read as a flag; the codes themselves come from the fault-text slot
#     below, which only ``fault_log.py`` reads.
CONF_HEAT_PUMP_MODE_ENTITY: Final = "heat_pump_mode_entity"
CONF_HEAT_PUMP_DEFROST_ENTITY: Final = "heat_pump_defrost_entity"
CONF_HEAT_PUMP_DUTY_ENTITY: Final = "heat_pump_duty_entity"  # the duty under way, ``pump_mode.served_duty``
CONF_HEAT_PUMP_ONLINE_ENTITY: Final = "heat_pump_online_entity"
CONF_HEAT_PUMP_FAULT_ENTITY: Final = "heat_pump_fault_entity"
#: The pump's fault-description entities (R11-OWNER-FAULT-TEXT): 1 to
#: ``FAULT_TEXT_ENTITIES_MAX`` sensors whose state is ``OK`` or a comma list of
#: codes -- the Tuya integration's "Fault Description", the GCHV package's four
#: "HP Alarm bitmap" sensors. Options-only; the options step enforces the cap,
#: which a multiple entity selector does not.
CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: Final = "heat_pump_fault_text_entities"
FAULT_TEXT_ENTITIES_MAX: Final = 4

# --- What the pump's own electric heat and its night mode are doing --------
#
# Three more optional read-only slots, in the same spirit and read through the
# same reader. They exist because `_detect_immersion` infers a resistive
# element from a power meter reading above nameplate x IMMERSION_FACTOR, and
# some pumps publish no power meter at all -- the Rotenso Windmi's Tuya
# surface carries a unit-less demand level, which `inputs.normalize_power_kw`
# correctly refuses -- so that latch can never fire on such an install while
# the pump's own two heaters are exactly the "different appliance on the same
# meter" it models. Nothing here is Tuya-specific: any integration publishing
# the same three ideas fits, and each slot is filled independently.
#
#   * Space backup heater. A resistive element in the space-heating circuit.
#     Its kilowatts are real heat into the house, so the plant-wide learners
#     keep running; what is wrong is the ELECTRICAL attribution, which is
#     precisely the immersion latch's contract.
#   * DHW tank booster. The same element on the hot-water side, and the one
#     whose starts say the tank keeps arriving late.
#   * Capacity limited. Night/silent mode: the unit runs at a reduced
#     compressor frequency, so the efficiency and capacity it shows are not
#     the ones it would show unconstrained.
CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY: Final = "heat_pump_backup_heater_entity"
CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY: Final = "heat_pump_dhw_booster_entity"
#: Whether an electric heater without a signal of its own is on the power
#: meter: "yes", "no", or absent, never answered (``setup_check.power``).
CONF_HEATER_ON_POWER_METER: Final = "heater_on_power_meter"
HEATER_ON_METER_YES: Final = "yes"
HEATER_ON_METER_NO: Final = "no"
CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: Final = (
    "heat_pump_capacity_limited_entity"
)

# --- The water the pump is actually moving (#1067) -------------------------
#
# Two more optional read-only slots, on the same page, read through the same
# reader. ``ThermalModel.compute_cop`` already takes a ``flow_temp``, but the
# only value ever passed is the buffer tank's, and only while a mixing valve
# throttles (``cop_flow_carnot``). On a direct plant -- a monoblock feeding
# the emitters with no buffer, which is what this hardware is sold into --
# the lift term therefore never applies at all, so the efficiency learner
# attributes the whole commanded-versus-measured ratio to ``cop_scale``
# whatever lift the machine was working at, and that scale then walks with
# the weather.
#
#   * Supply (flow) water temperature. What the pump is sending out.
#   * Return water temperature. What comes back to the pump.
#
# THE TRAP on the return slot, stated again in the field's data_description
# and in docs/configuration.md: this is the PUMP LOOP's return. On a
# direct-to-floor plant that is also the floor loop's return and may already
# be in ``CONF_FLOOR_RETURN_TEMP_ENTITY``, which seeds the slab estimate;
# behind a buffer or a mixing valve it is different water entirely, and
# filling the floor-return slot with it gives a wrong slab.
CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: Final = "heat_pump_supply_temp_entity"
#: The pump's maximum outlet temperature, degC (a machine rating); absent: no ceiling.
CONF_HEAT_PUMP_MAX_OUTLET_TEMP: Final = "heat_pump_max_outlet_temp"
CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: Final = "heat_pump_return_temp_entity"

# Power units the optional entities may report in, normalised to kW. Assuming
# kW because the internal model uses kW misreads a 3000 W draw as 3000 kW.
POWER_UNIT_TO_KW: Final = {
    "W": 0.001,
    "kW": 1.0,
    "MW": 1000.0,
    "mW": 1e-6,
}

#: Water density the flow conversion uses, kg per litre (#2016).
WATER_KG_PER_L: Final = 0.998
#: The heat that warms one litre of water by one kelvin, kWh per litre per K:
#: the package's one value of it (round-11 D7-s3-04). The tank-geometry helpers
#: and ``thermal_model`` read it here rather than the reverse.
WATER_SPECIFIC_HEAT: Final = 0.00116
#: The same heat per kilogram in kJ, for a flow read in kg/s (#2016): derived,
#: never a second value -- a literal 4.186 here read 0.04 % off the tank's.
WATER_CP_KJ_PER_KG_K: Final = WATER_SPECIFIC_HEAT * 3600.0 / WATER_KG_PER_L
#: Flow units the flow meter may report in, normalised to kg/s: a volume rate
#: goes through :data:`WATER_KG_PER_L`. An unlisted unit is no reading, never
#: a guess.
FLOW_UNIT_TO_KG_S: Final = {
    "L/min": WATER_KG_PER_L / 60.0,
    "L/s": WATER_KG_PER_L,
    "L/h": WATER_KG_PER_L / 3600.0,
    "m³/h": WATER_KG_PER_L * 1000.0 / 3600.0,
    "m³/s": WATER_KG_PER_L * 1000.0,
    "kg/s": 1.0,
    "kg/min": 1.0 / 60.0,
    "kg/h": 1.0 / 3600.0,
}

# Temperature units a sensor may report in, as (offset, factor) pairs taking
# the reading to the degC the model works in: (value + offset) * factor. Home
# Assistant converts a device_class:temperature sensor to the instance unit
# system in the state machine, so a US-customary install hands the integration
# the same physical plant in °F (#961); a device-class-less sensor can carry
# the bare spellings some hubs publish. degC is the identity row so a metric
# read passes through unchanged, bit-for-bit.
TEMPERATURE_UNIT_TO_C: Final = {
    "°C": (0.0, 1.0),
    "C": (0.0, 1.0),
    "degC": (0.0, 1.0),
    "°F": (-32.0, 5.0 / 9.0),
    "F": (-32.0, 5.0 / 9.0),
    "degF": (-32.0, 5.0 / 9.0),
    "K": (-273.15, 1.0),
}

# Energy units likewise, as factors taking the reading to kWh. A meter
# reporting Wh was adopted as that many kWh — three orders of magnitude —
# because nothing consulted the unit (#961).
ENERGY_UNIT_TO_KWH: Final = {
    "kWh": 1.0,
    "Wh": 0.001,
    "MWh": 1000.0,
}

# Price units (#1513): the energy half of ``<money>/<energy>`` as the factor
# taking a price per that energy to a price per kWh (the inverse of the
# table above), and the money half's minor units, each a hundredth of the
# major one. An ISO code or one of the symbols is the major unit itself.
PRICE_ENERGY_TO_KWH: Final = {"kwh": 1.0, "mwh": 0.001, "wh": 1000.0}
PRICE_MINOR_UNITS: Final = frozenset(
    {"öre", "ore", "øre", "c", "¢", "ct", "cent", "cents", "snt", "p", "gr"}
)
PRICE_MAJOR_SYMBOLS: Final = frozenset({"kr", "€", "$", "£", "zł"})

# Learned correction to the modelled COP, from measured electrical input
# against modelled thermal output. 1.0 means the COP curve is taken at face
# value. The bounds stop a mis-scaled power entity from destroying the model.
CONF_COP_SCALE: Final = "cop_scale"
DEFAULT_COP_SCALE: Final = 1.0
COP_SCALE_MIN: Final = 0.5
COP_SCALE_MAX: Final = 1.6
# The meter measures electrical input, never delivered heat, so a
# commanded-vs-measured gap is ambiguous: a modest one is efficiency signal,
# a large one means the pump simply is not running the plan (compressor
# limits, cycling, ramp lag) and delivered thermal is unknown. Booking such
# an interval as efficiency wrote tracking error into ``cop_scale`` — and
# from there into every priced plan. Beyond this relative gap the sample is
# discarded as untrustworthy rather than folded (v4.0.5).
COP_TRACKING_ERROR_GATE: Final = 0.3

# --- Input staleness watchdog (item 12) ------------------------------------
#
# Every sensor read is guarded against ``unavailable``/``unknown``, but a dead
# battery or a dropped radio leaves a perfectly valid-looking constant in the
# state machine forever. The optimizer then plans against a fiction, and worse,
# the learners observe a flatline, attribute it to thermal behaviour, and
# persist a corrupted parameter that survives a restart. Fail closed: an
# over-age value is treated as missing, not as data.
CONF_STALENESS_ENABLED: Final = "staleness_watchdog_enabled"
DEFAULT_STALENESS_ENABLED: Final = True
# How much slack to allow on top of the per-input limits, for installs with
# deliberately slow-reporting sensors.
CONF_STALENESS_SCALE: Final = "staleness_max_age_scale"
DEFAULT_STALENESS_SCALE: Final = 1.0
STALENESS_SCALE_MIN: Final = 0.5
STALENESS_SCALE_MAX: Final = 10.0

# Per-input age limits in minutes. These are deliberately generous multiples of
# a normal reporting interval so that a healthy sensor never trips them.
#
# The temperature of a slow store -- a room, a floor, a tank -- has no normal
# reporting interval when its probe reports on change (D1-s5-51): a battery
# Zigbee or BLE thermometer in a stable room sends nothing for hours and Home
# Assistant writes nothing, so its age measures how still the room is, not
# whether the probe is alive. At 60 min the integration published Indoor
# Temperature unavailable through every calm evening and night (field gaps of
# 4 h 15 min between reports of a healthy probe) and froze the learners on
# their best data. Six hours clears that gap with margin; the cost is that a
# probe which dies silently feeds the learners up to six hours of flatline
# before they freeze, where 60 min allowed one.
QUIET_STORE_MAX_AGE_MINUTES: Final = 360.0
INPUT_MAX_AGE_MINUTES: Final = {
    CONF_INDOOR_TEMP_ENTITY: QUIET_STORE_MAX_AGE_MINUTES,
    CONF_OUTDOOR_TEMP_ENTITY: 180.0,
    CONF_DHW_TEMP_ENTITY: QUIET_STORE_MAX_AGE_MINUTES,
    CONF_FLOOR_RETURN_TEMP_ENTITY: QUIET_STORE_MAX_AGE_MINUTES,
    CONF_SOLAR_RADIATION_ENTITY: 90.0,
    CONF_POWER_ENTITY: 30.0,
    CONF_ENERGY_ENTITY: 180.0,
    CONF_HEAT_ENERGY_ENTITY: 180.0,
    CONF_HOUSE_POWER_ENTITY: 30.0,
}
# Buffer tank and other keys defined later in this module are added to the map
# at the bottom of the file, where their names exist.


# --- External heat source detection (item 5) -------------------------------
#
# Defaults to off. Most users have no wood furnace, and a feature that cannot
# save them anything should not be able to cost them anything either.
CONF_EXTERNAL_HEAT_ENABLED: Final = "external_heat_detection_enabled"
CONF_EXTERNAL_HEAT_ENTITY: Final = "external_heat_entity"
CONF_EXTERNAL_HEAT_MIN_RISE: Final = "external_heat_min_rise"  # °C/h
CONF_EXTERNAL_HEAT_DECAY_MINUTES: Final = "external_heat_decay_minutes"

DEFAULT_EXTERNAL_HEAT_ENABLED: Final = False
DEFAULT_EXTERNAL_HEAT_MIN_RISE: Final = 1.5  # °C/h
DEFAULT_EXTERNAL_HEAT_DECAY_MINUTES: Final = 90.0

# --- Wood furnace displacement (item 28) -----------------------------------
#
# Three optional sensors on a wood-furnace topology: the temperature after
# the valve mixing the wood tank and the heat-pump tank, and top/bottom
# probes in the wood tank. The outlet identifies how much of what the house
# receives is coming from the wood side (a continuous 0-1 displacement,
# where the plain detector only knows a boolean), and the tank pair bounds
# how long the fire can keep it up.
CONF_VALVE_OUTLET_TEMP_ENTITY: Final = "valve_outlet_temp_entity"
CONF_WOOD_TANK_TOP_ENTITY: Final = "wood_tank_top_entity"
CONF_WOOD_TANK_BOTTOM_ENTITY: Final = "wood_tank_bottom_entity"
CONF_WOOD_TANK_VOLUME: Final = "wood_tank_volume"  # liters
DEFAULT_WOOD_TANK_VOLUME: Final = 500.0
CONF_WOOD_FURNACE_ENABLED: Final = "wood_furnace_enabled"
CONF_WOOD_TYPE: Final = "wood_type"
CONF_WOOD_PACKING: Final = "wood_packing"
CONF_WOOD_PRICE_SEK_M3: Final = "wood_price_sek_m3"
CONF_WOOD_FURNACE_EFFICIENCY: Final = "wood_furnace_efficiency"
DEFAULT_WOOD_TYPE: Final = "mixed"
DEFAULT_WOOD_PACKING: Final = "packed"
DEFAULT_WOOD_FURNACE_EFFICIENCY: Final = 75.0
# How long before a cheaper-than-pump window the furnace should be lit, so
# the boiler is past its warm-up and charging the tank as the window opens.
CONF_WOOD_LIGHTING_LEAD_MINUTES: Final = "wood_lighting_lead_minutes"
DEFAULT_WOOD_LIGHTING_LEAD_MINUTES: Final = 60.0
WOOD_TYPES: Final = ("birch", "pine", "mixed")
WOOD_PACKINGS: Final = ("packed", "loose")

# The forecast fed to the optimizer is deliberately short-lived, mirroring
# the DHW suppression's hard cap: whatever the detector's own decay says,
# free heat is never promised further ahead than this. A fire is human
# behaviour -- only the decay of one already lit is forecastable, and a
# wrong promise here is a cold house in winter.
EXTERNAL_HEAT_FORECAST_MAX_HOURS: Final = 2.0
# Below this margin between the wood tank and the heat-pump tank the mixing
# fraction is unidentifiable and the displacement reads zero.
WOOD_TANK_MIN_MARGIN: Final = 2.0  # °C
# Sanity ceiling for the modelled wood tank (issue #40). A wood boiler is
# not commanded by the optimizer, so unlike the buffer cap there is no
# refused-heat accounting behind this — it only stops a runaway Euler step
# from planning against steam.
WOOD_TANK_MAX_TEMP: Final = 95.0  # °C

# The temperature people actually use hot water at, after mixing at the tap.
# Shared by the MixedHotWater sensor and the tank's draw debit: enthalpy per
# nominal draw is constant for any tank at or above this, and degrades below.
DHW_MIXED_USE_TEMP: Final = 40.0

# --- DHW refill coil in the wood tank (v3.15.1, issue #40) ------------------
#
# The owner's DHW tank refills through a coil immersed in the wood buffer
# tank, so incoming mains water arrives preheated when that tank is hot.
# Off by default; only acts when the wood tank is modelled as its own store
# (the preheat depends on a real wood-tank temperature).
CONF_DHW_WOOD_COIL_ENABLED: Final = "dhw_wood_coil_enabled"
DEFAULT_DHW_WOOD_COIL_ENABLED: Final = False
# Heat-exchanger effectiveness: the fraction of the wood-tank-to-mains
# temperature difference the coil recovers. Deliberately conservative — a
# generous value would promise free hot water a mediocre coil cannot
# deliver, and the failure directions are not symmetric. Constant, not
# config, until someone measures a real coil; no learner in v1.
DHW_WOOD_COIL_EFFECTIVENESS: Final = 0.5
# The coil's cold end is the draw's own: ``ThermalParameters.dhw_inlet_reference``
# at every call site, whose default is DEFAULT_DHW_INLET_TEMP below.

# --- Topology layout keys (issue #40) --------------------------------------
#
# Named hydronic layouts. v3.15.0 uses them to gate the two-tank model; the
# v3.16.0 catalog carries one entry per key (edge set, required slots,
# model variant) so the editor, the diagram and the model dispatch share one
# vocabulary. Strings, not an enum, because they are stored in config
# options and shown in diagnostics.
TOPOLOGY_NO_VALVE: Final = "no_valve"
TOPOLOGY_SINGLE_TANK_VALVE: Final = "single_tank_valve"
TOPOLOGY_TWO_TANK_4WAY: Final = "two_tank_4way"
# The layout the pre-v3.14.1 drawing showed; some houses genuinely have it
# (valve on the radiator circuit, slab fed direct from the tank).
TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: Final = "valve_upper_direct_slab"
# Known, not yet modelled: drawable in the catalog, selectable never, until
# physics exists for a shunt on the slab circuit.
TOPOLOGY_SLAB_SHUNT: Final = "slab_shunt"

# The user's chosen layout (v3.16.0). Absent = the derived default, so
# untouched installs are byte-identical. Only catalog keys whose
# requirements the configuration meets are ever stored (the apply_topology
# service validates), and a stored key that stops being valid — the valve
# mode changed, the probe was removed — falls back to the derived default
# rather than erroring.
CONF_TOPOLOGY_LAYOUT: Final = "topology_layout"
# Cosmetic box positions from the layout editor, {place: [x, y]}. Never
# affects physics; free-form edges are never stored — snapping means the
# drawn edge set is matched against the catalog and only the KEY is saved.
CONF_TOPOLOGY_POSITIONS: Final = "topology_positions"
# Plumbing answers from the setup tab, stored by apply_topology (R11-OWNER-TWO-TANK-COUPLING-COP: the
# coupling and the inlet for two_tank_4way only). A missing answer is the first value of its set.
CONF_TANK_COUPLING: Final = "tank_coupling"
TANK_COUPLING_SEPARATE: Final = "separate"
TANK_COUPLING_JOINED: Final = "joined"
CONF_PUMP_INLET: Final = "pump_inlet"
PUMP_INLET_BUFFER_BOTTOM: Final = "buffer_bottom"
PUMP_INLET_JOINING_PIPE: Final = "joining_pipe"
CONF_DHW_EXCHANGER: Final = "dhw_exchanger"
TANK_COUPLINGS: Final = (TANK_COUPLING_SEPARATE, TANK_COUPLING_JOINED)
PUMP_INLETS: Final = (PUMP_INLET_BUFFER_BOTTOM, PUMP_INLET_JOINING_PIPE)


def topology_layout_valid(
    key: str, *, two_zone: bool, throttling: bool, wood_probe: bool
) -> bool:
    """Whether a stored layout key is honest for this configuration.

    Lives here, beside the keys, because both ``ThermalParameters`` (model
    dispatch) and ``topology`` (catalog, service validation) need the same
    answer and importing either from the other is circular. A key is valid
    when the model variant it names can actually run on what is configured:

    * ``no_valve`` — no throttling valve (with one, delivery IS throttled
      and drawing it otherwise would lie);
    * ``single_tank_valve`` — a throttling valve. Deliberately valid even
      when the two-tank layout is available: storing it is the user's
      off-switch for the two-tank model;
    * ``two_tank_4way`` — valve + two zones + a real wood-tank probe (the
      v3.15.0 gate, unchanged);
    * ``valve_upper_direct_slab`` — valve + two zones, and NO wood probe:
      no model variant exists for two tanks with a direct-fed slab, and a
      catalog that accepted the combination would be promising physics
      nobody wrote;
    * ``slab_shunt`` — never: recorded as known-but-unmodelled.
    """
    if key == TOPOLOGY_NO_VALVE:
        return not throttling
    if key == TOPOLOGY_SINGLE_TANK_VALVE:
        return throttling
    if key == TOPOLOGY_TWO_TANK_4WAY:
        return throttling and two_zone and wood_probe
    if key == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB:
        return throttling and two_zone and not wood_probe
    return False


# --- Unknown price horizon (item 7) ----------------------------------------
#
# A flat repeat of the last published price past the horizon has no trough to
# wait for, so it would systematically under-defer load.
CONF_PRICE_PRIOR_ENABLED: Final = "price_prior_enabled"
DEFAULT_PRICE_PRIOR_ENABLED: Final = True
PRICE_MODEL_STORE_VERSION: Final = 1


# --- Capacity (peak power) tariff, item 8 ----------------------------------
CONF_PEAK_TARIFF_ENABLED: Final = "peak_tariff_enabled"
CONF_PEAK_TARIFF_PRICE: Final = "peak_tariff_price_per_kw"
CONF_PEAK_TARIFF_COUNT: Final = "peak_tariff_peaks_averaged"
CONF_PEAK_TARIFF_WINDOW: Final = "peak_tariff_window_minutes"

DEFAULT_PEAK_TARIFF_ENABLED: Final = False
# A representative Swedish effekttariff. Only used as the form default; the
# real figure is on the user's grid invoice.
DEFAULT_PEAK_TARIFF_PRICE: Final = 45.0  # currency per kW per month
DEFAULT_PEAK_TARIFF_COUNT: Final = 3
DEFAULT_PEAK_TARIFF_WINDOW: Final = 60  # minutes

# --- The bill beyond spot: v4.0.0 T1 ---------------------------------------
#
# Every key here is optional and default inert: mode "none" produces a zero
# fee vector, empty masks are "all hours count at full rate" (exactly the
# pre-T1 model), λ = 0 prices prior-filled steps at the mean as before, and
# a zero fixed contract price disables that shadow column.

# Time-of-use grid transfer fees (#1). Tibber's `total` includes tax and VAT
# but not the DSO transfer fee, so the layer is additive, never double
# counted.
CONF_GRID_FEE_MODE: Final = "grid_fee_mode"  # none | rules | entity
DEFAULT_GRID_FEE_MODE: Final = "none"
CONF_GRID_FEE_RULES: Final = "grid_fee_rules"
DEFAULT_GRID_FEE_RULES: Final = ""
CONF_GRID_FEE_ENTITY: Final = "grid_fee_entity"  # SEK/kWh sensor
CONF_GRID_FEE_FIXED: Final = "grid_fee_fixed"  # SEK/kWh always added
DEFAULT_GRID_FEE_FIXED: Final = 0.0
CONF_DSO_PRODUCT: Final = "dso_product"
DEFAULT_DSO_PRODUCT: Final = "none"

# Windowed and seasonal effekttariff structures (#13). Empty month/hour
# masks mean every hour counts, and factor 1.0 means off-peak hours count
# at full rate — together exactly the flat model that shipped before.
CONF_PEAK_TARIFF_MONTHS: Final = "peak_tariff_months"  # e.g. "Nov-Mar"
DEFAULT_PEAK_TARIFF_MONTHS: Final = ""
CONF_PEAK_TARIFF_HOURS: Final = "peak_tariff_hours"  # e.g. "07:00-19:00"
DEFAULT_PEAK_TARIFF_HOURS: Final = ""
CONF_PEAK_TARIFF_WEEKDAYS_ONLY: Final = "peak_tariff_weekdays_only"
DEFAULT_PEAK_TARIFF_WEEKDAYS_ONLY: Final = False
CONF_PEAK_TARIFF_OFFPEAK_FACTOR: Final = "peak_tariff_offpeak_factor"
DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR: Final = 1.0
# The k billed peaks fall on k different days (#1512). On by default: the
# Swedish tariffs this models bill that way, and at one peak averaged the
# rule changes nothing.
CONF_PEAK_TARIFF_DISTINCT_DAYS: Final = "peak_tariff_distinct_days"
DEFAULT_PEAK_TARIFF_DISTINCT_DAYS: Final = True

# Risk-adjusted pricing on the unpublished horizon (#34). λ = 0 keeps the
# prior's mean pricing; the sigma vector still rides along for display.
CONF_PRICE_RISK_LAMBDA: Final = "price_risk_lambda"
DEFAULT_PRICE_RISK_LAMBDA: Final = 0.0

# Contract-type shadow settlement (#23): the fixed-price column's SEK/kWh.
# 0 means "no fixed contract to compare against".
CONF_CONTRACT_FIXED_PRICE: Final = "contract_fixed_price"
DEFAULT_CONTRACT_FIXED_PRICE: Final = 0.0

# Optional counterfactual Scenario savings (R11-OWNER-SCENARIO-SAVINGS).
CONF_SCENARIO_SAVINGS_ENABLED: Final = "scenario_savings_enabled"
DEFAULT_SCENARIO_SAVINGS_ENABLED: Final = False
CONF_SCENARIO_SOURCE: Final = "scenario_source"
SCENARIO_SOURCE_TEMPLATE: Final = "template"
SCENARIO_SOURCE_EXTERNAL: Final = "external_integration"
SCENARIO_SOURCES: Final = (SCENARIO_SOURCE_TEMPLATE, SCENARIO_SOURCE_EXTERNAL)
DEFAULT_SCENARIO_SOURCE: Final = SCENARIO_SOURCE_TEMPLATE
CONF_SCENARIO_TEMPLATE: Final = "scenario_template"
SCENARIO_TEMPLATE_FLAT: Final = "flat"
SCENARIO_TEMPLATE_SCALED: Final = "scaled"
SCENARIO_TEMPLATE_ENTITY: Final = "price_entity"
SCENARIO_TEMPLATES: Final = (SCENARIO_TEMPLATE_FLAT, SCENARIO_TEMPLATE_SCALED, SCENARIO_TEMPLATE_ENTITY)
DEFAULT_SCENARIO_TEMPLATE: Final = SCENARIO_TEMPLATE_FLAT
CONF_SCENARIO_FLAT_PRICE: Final = "scenario_flat_price"
DEFAULT_SCENARIO_FLAT_PRICE: Final = 1.0
CONF_SCENARIO_SCALE: Final = "scenario_scale"
DEFAULT_SCENARIO_SCALE: Final = 1.0
CONF_SCENARIO_OFFSET: Final = "scenario_offset"
DEFAULT_SCENARIO_OFFSET: Final = 0.0
CONF_SCENARIO_ENTITY: Final = "scenario_entity"
CONF_SCENARIO_CURRENCY_FACTOR: Final = "scenario_currency_factor"
DEFAULT_SCENARIO_CURRENCY_FACTOR: Final = 1.0

# --- Fuse, the live peak guard and outage recovery: v4.0.0 T2 ---------------
#
# All default inert: fuse 0 A means unconfigured (advisor, guard and
# headroom all dormant — a plausible default like 16 A would cap a 20 A
# house); both guards default off, and the peak-guard listener is not even
# registered while its flag is off.
CONF_MAIN_FUSE_A: Final = "main_fuse_amperes"
DEFAULT_MAIN_FUSE_A: Final = 0
CONF_MAIN_FUSE_PHASES: Final = "main_fuse_phases"
DEFAULT_MAIN_FUSE_PHASES: Final = 3
CONF_FUSE_GUARD_ENABLED: Final = "fuse_guard_enabled"
DEFAULT_FUSE_GUARD_ENABLED: Final = False
CONF_PEAK_GUARD_ENABLED: Final = "peak_guard_enabled"
DEFAULT_PEAK_GUARD_ENABLED: Final = False
CONF_PEAK_GUARD_MARGIN_KW: Final = "peak_guard_margin_kw"
DEFAULT_PEAK_GUARD_MARGIN_KW: Final = 0.5
# #1067 (W1067-G4): the pump's own silent/night-mode schedule and the
# fraction of nameplate it keeps inside it, as a ceiling on the plan
# (silent_mode.py). The window uses the hot-water window grammar. Both
# defaults are inert: no window, and a fraction of 1.0, cap nothing.
CONF_SILENT_MODE_WINDOWS: Final = "silent_mode_windows"
DEFAULT_SILENT_MODE_WINDOWS: Final = ""
CONF_SILENT_MODE_FRACTION: Final = "silent_mode_power_fraction"
DEFAULT_SILENT_MODE_FRACTION: Final = 1.0
# #1910 (silent windows, SW-1): the USER's quiet schedule, beside the pump's
# own one above. Two keys, one spec per action, both in the unchanged
# hot-water window grammar so every loader and its 127-day-set round-trip
# invariant keep holding. The fraction the silent action keeps is the
# existing CONF_SILENT_MODE_FRACTION above -- one knob, not two. Both
# defaults are empty: no rows, and the module is inert (quiet_windows.py).
CONF_QUIET_SILENT_WINDOWS: Final = "quiet_silent_windows"
CONF_QUIET_OFF_WINDOWS: Final = "quiet_off_windows"
# #1067 (W1067-G7): the entity-id prefix of a GCHV Modbus package the options
# flow reads suggestions from (modbus_prefill.py). "hp" is the package
# generator's own; the key is read only by that page, never by the plan.
CONF_MODBUS_PREFILL_PREFIX: Final = "modbus_prefill_prefix"
DEFAULT_MODBUS_PREFILL_PREFIX: Final = "hp"
#: #1067 (W1067-POST1): whether the initial config flow offers that pre-fill
#: when a heat-pump device has been added to the install. Off by default: an
#: offer the user did not ask for is a new surface on the setup path, and the
#: switch that answers it lives on the pre-fill's own page. Stored rather than
#: transient -- the offer is a standing preference, and the wizard reads it
#: from the entries' options, so it survives restarts and applies install-wide
#: (any entry that has it on switches the offer on). Read only by
#: ``config_flow.py``; the plan reads nothing of it.
CONF_PREFILL_OFFER: Final = "prefill_offer"
DEFAULT_PREFILL_OFFER: Final = False
CONF_OUTAGE_RECOVERY_ENABLED: Final = "outage_recovery_enabled"
DEFAULT_OUTAGE_RECOVERY_ENABLED: Final = False

#: Swedish standard main-fuse ladder, for the right-sizing advisor (#3).
FUSE_LADDER_A: Final = (16, 20, 25, 35, 50, 63)
#: How far the guard lowers the ECL displace while suppressing (#7).
PEAK_GUARD_DISPLACE_NUDGE_C: Final = 2.0
#: A coordinator-update gap longer than this reads as a power outage (#22).
OUTAGE_GAP_MINUTES: Final = 90.0
#: How long the staggered-recovery window lasts after an outage.
OUTAGE_RECOVERY_HOURS: Final = 2.0
#: How long hot water queues behind space heating in recovery.
OUTAGE_DHW_DELAY_MINUTES: Final = 45.0


# --- Compressor cycling, item 10 -------------------------------------------
#
# Still zero, and that is now a measured decision rather than an assumption.
#
# Until v3.9.0 chatter was discouraged by a `0.01 * sum(dP^2)` term in the
# objective, priced in no units at all. Removing it was clearly right. Moving
# its job here, by shipping a non-zero default, was tried and rejected:
# sweeping 0.00 / 0.05 / 0.10 / 0.20 SEK per cycle moved the *cycling charge*
# by at most 0.5 SEK while moving the *electricity* cost by up to 2.2 SEK, and
# not monotonically -- 0.10 produced fewer starts than 0.05 on the same
# scenario. At these magnitudes the term does not steer the plan, it perturbs
# which local optimum the solver lands in, and the perturbation is worth more
# than the term. Shipping that as a default would be churn dressed as tuning.
#
# So it stays opt-in. Removing the mispriced term costs about 5% more
# compressor starts across the scenario set (127 -> 133) and saves about 9% of
# the electricity, which is a trade worth taking; anyone who wants the starts
# back has a knob denominated in real currency. `tests/validate.py` reports the
# start count per scenario, which is how that decision gets made from evidence.
# The option's default stays 0. One exception is applied at solve time, not
# here: an install whose planned levels are clamped (it cannot duty-cycle)
# and that prices no start plans at ``optimizer.CLAMPED_DEFAULT_START_PRICE``
# (``OptimizationConfig.start_price``), because a clamped plan is committed to
# whole runs and an unpriced commit can ship more starts than the plan it
# replaced.
CONF_CYCLING_COST: Final = "compressor_cycling_cost"
DEFAULT_CYCLING_COST: Final = 0.0

# --- PV self-consumption, item 9 -------------------------------------------
CONF_PV_ENABLED: Final = "pv_enabled"
CONF_PV_PEAK_KW: Final = "pv_peak_kw"
CONF_PV_EFFICIENCY: Final = "pv_system_efficiency"
CONF_PV_EXPORT_PRICE: Final = "pv_export_price"
CONF_PV_EXPORT_PRICE_ENTITY: Final = "pv_export_price_entity"
CONF_PV_PRODUCTION_ENTITY: Final = "pv_production_entity"
CONF_PV_FORECAST_ENTITIES: Final = "pv_forecast_entities"

DEFAULT_PV_ENABLED: Final = False
DEFAULT_PV_PEAK_KW: Final = 0.0
DEFAULT_PV_EFFICIENCY: Final = 0.80
DEFAULT_PV_EXPORT_PRICE: Final = 0.0

# --- Away / holiday mode, item 13 ------------------------------------------
CONF_AWAY_ENABLED: Final = "away_enabled"
CONF_AWAY_PRESENCE_ENTITY: Final = "away_presence_entity"
CONF_AWAY_RETURN_ENTITY: Final = "away_return_entity"
CONF_AWAY_TEMPERATURE: Final = "away_temperature"
CONF_AWAY_DHW_MIN_TEMP: Final = "away_dhw_min_temperature"

DEFAULT_AWAY_ENABLED: Final = False
DEFAULT_AWAY_TEMPERATURE: Final = 16.0
DEFAULT_AWAY_DHW_MIN_TEMP: Final = 20.0

# --- Active system identification, item 18 ---------------------------------
CONF_SYSID_ENABLED: Final = "system_identification_enabled"
DEFAULT_SYSID_ENABLED: Final = False

# --- Revealed-preference comfort tuning, item 19 ---------------------------
CONF_COMFORT_LEARNING_ENABLED: Final = "comfort_learning_enabled"
DEFAULT_COMFORT_LEARNING_ENABLED: Final = False

# --- The debug collector, #1939 ---------------------------------------------
CONF_DEBUG_COLLECT: Final = "debug_collect_enabled"
DEFAULT_DEBUG_COLLECT: Final = False

# --- Building presets, item 17 ---------------------------------------------
CONF_BUILDING_PRESET_ENABLED: Final = "building_preset_enabled"
CONF_BUILDING_STRUCTURE: Final = "building_structure"
CONF_BUILDING_ERA: Final = "building_era"
CONF_BUILDING_FOUNDATION: Final = "building_foundation"
CONF_HEATED_AREA: Final = "heated_area_m2"
CONF_UPPER_EMITTER: Final = "upper_floor_emitter"
CONF_LOWER_EMITTER: Final = "lower_floor_emitter"
EMITTER_FLOOR: Final = "floor"
EMITTER_RADIATORS: Final = "radiators"
EMITTER_FAN_CONVECTORS: Final = "fan_convectors"
CONF_ZONE_EMITTERS: Final = "zone_emitters"  # zone id to a list of {kind, size}; absent, the answers above
CONF_UPPER_FAN_ENTITY: Final = "upper_fan_entity"
CONF_LOWER_FAN_ENTITY: Final = "lower_fan_entity"

DEFAULT_BUILDING_PRESET_ENABLED: Final = False
DEFAULT_HEATED_AREA: Final = 140.0

# --- Closed-loop accuracy and energy statistics, items 11 and 15 -----------
ACCURACY_STORE_VERSION: Final = 1
ENERGY_STORE_VERSION: Final = 1
# One version per store (#1740): a bump migrates the store it names, no other.
SNAPSHOT_STORE_VERSION: Final = 1
LEDGER_STORE_VERSION: Final = 2
# The frost derate's bounds, and the version of the record that stores it.
DERATE_MIN: Final = 0.55  # less delivered is a broken sensor, not frost
DERATE_MAX: Final = 1.0  # a loss only: frost cannot make a pump beat its curve
DEFROST_STORE_VERSION: Final = 2  # v1 held only the fallback's factors, counts
LEAD_BUCKETS: Final[tuple[float, ...]] = (1.0, 3.0, 6.0, 12.0, 24.0)  # lead hours


# Service for the card's what-if simulator (item 21).
SERVICE_SIMULATE_PLAN: Final = "simulate_plan"
SERVICE_APPLY_SCHEDULE: Final = "apply_schedule"
# Assign (or clear) one optional sensor from the card's setup diagram. Item
# 32's click-to-assign, built on the card rather than in a custom panel: the
# card is already authenticated and already draws the diagram, and one
# validated service is a far smaller surface than a second frontend with its
# own hand-rolled config-write path.
SERVICE_ASSIGN_ENTITY: Final = "assign_entity"
# Store the layout the user chose in the card's editor (v3.16.0), plus the
# cosmetic box positions. Mirrors assign_entity's discipline: server-side
# validation, an options write, the ordinary reload.
SERVICE_APPLY_TOPOLOGY: Final = "apply_topology"
# Manual plan override: pin *when* the pump runs, safety permitting.
SERVICE_APPLY_MANUAL_PLAN: Final = "apply_manual_plan"
SERVICE_CLEAR_MANUAL_PLAN: Final = "clear_manual_plan"
SERVICE_RESTORE_SNAPSHOT: Final = "restore_learned_snapshot"
#: T6 #52 — attribute the last settled interval's temperature residual.
SERVICE_DIAGNOSE_INTERVAL: Final = "diagnose_interval"
#: #1939 — start, stop or read an entry's debug collection.
SERVICE_DEBUG_COLLECT: Final = "debug_collect"
#: R10-HOTFIX-LEARNER-INPUTS — the heat-loss learners back to the configuration.
SERVICE_RESET_HEAT_LOSS: Final = "reset_heat_loss_learners"
#: R10-FACTORY-RESET — one entry's settings, learners or both to their defaults.
SERVICE_FACTORY_RESET: Final = "factory_reset"
#: R11-AI-SETUP-ASSISTANT — export tuning brief and validate pasted assistant suggestions.
SERVICE_EXPORT_TUNING_BRIEF: Final = "export_tuning_brief"
SERVICE_SUGGEST_SETTINGS: Final = "suggest_settings"
#: What a notification automation held back in quiet hours and still stands.
SERVICE_GET_MESSAGES: Final = "get_messages"
MANUAL_PLAN_STORE_VERSION: Final = 1
# A full solve is seconds of CPU. Dragging a slider must not trigger one per
# pixel, so simulation requests are rate-limited to this interval.
SIMULATE_MIN_INTERVAL_SECONDS: Final = 3.0

# ECL110 / MQTT configuration
CONF_ECL110_COMMAND_TOPIC: Final = "ecl110_command_topic"  # legacy JSON command topic
CONF_ECL110_DISPLACE_SET_TOPIC: Final = "ecl110_displace_set_topic"
CONF_ECL110_STATE_TOPIC: Final = "ecl110_state_topic"
CONF_ECL110_QOS: Final = "ecl110_mqtt_qos"
CONF_ECL110_RETAIN: Final = "ecl110_mqtt_retain"
CONF_ECL110_DISPLACE_MIN: Final = "ecl110_displace_min"
CONF_ECL110_DISPLACE_MAX: Final = "ecl110_displace_max"
CONF_ECL110_PID_TIME_CONSTANT: Final = "ecl110_pid_time_constant_hours"
# The heat-curve displace through a Home Assistant entity (R10-GENERIC-HEAT-CURVE).
CONF_HEAT_CURVE_DISPLACE_ENTITY: Final = "heat_curve_displace_entity"
CONF_HEAT_CURVE_TARGET_KIND: Final = "heat_curve_target_kind"
CONF_HEAT_CURVE_OFFSET_BAND_K: Final = "heat_curve_offset_band_k"
CONF_HEAT_CURVE_PERSISTENT_BAND_K: Final = "heat_curve_persistent_band_k"
CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY: Final = "heat_curve_persistent_writes_per_day"
CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES: Final = "heat_curve_persistent_min_dwell_minutes"
#: What the entity is. ``offset``: a zero-neutral, volatile whole-curve offset;
#: ``persistent``: a curve parameter the controller stores, displaced from the
#: baseline captured before the first write (R10-GENERIC-HEAT-CURVE-PERSISTENT).
HEAT_CURVE_KIND_OFFSET: Final = "offset"
HEAT_CURVE_KIND_PERSISTENT: Final = "persistent"
HEAT_CURVE_TARGET_KINDS: Final = (HEAT_CURVE_KIND_OFFSET, HEAT_CURVE_KIND_PERSISTENT)

# Temperature settings
CONF_TARGET_TEMP: Final = "target_temperature"
CONF_MIN_TEMP: Final = "min_temperature"
CONF_NIGHT_MIN_OFFSET: Final = "night_min_offset"  # K under min_temperature at night
CONF_MAX_TEMP: Final = "max_temperature"
CONF_COMFORT_TEMP_DAY: Final = "comfort_temp_day"
CONF_COMFORT_TEMP_NIGHT: Final = "comfort_temp_night"
CONF_DAY_START_HOUR: Final = "day_start_hour"
CONF_DAY_END_HOUR: Final = "day_end_hour"
CONF_COMFORT_TEMP_DAY_WEEKEND: Final = "comfort_temp_day_weekend"
CONF_COMFORT_TEMP_NIGHT_WEEKEND: Final = "comfort_temp_night_weekend"
CONF_DAY_START_HOUR_WEEKEND: Final = "day_start_hour_weekend"
CONF_DAY_END_HOUR_WEEKEND: Final = "day_end_hour_weekend"
CONF_HOLIDAY_CALENDAR_ENTITY: Final = "holiday_calendar_entity"
CONF_HOLIDAY_DHW_WINDOWS: Final = "holiday_dhw_windows"
CONF_HOLIDAY_COMFORT_DAY: Final = "holiday_comfort_temp_day"
CONF_HOLIDAY_COMFORT_NIGHT: Final = "holiday_comfort_temp_night"
CONF_HOLIDAY_DAY_START_HOUR: Final = "holiday_day_start_hour"
CONF_HOLIDAY_DAY_END_HOUR: Final = "holiday_day_end_hour"

# Options-flow dialog behaviour (#100): after saving a page, return to the
# section menu (the default) or close the dialog. A
# schema field is the only mechanism a form has for expressing two
# outcomes from one submit, and the value never persists: the flow strips
# it before merging the page into the entry's options.
CONF_AFTER_SAVE: Final = "after_save"
AFTER_SAVE_MENU: Final = "menu"
AFTER_SAVE_CLOSE: Final = "close"

# Thermal model parameters (legacy / general)
CONF_HOUSE_THERMAL_MASS: Final = "house_thermal_mass"  # kWh/°C
CONF_HOUSE_HEAT_LOSS_COEFFICIENT: Final = "house_heat_loss_coefficient"  # kW/°C
CONF_SLAB_THERMAL_MASS: Final = "slab_thermal_mass"  # kWh/°C
CONF_SLAB_HEAT_TRANSFER: Final = "slab_heat_transfer"  # kW/°C
CONF_HEAT_PUMP_COP_NOMINAL: Final = "heat_pump_cop_nominal"
CONF_HEAT_PUMP_MAX_POWER: Final = "heat_pump_max_power"  # kW electrical
CONF_HEAT_PUMP_MIN_POWER: Final = "heat_pump_min_power"  # kW electrical
CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: Final = "heat_pump_cop_partload_derate"
# #4002 (Markus8510): a user performance map, outdoor x supply -> COP, as text
# (cop_law.parse_map), and whether its values already carry defrost losses.
CONF_COP_MAP: Final = "heat_pump_cop_map"
CONF_COP_MAP_INCLUDES_DEFROST: Final = "heat_pump_cop_map_includes_defrost"

# Two-zone model parameters
#
# Whether the two-zone model runs was historically inferred from whether any
# zone key exists at all — which an options page can never undo, because an
# options page saves a value and never removes a key. The mode is the explicit
# override (v4.0.0): "auto" (the default, and
# what every untouched install effectively has) keeps the presence rule
# byte-for-byte; "on"/"off" force the model regardless of which keys exist.
CONF_TWO_ZONE_MODE: Final = "two_zone_mode"
TWO_ZONE_MODE_AUTO: Final = "auto"
TWO_ZONE_MODE_ON: Final = "on"
TWO_ZONE_MODE_OFF: Final = "off"
TWO_ZONE_MODES: Final = (TWO_ZONE_MODE_AUTO, TWO_ZONE_MODE_ON, TWO_ZONE_MODE_OFF)
DEFAULT_TWO_ZONE_MODE: Final = TWO_ZONE_MODE_AUTO
# The shared non-zero floor for fields where 0 is physically nonsensical but
# was, on some surfaces, still selectable (D6-03, #274): config_flow.py's
# NumberSelector minimums, which the service schemas read (``option_range``), and
# ThermalParameters.clamp()'s stored-value floor all read this one constant,
# so a UI form, a service call and a value already stored in the config
# entry agree on what "not zero" means for the same field instead of
# drifting the way
# inter_zone_heat_transfer and window_area once did: services.yaml and the
# config-flow forms let the Developer Tools form and the setup wizard admit
# 0 while the service schema already rejected it.
POSITIVE_PARAM_FLOOR: Final = 0.01
CONF_UPPER_FLOOR_THERMAL_MASS: Final = "upper_floor_thermal_mass"  # kWh/°C
CONF_LOWER_FLOOR_THERMAL_MASS: Final = "lower_floor_thermal_mass"  # kWh/°C
CONF_UPPER_FLOOR_HEAT_LOSS: Final = "upper_floor_heat_loss"  # kW/°C
CONF_LOWER_FLOOR_HEAT_LOSS: Final = "lower_floor_heat_loss"  # kW/°C
CONF_INTER_ZONE_TRANSFER: Final = "inter_zone_heat_transfer"  # kW/°C
CONF_RADIATOR_POWER_FRACTION: Final = "radiator_power_fraction"  # 0-1
CONF_UPPER_FLOOR_AREA_RATIO: Final = "upper_floor_area_ratio"  # 0-1
CONF_BUFFER_TANK_VOLUME: Final = "buffer_tank_volume"  # liters
CONF_BUFFER_TANK_LOSS: Final = "buffer_tank_heat_loss"  # kW/°C

# Solar gain parameters
CONF_WINDOW_AREA: Final = "window_area"  # m²
CONF_SOLAR_ORIENTATION_FACTOR: Final = "solar_orientation_factor"  # 0-1
CONF_SOLAR_HEAT_GAIN_COEFF: Final = "solar_heat_gain_coefficient"  # SHGC 0-1
CONF_SOLAR_UPPER_FRACTION: Final = "solar_upper_fraction"  # fraction going to upper floor

# DHW (Domestic Hot Water) parameters
# Explicit override of the volume/probe/windows presence trio. Absent: infer.
CONF_DHW_ENABLED: Final = "dhw_enabled"
CONF_DHW_TANK_VOLUME: Final = "dhw_tank_volume"  # liters
CONF_DHW_SETPOINT: Final = "dhw_setpoint"  # °C
CONF_DHW_MIN_TEMP: Final = "dhw_min_temperature"  # °C
# Optional live set-point entities (#408). Unset by default so an existing
# entry is byte-inert. The DHW slot is a number/input_number/climate the
# pump exposes; the space slot is the same shape, plus a unit declaration
# because CONF_MIXING_VALVE_TARGET is an indoor target and a flow entity
# pointed at it would command ~21 °C to hardware expecting 35–45 °C.
CONF_DHW_SETPOINT_ENTITY: Final = "dhw_setpoint_entity"
CONF_SPACE_SETPOINT_ENTITY: Final = "space_setpoint_entity"
CONF_SPACE_SETPOINT_UNIT: Final = "space_setpoint_unit"
SPACE_SETPOINT_UNITS: Final = ("indoor", "flow", "return")
DEFAULT_SPACE_SETPOINT_UNIT: Final = "indoor"
#: The units whose number is a water temperature: the pump-duty arbiter writes
#: the same heating flow to either. "return" is a controller that takes the
#: set-point as its return-water target (a smart-home interface input, on
#: the reporting install): the lift and ceiling below are its own, and only the values
#: the arbiter derives from a supply temperature (the rated hold, the weather
#: curve) are moved down by the rated spread (``pump_arbiter._as_target``).
SPACE_SETPOINT_WATER_UNITS: Final = ("flow", "return")
#: Heating flow at full planned power, °C. The arbiter moves toward the
#: return temperature as the planned level falls (#1955). Absent keeps
#: :data:`pump_arbiter.FLOW_HEAT_C`.
CONF_FLOW_HEAT_C: Final = "flow_heat_c"
DEFAULT_FLOW_HEAT_C: Final = 55.0
#: The highest heating-flow ceiling the options flow offers, °C, and the
#: highest set-point-entity maximum a boost writes (``pump_arbiter.
#: _boost_ceiling_c``): above it the entity is no heating-flow set-point
#: (a generic number helper reads 100), so a boost keeps the planned level.
FLOW_HEAT_C_MAX: Final = 70.0
#: The lowest heating-flow ceiling and manual high limit the options flow
#: offers, °C: above the 25 °C gate, which a ceiling there would write as off.
FLOW_LIMIT_C_MIN: Final = 30.0
#: The flow set-point's lift over the measured inlet water at the modulation
#: floor, K. Absent keeps :data:`thermal_model.FLOW_MIN_LIFT_K`. A controller
#: that takes the set-point as its return-water target modulates on the gap
#: between the two, so it wants a lift of about 1-2 K, not the rated 5 K
#: supply-over-return spread a supply target is anchored at.
CONF_FLOW_MIN_LIFT_K: Final = "flow_min_lift_k"
DEFAULT_FLOW_MIN_LIFT_K: Final = 5.0
#: Frost hold (``frost_hold``): on an install with a power switch, an idle
#: step below this outdoor temperature, or with no outdoor reading, keeps the
#: pump on instead of switching it off, so it can defrost and protect itself.
#: On by default; the threshold is the owner's (tvofi, 2026-11-22).
CONF_FROST_HOLD: Final = "frost_hold"
DEFAULT_FROST_HOLD: Final = True
CONF_FROST_HOLD_BELOW_C: Final = "frost_hold_below_c"
DEFAULT_FROST_HOLD_BELOW_C: Final = 2.0
#: Close the water set-point on measured power (R10-WATER-SETPOINT-FEEDBACK):
#: on by default, as tvofi ruled (2026-11-09) for an install with a water
#: unit and a power meter, the only installs it acts on.
CONF_SPACE_SETPOINT_POWER_FEEDBACK: Final = "space_setpoint_power_feedback"
DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK: Final = True
#: The controller's own lower and upper limit on the water set-point it is
#: sent, each as an optional sensor: the feedback loop stays inside the pair
#: instead of finding each limit by having a write cut. On a heat pump's
#: Smart Home Interface they are inputs 10104 (minimum return target,
#: parameter 979) and 10103 (return limit, parameter 87), which clamp
#: register 10001 (#3372 comment 6756915104). Unset, nothing reads them.
CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY: Final = "space_setpoint_low_limit_entity"
CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY: Final = "space_setpoint_high_limit_entity"
#: The upper limit typed by hand, °C, for a controller that publishes none
#: (``flow_limit``): with the sensor too, the lower of the two binds.
CONF_SPACE_SETPOINT_HIGH_LIMIT_C: Final = "space_setpoint_high_limit_c"
#: ``false`` keeps the duty-cycle reading on a switch-plus-setpoint
#: install. Absent follows the install probe (#1955).
CONF_CLAMP_PLANNED_LEVELS: Final = "clamp_planned_levels"
#: Whether the compressor can run below its minimum power (#3289). ``on_off``
#: plans every step at 0 or between min and max power; ``modulating`` keeps a
#: level below the minimum as a duty-cycle average; ``auto`` (the default, same
#: as absent) follows ``clamp_planned_levels``, then the install probe.
CONF_COMPRESSOR_MODULATION: Final = "compressor_modulation"
COMPRESSOR_MODULATION_AUTO: Final = "auto"
COMPRESSOR_MODULATION_ON_OFF: Final = "on_off"
COMPRESSOR_MODULATION_MODULATING: Final = "modulating"
COMPRESSOR_MODULATIONS: Final = (
    COMPRESSOR_MODULATION_AUTO,
    COMPRESSOR_MODULATION_ON_OFF,
    COMPRESSOR_MODULATION_MODULATING,
)
DEFAULT_COMPRESSOR_MODULATION: Final = COMPRESSOR_MODULATION_AUTO
CONF_DHW_DAILY_CONSUMPTION: Final = "dhw_daily_consumption"  # liters/day
# How fast the tank cools when nothing is drawn, expressed at a reference
# condition so it stays meaningful regardless of tank size. Self-learned at
# runtime from observed standby decay.
CONF_DHW_COOLING_RATE: Final = "dhw_cooling_rate"  # °C/h at reference conditions
CONF_BUFFER_COOLING_RATE: Final = "buffer_cooling_rate"  # °C/h at reference

# Mixing valve (item 29). Defaults to "none", which keeps the existing
# behaviour exactly: with no valve, whatever the pump makes goes straight to
# the emitters, and that is a correct model rather than a bug.
CONF_MIXING_VALVE_MODE: Final = "mixing_valve_mode"
CONF_MIXING_VALVE_TARGET: Final = "mixing_valve_target"  # °C indoor
CONF_MIXING_VALVE_TARGET_ENTITY: Final = "mixing_valve_target_entity"
# The entity `smart_write` commands: a number, input_number or climate entity
# exposed by the valve's own controller. This is the actuation path the mode
# waited for -- a mode that cannot do what its name says is worse than one
# that is absent, so `smart_write` only became selectable when this landed.
CONF_MIXING_VALVE_WRITE_ENTITY: Final = "mixing_valve_write_entity"
# Do not rewrite the valve target for changes smaller than this. The write
# runs after every optimization cycle, and most cycles the answer is the same
# number -- hammering a device with identical setpoints every optimization
# cycle wears flash on some controllers and floods others' logs.
MIXING_VALVE_WRITE_EPSILON: Final = 0.25  # K
# What kind of set-point the write entity expects (#398). "indoor" is the
# value already written -- a room-temperature target, unit-correct for a
# thermostat-shaped entity -- and stays the default so an existing entry's
# behaviour does not move. "flow" is for a valve or heat-pump controller
# whose set-point is a *water* temperature: pointing an indoor target at one
# of those commands roughly 21 C to something expecting 35-45 C, so the
# choice is explicit rather than guessed from the entity.
CONF_MIXING_VALVE_WRITE_TARGET_KIND: Final = "mixing_valve_write_target_kind"
DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND: Final = "indoor"
# #1067 (W1067-G3): price the lift of the supply water a DIRECT plant runs at
# -- the weather curve plus the bias ``flow_lift`` learns -- into every plan.
# Off by default so no existing plan moves; refused with a throttling valve,
# whose tank temperature is already the priced flow.
CONF_FLOW_CURVE_COP_ENABLED: Final = "flow_curve_cop_enabled"
DEFAULT_FLOW_CURVE_COP_ENABLED: Final = False
CONF_BUFFER_MAX_TEMP: Final = "buffer_max_temperature"  # °C
DEFAULT_BUFFER_MAX_TEMP: Final = 70.0  # °C
# 0.0 means "not set": the comfort ceiling is used instead, which is the
# recommended setting for a dumb valve anyway.
DEFAULT_MIXING_VALVE_TARGET: Final = 0.0  # °C
CONF_BUFFER_TANK_TEMP_ENTITY: Final = "buffer_tank_temp_entity"
CONF_HOUSE_HEAT_LOSS_SCALE: Final = "house_heat_loss_scale"  # dimensionless
CONF_LOWER_FLOOR_LOSS_RATIO: Final = "lower_floor_loss_ratio"  # dimensionless

# DHW demand windows — the time frames where hot water must be available
CONF_DHW_SCHEDULE_ENABLED: Final = "dhw_schedule_enabled"
CONF_DHW_WINDOWS: Final = "dhw_windows"  # "06:00-08:30, 17:00-22:00"
#: #1260 — the per-weekday override switch. True while the seven fields
#: below are in force; False switches them off without erasing them. An
#: unset key means "on iff any field holds a spec", so an entry whose
#: specs predate the toggle (or were written by hand) stays on. The
#: resolution order the optimizer applies is: per-day override, then the
#: holiday windows, then this switch's absent sibling ``dhw_windows``
#: (flat, or its own day selectors).
CONF_DHW_WINDOWS_BY_DAY: Final = "dhw_windows_by_day"
#: The seven override fields, Monday-first to match ``datetime.weekday()``
#: and the grammar's day tokens. Flat keys, the shape every neighbouring
#: schedule variant already uses (``comfort_temp_day_weekend``,
#: ``holiday_dhw_windows``): each holds one ordinary window list for the
#: weekday its name spells, empty = inherit the lower tiers.
CONF_DHW_WINDOWS_DAY: Final = (
    "dhw_windows_mon",
    "dhw_windows_tue",
    "dhw_windows_wed",
    "dhw_windows_thu",
    "dhw_windows_fri",
    "dhw_windows_sat",
    "dhw_windows_sun",
)
CONF_DHW_IDLE_MIN_TEMP: Final = "dhw_idle_min_temperature"  # °C outside windows

# DHW anti-legionella cycle
CONF_DHW_LEGIONELLA_ENABLED: Final = "dhw_legionella_enabled"
CONF_DHW_LEGIONELLA_TEMP: Final = "dhw_legionella_temperature"  # °C
CONF_DHW_LEGIONELLA_INTERVAL_DAYS: Final = "dhw_legionella_interval_days"

# --- Hot water, v4.0.0 T3 ---------------------------------------------------
#
# All default inert. The inlet default of 10.0 °C is load-bearing: it is the
# number the two previously hard-coded cold-water temperatures used, and
# every ready target in every existing install sits on it — the T3 identity
# test asserts a fresh model with these defaults plans byte-identically.
# NONE of these keys may join the ``dhw_enabled`` presence trio.
CONF_DHW_INLET_TEMP: Final = "dhw_inlet_temp"  # °C cold-water inlet, annual mean
DEFAULT_DHW_INLET_TEMP: Final = 10.0
#: Peak-to-mean amplitude of the seasonal inlet swing, °C. 0 = constant.
CONF_DHW_INLET_SEASONAL_AMPLITUDE: Final = "dhw_inlet_seasonal_amplitude"
DEFAULT_DHW_INLET_SEASONAL_AMPLITUDE: Final = 0.0
CONF_DHW_INLET_ENTITY: Final = "dhw_inlet_entity"  # live sensor wins over model
CONF_TANK_ROOM_TEMP: Final = "tank_room_temperature"  # °C air every storage tank loses heat to
CONF_BUFFER_ROOM_TEMP_ENTITY: Final = "buffer_room_temp_entity"  # live air around the buffer wins over the number
#: Fraction of drain heat a greywater recovery unit returns to the inlet.
CONF_GREYWATER_RECOVERY: Final = "greywater_recovery_effectiveness"
DEFAULT_GREYWATER_RECOVERY: Final = 0.0
#: #20 — ready targets from learned per-window draw quantiles.
CONF_DHW_QUANTILE_TARGETS_ENABLED: Final = "dhw_quantile_targets_enabled"
DEFAULT_DHW_QUANTILE_TARGETS_ENABLED: Final = False
#: #24 — credit disinfection achieved by any heat source, hold-verified.
CONF_DHW_FREE_DISINFECTION_ENABLED: Final = "dhw_free_disinfection_enabled"
DEFAULT_DHW_FREE_DISINFECTION_ENABLED: Final = False
#: #47 — let the legionella cycle shop for a cheap day inside its interval.
CONF_DHW_ELASTIC_LEGIONELLA_ENABLED: Final = "dhw_elastic_legionella_enabled"
DEFAULT_DHW_ELASTIC_LEGIONELLA_ENABLED: Final = False
CONF_DHW_LEGIONELLA_MIN_INTERVAL_DAYS: Final = "dhw_legionella_min_interval_days"
DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS: Final = 5.0
#: #3225 — a combi store: one volume is both the buffer and the hot water tank: hot
#: water is made through an exchanger in the heating water. The model reads
#: the exchanger effectiveness eps = (T_tap - T_in) / (T_store - T_in) at the
#: typical draw flow, the litres of potable water held inside the store, and
#: ``combi_charge_below`` (share of a hot-water charge that warms the lower
#: zone). Pre-7.4 entries carrying ``dhw_combi_tank_enabled`` migrate once via
#: ``thermal_model.store_as_two_tanks``.
#: Share of a combi store's volume above the heating return (the hot-water zone).
COMBI_UPPER_SHARE: Final = 0.5
#: K the tank is held above what the tap minimum needs, so that a draw before the pump's restart still meets it.
COMBI_TAP_MARGIN_K: Final = 4.0
#: Share of a hot-water charge that warms the lower part of a store without a clear difference between top and bottom.
COMBI_CHARGE_BELOW_UNIFORM: Final = 0.7
#: Minimum exchanger effectiveness so the tap-to-store transform divisor stays finite.
COMBI_DHW_EFFECTIVENESS_FLOOR: Final = 0.1
CONF_COMBI_STORE: Final = "combi_store"
CONF_COMBI_CHARGE_BELOW: Final = "combi_charge_below"
COMBI_STORE_SEPARATE: Final = "separate"
COMBI_STORE_LAYERED: Final = "layered"
COMBI_STORE_UNIFORM: Final = "uniform"
COMBI_STORE_TANK_IN_TANK: Final = "tank_in_tank"
COMBI_STORE_UNASKED: Final = "unasked"
COMBI_STORE_MODES: Final = (COMBI_STORE_LAYERED, COMBI_STORE_UNIFORM, COMBI_STORE_TANK_IN_TANK)
COMBI_STORE_VALUES: Final = (*COMBI_STORE_MODES, COMBI_STORE_UNASKED)
ISSUE_COMBI_STORE_LAYERED: Final = "combi_store_layered"
CONF_DHW_COMBI_TANK_ENABLED: Final = "dhw_combi_tank_enabled"
CONF_DHW_COMBI_TANK_TYPE: Final = "dhw_combi_tank_type"
CONF_COMBI_DHW_EFFECTIVENESS: Final = "combi_dhw_effectiveness"
CONF_COMBI_POTABLE_VOLUME_L: Final = "combi_potable_volume_l"
#: Forces the legionella cycle on a combi store whose potable volume is at or
#: under COMBI_LEGIONELLA_POTABLE_LIMIT_L, where it defaults off.
CONF_DHW_COMBI_LEGIONELLA_FORCE: Final = "dhw_combi_legionella_force"
DEFAULT_DHW_COMBI_LEGIONELLA_FORCE: Final = False


class CombiTankPreset(NamedTuple):
    """One physical combi construction: the two numbers the model reads."""

    effectiveness: float
    potable_volume_l: float


#: Keyed by physical construction, never by product (design §T.4). Sources:
#: internal_coil eps [assumed; one measured 1.8 kW/K corrugated coil gives 0.89
#: at 12 l/min], 30 l a mid coil content [assumed]; tank_in_tank eps
#: [assumed], 150 l inside the ~100-250 l inner tanks published (IEA SHC Task
#: 26 store C: 228 l); external_station eps [datasheet range: 0.88 at 16 l/min
#: to 0.58 at 38 l/min in one station table], 0 l (a plate exchanger stores
#: no potable water). "custom" has no row: the user's own two numbers.
COMBI_TANK_PRESETS: Final[dict[str, CombiTankPreset]] = {
    "internal_coil": CombiTankPreset(0.85, 30.0),
    "tank_in_tank": CombiTankPreset(0.95, 150.0),
    "external_station": CombiTankPreset(0.75, 0.0),
}
COMBI_TANK_CUSTOM: Final = "custom"
DEFAULT_DHW_COMBI_TANK_TYPE: Final = "internal_coil"
DEFAULT_COMBI_DHW_EFFECTIVENESS: Final = COMBI_TANK_PRESETS["internal_coil"].effectiveness
DEFAULT_COMBI_POTABLE_VOLUME_L: Final = COMBI_TANK_PRESETS["internal_coil"].potable_volume_l
#: At or under this many litres of potable water a combi store holds none
#: worth disinfecting (a plate exchanger's content and its fittings), so the
#: cycle defaults off there on physical grounds [assumed threshold]; it is
#: not a DVGW W 551 exemption, which a one- or two-family house never needs.
COMBI_LEGIONELLA_POTABLE_LIMIT_L: Final = 3.0
#: #28 — display only: the shower the tank actually holds.
CONF_SHOWER_FLOW_LPM: Final = "shower_flow_lpm"
DEFAULT_SHOWER_FLOW_LPM: Final = 8.0
#: #6 — pump switches the scheduler may drive, unset = never touched.
CONF_VVC_PUMP_ENTITY: Final = "vvc_pump_entity"
CONF_VVC_LEAD_MINUTES: Final = "vvc_lead_minutes"
DEFAULT_VVC_LEAD_MINUTES: Final = 20
CONF_SPACE_PUMP_ENTITY: Final = "space_circulation_pump_entity"
#: #1067 (W1067-G5) — the pump's own disinfection program as a switch, and
#: whether the anti-legionella boost may drive it. Observe (the default)
#: reads and publishes it and writes nothing; control is the frequency
#: stage's opt-in word (freq_control.py) and needs the switch. No row in
#: INPUT_MAX_AGE_MINUTES: it is read UNBOUNDED on the external-heat flag's
#: rationale, because a switch is written only when it changes, so its age
#: says when someone last decided, not whether anyone still checks.
CONF_DHW_DISINFECTION_SWITCH_ENTITY: Final = "dhw_disinfection_switch_entity"
CONF_DHW_DISINFECTION_MODE: Final = "dhw_disinfection_mode"
DEFAULT_DHW_DISINFECTION_MODE: Final = "observe"
#: The pump-duty arbiter (pump_arbiter.py): off (the default) makes the
#: arbiter write nothing and read no pump entity; the compressor's running
#: signal is observed in every mode, for the start counter, by
#: running_signal.py. Observe classifies what the pump did on each planned step;
#: control writes the pump's mode and set-points per step, retries a write
#: the pump ignored and stands down to off on any other change it did not make.
CONF_PUMP_DUTY_MODE: Final = "pump_duty_mode"
DEFAULT_PUMP_DUTY_MODE: Final = "off"
PUMP_DUTY_MODES: Final = ("off", "observe", "control")
#: Suspend actuation while the fault alarm (``CONF_HEAT_PUMP_FAULT_ENTITY``)
#: holds (fault_hold.py); on by default, off keeps the old behaviour.
CONF_FAULT_HOLD: Final = "fault_hold"
DEFAULT_FAULT_HOLD: Final = True
#: The install has no cooling circuit: a cooling mode the select reads is
#: written back to heating (supply_hold.return_heating); off by default.
CONF_NO_COOLING_CIRCUIT: Final = "no_cooling_circuit"
DEFAULT_NO_COOLING_CIRCUIT: Final = False
#: The shortest heating leg between two hot-water legs and the shortest
#: hot-water leg the arbiter serves and the planner prices, minutes, 0 off
#: (duty_legs.LegRule; tvofi, 2026-11-22: "as settings, default 10 min").
CONF_MODE_LEG_HEAT_MIN_MINUTES: Final = "mode_leg_heat_min_minutes"
CONF_MODE_LEG_DHW_MIN_MINUTES: Final = "mode_leg_dhw_min_minutes"
DEFAULT_MODE_LEG_MIN_MINUTES: Final = 10.0
#: The pump's own start hysteresis per duty, K, read from an entity as a
#: temperature difference (``inputs.read_temperature_delta_k``) with no age
#: gate: a setting changes only when someone changes it. Hot water: the pump
#: starts a charge only below its target less this, so the plan places no
#: charge on a warmer tank. Heating: its controller starts only once the
#: target sits this far above the water, so the floor's lift is never below
#: it (``thermal_model.start_flow_min_lift_k``).
CONF_SPACE_HYSTERESIS_ENTITY: Final = "space_hysteresis_entity"
CONF_DHW_HYSTERESIS_ENTITY: Final = "dhw_hysteresis_entity"
#: How long a switch the optimizer turned on may stay unreadable before its
#: record is dropped with a repair, when it is no longer the configured
#: switch or has no state at all (renamed or deleted). Not immediate: at
#: Home Assistant startup another integration's switch has no state until
#: that integration loads, and dropping the record then would leave a
#: heating element on after every restart.
DHW_DISINFECTION_LOST_MINUTES: Final = 30.0

#: #24 — minutes the tank must HOLD the disinfection temperature before the
#: cycle counts. Momentary blips at temperature kill nothing.
DHW_LEGIONELLA_HOLD_MINUTES: Final = 20.0
# How far under the disinfection temperature a tank still counts as held, K.
CREDIT_HOLD_MARGIN_K: Final = 0.5
# How long a commanded disinfection boost may stay commanded before the
# integration stops waiting for it to finish and judges what it achieved. A
# cycle the plan cannot complete — a pump that tops out below the disinfection
# temperature, a tank too big to reach it inside a horizon — is re-commanded on
# every solve, so without a bound the "boost window" never closes, nothing is
# ever recorded, and the countdown latches overdue for ever. Long enough that
# any healthy tank finishes well inside it; far shorter than the interval.
DHW_LEGIONELLA_BOOST_MAX_HOURS: Final = 12.0
#: The longest settling tail a space boost owes the interval learners, hours
#: (#1935): ``boost.SPACE_SETTLE_TAIL``, which ``boost.settle_tail`` scales to
#: the boosted time, and the store's look-ahead for the persisted tail.
BOOST_SPACE_SETTLE_TAIL_HOURS: Final = 12.0
#: The longest boost a press or an extension sets, hours (``boost.BOOST_MAX``).
BOOST_MAX_HOURS: Final = 8.0
#: The tail of a boost that ran ``BOOST_MAX_HOURS``: the two-hour tail plus its
#: decay constant (half of it) times ln(8 h / 2 h); the store's look-ahead.
BOOST_SPACE_SETTLE_TAIL_MAX_HOURS: Final = BOOST_SPACE_SETTLE_TAIL_HOURS * (1 + math.log(BOOST_MAX_HOURS / 2) / 2)
#: The interval learners' longest sample, hours: the coordinator's sample bound
#: and ``boost.settle_tail``'s floor, which must hold every sample a boost overlaps.
HOUSE_LOSS_MAX_SAMPLE_HOURS: Final = 1.5
#: Under this indoor/outdoor difference, °C, a room says almost nothing about the
#: heat loss: dividing by it amplifies sensor noise without limit.
HOUSE_LOSS_MIN_DELTA: Final = 6.0
#: #20 — events per window before the p90 fully replaces the mean (ramp).
DHW_QUANTILE_MIN_EVENTS: Final = 8
#: #18 — day-type samples at which the blend is half day-type, half pooled.
DHW_DAYTYPE_BLEND_K: Final = 14.0
#: #6 — a zone this close to its comfort floor forces the space pump on.
SPACE_PUMP_FLOOR_MARGIN_C: Final = 0.3

# --- Model & learning, v4.0.0 T4a --------------------------------------------
#
# Detection and learner-freezing ship default-ON: a freeze only stops
# learning, it never changes a plan, so both are plan-neutral guard
# extensions. Only the pieces that could move a plan are gated.
#: #26 — relax the comfort floor while a window is detected open.
CONF_OPEN_WINDOW_RELAX_ENABLED: Final = "open_window_relax_enabled"
DEFAULT_OPEN_WINDOW_RELAX_ENABLED: Final = False
#: #11 — nudge DHW readiness when the immersion element keeps rescuing it.
CONF_IMMERSION_FEEDBACK_ENABLED: Final = "immersion_feedback_enabled"
DEFAULT_IMMERSION_FEEDBACK_ENABLED: Final = False

#: #26 — the ventilation CUSUM: °C of accumulated colder-than-predicted
#: residual beyond the per-sample allowance before "window open" trips.
VENT_CUSUM_THRESHOLD_C: Final = 1.2
VENT_CUSUM_DRIFT_C: Final = 0.08
#: Per-sample cap on what feeds the ventilation CUSUM. Half the threshold,
#: so no single glitched reading can trip the detector alone — at least
#: three consecutive abnormal samples (~1.5 h) are needed, which is the
#: timescale of a window actually standing open.
VENT_CUSUM_CLIP_C: Final = VENT_CUSUM_THRESHOLD_C / 2.0
#: Hours without any residual feed before a tripped ventilation latch is
#: force-released. The feed dries up entirely in mild weather (the
#: heat-loss learner needs indoor−outdoor ≥ 6 °C), and a latch nothing
#: can feed would otherwise freeze every learner indefinitely.
VENT_CUSUM_STARVE_HOURS: Final = 6.0
#: #2241: time constant of the reference the ventilation CUSUM measures
#: from. The detector folds the residual's departure from what it normally
#: reads -- a level plus slopes on the interval's heat input and sun, fitted
#: over this horizon -- so a model bias the learners have not yet removed
#: (steady, or scaling with the heat put in as a meter or COP error does, or
#: with the sun as an aperture error does) folds nothing; only a change does.
#: The fit must hold across the longest window an occupant leaves open
#: (overnight, 8-12 h) while still following a bias that persists for days,
#: which the heat-loss learner itself takes days to remove.
VENT_CUSUM_REFERENCE_HOURS: Final = 24.0

# T4b — weather inputs (#21 #30). The humidity feed ships ungated: with no
# defrost evidence the derate is 1.0 everywhere, so it is inert by
# construction. The rain/snow split and the roof-snow solar damping move
# real physics, so each is gated.
#: #30 — weight the rain heat-loss multiplier by the liquid fraction of
#: precipitation. Snow does not wet the building envelope.
CONF_PRECIP_TYPE_ENABLED: Final = "precip_type_enabled"
DEFAULT_PRECIP_TYPE_ENABLED: Final = False
#: #30 — damp modelled solar gain for a while after heavy snowfall
#: (snow on roof glazing and low winter panes). Deliberately crude.
CONF_SNOW_ROOF_FACTOR_ENABLED: Final = "snow_roof_factor_enabled"
DEFAULT_SNOW_ROOF_FACTOR_ENABLED: Final = False
#: Open-Meteo's own snowfall convention: cm of snow ≈ 0.7 × mm of water.
SNOW_CM_PER_MM_WATER: Final = 0.7
#: Accumulated snowfall that counts as "heavy" (cm within a day).
SNOW_HEAVY_CM: Final = 2.0
#: Solar-gain multiplier while the roof is assumed snowed over, and how
#: long the assumption holds after the heavy fall.
SNOW_ROOF_DAMPING: Final = 0.5
SNOW_ROOF_DAYS: Final = 2.0

# T4b — the learners (#17 #36 #53 #2). Each ships its learning AND its
# application behind one flag: half-armed states (learning silently, then
# a config change suddenly applying weeks of unreviewed evidence) are
# worse than off.
#: #17 — cap planned electrical power to what the unit has actually
#: delivered per outdoor bucket, through T2's caps_extra channel.
CONF_CAPACITY_CURVE_ENABLED: Final = "capacity_curve_enabled"
DEFAULT_CAPACITY_CURVE_ENABLED: Final = False
#: Samples a 3 °C bucket needs before its envelope caps anything.
CAPACITY_MIN_SAMPLES: Final = 5
#: The cap can never starve the house: at least this fraction of
#: nameplate is always available. The program's worst failure mode is a
#: starved house at −15 °C, not an optimistic plan.
CAPACITY_FLOOR_FRACTION: Final = 0.6
#: Slow forgetting on the envelope so a one-off spike does not pin it.
CAPACITY_FORGET: Final = 0.999
#: #36 — learn a scale on the modelled solar aperture (window_area x
#: SHGC) from sunny-step residuals.
CONF_SOLAR_APERTURE_LEARNING_ENABLED: Final = "solar_aperture_learning_enabled"
DEFAULT_SOLAR_APERTURE_LEARNING_ENABLED: Final = False
SOLAR_APERTURE_MIN: Final = 0.3
SOLAR_APERTURE_MAX: Final = 2.0
#: Irradiance below this carries no aperture information, W/m².
SOLAR_APERTURE_MIN_IRRADIANCE: Final = 150.0
#: EWMA horizon for the regression moments (per accepted sample).
SOLAR_APERTURE_ALPHA: Final = 0.02
#: Accepted sunny samples before the learned scale applies.
SOLAR_APERTURE_MIN_SAMPLES: Final = 30
#: The dark gauge (#2223, class N-confounded-learner): an interval at or
#: below this irradiance carries no modelled solar term worth the name, so
#: the heat-loss folds take it and a sunlit one they leave to the aperture
#: learner. Also the refit pair's admission and the internal-gains gate --
#: one threshold, because they are one question. Justified where it binds:
#: at the shipped aperture product (10 m² x 0.7 x 0.7) the modelled solar
#: gain at 50 W/m² is 0.245 kW, which one half-hour interval at the house
#: capacity turns into 0.012 K, under 0.02 K of residual against the
#: learner's 1.0 K rejection.
HEAT_LOSS_MAX_SOLAR_W_M2: Final = 50.0
#: #53 — per-hour internal gains, started at the constant (D2-s3-11: no ridge).
CONF_INTERNAL_GAINS_LEARNING_ENABLED: Final = (
    "internal_gains_learning_enabled"
)
DEFAULT_INTERNAL_GAINS_LEARNING_ENABLED: Final = False
INTERNAL_GAINS_ALPHA: Final = 0.05
#: Per-hour ceiling as a multiple of the configured constant.
INTERNAL_GAINS_MAX_FACTOR: Final = 3.0
#: #2223: the share of the heat-loss walk the level must have traversed
#: before the hour shape folds. One residual feeds both learners, and the
#: ΔT that carries a heat-loss error is correlated with the hour, so the
#: shape absorbs the level until the level is pinned. At 0.9 the walk's
#: remaining distance is 10 % of the prior's error -- 5 % of the anchor on
#: a prior half again its truth -- which is the tolerance the class is
#: measured against (``dev/audit/rca/R10-N-confounded-learner.md``).
INTERNAL_GAINS_MIN_UA_CONFIDENCE: Final = 0.9
#: #2 — a standing learned bias on the ECL110 heat curve displace.
CONF_CURVE_LEARNING_ENABLED: Final = "curve_learning_enabled"
DEFAULT_CURVE_LEARNING_ENABLED: Final = False

# T5 — comfort floors (#16 #54). Both move the floor inside the objective,
# so both are gated; the mold guard is double-gated on its entity too.
#: #16 — raise the comfort floor by the model's own expected error at
#: each step's lead time, damped by trust and hard-capped.
CONF_CONFIDENCE_MARGINS_ENABLED: Final = "confidence_margins_enabled"
DEFAULT_CONFIDENCE_MARGINS_ENABLED: Final = False
#: The margin can never exceed this, however bad the history looks (K).
CONFIDENCE_MARGIN_CAP_C: Final = 0.8
#: #54 — keep every cold surface under the mold threshold.
CONF_MOLD_GUARD_ENABLED: Final = "mold_guard_enabled"
DEFAULT_MOLD_GUARD_ENABLED: Final = False
CONF_INDOOR_HUMIDITY_ENTITY: Final = "indoor_humidity_entity"
#: Temperature factor of the worst thermal bridge: surface temperature =
#: T_out + fRsi (T_room − T_out). 0.75 is the Swedish BBR guidance value.
CONF_THERMAL_BRIDGE_FRSI: Final = "thermal_bridge_frsi"
DEFAULT_THERMAL_BRIDGE_FRSI: Final = 0.75
#: Mold growth needs sustained surface RH above roughly this fraction.
MOLD_SURFACE_RH_LIMIT: Final = 0.8
#: #1495 — the mold-floor breach warning: fire when the measured room sits
#: this far (°C) below the computed mold-safe floor, so a DHW-only / blocked
#: install free-cooling past its promise is visible instead of silent.
CONF_MOLD_FLOOR_BREACH_MARGIN: Final = "mold_floor_breach_margin"
DEFAULT_MOLD_FLOOR_BREACH_MARGIN: Final = 0.5

# T6 — insight (#29 #52 #55 #65 #39 #40). Everything here reads the system;
# the only plan-affecting piece is the wear autotune, gated off by default.
#: #55 — what a compressor swap costs. 0 means wear books 0 SEK/start,
#: which keeps the counter pure observation until the user prices it.
CONF_COMPRESSOR_REPLACEMENT_COST: Final = "compressor_replacement_cost"
DEFAULT_COMPRESSOR_REPLACEMENT_COST: Final = 0.0
#: #55 — the manufacturer's rated start count the swap cost spreads over.
CONF_COMPRESSOR_RATED_STARTS: Final = "compressor_rated_starts"
DEFAULT_COMPRESSOR_RATED_STARTS: Final = 100000
#: #55 — feed the realised wear price (cost/rated) into the optimizer's
#: cycling penalty. The one T6 switch that changes plans.
CONF_WEAR_AUTOTUNE_ENABLED: Final = "wear_autotune_enabled"
DEFAULT_WEAR_AUTOTUNE_ENABLED: Final = False
#: #39 — refresh one what-if price tile after each scheduled solve.
#: Off by default: a rotation of the tile set is up to five extra solves of
#: real CPU, one for each degree tile and up to three for the power-cap tile.
CONF_PRICE_TILES_ENABLED: Final = "price_tiles_enabled"
DEFAULT_PRICE_TILES_ENABLED: Final = False
#: #65 — smoothing for the daily operation-score samples (~3 weeks).
SCORE_ALPHA: Final = 0.05
#: #908 — consecutive free-price days (mean spot <= 0.01) after which the
#: operation score resets to no-evidence instead of freezing: 1/SCORE_ALPHA,
#: the EMA's own memory horizon. Past it a frozen value claims memory the
#: score's arithmetic no longer has. Shorter runs still freeze.
SCORE_FREE_SPAN_RESET: Final = 20

# T7 — inverter frequency (#61). Observe is the default and actuates
# nothing; control is an explicit per-install opt-in AFTER the user has
# validated their number entity against the real hardware.
CONF_COMPRESSOR_FREQ_ENTITY: Final = "compressor_freq_entity"
#: Optional separate sensor carrying the ACTUAL compressor frequency.
#: Many number entities are setpoint registers that echo the last written
#: value — feedback read from one can never diverge, which makes the
#: watchdog decorative and teaches the map against a frozen setpoint.
CONF_COMPRESSOR_FREQ_SENSOR: Final = "compressor_freq_sensor"
#: Optional water mass-flow sensor in the heat pump's own loop (#2016), on its
#: supply and return probes' water, upstream of any mixing valve or secondary
#: source; past a DHW diverter on the space side, or before it with
#: ``CONF_HEAT_METER_SEES_DHW`` on. Measured heat (``flow_meter``).
CONF_FLOW_METER_ENTITY: Final = "flow_meter_entity"
# Optional house-circuit meter on the emitters' water, after any valve or buffer:
# the heat they received (``flow_meter.read_house_heat_kw``), never the pump's.
CONF_HOUSE_FLOW_METER_ENTITY: Final = "house_flow_meter_entity"
CONF_HOUSE_SUPPLY_TEMP_ENTITY: Final = "house_supply_temp_entity"
CONF_HOUSE_RETURN_TEMP_ENTITY: Final = "house_return_temp_entity"
#: Optional sensor carrying the heat the pump delivers, in W or kW (#1955
#: fold e). The direct reading of what the flow meter estimates, so it
#: outranks the meter whenever it is configured, and with a power entity it
#: makes COP an observable (``flow_meter.read_heat_output_kw``).
CONF_THERMAL_POWER_ENTITY: Final = "heat_pump_thermal_power_entity"
#: Whether the power and the thermal power entity are meters or a vendor's
#: model (R10-HOTFIX-COP-UNMEASURED): a COP is measured only from metered heat
#: over metered power (``thermal_model.InstallCapability.cop_measured``), while
#: every learner trains on either. ``auto`` reads an entity whose id names an
#: estimate (``ESTIMATE_ID_MARK``, as an "Estimated Power Draw" sensor's does) as
#: one and any other as a meter; the explicit answers override it.
CONF_POWER_SOURCE: Final = "heat_pump_power_source"
CONF_THERMAL_POWER_SOURCE: Final = "heat_pump_thermal_power_source"
METER_SOURCE_AUTO: Final = "auto"
METER_SOURCE_METER: Final = "meter"
METER_SOURCE_ESTIMATE: Final = "estimate"
DEFAULT_METER_SOURCE: Final = METER_SOURCE_AUTO
ESTIMATE_ID_MARK: Final = "estimat"
#: Whether the heat reading (the heat counter, else the thermal power entity,
#: else the flow meter) sees the hot-water circuit, as a meter ahead of the diverter does. Declared,
#: never assumed: off, a hot-water interval records no measured COP.
CONF_HEAT_METER_SEES_DHW: Final = "heat_meter_sees_dhw"
DEFAULT_HEAT_METER_SEES_DHW: Final = False
#: An instantaneous COP sensor (#4002), the COP evidence alone (``flow_meter.read_cop``), with a
#: source and a hot-water flag of its own (``thermal_model.probe_install``). Off, the learner below
#: takes no evidence and the plan prices the law in force at the configured ``cop_scale``.
CONF_COP_ENTITY: Final = "heat_pump_cop_entity"
CONF_COP_SOURCE: Final = "heat_pump_cop_source"
CONF_COP_SEES_DHW: Final = "heat_pump_cop_sees_dhw"
CONF_COP_LEARNING_ENABLED: Final = "cop_learning_enabled"
DEFAULT_COP_LEARNING_ENABLED: Final = True
CONF_FREQ_CONTROL_MODE: Final = "freq_control_mode"
#: The two frequency-control stages. Anything unrecognised in config reads
#: as observe. Here rather than in ``freq_control`` because ``entry_config``
#: parses them, and ``freq_control`` reads the plan's running rule from
#: ``thermal_model``, which reads ``entry_config``.
FREQ_MODE_OBSERVE: Final = "observe"
FREQ_MODE_CONTROL: Final = "control"
DEFAULT_FREQ_CONTROL_MODE: Final = FREQ_MODE_OBSERVE
#: The compressor's frequency range where no number entity publishes one:
#: a sensor-only install's whole range (#1067), and the stand-in for a
#: min or max attribute a number entity leaves out.
CONF_COMPRESSOR_FREQ_MIN_HZ: Final = "compressor_freq_min_hz"
DEFAULT_COMPRESSOR_FREQ_MIN_HZ: Final = 20.0
CONF_COMPRESSOR_FREQ_MAX_HZ: Final = "compressor_freq_max_hz"
DEFAULT_COMPRESSOR_FREQ_MAX_HZ: Final = 120.0
#: How far the comfort floor is relaxed while a window is open (gated).
OPEN_WINDOW_RELAX_C: Final = 1.0
#: #11 — measured power above nameplate by this factor reads as the
#: immersion element, not the compressor.
IMMERSION_FACTOR: Final = 1.15
#: #12 — samples a 3 °C bucket needs before its baseline is trusted.
COP_BASELINE_MIN_SAMPLES: Final = 20
#: Weeks-scale EWMA for the long COP baseline.
COP_BASELINE_ALPHA: Final = 0.02
#: #12 — accumulated relative COP shortfall before the repair issue.
COP_HEALTH_THRESHOLD: Final = 0.8
COP_HEALTH_DRIFT: Final = 0.01

# Weather sensitivity parameters
CONF_WIND_SENSITIVITY: Final = "wind_sensitivity_factor"  # fraction per m/s
CONF_RAIN_HEAT_LOSS_MULTIPLIER: Final = "rain_heat_loss_multiplier"  # multiplier

# Optimization settings
CONF_OPTIMIZATION_INTERVAL: Final = "optimization_interval"  # minutes
CONF_PRICE_WEIGHT: Final = "price_weight"
CONF_COMFORT_WEIGHT: Final = "comfort_weight"
CONF_COMFORT_WEIGHT_OLD_SCALE: Final = "comfort_weight_old_scale"  # no field: set by the migration to 7.5, dropped by comfort_learning.restated_options

# Defaults
DEFAULT_TARGET_TEMP: Final = 21.0
DEFAULT_MIN_TEMP: Final = 19.0
DEFAULT_MAX_TEMP: Final = 23.0
DEFAULT_NIGHT_MIN_OFFSET: Final = 0.5  # K
NIGHT_MIN_OFFSET_MAX: Final = 3  # K, the most the form offers
DEFAULT_COMFORT_TEMP_DAY: Final = 21.0
DEFAULT_COMFORT_TEMP_NIGHT: Final = 19.5
#: The day/night comfort selectors' own range. The cross-field rules in
#: ``comfort_band`` demand nothing a slider cannot produce, so the rule
#: and the selector share these bounds (issue #92) instead of each
#: carrying its own copy of the numbers.
COMFORT_TEMP_DAY_SELECTOR_MIN: Final = 16
COMFORT_TEMP_DAY_SELECTOR_MAX: Final = 26
COMFORT_TEMP_NIGHT_SELECTOR_MIN: Final = 15
COMFORT_TEMP_NIGHT_SELECTOR_MAX: Final = 24
DEFAULT_DAY_START_HOUR: Final = 7
DEFAULT_DAY_END_HOUR: Final = 22

DEFAULT_HOUSE_THERMAL_MASS: Final = 10.0  # kWh/°C - typical well-insulated house
DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT: Final = 0.15  # kW/°C
DEFAULT_SLAB_THERMAL_MASS: Final = 5.0  # kWh/°C - concrete slab
DEFAULT_SLAB_HEAT_TRANSFER: Final = 0.8  # kW/°C - slab to room
DEFAULT_HEAT_PUMP_COP_NOMINAL: Final = 3.5
DEFAULT_COP_MAP: Final = ""  # off: the nameplate curve prices COP
DEFAULT_COP_MAP_INCLUDES_DEFROST: Final = True
DEFAULT_HEAT_PUMP_MAX_POWER: Final = 5.0  # kW
DEFAULT_HEAT_PUMP_MIN_POWER: Final = 1.0  # kW
#: COP share lost at max power against min power. 0 prices no part-load
#: effect: without a heat meter the slope is not observable on an install.
DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE: Final = 0.0
#: Upper bound on the configured derate; the plant grid of
#: dev/audit/harnesses/r10_cop_partload.py spans 0.03-0.19 at fixed lift.
MAX_HEAT_PUMP_COP_PARTLOAD_DERATE: Final = 0.5

# Two-zone defaults
DEFAULT_UPPER_FLOOR_THERMAL_MASS: Final = 3.0  # kWh/°C - lighter (radiators + air)
DEFAULT_LOWER_FLOOR_THERMAL_MASS: Final = 8.0  # kWh/°C - heavy concrete slab
DEFAULT_UPPER_FLOOR_HEAT_LOSS: Final = 0.08  # kW/°C
DEFAULT_LOWER_FLOOR_HEAT_LOSS: Final = 0.07  # kW/°C
DEFAULT_INTER_ZONE_TRANSFER: Final = 0.5  # kW/°C - open layout heat transfer
DEFAULT_RADIATOR_POWER_FRACTION: Final = 0.4  # 40% to radiators, 60% to floor
DEFAULT_UPPER_FLOOR_AREA_RATIO: Final = 0.5  # equal floors
DEFAULT_BUFFER_TANK_VOLUME: Final = 35.0  # liters
DEFAULT_BUFFER_TANK_LOSS: Final = 0.01  # kW/°C - small tank

# Below this volume the buffer tank is not treated as a store, whatever the
# valve mode: the physics (valve delivery, standing loss, the temperature cap)
# stay modelled, but the terminal credit and the settlement cap ignore it, so
# the optimizer cannot plan around charge it could never meaningfully hold.
# The default 35 L tank is worth ~0.8 kWh over a 20 K swing -- below the
# resolution of a single 15-minute step -- and the honest behaviour at that
# size is to stop pretending (item 27). 100 L over a 30 K usable swing is
# ~3.5 kWh, a couple of hours of winter house load, which is where a store
# starts to be able to move money.
BUFFER_STORE_MIN_VOLUME: Final = 100.0  # liters

# Solar gain defaults
DEFAULT_WINDOW_AREA: Final = 10.0  # m² total glazing area
DEFAULT_SOLAR_ORIENTATION_FACTOR: Final = 0.7  # south-facing bias
DEFAULT_SOLAR_HEAT_GAIN_COEFF: Final = 0.7  # typical double-glazed low-e
DEFAULT_SOLAR_UPPER_FRACTION: Final = 0.4  # 40% upper, 60% lower (open layout, sun hits lower floor)

# DHW defaults
DEFAULT_DHW_TANK_VOLUME: Final = 200.0  # liters
DEFAULT_DHW_SETPOINT: Final = 55.0  # °C - "ready" temperature at window start
DEFAULT_DHW_MIN_TEMP: Final = 45.0  # °C - usable minimum inside demand windows

# How far below the setpoint the usable minimum is allowed to sit. A minimum
# equal to the setpoint leaves no deadband at all: the tank would have to hold
# exactly its target, so the pump would short-cycle against its own hysteresis
# chasing a band of zero width. The card clamps its slider to the ceiling this
# implies, but the ceiling is enforced in ``apply_schedule`` too, because both
# it and ``simulate_plan`` can be called straight from an automation.
DHW_MIN_TEMP_SETPOINT_MARGIN: Final = 5.0  # °C
DEFAULT_DHW_DAILY_CONSUMPTION: Final = 150.0  # liters/day average household

# Standby cooling of the DHW tank, stated at a reference condition: a tank at
# 45 °C surrounded by 20 °C air loses 0.3 °C per hour. The optimizer converts
# this into a UA value (kW/°C) using the tank's thermal mass, and the
# coordinator refines it from measured decay.
DEFAULT_DHW_COOLING_RATE: Final = 0.3  # °C/h
DHW_COOLING_REFERENCE_TANK_TEMP: Final = 45.0  # °C
DHW_COOLING_REFERENCE_AMBIENT_TEMP: Final = 20.0  # °C
DHW_COOLING_REFERENCE_DELTA: Final = DHW_COOLING_REFERENCE_TANK_TEMP - DHW_COOLING_REFERENCE_AMBIENT_TEMP
DEFAULT_TANK_ROOM_TEMP: Final = DHW_COOLING_REFERENCE_AMBIENT_TEMP  # °C, the reference room
# Plausible bounds for the learned rate — a tank that appears to cool outside
# these is being contaminated by draws or a bad sensor reading.
DHW_COOLING_RATE_MIN: Final = 0.05  # °C/h
DHW_COOLING_RATE_MAX: Final = 3.0  # °C/h

# Standby cooling of the buffer tank, stated the same way as the DHW tank so it
# can be learned by the same estimator. A buffer tank holds very little water,
# so even a modest heat loss moves its temperature quickly: 6 °C/h at 25 °C
# above ambient. That is chosen to reproduce the previous fixed 0.01 kW/°C,
# since UA = rate * C / 25 and a 35 L tank has C = 0.0407 kWh/°C.
DEFAULT_BUFFER_COOLING_RATE: Final = 6.0  # °C/h
BUFFER_COOLING_RATE_MIN: Final = 0.5  # °C/h
BUFFER_COOLING_RATE_MAX: Final = 30.0  # °C/h

# ...and all three of those numbers are for a 35 L tank. They cannot be applied
# unscaled to a larger one.
#
# The UA is derived as `rate * C / 25`, and C scales with volume -- so holding
# the rate fixed makes UA scale with volume too. Physically UA follows the tank's
# *surface area*, which grows as volume^(2/3). Cooling rate is UA/C, so it falls
# as volume^(-1/3): a bigger tank has proportionally less skin to lose heat
# through, which is why large accumulators hold their charge overnight and a
# small buffer does not.
#
# Left unscaled the error is severe and it silently kills the case for storing
# anything. A 750 L tank at the 35 L rate is modelled as losing 43.8 kWh over
# six hours from a 26.1 kWh charge -- 168 % of the charge. The clamp floor is
# worse than the default, because it stops the *learner* from ever finding the
# truth: at 0.5 °C/h a 750 L tank still models 17 W/K against a real ~2 W/K.
# The heat capacity these tanks are modelled with is :data:`WATER_SPECIFIC_HEAT`,
# defined once beside the water density above.


# Bounds on how well or badly a tank can physically be insulated, in W/m2K.
# Scaling the legacy rate geometrically is the right *shape* but keeps its
# magnitude, and that magnitude is not physical: 6 C/h at 35 L works out at
# 9.7 W/K, which for a tank of roughly 0.64 m2 implies no insulation at all.
# Deriving the clamp from surface area and an insulation quality instead means
# the learner can reach what a real accumulator actually does -- around
# 2 W/K for 750 L -- rather than being floored several times above it.
BUFFER_INSULATION_U_BEST: Final = 0.2  # W/m2K, thick modern insulation
BUFFER_INSULATION_U_TYPICAL: Final = 1.0  # W/m2K, an ordinary insulated tank
BUFFER_INSULATION_U_WORST: Final = 8.0  # W/m2K, effectively a bare cylinder


# --- One finite-float coercion (D7-s2-58, #2239) ---------------------------
#
# Here, the package's one dependency-free module, rather than in inputs.py:
# a model, a learner, the config parse and the glue all ask "is this value a
# finite number", and inputs.py's reader runs on Home Assistant's clock, so
# reading the answer there would lift every pure caller into the glue layer.
# Nine coercers each answered it with their own bool, text, NaN and overflow
# policy before this; tests/finite_boundary.py's census holds the count at one.


@overload
def finite_float(value: Any) -> float | None: ...
@overload
def finite_float(value: Any, default: float) -> float: ...
@overload
def finite_float(value: Any, default: float | None) -> float | None: ...
def finite_float(value: Any, default: float | None = None) -> float | None:
    """``value`` as a finite float; anything else is ``default``.

    The one coercion every reader shares (D7-s2-58): ``None``, text that is not a number,
    NaN, an infinity and an int past a double (an attribute- or service-fed value orjson
    never parsed) are all unreadable, never a raise and never a non-finite number handed on
    to the solver. Only a real number or text is read: a ``bool`` is not a number here,
    although ``float()`` takes it -- ``True`` read as 1.0 kW, 1.0 degC or a 1 degC away
    target is a guess, not a reading -- and neither are bytes.
    """
    if type(value) is float: return value if math.isfinite(value) else default  # most values; the ``Real`` test below is dear
    if isinstance(value, bool) or not isinstance(value, (Real, str)):
        return default
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return default
    return result if math.isfinite(result) else default


def typed_number(value: Any) -> int | float | None:
    """``value`` where it is a finite int or float, else None: a seam that parses neither text nor other types."""
    if type(value) is float or type(value) is int:  # most values, in one comparison: NaN, an infinity and an int past a double fail it
        return value if -sys.float_info.max <= value <= sys.float_info.max else None
    return value if isinstance(value, (int, float)) and finite_float(value) is not None else None


def typed_int(value: Any) -> int | None:
    """``value`` where it is a whole number and not a ``bool``, else None."""
    number = typed_number(value)
    return number if isinstance(number, int) else None


def finite_floats(raw: Any) -> list[float] | None:
    """``raw`` as a list of finite floats, or None: not a list, or one element is no number."""
    if not isinstance(raw, list):
        return None
    values = [float(number) for v in raw if (number := typed_number(v)) is not None]
    return values if len(values) == len(raw) else None


def stored_count(raw: Any) -> int | None:
    """A stored sample count a fold could have written, else None (D1-s2-03).

    A count past int64 wedges the published state's ``np.isfinite`` on every cycle, across
    restarts. No fold reaches 2**31 in a lifetime, so past it the count is corrupt, not evidence.
    """
    count = finite_float(raw)
    return int(count) if count is not None and count.is_integer() and 0 <= count <= 2**31 else None


def clamp[N: float](value: N, low: N, high: N) -> N:
    """``value`` held inside ``low`` to ``high``; ``low`` where it is not a number.

    The order of the arguments decides what NaN becomes, and the hand-written spellings answered it
    with opposite ends (D7-s3-79): an unknown efficiency read as a perfect one. ``low`` also wins where the ends cross.
    """
    return max(low, min(value, high))


def same_setting(stored: Any, posted: Any) -> bool:
    """Whether two values are one setting: a number equals its text and a rounded copy of itself, never a bool."""
    if isinstance(stored, bool) != isinstance(posted, bool):
        return False
    if stored == posted or (isinstance(stored, str) and isinstance(posted, str)):
        return bool(stored == posted)
    was, now = finite_float(stored), finite_float(posted)
    return was is not None and now is not None and math.isclose(was, now, rel_tol=1e-9, abs_tol=1e-9)


def buffer_tank_surface_area(volume_litres: float) -> float:
    """Outer area of a tank of this volume, m2.

    Assumes an upright cylinder about two and a half times as tall as it is
    wide, which is what accumulators of every size look like. Exactness does not
    matter here; the volume^(2/3) growth does.
    """
    volume = finite_float(volume_litres)
    if volume is None:
        return 0.0
    volume_m3 = max(volume, 1e-6) / 1000.0
    diameter: float = (volume_m3 / 1.963) ** (1.0 / 3.0)  # H = 2.5 D
    return 9.42 * diameter * diameter  # side + both ends


def buffer_cooling_rate_bounds(volume_litres: float) -> tuple[float, float]:
    """Clamp range for the learned cooling rate at a given tank volume, C/h.

    Converted from the insulation bounds above through this tank's own geometry
    and thermal mass, since the learner speaks in C/h while the physics is a UA.
    """
    area = buffer_tank_surface_area(volume_litres)
    capacity = max(float(volume_litres), 1e-6) * WATER_SPECIFIC_HEAT
    if area <= 0.0 or capacity <= 0.0:
        return BUFFER_COOLING_RATE_MIN, BUFFER_COOLING_RATE_MAX
    # rate = UA * reference_delta / C, with UA in kW/K.
    to_rate = DHW_COOLING_REFERENCE_DELTA / capacity / 1000.0
    return (BUFFER_INSULATION_U_BEST * area * to_rate, BUFFER_INSULATION_U_WORST * area * to_rate)


def default_buffer_cooling_rate(volume_litres: float) -> float:
    """Prior for the cooling rate at a given volume, before anything is learned.

    Derived the same way as the bounds, from an ordinarily-insulated tank. The
    old flat 6 C/h came out at 9.7 W/K on a 35 L tank -- above the bare-cylinder
    ceiling above, i.e. a prior that assumed *worse* than no insulation at all,
    and 30x too lossy by the time it was applied to an accumulator.
    """
    area = buffer_tank_surface_area(volume_litres)
    capacity = max(float(volume_litres), 1e-6) * WATER_SPECIFIC_HEAT
    if area <= 0.0 or capacity <= 0.0:
        return DEFAULT_BUFFER_COOLING_RATE
    return BUFFER_INSULATION_U_TYPICAL * area * DHW_COOLING_REFERENCE_DELTA / capacity / 1000.0

# The house heat loss coefficient the user configures is a nameplate estimate.
# What the optimizer actually needs is how fast *this* house loses heat, so the
# coordinator learns a dimensionless correction factor from the error between
# predicted and observed indoor temperature. 1.0 means the configured value is
# exactly right; the bounds stop a bad sensor or an open window from running
# away with the model.
DEFAULT_HOUSE_HEAT_LOSS_SCALE: Final = 1.0
HOUSE_HEAT_LOSS_SCALE_MIN: Final = 0.3
HOUSE_HEAT_LOSS_SCALE_MAX: Final = 3.0

# How much of the total loss belongs to the lower zone, relative to the
# configured split (item 31).
#
# `house_heat_loss_scale` multiplies *both* zone losses, so it can move the
# total but never the split. Learning both zone losses independently alongside
# it would give three parameters for two degrees of freedom -- they would trade
# off against each other and drift without ever hurting the fit. So the two are
# given separate jobs: the scale owns the level and is fitted from the upper
# zone, which this ratio does not touch; the ratio owns the split and is fitted
# from the lower zone, given the scale. Two parameters, two independent
# measurements, no collinearity.
#
# It stays at 1.0 unless a real lower-floor sensor is configured. Without one the
# lower zone is an estimate derived from the floor return water, and fitting
# against it would be fitting against a fabricated target.
DEFAULT_LOWER_FLOOR_LOSS_RATIO: Final = 1.0
LOWER_FLOOR_LOSS_RATIO_MIN: Final = 0.3
LOWER_FLOOR_LOSS_RATIO_MAX: Final = 3.0
# What the heat-loss learners replay as the interval's heat input, worst
# first: the commanded draw carries every delivery shortfall into the fit, a
# metered draw does not, and a measured heat carries no COP inference at all.
# Evidence on an earlier basis than the one in force is void against it
# (G-ID-3); a later one is kept. The third is earned at the first fold that
# replayed a measured heat (``heat_energy.HeatEnergyMeter.earned``), not
# configured, so a meter the replay never uses keeps the scale. On a thermal
# power install an interval without a usable reading still replays the draw
# under it, as #2753 does: freezing those would be worse on a combination
# selector, where no interval is space-only. A counter install folds the
# scale at span close alone, so it mixes nothing.
HEAT_LOSS_BASES: Final = ("commanded", "metered", "measured_heat")
#: The heat-loss learners by their store key: what the one void path
#: (``ThermalLearning._void``) resets and the reset action's ``learners`` offers.
HEAT_LOSS_LEARNERS: Final = ("house_heat_loss_scale", "lower_floor_loss_ratio")
#: A factory reset's scopes (R10-FACTORY-RESET), the service's ``scope`` and the
#: options step's choice: the settings, every learned store, or both.
FACTORY_RESET_SCOPES: Final = ("settings", "learners", "both")

# DHW demand window defaults
DEFAULT_DHW_SCHEDULE_ENABLED: Final = True
DEFAULT_DHW_WINDOWS: Final = "06:00-08:30, 17:00-22:00"
# Outside the demand windows there is no availability requirement. The default
# equals the tank ambient temperature, i.e. "let it coast".
DEFAULT_DHW_IDLE_MIN_TEMP: Final = 20.0  # °C

# DHW anti-legionella defaults
DEFAULT_DHW_LEGIONELLA_ENABLED: Final = True
DEFAULT_DHW_LEGIONELLA_TEMP: Final = 60.0  # °C
DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS: Final = 7.0

# Weather sensitivity defaults.
#
# Wind: heat loss scales as (1 + sensitivity × wind speed). Only the
# infiltration and convective-film share of the loss responds to wind at all —
# transmission through the insulated envelope does not — so for a reasonably
# tight house the whole-house effect is a few percent per m/s. Measured
# infiltration studies put a 10 m/s wind at roughly +20-40% loss, i.e. a
# sensitivity of 0.02-0.04. The previous default of 0.15 claimed +150% at
# 10 m/s: a physically implausible figure that made every windy forecast
# panic-charge the house, and the passive learner then spent weeks walking the
# overall loss scale back down to compensate. Existing installations keep
# whatever value is stored in their config entry; only new setups see this.
DEFAULT_WIND_SENSITIVITY: Final = 0.03  # 3% heat loss increase per m/s wind
DEFAULT_RAIN_HEAT_LOSS_MULTIPLIER: Final = 1.15  # 15% increase when raining

# ECL110 defaults (manual "Displace" = parallel heat-curve shift in °C).
# R5-D12-01 deleted the DEFAULT_*_TOPIC trio: a topic is exactly its stored
# value, and no shipped default stands in for an absent key anywhere.
DEFAULT_ECL110_QOS: Final = 1
DEFAULT_ECL110_RETAIN: Final = False
DEFAULT_ECL110_DISPLACE_MIN: Final = -20.0
DEFAULT_ECL110_DISPLACE_MAX: Final = 20.0
DEFAULT_ECL110_PID_TIME_CONSTANT: Final = 1.5  # hours, first-order approximation
DEFAULT_HEAT_CURVE_TARGET_KIND: Final = HEAT_CURVE_KIND_OFFSET
# The most the entity arm may offset the curve, K, either way; the user range is
# 0.5 to 5 K. Web research handoff-body/r10-ghc-research 52f5a442, BODY.md, its
# "Recommended defaults" row "O5a band | 3 K | 0.5 to 5 K": 5 K is one
# controller's own user correction (documented, a third-party app), 3 K an estimate between
# that and SG-Ready's +1/+2 offset steps (NIBE, documented).
DEFAULT_HEAT_CURVE_OFFSET_BAND_K: Final = 3.0
HEAT_CURVE_OFFSET_BAND_RANGE_K: Final = (0.5, 5.0)
# Kind persistent, the same research body's "Recommended defaults" rows. Band
# (O5a): the offset kind's 3 K and 0.5 to 5 K, for the same reasons. Writes per
# local day (O5b), restores included: 12, six displace-and-restore episodes,
# under Daikin's documented 7000 a year (about 19 a day; forum-quoted) and 66 %
# of a 100k-cycle NAND cell over 15 years (Micron, documented); 12 rather than
# 19 rests on wear levelling (estimate). 0 writes nothing; 48 is above Daikin's
# quota. Dwell (O5c): 60 min, about three radiator time constants of ~20 min
# (forum); SG-Ready's 10 min minimum (documented, secondary) is under the 15 min
# floor, 6 h covers a slow floor (2 to 3 h, forum).
DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K: Final = 3.0
HEAT_CURVE_PERSISTENT_BAND_RANGE_K: Final = (0.5, 5.0)
DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY: Final = 12
HEAT_CURVE_PERSISTENT_WRITES_PER_DAY_RANGE: Final = (0, 48)
DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES: Final = 60
HEAT_CURVE_PERSISTENT_MIN_DWELL_RANGE_MINUTES: Final = (15, 360)


# How long a hand-arranged plan stays pinned, measured from the moment it is
# applied. Applying again restarts the clock.
#
# 20 rather than 24 is load-bearing, so do not quietly round it up. The
# optimizer's horizon is 24 h, so a 24-hour override would cover the whole
# horizon at every moment and leave no free step -- re-applying daily would
# switch the optimizer off while appearing to leave it on. At 20 there is always
# a tail of about four hours it still owns. The invariant is *override shorter
# than horizon*, not the number 20.
#
# Both sides obey this one constant: the service uses it as the `expires_at`
# default, and the card publishes it to the chart as the ceiling a slot may be
# dragged to. If they drifted apart, the card would show slots as pinned past
# the point where `channel_pins` frees them, which is the bug this replaced.
MANUAL_PLAN_WINDOW_HOURS: Final = 20
DEFAULT_OPTIMIZATION_INTERVAL: Final = 30  # minutes
DEFAULT_PRICE_WEIGHT: Final = 1.0
DEFAULT_COMFORT_WEIGHT: Final = 5.0

# Optimization modes
MODE_COMFORT: Final = "comfort"
MODE_ECONOMY: Final = "economy"
#: How much lower the plan may take the house in economy mode, in K. Economy
#: buys savings with comfort, and this is the whole of what it spends: the band
#: widens downward and nothing else about the solve changes.
#:
#: A price-weight multiplier was the obvious alternative and was measured and
#: rejected. It is the same degree of freedom the comfort learner already owns
#: and would be erased by it, it does nothing at all in the two winter profiles
#: where a savings mode is most wanted, and it raised the bill 29 % on the
#: shoulder profile. Widening the band measures -24.6 % on winter_typical and
#: -18.9 % on winter_narrow, and only -4.5 % on flat prices -- the right shape
#: for a mode that promises savings in exchange for comfort.
ECONOMY_MIN_TEMP_WIDENING: Final = 1.5  # K
#: Economy is not a licence to freeze the house. Whatever the configured floor,
#: the widening stops here.
ECONOMY_ABSOLUTE_FLOOR: Final = 15.0  # °C
MODE_OFF: Final = "off"
MODE_BOOST: Final = "boost"
MODE_AUTO: Final = "auto"

#: Every mode the service and the persistence layer accept. Written out inline
#: in the service schema before this, so there was no single place to add one.
OPERATION_MODES: Final = (MODE_AUTO, MODE_COMFORT, MODE_ECONOMY, MODE_OFF, MODE_BOOST)
#: The modes whose cycle solves a plan. In every other one a fixed rule runs and
#: the coordinator still holds the last solve, which is not what the pump follows.
SOLVING_MODES: Final = (MODE_AUTO, MODE_ECONOMY)

#: The entry title the setup form offers, and the English device name.
DEFAULT_DEVICE_NAME: Final = "Heat Pump Optimizer"

#: The states Optimization Mode and Heat Pump Action may publish (#558 D3).
#: These are SensorDeviceClass.ENUM option lists, so Home Assistant raises
#: ValueError on every state write outside them -- a missing member is a dead
#: entity on a real install, not a cosmetic gap. Both are the measured union
#: of their producers, and the producers are named so the next reader
#: re-derives rather than trusting the list.
#:
#: Optimization Mode publishes ``self._mode``, which only OPERATION_MODES can
#: reach: the set_mode service schema is ``vol.In(OPERATION_MODES)``,
#: climate.py and switch.py pass MODE_ constants, and the restore path admits
#: a stored value only when it is already a member.
#:
#: Heat Pump Action publishes ``current_action["mode"]``.
#: tests/entities.py derives this set from optimizer.py, coordinator.py,
#: sysid.py, boost.py and manual_plan.py, so a new mode fails there first.
HEAT_PUMP_ACTION_STATES: Final = (
    "boost", "comfort", "eco", "hot_water", "idle", "normal", "off", "pre_heat",
    "system_identification",
)

# Service names
SERVICE_RUN_OPTIMIZATION: Final = "run_optimization"
SERVICE_SET_MODE: Final = "set_mode"
SERVICE_SET_THERMAL_PARAMS: Final = "set_thermal_parameters"
SERVICE_SET_AWAY: Final = "set_away"
SERVICE_SET_BOOST: Final = "set_boost"

# The buffer tank key is defined after the staleness table above, so its age
# limit is registered here rather than inline.
INPUT_MAX_AGE_MINUTES[CONF_BUFFER_TANK_TEMP_ENTITY] = QUIET_STORE_MAX_AGE_MINUTES
INPUT_MAX_AGE_MINUTES[CONF_BUFFER_ROOM_TEMP_ENTITY] = QUIET_STORE_MAX_AGE_MINUTES  # quiet air; stale: the number
INPUT_MAX_AGE_MINUTES[CONF_PV_PRODUCTION_ENTITY] = 30.0
INPUT_MAX_AGE_MINUTES[CONF_PV_FORECAST_ENTITIES] = 1440.0
# Matches the indoor sensor: it is the same kind of measurement, read on the
# same cycle. A key missing from this table gets no age limit at all, which
# silently disables the staleness watchdog for it.
INPUT_MAX_AGE_MINUTES[CONF_LOWER_FLOOR_TEMP_ENTITY] = QUIET_STORE_MAX_AGE_MINUTES
# The mixing-valve target is deliberately ABSENT (R9 F4.2, carry-1655): it is
# a set-point, stamped only when a person or an automation changes it, so its
# age is "how long since someone decided", not "how long since anyone
# checked" -- the external-heat flag's case below. Under the 60 min limit it
# carried, a target left alone for an hour read stale and the model fell back
# to the configured one. A dead valve still fails closed: `unavailable` and
# `unknown` are refused before any age is read.
# A stalled hot sensor on the wood side would look like an indefinite free
# fire, which is the expensive failure direction -- these go stale early.
INPUT_MAX_AGE_MINUTES[CONF_VALVE_OUTLET_TEMP_ENTITY] = 60.0
INPUT_MAX_AGE_MINUTES[CONF_WOOD_TANK_TOP_ENTITY] = 60.0
INPUT_MAX_AGE_MINUTES[CONF_WOOD_TANK_BOTTOM_ENTITY] = 60.0
# The external-heat override, and ONLY when it reads as a number. A flue
# probe stuck hot on a flat battery looks like an indefinite free fire — the
# same failure the probes above are gated against — and a probe re-reports
# every poll, so its age means something. A flag does not: the slot also
# accepts input_boolean/switch/binary_sensor, and a helper is written only
# when it changes, so its age is "how long since the user decided", not "how
# long since anyone checked". _external_heat_override therefore reads the
# flag case UNBOUNDED and only numbers land on this limit; ageing a helper
# out would silently discard a deliberate setting in both directions.
INPUT_MAX_AGE_MINUTES[CONF_EXTERNAL_HEAT_ENTITY] = 60.0

# What the pump says about itself. The reference integration polls the Tuya
# cloud every 3 minutes by default, and in MQTT push mode does not poll at
# all — it pushes on change — so these horizons are set well clear of a
# healthy reporting gap rather than tuned to a poll interval.
#
# Mode and fault are slow-moving state: an hour without a report is the
# threshold at which "what the pump last said" stops being evidence about
# what it is doing now.
INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_MODE_ENTITY] = 60.0
#: How long the LAST RECOGNISED mode may keep acting after the entity stopped
#: being readable. Without a bound this fallback made the horizon above
#: functionally inert: an unreadable reading fell back to the last good mode,
#: which restored identical capability with ``mode_observed`` still true, and
#: nothing ever cleared it. A pump last seen cooling whose mode entity then
#: died left space heating hard-zeroed and the learners frozen for the life of
#: the install, recoverable only by clearing the slot or restarting Home
#: Assistant. ``pump_signals``' own rule says it plainly: "a cooling mode read
#: six hours ago must not still be freezing the learners".
#:
#: Three hours: comfortably longer than the reading's own 60 minute horizon,
#: so an ordinary poll gap or a brief restart never disturbs a real mode; and
#: comfortably shorter than the six hours the rule names as too long. Past it
#: the mode resolves to full capability -- "plan normally", the documented
#: safe direction -- and a repair issue says the entity has gone quiet.
MODE_LAST_GOOD_MAX_AGE_MINUTES: Final = 180.0
INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_FAULT_ENTITY] = 60.0
# Defrost is an event, not a state: an old defrost flag describes a cycle
# that finished long ago, and a stuck "on" would read as a pump permanently
# buying no heat. Matched to the power meter's horizon — it is the same kind
# of fast signal, read on the same cycle.
INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_DEFROST_ENTITY] = 30.0
INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_DUTY_ENTITY] = 30.0  # as fast as defrost; stale reads as no duty
# Online is a liveness signal, so an old one is worth nothing by definition.
# Note what this horizon does NOT do: in cloud mode a pump that has dropped
# off the network still produces a *fresh* online entity saying "off",
# because that integration keeps polling Tuya successfully and writes the
# entity on every cycle. The cloud gap is closed by this signal's VALUE, not
# by its age; the horizon only catches the source integration itself going
# silent.
INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_ONLINE_ENTITY] = 30.0
# The pump's own electric heat and its night mode are fast signals about what
# the machine is doing RIGHT NOW, not slow-moving state: a booster that ran an
# hour ago says nothing about this interval's meter reading, and a night-mode
# flag read this morning must not still be skipping folds this afternoon.
# Matched to the defrost horizon for that reason -- same kind of signal, read
# on the same cycle -- rather than to mode and fault's hour.
INPUT_MAX_AGE_MINUTES.update(dict.fromkeys((
    CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
), 30.0))
# Supply and return water are the FASTEST temperatures on the plant: they
# swing several K within one compressor cycle, so a reading half an hour old
# describes a different operating point, not this interval's lift. The power
# meter's horizon is the right precedent -- both are "what the machine is
# doing right now", read on the same cycle -- and the outdoor forecast's
# three hours is exactly the wrong one, because that horizon is generous
# precisely because outdoor air does not move fast.
INPUT_MAX_AGE_MINUTES.update(dict.fromkeys((
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, CONF_FLOW_METER_ENTITY,
    CONF_HOUSE_FLOW_METER_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY,
    CONF_THERMAL_POWER_ENTITY, CONF_COP_ENTITY,
), 30.0))

# Humidity drives the mold floor: a frozen sensor would hold a raised floor
# forever, so it gets the reader's indoor-scale limit.
INPUT_MAX_AGE_MINUTES[CONF_INDOOR_HUMIDITY_ENTITY] = 120.0

# The hybrid second heat source's keys (#4001); hybrid_source.py says what each means.
CONF_HYBRID_SOURCE_ENABLED: Final = "hybrid_source_enabled"
CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: Final = "hybrid_source_availability_entity"
CONF_HYBRID_SOURCE_OWNS_DHW: Final = "hybrid_source_owns_dhw"
CONF_HYBRID_SOURCE_COST: Final = "hybrid_source_cost"
CONF_HYBRID_SOURCE_COST_ENTITY: Final = "hybrid_source_cost_entity"
CONF_HYBRID_SOURCE_CAPACITY_KW: Final = "hybrid_source_capacity_kw"
CONF_HYBRID_SOURCE_HOLD_TEMP: Final = "hybrid_source_hold_temp"
CONF_HYBRID_SOURCE_DESIGN_SPREAD: Final = "hybrid_source_design_spread"
DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K: Final = 5.0  # an underfloor circuit's; radiators about 10
HYBRID_SOURCE: Final = "hybrid"
INPUT_MAX_AGE_MINUTES[CONF_HYBRID_SOURCE_COST_ENTITY] = 26 * 60.0  # a daily fuel price, plus two hours (D6)

# Room-side heat source keys (#4244); room_source.py defines presets and estimator laws.
ROOM_SOURCE_SLOTS: Final = ("a", "b")
ROOM_SOURCE_KIND_NONE: Final = "none"
ROOM_SOURCE_STORED_KINDS: Final = ("masonry", "stove", "fireplace", "other-stored")
ROOM_SOURCE_INSTANT_KINDS: Final = ("air-to-air", "electric-panel", "other-instant")
ROOM_SOURCE_KINDS: Final = (ROOM_SOURCE_KIND_NONE, *ROOM_SOURCE_STORED_KINDS, *ROOM_SOURCE_INSTANT_KINDS)
ROOM_SOURCE_ZONE_BOTH: Final = "both"
ROOM_SOURCE_ZONES: Final = ("upper", "lower", ROOM_SOURCE_ZONE_BOTH)
CONF_ROOM_SOURCE_A_KIND: Final = "room_source_a_kind"
CONF_ROOM_SOURCE_A_ZONE: Final = "room_source_a_zone"
CONF_ROOM_SOURCE_A_SURFACE_ENTITY: Final = "room_source_a_surface_entity"
CONF_ROOM_SOURCE_A_POWER_ENTITY: Final = "room_source_a_power_entity"
CONF_ROOM_SOURCE_A_FLAG_ENTITY: Final = "room_source_a_flag_entity"
CONF_ROOM_SOURCE_A_SURFACE_COEFF: Final = "room_source_a_surface_coeff"
CONF_ROOM_SOURCE_A_FIRING_KWH: Final = "room_source_a_firing_kwh"
CONF_ROOM_SOURCE_A_BURN_HOURS: Final = "room_source_a_burn_hours"
CONF_ROOM_SOURCE_A_DECAY_HOURS: Final = "room_source_a_decay_hours"
CONF_ROOM_SOURCE_A_FACTOR: Final = "room_source_a_factor"
CONF_ROOM_SOURCE_A_RATED_KW: Final = "room_source_a_rated_kw"
CONF_ROOM_SOURCE_B_KIND: Final = "room_source_b_kind"
CONF_ROOM_SOURCE_B_ZONE: Final = "room_source_b_zone"
CONF_ROOM_SOURCE_B_SURFACE_ENTITY: Final = "room_source_b_surface_entity"
CONF_ROOM_SOURCE_B_POWER_ENTITY: Final = "room_source_b_power_entity"
CONF_ROOM_SOURCE_B_FLAG_ENTITY: Final = "room_source_b_flag_entity"
CONF_ROOM_SOURCE_B_SURFACE_COEFF: Final = "room_source_b_surface_coeff"
CONF_ROOM_SOURCE_B_FIRING_KWH: Final = "room_source_b_firing_kwh"
CONF_ROOM_SOURCE_B_BURN_HOURS: Final = "room_source_b_burn_hours"
CONF_ROOM_SOURCE_B_DECAY_HOURS: Final = "room_source_b_decay_hours"
CONF_ROOM_SOURCE_B_FACTOR: Final = "room_source_b_factor"
CONF_ROOM_SOURCE_B_RATED_KW: Final = "room_source_b_rated_kw"
INPUT_MAX_AGE_MINUTES.update(dict.fromkeys((CONF_ROOM_SOURCE_A_SURFACE_ENTITY, CONF_ROOM_SOURCE_A_POWER_ENTITY, CONF_ROOM_SOURCE_B_SURFACE_ENTITY, CONF_ROOM_SOURCE_B_POWER_ENTITY), 60.0))
INPUT_MAX_AGE_MINUTES.update({  # #4563 ground inlet, #4488 freq, #4495/#4487 daily prices
    CONF_DHW_INLET_ENTITY: 1440.0, CONF_COMPRESSOR_FREQ_ENTITY: 30.0, CONF_COMPRESSOR_FREQ_SENSOR: 30.0,
    CONF_PV_EXPORT_PRICE_ENTITY: 26 * 60.0, CONF_GRID_FEE_ENTITY: 26 * 60.0,
})

# The limits above are for a source that polls: one seen re-reporting an
# unchanged value, whose silence therefore means it stopped. A source that
# reports only on change writes nothing while its value holds, so its age
# measures how still the value is, not whether the source is alive (R10
# N-staleness, #2234): a power meter holding 0 W for an idle night read stale
# on 39 of 48 cycles. This table is the limit for a source never seen
# re-reporting (``inputs.age_limit_for``). ``inf``: the value can hold
# indefinitely, so only ``unavailable`` says the source is gone. Every other
# key keeps its polling limit, and tests/features.py names why for each.
INPUT_ON_CHANGE_MAX_AGE_MINUTES: Final = {
    **INPUT_MAX_AGE_MINUTES,
    # Power, energy, daily fuel, house, mode, water, flow, COP, freq, inlet, prices and room-source power hold steady.
    **dict.fromkeys((
        CONF_POWER_ENTITY, CONF_ENERGY_ENTITY, CONF_HEAT_ENERGY_ENTITY, CONF_HYBRID_SOURCE_COST_ENTITY,
        CONF_HOUSE_POWER_ENTITY, CONF_HEAT_PUMP_MODE_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
        CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, CONF_FLOW_METER_ENTITY, CONF_HOUSE_FLOW_METER_ENTITY,
        CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY, CONF_COP_ENTITY,
        CONF_DHW_INLET_ENTITY, CONF_COMPRESSOR_FREQ_ENTITY, CONF_COMPRESSOR_FREQ_SENSOR, CONF_PV_EXPORT_PRICE_ENTITY,
        CONF_GRID_FEE_ENTITY, CONF_ROOM_SOURCE_A_POWER_ENTITY, CONF_ROOM_SOURCE_B_POWER_ENTITY,
    ), math.inf),
    # Room humidity and room-source surfaces: the quiet-store bound.
    **dict.fromkeys((CONF_INDOOR_HUMIDITY_ENTITY, CONF_ROOM_SOURCE_A_SURFACE_ENTITY, CONF_ROOM_SOURCE_B_SURFACE_ENTITY), QUIET_STORE_MAX_AGE_MINUTES),
}

# Physical windows, degC, for every temperature key ``InputReader.read``
# serves (D1-s5-52). A DS18B20 reports -127 for a lost bus and 85 for a
# power-on reset; both are finite numbers in the right unit, and without a
# window they reached the published sensors, the learners and the solve's
# initial state as measurements. Each window holds every reading its medium
# can physically produce and nothing else, so it refuses fault codes rather
# than judging the plant: 85 inside a tank's window is a hot tank, and stays
# one. A key absent here has no window (humidity, power, energy, price).
ROOM_AIR_RANGE_C: Final = (-30.0, 60.0)
OUTDOOR_AIR_RANGE_C: Final = (-70.0, 70.0)
# Water at the pressure a heating circuit or a store runs at: relief valves
# open below 100, and a glycol circuit may run a little under zero.
WATER_RANGE_C: Final = (-20.0, 100.0)
DHW_INLET_RANGE_C: Final = (-5.0, 35.0)  # cold mains ground-temp bounds (#4563)
# A floor circuit: screed limits its water to about 55 C, so the reset code
# 85 is a fault there, where in a tank it is a hot tank.
FLOOR_WATER_RANGE_C: Final = (-20.0, 60.0)
# A flue probe (the external-heat slot read as a number) runs far above any
# water; only the fault codes below zero are refused there.
FLUE_RANGE_C: Final = (-70.0, 1000.0)
SURFACE_RANGE_C: Final = (-20.0, 300.0)
INPUT_PLAUSIBLE_RANGE_C: Final = {
    CONF_INDOOR_TEMP_ENTITY: ROOM_AIR_RANGE_C, CONF_LOWER_FLOOR_TEMP_ENTITY: ROOM_AIR_RANGE_C,
    CONF_OUTDOOR_TEMP_ENTITY: OUTDOOR_AIR_RANGE_C,
    CONF_BUFFER_ROOM_TEMP_ENTITY: OUTDOOR_AIR_RANGE_C,  # an outdoor buffer's air is outdoor air
    CONF_FLOOR_RETURN_TEMP_ENTITY: FLOOR_WATER_RANGE_C, CONF_DHW_INLET_ENTITY: DHW_INLET_RANGE_C,
    **dict.fromkeys((
        CONF_DHW_TEMP_ENTITY, CONF_BUFFER_TANK_TEMP_ENTITY, CONF_MIXING_VALVE_TARGET_ENTITY, CONF_VALVE_OUTLET_TEMP_ENTITY,
        CONF_WOOD_TANK_TOP_ENTITY, CONF_WOOD_TANK_BOTTOM_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY,
        CONF_HOUSE_RETURN_TEMP_ENTITY, CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY, CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY,
    ), WATER_RANGE_C),
    CONF_EXTERNAL_HEAT_ENTITY: FLUE_RANGE_C, CONF_ROOM_SOURCE_A_SURFACE_ENTITY: SURFACE_RANGE_C, CONF_ROOM_SOURCE_B_SURFACE_ENTITY: SURFACE_RANGE_C,
}
#: Slots offered for a quantity other than a temperature. Their window gates
#: a temperature or a unitless reading only. A boiler power sensor at 12000 W
#: in the external-heat slot is a reading, not a fault code (#4001).
INPUT_RANGE_TEMPERATURE_ONLY: Final = frozenset({CONF_EXTERNAL_HEAT_ENTITY})


# --- Entity families (N-name-sort barrier, #1760) ---------------------------
#
# A family is a translation key's lead token -- the token the suggested
# object id is built from -- plus the explicit overrides below for members
# homed elsewhere, whose suggested object id leads with the family
# (entity._pin_identity). tests/entities.py holds the check this
# declaration feeds: every family of two or more members must form one
# contiguous run in the English and Swedish name sorts. Moving an entity
# between families is a visible edit to this one table.
ENTITY_FAMILY_OVERRIDES: Final[dict[str, str]] = {
    # The accuracy readout sorts with its prediction sensor (#1668), not
    # among the diagnose buttons' other neighbours.
    "diagnose_last_interval": "prediction",
    # The four lifetime meters left the Cost family. Their names lead with
    # the meters' own token, so the name sort keeps them in one run (#1668).
    # Their suggested object ids lead with it too (entity._pin_identity,
    # D8-s2-02). Translation keys and unique ids are untouched.
    "cost_total_heating": "lifetime",
    "space_heating_cost": "lifetime",
    "space_heating_energy": "lifetime",
    "total_energy": "lifetime",
}

#: Least total electrical draw, kW, above which the pump counts as running.
MIN_RUNNING_DRAW_KW = 0.1
