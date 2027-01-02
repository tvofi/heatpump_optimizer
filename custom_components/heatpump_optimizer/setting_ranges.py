"""Every setting as data: its page, default, field, range and unit, what shows it, and where it stands on the page.

The one place a setting is described. The settings form renders these rows (``config_flow``), the actions take
their ranges from them (``services``), the learners and the store's limits read the same range, and
``setting_rules`` judges what a save would leave. It imports no Home Assistant and nothing that reads a
configuration, so each of them can import it.

A row says what shows it and how a default is worked out by name; ``config_flow`` holds the functions of those
names, and a choice's options stay with the module that gives them their meaning.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Final, NamedTuple

from . import const as c, mixing_valve
from .plan_step import PLAN_STEP_MINUTES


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
STORED: Final = _Rule("STORED")

#: The row is a whole block of fields, built from the configuration by ``config_flow``'s function of its field's name.
DYNAMIC: Final = _Rule("DYNAMIC")


class Computed(NamedTuple):
    """A default worked out from the configuration by ``config_flow``'s function of this name."""

    name: str


class Follows(NamedTuple):
    """The stored value, else that of ``key``, else ``default``: a weekend hour nobody set is the weekday's."""

    key: str
    default: Any


class Suggested(NamedTuple):
    """Suggest the stored value, falling back to ``fallback`` when unset.

    ``emptied`` is what a save stores for a field the user emptied: ``""`` for a
    text, ``None`` for a number; at ``STORED`` the stored value stands.
    ``setup`` is what the set-up wizard proposes, where the form suggests nothing."""

    fallback: Any
    emptied: Any = STORED
    setup: Any = None


#: Suggest the stored value and render nothing when the key is absent, never a
#: default: ``two_zone_enabled`` and ``dhw_enabled`` are inferred from whether
#: their keys exist, so one written on an untouched save would flip the entry.
SUGGESTED: Final = Suggested(None)


def _model(setup: float) -> Suggested:
    """``SUGGESTED`` for a figure of the thermal model, ``setup`` its shipped value."""
    return Suggested(None, STORED, setup)


#: The same for a number the user can empty.
OPTIONAL_NUMBER: Final = Suggested(None, None)


class Number(NamedTuple):
    """A number from ``low`` to ``high``; ``step`` is a slider's grid, and what a measured figure is rounded to."""

    low: float
    high: float
    step: float
    unit: str | None = None
    slider: bool = False


class Money(NamedTuple):
    """An amount up to ``high`` Swedish kronor, scaled to the home's currency; ``signed`` from as far below zero."""

    high: float
    step: float
    per: str = ""
    signed: bool = False


class Entity(NamedTuple):
    """An entity of one of ``domains``."""

    domains: tuple[str, ...]
    device_class: str | None = None
    multiple: bool = False


class Slot(NamedTuple):
    """An entity of the domains the card's setup drawing takes for the same key (``setup_slots``)."""

    device_class: str | None = None


class Choice(NamedTuple):
    """One of a fixed list, by the name its texts stand under (``selector.<words>``)."""

    words: str


class Text(NamedTuple):
    """Free text."""

    multiline: bool = False
    password: bool = False


class Built(NamedTuple):
    """A field only its own module can describe, by name."""

    name: str


class Row(NamedTuple):
    """One setting on one page of the form; ``group`` is the section it stands in."""

    step: str
    key: str
    default: Any
    field: Any
    required: bool = False
    shown_if: str | None = None
    group: str | None = None


SWITCH: Final = Built("switch")
FLAG: Final = Built("flag")
LOCATION: Final = Built("location")
SCENARIO_ENTITY: Final = Built("scenario_entity")
TEXT: Final = Text()
METER_SOURCE: Final = Choice("meter_source")
COMFORT_DAY: Final = Number(c.COMFORT_TEMP_DAY_SELECTOR_MIN, c.COMFORT_TEMP_DAY_SELECTOR_MAX, 0.5, "°C", slider=True)
COMFORT_NIGHT: Final = Number(c.COMFORT_TEMP_NIGHT_SELECTOR_MIN, c.COMFORT_TEMP_NIGHT_SELECTOR_MAX, 0.5, "°C", slider=True)
DAY_START: Final = Number(0, 23, 1, slider=True)
DAY_END: Final = Number(1, 24, 1, slider=True)
#: What a weekend's or a holiday's own hour and temperature are while nobody set them: the weekday's.
AS_WEEKDAY: Final = Follows(c.CONF_COMFORT_TEMP_DAY, c.DEFAULT_COMFORT_TEMP_DAY)
AS_WEEKNIGHT: Final = Follows(c.CONF_COMFORT_TEMP_NIGHT, c.DEFAULT_COMFORT_TEMP_NIGHT)
STARTS_AS_WEEKDAY: Final = Follows(c.CONF_DAY_START_HOUR, c.DEFAULT_DAY_START_HOUR)
ENDS_AS_WEEKDAY: Final = Follows(c.CONF_DAY_END_HOUR, c.DEFAULT_DAY_END_HOUR)
COMPRESSOR_HZ: Final = Number(1, 250, 1, "Hz")
#: The heating ceiling and the manual high limit: one water set-point range, °C.
WATER_LIMIT_C: Final = Number(c.FLOW_LIMIT_C_MIN, c.FLOW_HEAT_C_MAX, 0.5, "°C")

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
# is admitted anyway by ``_fit_stored_values``, which relaxes only the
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


def _room_source_rows(slot: str, surface: str, power: str, flag: str) -> tuple[Row, ...]:
    """One room-side heat source's rows; ``surface``, ``power`` and ``flag`` are its three entities' keys."""
    numbers = (
        ("surface_coeff", Number(0.0, 2.0, 0.01, "kW/°C"), "stored"),
        ("firing_kwh", Number(0.5, 200.0, 0.5, "kWh"), "stored"),
        ("burn_hours", Number(0.1, 12.0, 0.1, "h"), "stored"),
        ("decay_hours", Number(0.1, 48.0, 0.5, "h"), "stored"),
        ("factor", Number(0.1, 10.0, 0.1), "instant"),
        ("rated_kw", Number(0.0, 50.0, 0.1, "kW"), "active"),
    )
    key = f"room_source_{slot}"
    return (
        Row("building", f"{key}_kind", c.ROOM_SOURCE_KIND_NONE, Choice("room_source_kind"), group="room_source"),
        Row("building", f"{key}_zone", c.ROOM_SOURCE_ZONE_BOTH, Choice("room_source_zone"), shown_if=f"{key}_active", group="room_source"),
        Row("building", surface, STORED, Entity(("sensor",), "temperature"), shown_if=f"{key}_stored", group="room_source"),
        Row("building", power, STORED, Entity(("sensor",), "power"), shown_if=f"{key}_instant", group="room_source"),
        Row("building", flag, STORED, FLAG, shown_if=f"{key}_active", group="room_source"),
        *(Row("building", f"{key}_{suffix}", OPTIONAL_NUMBER, field, shown_if=f"{key}_{kind}", group="room_source")
          for suffix, field, kind in numbers),
    )


#: The fields only setup, reconfigure and reauth ask: stored in ``entry.data``, on no options page.
SETUP_ROWS: Final[tuple[Row, ...]] = (
    Row("user", c.CONF_PRICE_SOURCE, c.DEFAULT_PRICE_SOURCE, Choice("price_source")),
    Row("user", c.CONF_TIBBER_TOKEN, "", Text(password=True)),
    Row("user", c.CONF_WEATHER_ENTITY, "", Entity(("weather",)), required=True),
)


