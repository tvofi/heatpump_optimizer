"""The setup slots: every optional entity role a setup picture may show.

One row per role -- its config key, the place it is drawn at, its label, the
domains it accepts and the device class its picker ranks by. ``topology``
draws them, the options flow builds each role's picker from them and the
``assign_entity`` service validates against them, so the three cannot offer
different things for one key. Kept out of ``topology`` because the table reads
a constant per role, and kept free of Home Assistant imports.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from . import mixing_valve, room_source
from .const import (
    CONF_BUFFER_ROOM_TEMP_ENTITY,
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_COMPRESSOR_FREQ_SENSOR,
    CONF_COP_ENTITY,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_DHW_INLET_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_ENERGY_ENTITY,
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_FLOW_METER_ENTITY,
    CONF_HEAT_ENERGY_ENTITY,
    CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_DEFROST_ENTITY,
    CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
    CONF_HEAT_PUMP_DUTY_ENTITY,
    CONF_HEAT_PUMP_FAULT_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_ONLINE_ENTITY,
    CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
    CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
    CONF_HEAT_PUMP_SWITCH_ENTITY,
    CONF_HOUSE_FLOW_METER_ENTITY,
    CONF_HOUSE_POWER_ENTITY,
    CONF_HOUSE_RETURN_TEMP_ENTITY,
    CONF_HOUSE_SUPPLY_TEMP_ENTITY,
    CONF_INDOOR_HUMIDITY_ENTITY,
    CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_TARGET_ENTITY,
    CONF_MIXING_VALVE_WRITE_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_PV_PRODUCTION_ENTITY,
    CONF_SOLAR_RADIATION_ENTITY,
    CONF_SPACE_PUMP_ENTITY,
    CONF_THERMAL_POWER_ENTITY,
    CONF_VALVE_OUTLET_TEMP_ENTITY,
    CONF_VVC_PUMP_ENTITY,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
)

# Every sensor slot the diagram can show: (config key, place, label).
# Places are stable ids both renderers key their drawing off; adding a place
# here without teaching the renderers about it is harmless — unknown places
# land in the "elsewhere" group rather than vanishing.
# The domains each slot accepts, so the card's picker and the assign service
# agree about what may go where. Assigning a switch to a temperature slot is
# the mistake a clickable diagram makes easy, and the one that produces a
# model quietly planning against nonsense rather than an error.
_TEMP = ("sensor", "number", "input_number")
# What the pump reports about itself. A flag may plausibly arrive as a
# binary_sensor, as a switch (some integrations expose writable DPs that way),
# as an input_boolean mirroring one, or as a plain sensor carrying the raw
# code — so all four are accepted and `inputs.parse_bool` reconciles them.
#: Public because the options flow needs the same four domains for the
#: electric-heat and night-mode slots, which are options-only and so have no
#: row here to read them from. One tuple, not two spellings of one:
#: a picker that offers what the assign service would refuse is the defect
#: this table exists to prevent.
FLAG_DOMAINS: tuple[str, ...] = (
    "binary_sensor",
    "switch",
    "input_boolean",
    "sensor",
)
_FLAG = FLAG_DOMAINS
_MODE = ("select", "sensor", "input_select")

# What a slot is asking for, where the answer is narrower than the domains it
# accepts. ``sensor`` covers every reading a house produces, so on an install
# with hundreds of them the card's picker ranks a matching device class to the
# top of the list: the probe the slot is for is near the top before a single
# character is typed. RANKING ONLY -- nothing is hidden by it, because plenty
# of working sensors carry no device class at all, and a picker that hid those
# would hide the very probe the user came to assign.
#
# It lives here, in the same row as the domains, rather than in a second table
# inside the card: two descriptions of one slot are two things to keep in step,
# and the card's copy was reachable by no test at all.
_TEMPERATURE = "temperature"
_POWER = "power"
_ENERGY = "energy"
_IRRADIANCE = "irradiance"
_FLOW = "volume_flow_rate"
_FREQUENCY = "frequency"
_HUMIDITY = "humidity"
# The readings below are each read as a plain sensor by their consumer, so
# the slot accepts exactly the domains the options-flow picker for the same
# key offers: one list, or the card would offer what the options page refuses.
_SENSOR = ("sensor",)
_RELAY = ("switch", "input_boolean")
# Each room-source role's (label suffix, domains, device class): the domains
# its options picker offers.
_ROOM_ROLE: dict[str, tuple[str, tuple[str, ...], str | None]] = {
    "surface": ("surface temperature", _SENSOR, _TEMPERATURE),
    "power": ("power", _SENSOR, _POWER),
    "flag": ("firing or on/off", _FLAG, None),
}
SLOTS: tuple[tuple[str, str, str, tuple[str, ...], str | None], ...] = (
    (CONF_OUTDOOR_TEMP_ENTITY, "outdoor", "Outdoor temperature", _TEMP,
     _TEMPERATURE),
    (CONF_SOLAR_RADIATION_ENTITY, "outdoor", "Solar radiation", _TEMP,
     _IRRADIANCE),
    (CONF_PV_PRODUCTION_ENTITY, "outdoor", "PV production", _TEMP, _POWER),
    (CONF_INDOOR_TEMP_ENTITY, "upper_zone", "Indoor temperature", _TEMP,
     _TEMPERATURE),
    (CONF_LOWER_FLOOR_TEMP_ENTITY, "lower_zone", "Lower floor temperature",
     _TEMP, _TEMPERATURE),
    (CONF_FLOOR_RETURN_TEMP_ENTITY, "floor_loop", "Floor loop return", _TEMP,
     _TEMPERATURE),
    (CONF_HEAT_PUMP_SWITCH_ENTITY, "heat_pump", "Heat pump switch",
     ("switch", "input_boolean", "climate"), None),
    (CONF_POWER_ENTITY, "heat_pump", "Power meter", _TEMP, _POWER),
    (CONF_ENERGY_ENTITY, "heat_pump", "Energy meter", _TEMP, _ENERGY),
    (CONF_HOUSE_POWER_ENTITY, "heat_pump", "Whole-house power", _TEMP, _POWER),
    # v5.3.0: what the pump says about itself. All optional, all read-only,
    # all at the heat pump because that is the device they describe. None of
    # them has a device class worth ranking on: a mode is a select, and the
    # three flags arrive as whichever of four domains the integration chose.
    (CONF_HEAT_PUMP_MODE_ENTITY, "heat_pump", "Operating mode", _MODE, None),
    (CONF_HEAT_PUMP_DEFROST_ENTITY, "heat_pump", "Defrosting", _FLAG, None),
    (CONF_HEAT_PUMP_ONLINE_ENTITY, "heat_pump", "Online status", _FLAG, None),
    (CONF_HEAT_PUMP_FAULT_ENTITY, "heat_pump", "Fault alarm", _FLAG, None),
    # Owner order 2026-12-15: every optional role the integration has a key
    # for is published, so a card or dashboard adopts the measured value the
    # moment an install assigns it. The pump's own loop: what it moves, at
    # what temperatures, what heat that carries, and which duty it is on
    # (``pump_mode.served_duty``'s vocabulary).
    (CONF_FLOW_METER_ENTITY, "heat_pump", "Heat pump loop flow", _SENSOR,
     _FLOW),
    (CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, "heat_pump", "Heat pump supply",
     _SENSOR, _TEMPERATURE),
    (CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, "heat_pump", "Heat pump return",
     _SENSOR, _TEMPERATURE),
    (CONF_THERMAL_POWER_ENTITY, "heat_pump", "Heat output", _SENSOR, _POWER),
    (CONF_HEAT_PUMP_DUTY_ENTITY, "heat_pump", "Duty under way",
     ("sensor", "select", "input_select"), None),
    # The house circuit, on the emitters' water (``flow_meter``), and the pump
    # that circulates it. Homed in the house box, the one place every layout
    # draws, rather than on the valve, which a direct-fed house does not have.
    (CONF_HOUSE_FLOW_METER_ENTITY, "upper_zone", "House circuit flow",
     _SENSOR, _FLOW),
    (CONF_HOUSE_SUPPLY_TEMP_ENTITY, "upper_zone", "House circuit supply",
     _SENSOR, _TEMPERATURE),
    (CONF_HOUSE_RETURN_TEMP_ENTITY, "upper_zone", "House circuit return",
     _SENSOR, _TEMPERATURE),
    (CONF_SPACE_PUMP_ENTITY, "upper_zone", "Space-heating circulation pump",
     _RELAY, None),
    (CONF_BUFFER_TANK_TEMP_ENTITY, "buffer_tank", "Buffer tank temperature",
     _TEMP, _TEMPERATURE),
    (CONF_MIXING_VALVE_TARGET_ENTITY, "mixing_valve", "Valve target", _TEMP,
     _TEMPERATURE),
    # The entity the valve's set-point is written to: writable domains only.
    (CONF_MIXING_VALVE_WRITE_ENTITY, "mixing_valve", "Valve set-point control",
     ("number", "input_number", "climate"), None),
    (CONF_DHW_TEMP_ENTITY, "dhw_tank", "Hot water temperature", _TEMP,
     _TEMPERATURE),
    (CONF_VVC_PUMP_ENTITY, "dhw_tank", "Hot water circulation pump", _RELAY,
     None),
    # A stove sensor is a thermometer on some installs and a contact on
    # others, which is why it accepts four domains; ranking one of them would
    # push the other three down for no reason.
    (CONF_EXTERNAL_HEAT_ENTITY, "wood_tank", "Stove or flue sensor",
     ("sensor", "binary_sensor", "switch", "input_boolean"), None),
    (CONF_WOOD_TANK_TOP_ENTITY, "wood_tank", "Wood tank top", _TEMP,
     _TEMPERATURE),
    (CONF_WOOD_TANK_BOTTOM_ENTITY, "wood_tank", "Wood tank bottom", _TEMP,
     _TEMPERATURE),
    # "wood_valve" is a slot id, not a drawn place: the wood-side blending
    # valve was a box of its own until v4.0.0, when the user's #40 feedback
    # (item 3) had it removed — it modelled nothing, could not be deleted,
    # and drew a device nobody owns. ``describe_setup`` re-homes this slot
    # onto the 4-way valve in the two-tank layout and onto the wood tank
    # everywhere else.
    (CONF_VALVE_OUTLET_TEMP_ENTITY, "wood_valve", "Valve outlet temperature",
     _TEMP, _TEMPERATURE),
    # Owner order 2026-12-15, the readings left unplaced while this table
    # lived in topology.py (R11-OWNER-ROLE-SLOT-PICKERS-P3): each is drawn
    # only once an install assigns it (``ASSIGNED_ONLY``), so an install that
    # never did describes itself exactly as before. Each row's domains are the
    # options picker's for the same key.
    (CONF_COP_ENTITY, "heat_pump", "Heat pump COP", _SENSOR, None),
    (CONF_HEAT_ENERGY_ENTITY, "heat_pump", "Heat energy meter", _SENSOR,
     _ENERGY),
    (CONF_COMPRESSOR_FREQ_SENSOR, "heat_pump", "Compressor frequency",
     _SENSOR, _FREQUENCY),
    (CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, "heat_pump", "Backup heater",
     _FLAG, None),
    (CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, "heat_pump", "Capacity limited",
     _FLAG, None),
    (CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, "dhw_tank", "Hot water booster",
     _FLAG, None),
    (CONF_DHW_INLET_ENTITY, "dhw_tank", "Cold water inlet", _SENSOR,
     _TEMPERATURE),
    (CONF_DHW_DISINFECTION_SWITCH_ENTITY, "dhw_tank", "Disinfection switch",
     _RELAY, None),
    (CONF_BUFFER_ROOM_TEMP_ENTITY, "buffer_tank", "Buffer room temperature",
     _SENSOR, _TEMPERATURE),
    (CONF_INDOOR_HUMIDITY_ENTITY, "upper_zone", "Indoor humidity", _SENSOR,
     _HUMIDITY),
) + tuple(
    # The room-side heat sources (#4301 item 53f6faa5): drawn with the house
    # they heat, keyed by ``room_source`` so this table reads none of its
    # constants, and shown only where the model reads them (``describe_setup``).
    (key, "upper_zone", f"Room heat source {slot.upper()} {_ROOM_ROLE[role][0]}",
     *_ROOM_ROLE[role][1:])
    for key, slot, role in room_source.ENTITY_ROLES
)

#: Every config key a diagram may assign, and the domains it accepts. The one
#: source for the card's picker and the ``assign_entity`` service, so what the
#: diagram offers and what the service accepts cannot drift apart.
ASSIGNABLE_KEYS: dict[str, tuple[str, ...]] = {
    key: domains for key, _place, _label, domains, _class in SLOTS
}
ROOM_KEYS: frozenset[str] = frozenset(key for key, _slot, _role in room_source.ENTITY_ROLES)

#: The rows drawn only where the install assigned them: the readings
#: published after the table left topology.py, whose places every install
#: would otherwise grow an empty slot at.
ASSIGNED_ONLY: frozenset[str] = frozenset({
    CONF_COP_ENTITY,
    CONF_HEAT_ENERGY_ENTITY,
    CONF_COMPRESSOR_FREQ_SENSOR,
    CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
    CONF_DHW_INLET_ENTITY,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_BUFFER_ROOM_TEMP_ENTITY,
    CONF_INDOOR_HUMIDITY_ENTITY,
})


def slot_driven(
    key: str, config: Mapping[str, Any], valve_mode: str, room_keys: frozenset[str]
) -> bool:
    """Whether a present place's slot has a consumer on this install.

    The valve's write target is driven only in smart-write mode
    (``coordinator._command_valve_target``); in any other throttling mode the
    slot would offer a control nothing writes. A room-source role is read only
    where ``room_keys`` (``room_source.read_entity_keys``) holds it. An
    ``ASSIGNED_ONLY`` row is shown only where ``config`` assigns it. Every
    other slot is driven.
    """
    if key in ASSIGNED_ONLY:
        return bool(config.get(key))
    if key in ROOM_KEYS:
        return key in room_keys
    return (
        key != CONF_MIXING_VALVE_WRITE_ENTITY
        or valve_mode == mixing_valve.MODE_SMART_WRITE
    )