#: Every field the options flow presents, in the order each page renders them.
OPTION_ROWS: Final[tuple[Row, ...]] = (
    # -- entities
    Row("entities", c.CONF_PRICE_ENTITY, STORED, Entity(("sensor",)), group="pricing"),
    Row("entities", c.CONF_PRICE_VAT, c.DEFAULT_PRICE_VAT, Number(0.0, 2.0, 0.01), group="pricing"),
    Row("entities", c.CONF_PRICE_SURCHARGE, c.DEFAULT_PRICE_SURCHARGE, Money(2, 0.01, "/kWh"), group="pricing"),
    Row("entities", c.CONF_INDOOR_TEMP_ENTITY, STORED, Slot("temperature"), group="temperatures"),
    Row("entities", c.CONF_OUTDOOR_TEMP_ENTITY, STORED, Slot("temperature"), group="temperatures"),
    Row("entities", c.CONF_HEAT_PUMP_SWITCH_ENTITY, STORED, Slot(), group="plant"),
    Row("entities", c.CONF_DHW_TEMP_ENTITY, STORED, Slot("temperature"), group="plant"),
    Row("entities", c.CONF_BUFFER_TANK_TEMP_ENTITY, STORED, Slot("temperature"), group="plant"),
    Row("entities", c.CONF_FLOOR_RETURN_TEMP_ENTITY, STORED, Slot("temperature"), group="plant"),
    Row("entities", c.CONF_LOWER_FLOOR_TEMP_ENTITY, STORED, Slot("temperature"), group="plant"),
    Row("entities", c.CONF_SPACE_SETPOINT_ENTITY, STORED, Entity(("number", "input_number", "climate")), group="space_setpoint"),
    Row("entities", c.CONF_SPACE_SETPOINT_UNIT, c.DEFAULT_SPACE_SETPOINT_UNIT, Choice("space_setpoint_unit"), group="space_setpoint"),
    # The two ends of the heating flow the arbiter writes (#1955,
    # R10-SETPOINT-POWER), revealed once the entity is a water set-point:
    # the lift over the measured inlet at the modulation floor, and the
    # ceiling at full power. Their defaults are today's constants, so an
    # untouched page stores neither (``_ABSENT_FALLBACKS``).
    Row("entities", c.CONF_FLOW_MIN_LIFT_K, c.DEFAULT_FLOW_MIN_LIFT_K, Number(0.5, 15, 0.5, "K"), shown_if="water_space_setpoint", group="space_setpoint"),
    # The ceiling's minimum sits above pump_arbiter.FLOW_GATE_C (25 °C): a
    # ceiling at the gate would write "off" on every heating step.
    Row("entities", c.CONF_FLOW_HEAT_C, c.DEFAULT_FLOW_HEAT_C, WATER_LIMIT_C, shown_if="water_space_setpoint", group="space_setpoint"),
    Row("entities", c.CONF_FROST_HOLD, c.DEFAULT_FROST_HOLD, SWITCH, shown_if="power_switch", group="frost"),
    Row("entities", c.CONF_FROST_HOLD_BELOW_C, c.DEFAULT_FROST_HOLD_BELOW_C, Number(-15, 10, 0.5, "°C"), shown_if="power_switch", group="frost"),
    # Closing that flow on the measured draw (R10-WATER-SETPOINT-FEEDBACK):
    # on by default, and it acts only where a power meter is configured too.
    Row("entities", c.CONF_SPACE_SETPOINT_POWER_FEEDBACK, c.DEFAULT_SPACE_SETPOINT_POWER_FEEDBACK, SWITCH, shown_if="water_space_setpoint", group="space_setpoint"),
    # The controller"s limits on that set-point where it publishes them (a Smart Home Interface"s
    # inputs 10104 and 10103), and the upper one typed by hand: space writes stay inside (flow_limit).
    Row("entities", c.CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY, STORED, Entity(("sensor",), "temperature"), shown_if="water_space_setpoint", group="space_setpoint"),
    Row("entities", c.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY, STORED, Entity(("sensor",), "temperature"), shown_if="water_space_setpoint", group="space_setpoint"),
    Row("entities", c.CONF_SPACE_SETPOINT_HIGH_LIMIT_C, STORED, WATER_LIMIT_C, shown_if="water_space_setpoint", group="space_setpoint"),
    # -- entities_metering
    Row("entities_metering", c.CONF_SOLAR_RADIATION_ENTITY, STORED, Slot(), group="solar"),
    # An explicit source, never "Open-Meteo when no sensor": an external call is the user's decision.
    Row("entities_metering", c.CONF_SOLAR_FORECAST_SOURCE, c.DEFAULT_SOLAR_FORECAST_SOURCE, Choice("solar_forecast_source"), group="solar"),
    Row("entities_metering", c.CONF_SOLAR_LOCATION, Computed("solar_location"), LOCATION, group="solar"),
    Row("entities_metering", c.CONF_POWER_ENTITY, STORED, Slot("power"), group="meters"),
    # Meter, vendor estimate, or read from the entity's id (R10-HOTFIX-COP-UNMEASURED).
    Row("entities_metering", c.CONF_POWER_SOURCE, c.DEFAULT_METER_SOURCE, METER_SOURCE, group="meters"),
    Row("entities_metering", c.CONF_THERMAL_POWER_ENTITY, STORED, Slot("power"), group="meters"),
    Row("entities_metering", c.CONF_THERMAL_POWER_SOURCE, c.DEFAULT_METER_SOURCE, METER_SOURCE, group="meters"),
    Row("entities_metering", c.CONF_ENERGY_ENTITY, STORED, Slot("energy"), group="meters"),
    Row("entities_metering", c.CONF_HEAT_ENERGY_ENTITY, STORED, Entity(("sensor",), "energy"), group="meters"),
    Row("entities_metering", c.CONF_HEAT_METER_SEES_DHW, c.DEFAULT_HEAT_METER_SEES_DHW, SWITCH, group="meters"),
    Row("entities_metering", c.CONF_COP_ENTITY, STORED, Entity(("sensor",)), group="meters"),  # #4002: the COP evidence alone
    Row("entities_metering", c.CONF_COP_SOURCE, c.DEFAULT_METER_SOURCE, METER_SOURCE, shown_if="cop_entity", group="meters"),
    Row("entities_metering", c.CONF_COP_SEES_DHW, Follows(c.CONF_HEAT_METER_SEES_DHW, c.DEFAULT_HEAT_METER_SEES_DHW), SWITCH, shown_if="cop_entity", group="meters"),
    Row("entities_metering", c.CONF_HOUSE_POWER_ENTITY, STORED, Slot("power"), group="meters"),
    Row("entities_metering", c.CONF_COMPRESSOR_FREQ_ENTITY, STORED, Entity(("number",)), group="compressor"),
    Row("entities_metering", c.CONF_COMPRESSOR_FREQ_SENSOR, STORED, Entity(("sensor",), "frequency"), group="compressor"),
    # Two words, not a toggle: "control" is the moment actuation begins (T7 #61).
    Row("entities_metering", c.CONF_FREQ_CONTROL_MODE, c.DEFAULT_FREQ_CONTROL_MODE, Choice("freq_control_mode"), group="compressor"),
    Row("entities_metering", c.CONF_COMPRESSOR_FREQ_MIN_HZ, c.DEFAULT_COMPRESSOR_FREQ_MIN_HZ, COMPRESSOR_HZ, group="compressor"),
    Row("entities_metering", c.CONF_COMPRESSOR_FREQ_MAX_HZ, c.DEFAULT_COMPRESSOR_FREQ_MAX_HZ, COMPRESSOR_HZ, group="compressor"),
    Row("entities_metering", c.CONF_FLOW_METER_ENTITY, STORED, Slot(), group="flow"),
    # The house circuit's meter, on the emitters' water; its probes pre-fill from that water's (flow_meter).
    Row("entities_metering", c.CONF_HOUSE_FLOW_METER_ENTITY, STORED, Slot(), group="flow"),
    Row("entities_metering", c.CONF_HOUSE_SUPPLY_TEMP_ENTITY, STORED, Slot("temperature"), group="flow"),
    Row("entities_metering", c.CONF_HOUSE_RETURN_TEMP_ENTITY, STORED, Slot("temperature"), group="flow"),
    # -- entities_pump
    Row("entities_pump", c.CONF_HEAT_PUMP_MODE_ENTITY, STORED, Slot()),
    Row("entities_pump", c.CONF_NO_COOLING_CIRCUIT, c.DEFAULT_NO_COOLING_CIRCUIT, SWITCH, shown_if="mode_entity"),
    Row("entities_pump", c.CONF_PUMP_DUTY_MODE, c.DEFAULT_PUMP_DUTY_MODE, Choice("pump_duty_mode")),
    *(Row("entities_pump", key, c.DEFAULT_MODE_LEG_MIN_MINUTES, Number(0, PLAN_STEP_MINUTES, 1, "min"))
      for key in (c.CONF_MODE_LEG_HEAT_MIN_MINUTES, c.CONF_MODE_LEG_DHW_MIN_MINUTES)),
    # The pump's own start hysteresis per duty: one picker each, a number or a sensor.
    *(
        Row("entities_pump", key, STORED, Entity(("sensor", "number", "input_number")))
        for key in (c.CONF_SPACE_HYSTERESIS_ENTITY, c.CONF_DHW_HYSTERESIS_ENTITY)
    ),
    Row("entities_pump", c.CONF_HEAT_PUMP_DEFROST_ENTITY, STORED, Slot()),
    Row("entities_pump", c.CONF_HEAT_PUMP_ONLINE_ENTITY, STORED, Slot()),
    Row("entities_pump", c.CONF_HEAT_PUMP_FAULT_ENTITY, STORED, Slot()),
    # The fault's own code text, 1 to FAULT_TEXT_ENTITIES_MAX entities, read only
    # by ``fault_log``; options-only like the flags below.
    Row("entities_pump", c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES, STORED, Entity(("sensor", "text", "input_text"), None, multiple=True)),
    Row("entities_pump", c.CONF_FAULT_HOLD, c.DEFAULT_FAULT_HOLD, SWITCH),
    # The pump's own electric heat, tank booster and capacity limit: flag-domain slot rows.
    Row("entities_pump", c.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, STORED, FLAG),
    Row("entities_pump", c.CONF_HEAT_PUMP_DUTY_ENTITY, STORED, Slot()),
    Row("entities_pump", c.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, STORED, FLAG),
    Row("entities_pump", c.CONF_HEATER_ON_POWER_METER, STORED, Choice("heater_on_power_meter")),
    Row("entities_pump", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, STORED, FLAG),
    # The water the pump is moving (#1067): card slots at the heat pump, so
    # the domains are the slot's, narrowed to thermometers like every other
    # water temperature on the plant.
    Row("entities_pump", c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, STORED, Slot("temperature")),
    Row("entities_pump", c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, STORED, Slot("temperature")),
    # -- rooms: a list, cleared to None like an entity slot when emptied.
    Row("rooms", c.CONF_ROOM_TEMPERATURE_ENTITIES, STORED, Entity(("sensor", "climate"), "temperature", multiple=True)),  # #3616
    Row("rooms", c.CONF_ROOM_LIFT_ENABLED, c.DEFAULT_ROOM_LIFT_ENABLED, bool),
    # -- comfort
    Row("comfort", c.CONF_TARGET_TEMP, c.DEFAULT_TARGET_TEMP, Number(15, 28, 0.5, "°C", slider=True), required=True, group="band"),
    Row("comfort", c.CONF_MIN_TEMP, c.DEFAULT_MIN_TEMP, Number(14, 25, 0.5, "°C", slider=True), required=True, group="band"),
    Row("comfort", c.CONF_NIGHT_MIN_OFFSET, c.DEFAULT_NIGHT_MIN_OFFSET, Number(0, 3, 0.1, "K", slider=True), required=True, group="band"),
    Row("comfort", c.CONF_MAX_TEMP, c.DEFAULT_MAX_TEMP, Number(18, 28, 0.5, "°C", slider=True), required=True, group="band"),
    Row("comfort", c.CONF_COMFORT_TEMP_DAY, c.DEFAULT_COMFORT_TEMP_DAY, COMFORT_DAY, required=True, group="schedule"),
    Row("comfort", c.CONF_COMFORT_TEMP_NIGHT, c.DEFAULT_COMFORT_TEMP_NIGHT, COMFORT_NIGHT, required=True, group="schedule"),
    Row("comfort", c.CONF_DAY_START_HOUR, c.DEFAULT_DAY_START_HOUR, DAY_START, required=True, group="schedule"),
    Row("comfort", c.CONF_DAY_END_HOUR, c.DEFAULT_DAY_END_HOUR, DAY_END, required=True, group="schedule"),
    Row("comfort", c.CONF_COMFORT_TEMP_DAY_WEEKEND, AS_WEEKDAY, COMFORT_DAY, group="weekend"),
    Row("comfort", c.CONF_COMFORT_TEMP_NIGHT_WEEKEND, AS_WEEKNIGHT, COMFORT_NIGHT, group="weekend"),
    Row("comfort", c.CONF_DAY_START_HOUR_WEEKEND, STARTS_AS_WEEKDAY, DAY_START, group="weekend"),
    Row("comfort", c.CONF_DAY_END_HOUR_WEEKEND, ENDS_AS_WEEKDAY, DAY_END, group="weekend"),
    Row("comfort", c.CONF_HOLIDAY_COMFORT_DAY, AS_WEEKDAY, COMFORT_DAY, group="holiday"),
    Row("comfort", c.CONF_HOLIDAY_COMFORT_NIGHT, AS_WEEKNIGHT, COMFORT_NIGHT, group="holiday"),
    Row("comfort", c.CONF_HOLIDAY_DAY_START_HOUR, STARTS_AS_WEEKDAY, DAY_START, group="holiday"),
    Row("comfort", c.CONF_HOLIDAY_DAY_END_HOUR, ENDS_AS_WEEKDAY, DAY_END, group="holiday"),
    Row("comfort", c.CONF_MOLD_GUARD_ENABLED, c.DEFAULT_MOLD_GUARD_ENABLED, bool, group="mold"),
    Row("comfort", c.CONF_INDOOR_HUMIDITY_ENTITY, STORED, Entity(("sensor",), "humidity"), group="mold"),
    Row("comfort", c.CONF_THERMAL_BRIDGE_FRSI, c.DEFAULT_THERMAL_BRIDGE_FRSI, Number(0.3, 0.98, 0.01), group="mold"),
    Row("comfort", c.CONF_MOLD_FLOOR_BREACH_MARGIN, c.DEFAULT_MOLD_FLOOR_BREACH_MARGIN, Number(0.0, 5.0, 0.1, "°C"), group="mold"),
    # -- hot_water
    Row("hot_water", c.CONF_DHW_SCHEDULE_ENABLED, c.DEFAULT_DHW_SCHEDULE_ENABLED, SWITCH, group="schedule"),
    Row("hot_water", c.CONF_DHW_WINDOWS, Suggested(c.DEFAULT_DHW_WINDOWS, ""), TEXT, group="schedule"),
    Row("hot_water", c.CONF_HOLIDAY_DHW_WINDOWS, Suggested("", ""), TEXT, group="schedule"),
    # #1260: the toggle reveals the seven per-day rows below (the wood
    # block's ``shown_if`` mechanism), and its default is computed from those
    # rows -- on iff any holds a spec -- which is the same rule
    # ``dhw_schedule.day_overrides_enabled`` applies at load, so the form
    # and the optimizer cannot disagree about what "on" is.
    Row("hot_water", c.CONF_DHW_WINDOWS_BY_DAY, Computed("day_overrides"), SWITCH, group="schedule"),
    *(
        Row("hot_water", key, Suggested("", ""), TEXT, shown_if="day_overrides", group="by_day")
        for key in c.CONF_DHW_WINDOWS_DAY
    ),
    Row("hot_water", c.CONF_DHW_MIN_TEMP, c.DEFAULT_DHW_MIN_TEMP, Number(35, 55, 1, "°C", slider=True), group="temperatures"),
    Row("hot_water", c.CONF_DHW_IDLE_MIN_TEMP, c.DEFAULT_DHW_IDLE_MIN_TEMP, Number(10, 55, 1, "°C", slider=True), group="temperatures"),
    Row("hot_water", c.CONF_DHW_SETPOINT, c.DEFAULT_DHW_SETPOINT, Number(40, 65, 1, "°C", slider=True), group="temperatures"),
    Row("hot_water", c.CONF_DHW_SETPOINT_ENTITY, STORED, Entity(("number", "input_number", "climate", "water_heater")), group="temperatures"),
    Row("hot_water", c.CONF_DHW_LEGIONELLA_ENABLED, c.DEFAULT_DHW_LEGIONELLA_ENABLED, SWITCH, group="legionella"),
    Row("hot_water", c.CONF_DHW_LEGIONELLA_TEMP, c.DEFAULT_DHW_LEGIONELLA_TEMP, Number(55, 70, 1, "°C", slider=True), group="legionella"),
    Row("hot_water", c.CONF_DHW_LEGIONELLA_INTERVAL_DAYS, c.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS, Number(1, 30, 1, "days", slider=True), group="legionella"),
    # -- hot_water_tank
    Row("hot_water_tank", c.CONF_DHW_TANK_VOLUME, c.DEFAULT_DHW_TANK_VOLUME, Number(50, 1500, 10, "L"), group="tank"),
    Row("hot_water_tank", c.CONF_DHW_DAILY_CONSUMPTION, c.DEFAULT_DHW_DAILY_CONSUMPTION, Number(50, 1500, 10, "L/day"), group="tank"),
    Row("hot_water_tank", c.CONF_DHW_COOLING_RATE, c.DEFAULT_DHW_COOLING_RATE, Number(0.05, 3.0, 0.05, "°C/h"), group="tank"),
    Row("hot_water_tank", c.CONF_DHW_INLET_TEMP, c.DEFAULT_DHW_INLET_TEMP, Number(2, 25, 0.5, "°C"), group="inlet"),
    Row("hot_water_tank", c.CONF_DHW_INLET_SEASONAL_AMPLITUDE, c.DEFAULT_DHW_INLET_SEASONAL_AMPLITUDE, Number(0, 8, 0.5, "°C"), group="inlet"),
    Row("hot_water_tank", c.CONF_DHW_INLET_ENTITY, STORED, Entity(("sensor",), "temperature"), group="inlet"),
    Row("hot_water_tank", c.CONF_GREYWATER_RECOVERY, c.DEFAULT_GREYWATER_RECOVERY, Number(0, 0.9, 0.05, None, slider=True), group="recovery"),
    Row("hot_water_tank", c.CONF_DHW_QUANTILE_TARGETS_ENABLED, c.DEFAULT_DHW_QUANTILE_TARGETS_ENABLED, SWITCH, group="heavy_days"),
    Row("hot_water_tank", c.CONF_DHW_FREE_DISINFECTION_ENABLED, c.DEFAULT_DHW_FREE_DISINFECTION_ENABLED, SWITCH, group="disinfection"),
    Row("hot_water_tank", c.CONF_DHW_ELASTIC_LEGIONELLA_ENABLED, c.DEFAULT_DHW_ELASTIC_LEGIONELLA_ENABLED, SWITCH, group="disinfection"),
    Row("hot_water_tank", c.CONF_DHW_LEGIONELLA_MIN_INTERVAL_DAYS, c.DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS, Number(1, 14, 1, "days", slider=True), group="disinfection"),
    Row("hot_water_tank", c.CONF_DHW_DISINFECTION_SWITCH_ENTITY, STORED, Entity(("switch", "input_boolean")), group="disinfection"),
    Row("hot_water_tank", c.CONF_DHW_DISINFECTION_MODE, c.DEFAULT_DHW_DISINFECTION_MODE, Choice("dhw_disinfection_mode"), group="disinfection"),
    Row("hot_water_tank", c.CONF_SHOWER_FLOW_LPM, c.DEFAULT_SHOWER_FLOW_LPM, Number(4, 20, 0.5, "L/min"), group="tank"),
    # -- hot_water_pumps
    Row("hot_water_pumps", c.CONF_VVC_PUMP_ENTITY, STORED, Slot()),
    Row("hot_water_pumps", c.CONF_VVC_LEAD_MINUTES, c.DEFAULT_VVC_LEAD_MINUTES, Number(0, 120, 5, "min", slider=True)),
    # -- building
    Row("building", c.CONF_MIXING_VALVE_MODE, mixing_valve.MODE_NONE, Choice("mixing_valve_mode"), group="valve"),
    Row("building", c.CONF_MIXING_VALVE_TARGET, c.DEFAULT_MIXING_VALVE_TARGET, Number(0, 30, 0.5, "°C"), group="valve"),
    Row("building", c.CONF_MIXING_VALVE_TARGET_ENTITY, STORED, Slot("temperature"), group="valve"),
    Row("building", c.CONF_MIXING_VALVE_WRITE_ENTITY, STORED, Slot(), group="valve"),
    Row("building", c.CONF_MIXING_VALVE_WRITE_TARGET_KIND, c.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND, Choice("mixing_valve_write_target_kind"), group="valve"),
    Row("building", c.CONF_FLOW_CURVE_COP_ENABLED, c.DEFAULT_FLOW_CURVE_COP_ENABLED, SWITCH, group="valve"),
    Row("building", c.CONF_VALVE_OUTLET_TEMP_ENTITY, STORED, Slot(), shown_if="valve_without_wood", group="valve"),
    Row("building", c.CONF_BUFFER_TANK_VOLUME, c.DEFAULT_BUFFER_TANK_VOLUME, Number(10, 1500, 5, "L"), group="buffer"),
    Row("building", c.CONF_BUFFER_MAX_TEMP, c.DEFAULT_BUFFER_MAX_TEMP, Number(40, 90, 1, "°C", slider=True), group="buffer"),
    Row("building", c.CONF_TANK_ROOM_TEMP, c.DEFAULT_TANK_ROOM_TEMP, Number(-10, 35, 0.5, "°C"), group="plant_room"),
    Row("building", c.CONF_BUFFER_ROOM_TEMP_ENTITY, STORED, Entity(("sensor",), "temperature"), group="plant_room"),
    Row("building", c.CONF_COMBI_STORE, Computed("combi_store"), Choice("combi_store"), group="combi"),
    Row("building", c.CONF_DHW_COMBI_TANK_TYPE, c.DEFAULT_DHW_COMBI_TANK_TYPE, Choice("dhw_combi_tank_type"), group="combi"),
    Row("building", c.CONF_COMBI_DHW_EFFECTIVENESS, c.DEFAULT_COMBI_DHW_EFFECTIVENESS, Number(0.1, 1.0, 0.01), group="combi"),
    Row("building", c.CONF_COMBI_POTABLE_VOLUME_L, c.DEFAULT_COMBI_POTABLE_VOLUME_L, Number(0, 500, 1, "L"), group="combi"),
    Row("building", c.CONF_DHW_COMBI_LEGIONELLA_FORCE, c.DEFAULT_DHW_COMBI_LEGIONELLA_FORCE, SWITCH, group="combi"),
    Row("building", c.CONF_WOOD_FURNACE_ENABLED, Computed("wood_furnace"), bool, group="wood"),
    Row("building", c.CONF_VALVE_OUTLET_TEMP_ENTITY, STORED, Slot(), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_WOOD_TANK_TOP_ENTITY, STORED, Slot(), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_WOOD_TANK_BOTTOM_ENTITY, STORED, Slot(), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_WOOD_TANK_VOLUME, c.DEFAULT_WOOD_TANK_VOLUME, Number(50, 3000, 50, "L", slider=True), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_DHW_WOOD_COIL_ENABLED, c.DEFAULT_DHW_WOOD_COIL_ENABLED, bool, shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_EXTERNAL_HEAT_ENABLED, c.DEFAULT_EXTERNAL_HEAT_ENABLED, bool, shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_EXTERNAL_HEAT_ENTITY, STORED, Entity(("binary_sensor", "switch", "input_boolean", "sensor")), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_EXTERNAL_HEAT_MIN_RISE, c.DEFAULT_EXTERNAL_HEAT_MIN_RISE, Number(0.5, 10, 0.1, "°C/h"), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_EXTERNAL_HEAT_DECAY_MINUTES, c.DEFAULT_EXTERNAL_HEAT_DECAY_MINUTES, Number(15, 360, 15, "min", slider=True), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_WOOD_TYPE, c.DEFAULT_WOOD_TYPE, Choice("wood_type"), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_WOOD_PACKING, c.DEFAULT_WOOD_PACKING, Choice("wood_packing"), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_WOOD_PRICE_SEK_M3, OPTIONAL_NUMBER, Money(10000, 10, "/m³"), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_WOOD_FURNACE_EFFICIENCY, c.DEFAULT_WOOD_FURNACE_EFFICIENCY, Number(10, 95, 1, "%", slider=True), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_WOOD_LIGHTING_LEAD_MINUTES, c.DEFAULT_WOOD_LIGHTING_LEAD_MINUTES, Number(0, 240, 15, "min", slider=True), shown_if="wood_furnace", group="wood"),
    Row("building", c.CONF_HYBRID_SOURCE_ENABLED, False, bool, group="hybrid"),
    Row("building", c.CONF_HYBRID_SOURCE_COST, OPTIONAL_NUMBER, Money(10, 0.01, "/kWh"), shown_if="hybrid_source", group="hybrid"),
    Row("building", c.CONF_HYBRID_SOURCE_COST_ENTITY, STORED, Entity(("sensor", "input_number")), shown_if="hybrid_source", group="hybrid"),
    Row("building", c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, STORED, Entity(("binary_sensor", "switch", "input_boolean")), shown_if="hybrid_source", group="hybrid"),
    Row("building", c.CONF_HYBRID_SOURCE_CAPACITY_KW, 0.0, Number(0, 100, 0.5, "kW"), shown_if="hybrid_source", group="hybrid"),
    Row("building", c.CONF_HYBRID_SOURCE_HOLD_TEMP, 0.0, Number(0, 90, 1, "°C"), shown_if="hybrid_source", group="hybrid"),
    Row("building", c.CONF_HYBRID_SOURCE_DESIGN_SPREAD, c.DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K, Number(2, 30, 0.5, "K"), shown_if="hybrid_source", group="hybrid"),
    Row("building", c.CONF_HYBRID_SOURCE_OWNS_DHW, False, bool, shown_if="hybrid_source", group="hybrid"),
    *_room_source_rows("a", c.CONF_ROOM_SOURCE_A_SURFACE_ENTITY, c.CONF_ROOM_SOURCE_A_POWER_ENTITY, c.CONF_ROOM_SOURCE_A_FLAG_ENTITY),
    *_room_source_rows("b", c.CONF_ROOM_SOURCE_B_SURFACE_ENTITY, c.CONF_ROOM_SOURCE_B_POWER_ENTITY, c.CONF_ROOM_SOURCE_B_FLAG_ENTITY),
    Row("building", c.CONF_SPACE_PUMP_ENTITY, STORED, Slot(), group="circulation"),
    Row("building", c.CONF_UPPER_FAN_ENTITY, STORED, FLAG, shown_if="upper_fan", group="circulation"),
    Row("building", c.CONF_LOWER_FAN_ENTITY, STORED, FLAG, shown_if="lower_fan", group="circulation"),
    # -- thermal_model
    Row("thermal_model", c.CONF_HOUSE_THERMAL_MASS, _model(c.DEFAULT_HOUSE_THERMAL_MASS), Number(*RANGE_HOUSE_THERMAL_MASS, 0.5, "kWh/°C"), shown_if="single_zone"),
    Row("thermal_model", c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT, _model(c.DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT), Number(*RANGE_HOUSE_HEAT_LOSS, 0.01, "kW/°C"), shown_if="single_zone"),
    Row("thermal_model", c.CONF_SLAB_THERMAL_MASS, _model(c.DEFAULT_SLAB_THERMAL_MASS), Number(*RANGE_SLAB_THERMAL_MASS, 0.5, "kWh/°C")),
    Row("thermal_model", c.CONF_SLAB_HEAT_TRANSFER, _model(c.DEFAULT_SLAB_HEAT_TRANSFER), Number(*RANGE_SLAB_HEAT_TRANSFER, 0.1, "kW/°C")),
    Row("thermal_model", c.CONF_HEAT_PUMP_COP_NOMINAL, _model(c.DEFAULT_HEAT_PUMP_COP_NOMINAL), Number(1.5, 6.0, 0.1)),
    Row("thermal_model", c.CONF_HEAT_PUMP_MAX_POWER, _model(c.DEFAULT_HEAT_PUMP_MAX_POWER), Number(1, 20, 0.5, "kW")),
    Row("thermal_model", c.CONF_HEAT_PUMP_MIN_POWER, _model(c.DEFAULT_HEAT_PUMP_MIN_POWER), Number(0, 10, 0.5, "kW")),
    Row("thermal_model", c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP, SUGGESTED, Number(40, 85, 1, "°C")),
    Row("thermal_model", c.CONF_COMPRESSOR_MODULATION, Suggested(c.COMPRESSOR_MODULATION_AUTO), Choice("compressor_modulation")),
    Row("thermal_model", c.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE, _model(c.DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE), Number(0, c.MAX_HEAT_PUMP_COP_PARTLOAD_DERATE, 0.01)),
    Row("thermal_model", c.CONF_COP_MAP, Suggested(c.DEFAULT_COP_MAP, ""), Text(multiline=True)),
    Row("thermal_model", c.CONF_COP_MAP_INCLUDES_DEFROST, Suggested(c.DEFAULT_COP_MAP_INCLUDES_DEFROST), SWITCH),
    Row("thermal_model", c.CONF_COP_LEARNING_ENABLED, Suggested(c.DEFAULT_COP_LEARNING_ENABLED), SWITCH),
    # -- thermal_model_zones
    Row("thermal_model_zones", c.CONF_TWO_ZONE_MODE, Suggested(c.TWO_ZONE_MODE_AUTO), Choice("two_zone_mode"), group="mode"),
    Row("thermal_model_zones", c.CONF_UPPER_FLOOR_THERMAL_MASS, _model(c.DEFAULT_UPPER_FLOOR_THERMAL_MASS), Number(*RANGE_ZONE_THERMAL_MASS, 0.5, "kWh/°C"), group="zones"),
    Row("thermal_model_zones", c.CONF_LOWER_FLOOR_THERMAL_MASS, _model(c.DEFAULT_LOWER_FLOOR_THERMAL_MASS), Number(*RANGE_ZONE_THERMAL_MASS, 0.5, "kWh/°C"), group="zones"),
    Row("thermal_model_zones", c.CONF_UPPER_FLOOR_HEAT_LOSS, _model(c.DEFAULT_UPPER_FLOOR_HEAT_LOSS), Number(*RANGE_ZONE_HEAT_LOSS, 0.01, "kW/°C"), group="zones"),
    Row("thermal_model_zones", c.CONF_LOWER_FLOOR_HEAT_LOSS, _model(c.DEFAULT_LOWER_FLOOR_HEAT_LOSS), Number(*RANGE_ZONE_HEAT_LOSS, 0.01, "kW/°C"), group="zones"),
    Row("thermal_model_zones", c.CONF_INTER_ZONE_TRANSFER, _model(c.DEFAULT_INTER_ZONE_TRANSFER), Number(c.POSITIVE_PARAM_FLOOR, 3.0, 0.1, "kW/°C"), group="zones"),
    Row("thermal_model_zones", c.CONF_RADIATOR_POWER_FRACTION, _model(c.DEFAULT_RADIATOR_POWER_FRACTION), Number(0.0, 1.0, 0.05, slider=True), group="split"),
    Row("thermal_model_zones", c.CONF_UPPER_FLOOR_AREA_RATIO, _model(c.DEFAULT_UPPER_FLOOR_AREA_RATIO), Number(0.1, 0.9, 0.05, slider=True), group="split"),
    Row("thermal_model_zones", c.CONF_SOLAR_ORIENTATION_FACTOR, _model(c.DEFAULT_SOLAR_ORIENTATION_FACTOR), Number(0.0, 1.0, 0.05, slider=True), group="split"),
    # -- tuning
    Row("tuning", c.CONF_PRICE_WEIGHT, c.DEFAULT_PRICE_WEIGHT, Number(0.1, 10, 0.1), required=True, group="weights"),
    Row("tuning", c.CONF_COMFORT_WEIGHT, c.DEFAULT_COMFORT_WEIGHT, Number(0.1, 20, 0.1), required=True, group="weights"),
    Row("tuning", c.CONF_OPTIMIZATION_INTERVAL, c.DEFAULT_OPTIMIZATION_INTERVAL, Number(10, 120, 5, "min", slider=True), required=True, group="weights"),
    Row("tuning", c.CONF_CYCLING_COST, c.DEFAULT_CYCLING_COST, Money(10, 0.05), group="wear"),
    Row("tuning", c.CONF_PRICE_RISK_LAMBDA, c.DEFAULT_PRICE_RISK_LAMBDA, Number(0.0, 2.0, 0.05), group="risk"),
    Row("tuning", c.CONF_CONFIDENCE_MARGINS_ENABLED, c.DEFAULT_CONFIDENCE_MARGINS_ENABLED, bool, group="risk"),
    Row("tuning", c.CONF_COMPRESSOR_REPLACEMENT_COST, c.DEFAULT_COMPRESSOR_REPLACEMENT_COST, Money(100000, 100), group="wear"),
    Row("tuning", c.CONF_COMPRESSOR_RATED_STARTS, c.DEFAULT_COMPRESSOR_RATED_STARTS, Number(1000, 1000000, 1000), group="wear"),
    Row("tuning", c.CONF_WEAR_AUTOTUNE_ENABLED, c.DEFAULT_WEAR_AUTOTUNE_ENABLED, bool, group="wear"),
    Row("tuning", c.CONF_PRICE_TILES_ENABLED, c.DEFAULT_PRICE_TILES_ENABLED, bool, group="risk"),
    # -- heat_curve
    # R5-D12-01: the topic fields suggest EMPTY, never the shipped default
    # topics -- with no topic stored the coordinator runs no MQTT surface at
    # all, so the form"s suggestion and the key"s absence must agree, and an
    # untouched heat_curve save stays the no-op #100 promised. A user with
    # an ECL110 types their topics; ``EntryConfig`` defaults all three empty,
    # and ``heat_curve`` publishes nothing while both command topics are empty.
    Row("heat_curve", c.CONF_ECL110_DISPLACE_SET_TOPIC, Suggested("", ""), str),
    Row("heat_curve", c.CONF_ECL110_COMMAND_TOPIC, Suggested("", ""), str),
    Row("heat_curve", c.CONF_ECL110_STATE_TOPIC, Suggested("", ""), str),
    Row("heat_curve", c.CONF_ECL110_QOS, c.DEFAULT_ECL110_QOS, Number(0, 2, 1, slider=True)),
    Row("heat_curve", c.CONF_ECL110_RETAIN, c.DEFAULT_ECL110_RETAIN, bool),
    Row("heat_curve", c.CONF_ECL110_DISPLACE_MIN, c.DEFAULT_ECL110_DISPLACE_MIN, Number(-30, 0, 0.5, "°C")),
    Row("heat_curve", c.CONF_ECL110_DISPLACE_MAX, c.DEFAULT_ECL110_DISPLACE_MAX, Number(0, 30, 0.5, "°C")),
    Row("heat_curve", c.CONF_ECL110_PID_TIME_CONSTANT, c.DEFAULT_ECL110_PID_TIME_CONSTANT, Number(0.25, 6.0, 0.25, "h")),
    # R10-GENERIC-HEAT-CURVE: the same displace through a number entity. Not
    # climate: its target is absolute, and a whole-curve offset is a difference.
    Row("heat_curve", c.CONF_HEAT_CURVE_DISPLACE_ENTITY, STORED, Entity(("number", "input_number"))),
    Row("heat_curve", c.CONF_HEAT_CURVE_TARGET_KIND, c.DEFAULT_HEAT_CURVE_TARGET_KIND, Choice("heat_curve_target_kind")),
    Row("heat_curve", c.CONF_HEAT_CURVE_OFFSET_BAND_K, c.DEFAULT_HEAT_CURVE_OFFSET_BAND_K, Number(*c.HEAT_CURVE_OFFSET_BAND_RANGE_K, 0.5, "K")),
    Row("heat_curve", c.CONF_HEAT_CURVE_PERSISTENT_BAND_K, c.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K, Number(*c.HEAT_CURVE_PERSISTENT_BAND_RANGE_K, 0.5, "K"), shown_if="heat_curve_persistent"),
    Row("heat_curve", c.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY, c.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY, Number(*c.HEAT_CURVE_PERSISTENT_WRITES_PER_DAY_RANGE, 1, slider=True), shown_if="heat_curve_persistent"),
    Row("heat_curve", c.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, c.DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, Number(*c.HEAT_CURVE_PERSISTENT_MIN_DWELL_RANGE_MINUTES, 15, "min", slider=True), shown_if="heat_curve_persistent"),
    # -- building_preset
    Row("building_preset", "", DYNAMIC, "questionnaire", group="questionnaire"),
    Row("building_preset", "", DYNAMIC, "emitters", group="emitters"),
    Row("building_preset", c.CONF_BUILDING_PRESET_ENABLED, c.DEFAULT_BUILDING_PRESET_ENABLED, bool, group="derivation"),
    Row("building_preset", c.CONF_WINDOW_AREA, c.DEFAULT_WINDOW_AREA, Number(c.POSITIVE_PARAM_FLOOR, 50, 0.5, "m²"), group="climate"),
    Row("building_preset", c.CONF_SOLAR_HEAT_GAIN_COEFF, c.DEFAULT_SOLAR_HEAT_GAIN_COEFF, Number(0.1, 1.0, 0.05, slider=True), group="climate"),
    Row("building_preset", c.CONF_WIND_SENSITIVITY, c.DEFAULT_WIND_SENSITIVITY, Number(0.0, 0.5, 0.01), group="climate"),
    Row("building_preset", c.CONF_RAIN_HEAT_LOSS_MULTIPLIER, c.DEFAULT_RAIN_HEAT_LOSS_MULTIPLIER, Number(1.0, 1.5, 0.01), group="climate"),
    # -- grid
    Row("grid", c.CONF_PEAK_TARIFF_ENABLED, c.DEFAULT_PEAK_TARIFF_ENABLED, bool),
    Row("grid", c.CONF_PEAK_TARIFF_PRICE, c.DEFAULT_PEAK_TARIFF_PRICE, Money(500, 1, "/kW")),
    Row("grid", c.CONF_PEAK_TARIFF_COUNT, c.DEFAULT_PEAK_TARIFF_COUNT, Number(1, 10, 1, slider=True)),
    Row("grid", c.CONF_PEAK_TARIFF_WINDOW, Computed("peak_window"), Choice("peak_window")),
    Row("grid", c.CONF_PEAK_TARIFF_MONTHS, Suggested(c.DEFAULT_PEAK_TARIFF_MONTHS, ""), TEXT),
    Row("grid", c.CONF_PEAK_TARIFF_HOURS, Suggested(c.DEFAULT_PEAK_TARIFF_HOURS, ""), TEXT),
    Row("grid", c.CONF_PEAK_TARIFF_WEEKDAYS_ONLY, c.DEFAULT_PEAK_TARIFF_WEEKDAYS_ONLY, bool),
    Row("grid", c.CONF_PEAK_TARIFF_OFFPEAK_FACTOR, c.DEFAULT_PEAK_TARIFF_OFFPEAK_FACTOR, Number(0.0, 1.0, 0.05, slider=True)),
    Row("grid", c.CONF_PEAK_TARIFF_DISTINCT_DAYS, c.DEFAULT_PEAK_TARIFF_DISTINCT_DAYS, bool),
    # -- grid_connection
    Row("grid_connection", c.CONF_MAIN_FUSE_A, c.DEFAULT_MAIN_FUSE_A, Number(0, 125, 1, "A")),
    Row("grid_connection", c.CONF_MAIN_FUSE_PHASES, c.DEFAULT_MAIN_FUSE_PHASES, Number(1, 3, 1, slider=True)),
    Row("grid_connection", c.CONF_FUSE_GUARD_ENABLED, c.DEFAULT_FUSE_GUARD_ENABLED, bool),
    Row("grid_connection", c.CONF_PEAK_GUARD_ENABLED, c.DEFAULT_PEAK_GUARD_ENABLED, bool, shown_if="peak_lever"),
    Row("grid_connection", c.CONF_PEAK_GUARD_MARGIN_KW, c.DEFAULT_PEAK_GUARD_MARGIN_KW, Number(0.0, 3.0, 0.1, "kW", slider=True), shown_if="peak_lever"),
    Row("grid_connection", c.CONF_SILENT_MODE_WINDOWS, Suggested(c.DEFAULT_SILENT_MODE_WINDOWS, ""), TEXT),
    Row("grid_connection", c.CONF_SILENT_MODE_FRACTION, c.DEFAULT_SILENT_MODE_FRACTION, Number(c.CAPACITY_FLOOR_FRACTION, 1.0, 0.05, slider=True)),
    # -- messages
    Row("messages", c.CONF_MESSAGE_URGENCY, c.DEFAULT_MESSAGE_URGENCY, Choice("message_urgency")),
    Row("messages", c.CONF_MESSAGE_HOLD_WINDOWS, Suggested(c.DEFAULT_MESSAGE_HOLD_WINDOWS, ""), TEXT),
    # -- grid_fees
    Row("grid_fees", c.CONF_DSO_PRODUCT, c.DEFAULT_DSO_PRODUCT, Choice("dso_product")),
    Row("grid_fees", c.CONF_GRID_FEE_MODE, c.DEFAULT_GRID_FEE_MODE, Choice("grid_fee_mode")),
    Row("grid_fees", c.CONF_GRID_FEE_FIXED, c.DEFAULT_GRID_FEE_FIXED, Money(5, 0.01, "/kWh")),
    Row("grid_fees", c.CONF_GRID_FEE_RULES, Suggested(c.DEFAULT_GRID_FEE_RULES, ""), Text(multiline=True)),
    Row("grid_fees", c.CONF_GRID_FEE_ENTITY, STORED, Entity(("sensor",))),
    Row("grid_fees", c.CONF_CONTRACT_FIXED_PRICE, c.DEFAULT_CONTRACT_FIXED_PRICE, Money(10, 0.01, "/kWh")),
    # -- scenario_savings
    Row("scenario_savings", c.CONF_SCENARIO_SAVINGS_ENABLED, c.DEFAULT_SCENARIO_SAVINGS_ENABLED, bool),
    Row("scenario_savings", c.CONF_SCENARIO_SOURCE, c.DEFAULT_SCENARIO_SOURCE, Choice("scenario_source")),
    Row("scenario_savings", c.CONF_SCENARIO_TEMPLATE, c.DEFAULT_SCENARIO_TEMPLATE, Choice("scenario_template")),
    Row("scenario_savings", c.CONF_SCENARIO_FLAT_PRICE, c.DEFAULT_SCENARIO_FLAT_PRICE, Money(10, 0.01, "/kWh")),
    Row("scenario_savings", c.CONF_SCENARIO_SCALE, c.DEFAULT_SCENARIO_SCALE, Number(0, 10, 0.05)),
    Row("scenario_savings", c.CONF_SCENARIO_OFFSET, c.DEFAULT_SCENARIO_OFFSET, Money(10, 0.01, "/kWh", signed=True)),
    Row("scenario_savings", c.CONF_SCENARIO_ENTITY, STORED, SCENARIO_ENTITY),
    Row("scenario_savings", c.CONF_SCENARIO_CURRENCY_FACTOR, c.DEFAULT_SCENARIO_CURRENCY_FACTOR, Number(0.001, 1000, 0.01)),
    # -- solar_pv
    Row("solar_pv", c.CONF_PV_ENABLED, c.DEFAULT_PV_ENABLED, bool),
    Row("solar_pv", c.CONF_PV_PEAK_KW, c.DEFAULT_PV_PEAK_KW, Number(0, 100, 0.1, "kWp")),
    Row("solar_pv", c.CONF_PV_EFFICIENCY, c.DEFAULT_PV_EFFICIENCY, Number(0.3, 1.0, 0.01, slider=True)),
    Row("solar_pv", c.CONF_PV_EXPORT_PRICE, c.DEFAULT_PV_EXPORT_PRICE, Money(10, 0.01, "/kWh")),
    Row("solar_pv", c.CONF_PV_EXPORT_PRICE_ENTITY, STORED, Entity(("sensor",))),
    Row("solar_pv", c.CONF_PV_PRODUCTION_ENTITY, STORED, Slot("power")),
    Row("solar_pv", c.CONF_PV_FORECAST_ENTITIES, STORED, Entity(("sensor",), None, multiple=True)),
    # -- away
    Row("away", c.CONF_AWAY_PRESENCE_ENTITY, STORED, Entity(("person", "device_tracker", "calendar", "binary_sensor"))),
    Row("away", c.CONF_HOLIDAY_CALENDAR_ENTITY, STORED, Entity(("calendar",))),
    Row("away", c.CONF_AWAY_TEMPERATURE, c.DEFAULT_AWAY_TEMPERATURE, Number(5, 21, 0.5, "°C", slider=True)),
    Row("away", c.CONF_AWAY_DHW_MIN_TEMP, c.DEFAULT_AWAY_DHW_MIN_TEMP, Number(10, 55, 1, "°C", slider=True)),
    # -- learning
    Row("learning", c.CONF_STALENESS_ENABLED, c.DEFAULT_STALENESS_ENABLED, bool),
    Row("learning", c.CONF_STALENESS_SCALE, c.DEFAULT_STALENESS_SCALE, Number(c.STALENESS_SCALE_MIN, c.STALENESS_SCALE_MAX, 0.5, slider=True)),
    Row("learning", c.CONF_COMFORT_LEARNING_ENABLED, c.DEFAULT_COMFORT_LEARNING_ENABLED, bool),
    Row("learning", c.CONF_SYSID_ENABLED, c.DEFAULT_SYSID_ENABLED, bool),
    Row("learning", c.CONF_PRICE_PRIOR_ENABLED, c.DEFAULT_PRICE_PRIOR_ENABLED, bool),
    Row("learning", c.CONF_DEBUG_COLLECT, c.DEFAULT_DEBUG_COLLECT, bool),
    # -- learning_features
    Row("learning_features", c.CONF_OUTAGE_RECOVERY_ENABLED, c.DEFAULT_OUTAGE_RECOVERY_ENABLED, bool, group="weather"),
    Row("learning_features", c.CONF_OPEN_WINDOW_RELAX_ENABLED, c.DEFAULT_OPEN_WINDOW_RELAX_ENABLED, bool, group="weather"),
    Row("learning_features", c.CONF_IMMERSION_FEEDBACK_ENABLED, c.DEFAULT_IMMERSION_FEEDBACK_ENABLED, bool, group="plant"),
    Row("learning_features", c.CONF_PRECIP_TYPE_ENABLED, c.DEFAULT_PRECIP_TYPE_ENABLED, bool, group="weather"),
    Row("learning_features", c.CONF_SNOW_ROOF_FACTOR_ENABLED, c.DEFAULT_SNOW_ROOF_FACTOR_ENABLED, bool, group="weather"),
    Row("learning_features", c.CONF_CAPACITY_CURVE_ENABLED, c.DEFAULT_CAPACITY_CURVE_ENABLED, bool, group="model"),
    Row("learning_features", c.CONF_SOLAR_APERTURE_LEARNING_ENABLED, c.DEFAULT_SOLAR_APERTURE_LEARNING_ENABLED, bool, group="model"),
    Row("learning_features", c.CONF_INTERNAL_GAINS_LEARNING_ENABLED, c.DEFAULT_INTERNAL_GAINS_LEARNING_ENABLED, bool, group="model"),
    Row("learning_features", c.CONF_CURVE_LEARNING_ENABLED, c.DEFAULT_CURVE_LEARNING_ENABLED, bool, shown_if="heat_curve_commanded", group="model"),
    # -- modbus_prefill: only the prefix is a row; the preview it opens is
    # built from the rows of the keys it suggests (``_prefill_schema``).
    Row("modbus_prefill", c.CONF_MODBUS_PREFILL_PREFIX, c.DEFAULT_MODBUS_PREFILL_PREFIX, TEXT),
    # #1067 W1067-POST1: the offer switch, on the pre-fill's own page because
    # that is where the pre-fill is met -- "offer this at setup" belongs beside
    # the page it offers. Off by default, and stored rather than transient:
    # the initial flow reads it from the entries' options, so it survives a
    # restart and applies install-wide.
    Row("modbus_prefill", c.CONF_PREFILL_OFFER, c.DEFAULT_PREFILL_OFFER, SWITCH),
)


_SECOND_SOURCE: Final = {
    c.CONF_HYBRID_SOURCE_ENABLED: True, c.CONF_HYBRID_SOURCE_OWNS_DHW: None, c.CONF_HYBRID_SOURCE_COST: None,
    c.CONF_HYBRID_SOURCE_CAPACITY_KW: None, c.CONF_HYBRID_SOURCE_HOLD_TEMP: None}
_PANELS: Final = {c.CONF_PV_ENABLED: True, c.CONF_PV_PEAK_KW: None}
#: Each assigned entity that only a switch or a mode makes the integration read, with the settings that do: ``None`` for
#: one that stays at any value. The entity is in use while every other one has the value named. A figure that describes the
#: device and has no shipped value of its own (the panels' size, the second source's cost and limits) is one of them.
READ_BY: Final[dict[str, dict[str, Any]]] = {
    c.CONF_GRID_FEE_ENTITY: {c.CONF_GRID_FEE_MODE: "entity"},
    c.CONF_HYBRID_SOURCE_COST_ENTITY: _SECOND_SOURCE,
    c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: _SECOND_SOURCE,
    c.CONF_EXTERNAL_HEAT_ENTITY: {c.CONF_EXTERNAL_HEAT_ENABLED: True},
    c.CONF_INDOOR_HUMIDITY_ENTITY: {c.CONF_MOLD_GUARD_ENABLED: True},
    c.CONF_PV_PRODUCTION_ENTITY: _PANELS,
    c.CONF_PV_FORECAST_ENTITIES: _PANELS,
    c.CONF_PV_EXPORT_PRICE_ENTITY: _PANELS,
    c.CONF_SCENARIO_ENTITY: {c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_SOURCE: None, c.CONF_SCENARIO_TEMPLATE: None,
                             c.CONF_SCENARIO_CURRENCY_FACTOR: None},
}


#: What a factory reset keeps (``entry_config.FACTORY_KEPT``, beside the assigned entities): the wiring that connects the entry to the house,
#: each with the reason. Every other stored key is a setting and is dropped.
WIRING: Final[dict[str, str]] = {
    "name": "the entry's name (Home Assistant's CONF_NAME), not a setting",
    c.CONF_COMPRESSOR_FREQ_SENSOR: "an entity assignment",
    c.CONF_ZONE_GROUPS: "zone topology: which rooms, emitter and sensor each group is",
    c.CONF_PRICE_SOURCE: "the price source",
    c.CONF_TIBBER_TOKEN: "the price source's credential",
    c.CONF_SOLAR_FORECAST_SOURCE: "the solar feed, the price source's sibling: "
    "its default would leave an assigned radiation sensor unread",
    c.CONF_TWO_ZONE_MODE: "zone topology, written as the settings in force derive it",
    c.CONF_UPPER_EMITTER: "emitter topology",
    c.CONF_LOWER_EMITTER: "emitter topology",
    c.CONF_ZONE_EMITTERS: "emitter topology: each floor's kinds and sizes",
    c.CONF_DHW_ENABLED: "tank topology, written as the settings in force derive it",
    c.CONF_COMBI_STORE: "tank plumbing: whether the two tanks are zones of one combi store",
    c.CONF_COMBI_CHARGE_BELOW: "tank plumbing: share of a combi hot-water charge warming the lower zone",
    c.CONF_DHW_COMBI_TANK_TYPE: "tank plumbing: the combi tank's construction",
    c.CONF_BUFFER_TANK_VOLUME: "tank plumbing: a combi store needs its buffer volume to stay active",
    c.CONF_TANK_COUPLING: "tank plumbing: whether the two tanks are joined",
    c.CONF_PUMP_INLET: "tank plumbing: where the pump draws from",
    c.CONF_DHW_EXCHANGER: "tank plumbing: the separate hot-water tank's coil or jacket",
    c.CONF_WOOD_FURNACE_ENABLED: "furnace topology, written as the settings in force derive it",
    c.CONF_DHW_WOOD_COIL_ENABLED: "tank plumbing: a coil the furnace heats",
    c.CONF_ROOM_SOURCE_A_KIND: "what room source A's assigned entities are",
    c.CONF_ROOM_SOURCE_A_ZONE: "which zone room source A heats",
    c.CONF_ROOM_SOURCE_B_KIND: "what room source B's assigned entities are",
    c.CONF_ROOM_SOURCE_B_ZONE: "which zone room source B heats",
    c.CONF_MIXING_VALVE_MODE: "valve topology",
    c.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "what the valve's write entity is",
    c.CONF_SPACE_SETPOINT_UNIT: "what the setpoint entity's number means",
    c.CONF_SPACE_SETPOINT_HIGH_LIMIT_C: "the hottest water the house takes: without it a boost writes the entity's maximum",
    c.CONF_FLOW_HEAT_C: "the hottest water the plan asks for: the default is too hot for a floor loop",
    c.CONF_HEATER_ON_POWER_METER: "what the heat pump's power meter measures",
    c.CONF_HEAT_METER_SEES_DHW: "what the heat meter measures",
    c.CONF_COP_SEES_DHW: "what the COP sensor measures",
    c.CONF_NO_COOLING_CIRCUIT: "what the pump is piped to",
    c.CONF_TOPOLOGY_LAYOUT: "the plant layout",
    c.CONF_TOPOLOGY_POSITIONS: "the plant diagram's sensor positions",
    c.CONF_ECL110_COMMAND_TOPIC: "the controller's MQTT wiring",
    c.CONF_ECL110_DISPLACE_SET_TOPIC: "the controller's MQTT wiring",
    c.CONF_ECL110_STATE_TOPIC: "the controller's MQTT wiring",
    c.CONF_ECL110_QOS: "the controller's MQTT wiring",
    c.CONF_ECL110_RETAIN: "the controller's MQTT wiring",
    # ghc-d03: FACTORY_KEPT keeps the _entity key; without its kind a reset
    # would keep the entity and drop what it is.
    c.CONF_HEAT_CURVE_TARGET_KIND: "what the heat-curve entity is",
    c.CONF_MODBUS_PREFILL_PREFIX: "the heat pump device the entities came from",
    c.CONF_MAIN_FUSE_A: "the house's main fuse: a default arms the fuse guard "
    "against a fuse the house does not have",
    c.CONF_MAIN_FUSE_PHASES: "the house's main fuse",
}
def readers_in_use(config: Mapping[str, Any]) -> dict[str, Any]:
    """The stored settings that make ``config`` read the entities it assigns (``READ_BY``)."""
    return {
        key: config[key]
        for entity, readers in READ_BY.items()
        if config.get(entity) and all(value is None or config.get(key) == value for key, value in readers.items())
        for key in readers
        if key in config
    }


#: Each numeric setting's field, by key: the one range every reader of a setting goes by.
_NUMBERS: Final[dict[str, Number]] = {row.key: row.field for row in OPTION_ROWS if isinstance(row.field, Number)}


def absent_value(row: Row) -> Any:
    """What the integration runs with, and the form shows, while ``row``'s setting is not stored; ``STORED`` when neither is fixed."""
    if row.default is STORED:
        return None
    if isinstance(row.default, Suggested):
        return STORED if row.default.fallback is None else row.default.fallback
    return STORED if row.default is DYNAMIC or isinstance(row.default, (Computed, Follows)) else row.default


def number(key: str) -> Number:
    """The number field of ``key``; ``KeyError`` for a setting that is no number."""
    return _NUMBERS[key]


def option_range(key: str) -> tuple[float, float]:
    """The ``(low, high)`` the settings form offers for ``key``."""
    return number(key)[:2]


def money_top(key: str) -> float:
    """The highest amount ``key`` takes, in Swedish kronor."""
    return next(row.field.high for row in OPTION_ROWS if row.key == key and isinstance(row.field, Money))


def setup_default(key: str) -> Any:
    """What the set-up wizard proposes for ``key``: the form's own default, or the shipped figure of the model."""
    default = next(row.default for row in (*SETUP_ROWS, *OPTION_ROWS) if row.key == key)
    if isinstance(default, Suggested):
        return default.fallback if default.setup is None else default.setup
    return default


def field_default(key: str) -> Any:
    """The value ``key`` has while not stored: the form's, or the shipped figure of the model the set-up wizard proposes."""
    value = absent_value(next(row for row in (*SETUP_ROWS, *OPTION_ROWS) if row.key == key))
    return setup_default(key) if value is STORED else value
