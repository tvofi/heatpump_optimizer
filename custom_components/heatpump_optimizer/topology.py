"""One description of the configured system, shared by every picture of it.

Items 32 and 33. The config flow's setup overview and the card's setup page
both draw the same system — house, zones, tanks, valves, furnace, and every
sensor at its physical place. Two renderers with two ideas of the topology
would diverge the first time a sensor is added, so the description is built
here, once, and both consume it.

Everything is derived from configuration the integration already has — the
backlog is explicit that this needs no new options. The derived facts
(two-zone, DHW, valve mode, whether the tank is a store) come from
``ThermalParameters.from_config`` itself, so a picture can never disagree
with what the model actually believes.

**A slot that is empty is shown empty.** A diagram that silently omits an
unconfigured sensor looks complete, and "looks complete" is worse than no
diagram — the whole point is to reveal what is missing.

Kept free of Home Assistant imports so it can be unit-tested directly, like
`manual_plan`, `mixing_valve` and `external_heat`.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace as dataclass_replace
from typing import Any, Final

import numpy as np

from . import hybrid_source, mixing_valve, room_source
from .process_plant import describe_plant
from .presets import EMITTER_FLOOR, EMITTER_RADIATORS, EMITTERS
from .payload import SensorAdvisor, SensorAdvisorRow
from .tariff import metering_windows
from .wood_fuel import wood_furnace_on
from .const import (
    CONF_TOPOLOGY_POSITIONS,
    TOPOLOGY_NO_VALVE,
    TOPOLOGY_SINGLE_TANK_VALVE,
    TOPOLOGY_SLAB_SHUNT,
    TOPOLOGY_TWO_TANK_4WAY,
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
    topology_layout_valid,
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_ENERGY_ENTITY,
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_FLOW_METER_ENTITY,
    CONF_HEAT_PUMP_DEFROST_ENTITY,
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
    CONF_INDOOR_TEMP_ENTITY,
    CONF_LOWER_EMITTER,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_TARGET,
    CONF_MIXING_VALVE_TARGET_ENTITY,
    CONF_MIXING_VALVE_WRITE_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_POWER_ENTITY,
    CONF_PV_PRODUCTION_ENTITY,
    CONF_SOLAR_RADIATION_ENTITY,
    CONF_SPACE_PUMP_ENTITY,
    CONF_THERMAL_POWER_ENTITY,
    CONF_UPPER_EMITTER,
    CONF_VALVE_OUTLET_TEMP_ENTITY,
    CONF_VVC_PUMP_ENTITY,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    CONF_WOOD_TANK_VOLUME,
    DEFAULT_WOOD_TANK_VOLUME,
    HOUSE_HEAT_LOSS_SCALE_MAX,
    HOUSE_HEAT_LOSS_SCALE_MIN,
    LOWER_FLOOR_LOSS_RATIO_MAX,
    LOWER_FLOOR_LOSS_RATIO_MIN,
    buffer_cooling_rate_bounds,
    finite_float,
)
from .thermal_model import ThermalModel, ThermalParameters, ThermalState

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
#: row in ``_SLOTS`` to read them from. One tuple, not two spellings of one:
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
_SLOTS: tuple[tuple[str, str, str, tuple[str, ...], str | None], ...] = (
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
    key: domains for key, _place, _label, domains, _class in _SLOTS
}
_ROOM_KEYS: frozenset[str] = frozenset(key for key, _slot, _role in room_source.ENTITY_ROLES)


#: Swedish text for everything ``describe_setup`` and ``render_text_summary``
#: publish, keyed by the English string (D4-s2-81): the setup page and the
#: diagram showed English on a Swedish install because the producers took no
#: language. English is the key and the fallback, so an unlisted string, or any
#: other language, reads as it always did. The card's own text is its own table.
_SV: dict[str, str] = {
    "Outdoor temperature": "Utetemperatur",
    "Solar radiation": "Solinstrålning",
    "PV production": "Solcellsproduktion",
    "Indoor temperature": "Inomhustemperatur",
    "Lower floor temperature": "Temperatur nedre plan",
    "Floor loop return": "Golvslingans retur",
    "Radiator loop return": "Radiatorkretsens retur",
    "Heat pump switch": "Värmepumpens brytare",
    "Power meter": "Effektmätare",
    "Energy meter": "Energimätare",
    "Whole-house power": "Husets totala effekt",
    "Operating mode": "Driftläge",
    "Defrosting": "Avfrostning",
    "Online status": "Anslutningsstatus",
    "Fault alarm": "Fellarm",
    "Buffer tank temperature": "Buffertankens temperatur",
    "Valve target": "Ventilens börvärde",
    "Valve set-point control": "Ventilens börvärdesstyrning",
    "Heat pump loop flow": "Värmepumpskretsens flöde",
    "Heat pump supply": "Värmepumpens framledning",
    "Heat pump return": "Värmepumpens retur",
    "Heat output": "Avgiven värmeeffekt",
    "Duty under way": "Pågående drift",
    "House circuit flow": "Huskretsens flöde",
    "House circuit supply": "Huskretsens framledning",
    "House circuit return": "Huskretsens retur",
    "Space-heating circulation pump": "Cirkulationspump för husvärme",
    "Hot water circulation pump": "Varmvattencirkulationspump",
    "Hot water temperature": "Varmvattentemperatur",
    "Room heat source A surface temperature": "Rumsvärmekälla A yttemperatur",
    "Room heat source A power": "Rumsvärmekälla A effekt",
    "Room heat source A firing or on/off": "Rumsvärmekälla A eldning eller på/av",
    "Room heat source B surface temperature": "Rumsvärmekälla B yttemperatur",
    "Room heat source B power": "Rumsvärmekälla B effekt",
    "Room heat source B firing or on/off": "Rumsvärmekälla B eldning eller på/av",
    "Stove or flue sensor": "Kamin- eller rökgivare",
    "Wood tank top": "Vedtankens topp",
    "Wood tank bottom": "Vedtankens botten",
    "Valve outlet temperature": "Ventilens utgångstemperatur",
    "House: two zones": "Hus: två zoner",
    "House: one zone": "Hus: en zon",
    "Heat pump": "Värmepump",
    "Heat pump tank": "Värmepumpstank",
    "Buffer tank": "Buffertank",
    "System water": "Systemvatten",
    "System water temperature": "Systemvattnets temperatur",
    "Mixing valve": "Blandningsventil",
    "Hot water tank": "Varmvattentank",
    "Wood furnace tank": "Vedpannans tank",
    "Outside": "Ute",
    "not configured": "inte konfigurerad",
    "used as a store up to": "används som lager upp till",
    "too small to store": "för liten för att lagra",
    "none (delivery is not throttled)": "ingen (leveransen stryps inte)",
    "(refilled through a coil in the wood tank)":
        "(fylls på via en slinga i vedtanken)",
    "modelled as its own store": "modelleras som ett eget lager",
    "(modelled as heat into the heat-pump tank)":
        "(modelleras som värme in i värmepumpstanken)",
    "No mixing valve": "Ingen blandningsventil",
    "One tank behind a valve": "En tank bakom en ventil",
    "Two tanks, one 4-way valve": "Två tankar, en 4-vägsventil",
    "Valve on the radiators, slab fed direct":
        "Ventil på elementen, plattan matas direkt",
    "Separate slab shunt": "Separat plattshunt",
    "Valve on the upper floor, lower floor fed direct":
        "Ventil på övervåningen, nedervåningen matas direkt",
    "Separate lower floor shunt": "Separat shunt för nedervåningen",
    "Only the upper floor circuit sits behind the valve; the lower "
    "floor circuit drinks raw tank water.":
        "Bara övervåningens krets sitter bakom ventilen; nedervåningens "
        "krets får outblandat tankvatten.",
    "A second shunt on the lower floor circuit. Recorded as a known "
    "layout; not selectable until physics exists for it.":
        "En andra shunt på nedervåningens krets. Känd layout; går inte att "
        "välja förrän fysiken för den finns.",
    "a throttling valve, two zones, and no wood-tank probe (no "
    "model exists for two tanks with a direct-fed lower floor)":
        "en strypande ventil, två zoner och ingen vedtanksgivare (modell "
        "saknas för två tankar med direktmatad nedervåning)",
    "Everything the pump makes reaches the emitters; the tank is a "
    "pass-through with a standing loss.":
        "Allt pumpen producerar når värmeavgivarna; tanken är en "
        "genomströmning med stilleståndsförlust.",
    "The valve regulates one shared flow to every circuit; wood "
    "heat, if any, is folded into the heat-pump tank.":
        "Ventilen reglerar ett gemensamt flöde till alla kretsar; "
        "eventuell vedvärme räknas in i värmepumpstanken.",
    "A wood tank beside the heat-pump tank; the valve draws "
    "wood-first while usable and feeds both floors in parallel.":
        "En vedtank vid sidan av värmepumpstanken; ventilen tar "
        "först från veden så länge den går att använda och matar "
        "båda planen parallellt.",
    "Only the radiator circuit sits behind the valve; the slab "
    "drinks raw tank water.":
        "Bara elementkretsen sitter bakom ventilen; plattan får "
        "outblandat tankvatten.",
    "A second shunt on the slab circuit. Recorded as a known "
    "layout; not selectable until physics exists for it.":
        "En andra shunt på plattkretsen. Känd layout; går inte att välja "
        "förrän fysiken för den finns.",
    "no throttling mixing valve configured":
        "ingen strypande blandningsventil konfigurerad",
    "a throttling mixing valve": "en strypande blandningsventil",
    "a throttling valve, two zones and a wood-tank top probe":
        "en strypande ventil, två zoner och en givare i vedtankens topp",
    "a throttling valve, two zones, and no wood-tank probe (no "
    "model exists for two tanks with a direct-fed slab)":
        "en strypande ventil, två zoner och ingen vedtanksgivare (modell "
        "saknas för två tankar med direktmatad platta)",
    "not selectable: no model variant exists yet":
        "går inte att välja: ingen modellvariant finns ännu",
    "Sensor-gap cost (empty slots, estimated extra / month)":
        "Kostnad för sensorluckor (tomma platser, beräknad extrakostnad / månad)",
}

#: German, keyed and falling back the same way (R10-I18N-DE).
_DE: dict[str, str] = {
    "Valve set-point control": "Sollwertsteuerung des Ventils",
    "Heat pump loop flow": "Durchfluss im Wärmepumpenkreis",
    "Heat pump supply": "Vorlauf der Wärmepumpe",
    "Heat pump return": "Rücklauf der Wärmepumpe",
    "Heat output": "Abgegebene Wärmeleistung",
    "Duty under way": "Laufende Betriebsart",
    "House circuit flow": "Durchfluss im Hauskreis",
    "House circuit supply": "Vorlauf des Hauskreises",
    "House circuit return": "Rücklauf des Hauskreises",
    "Space-heating circulation pump": "Umwälzpumpe der Raumheizung",
    "Hot water circulation pump": "Warmwasser-Zirkulationspumpe",
    "Outdoor temperature":
        "Außentemperatur",
    "Solar radiation":
        "Sonneneinstrahlung",
    "PV production":
        "PV-Erzeugung",
    "Indoor temperature":
        "Innentemperatur",
    "Lower floor temperature":
        "Temperatur Untergeschoss",
    "Floor loop return":
        "Fußbodenkreis-Rücklauf",
    "Radiator loop return":
        "Heizkörperkreis-Rücklauf",
    "Heat pump switch":
        "Wärmepumpenschalter",
    "Power meter":
        "Leistungsmesser",
    "Energy meter":
        "Energiezähler",
    "Whole-house power":
        "Gesamtleistung des Hauses",
    "Operating mode":
        "Betriebsart",
    "Defrosting":
        "Abtauen",
    "Online status":
        "Online-Status",
    "Fault alarm":
        "Störungsmeldung",
    "Buffer tank temperature":
        "Pufferspeichertemperatur",
    "Valve target":
        "Ventil-Sollwert",
    "Hot water temperature":
        "Warmwassertemperatur",
    "Room heat source A surface temperature":
        "Raumheizquelle A Oberflächentemperatur",
    "Room heat source A power":
        "Raumheizquelle A Leistung",
    "Room heat source A firing or on/off":
        "Raumheizquelle A Befeuerung oder Ein/Aus",
    "Room heat source B surface temperature":
        "Raumheizquelle B Oberflächentemperatur",
    "Room heat source B power":
        "Raumheizquelle B Leistung",
    "Room heat source B firing or on/off":
        "Raumheizquelle B Befeuerung oder Ein/Aus",
    "Stove or flue sensor":
        "Kaminofen- oder Abgassensor",
    "Wood tank top":
        "Holzspeicher oben",
    "Wood tank bottom":
        "Holzspeicher unten",
    "Valve outlet temperature":
        "Ventil-Auslasstemperatur",
    "House: two zones":
        "Haus: zwei Zonen",
    "House: one zone":
        "Haus: eine Zone",
    "Heat pump":
        "Wärmepumpe",
    "Heat pump tank":
        "Wärmepumpenspeicher",
    "Buffer tank":
        "Pufferspeicher",
    "System water":
        "Systemwasser",
    "System water temperature":
        "Systemwassertemperatur",
    "Mixing valve":
        "Mischventil",
    "Hot water tank":
        "Warmwasserspeicher",
    "Wood furnace tank":
        "Holzkesselspeicher",
    "Outside":
        "Außen",
    "not configured":
        "nicht konfiguriert",
    "used as a store up to":
        "als Speicher genutzt bis",
    "too small to store":
        "zu klein zum Speichern",
    "none (delivery is not throttled)":
        "keine (Abgabe wird nicht gedrosselt)",
    "(refilled through a coil in the wood tank)":
        "(wird über eine Rohrwendel im Holzspeicher nachgeladen)",
    "modelled as its own store":
        "als eigener Speicher modelliert",
    "(modelled as heat into the heat-pump tank)":
        "(als Wärme in den Wärmepumpenspeicher modelliert)",
    "No mixing valve":
        "Kein Mischventil",
    "One tank behind a valve":
        "Ein Speicher hinter einem Ventil",
    "Two tanks, one 4-way valve":
        "Zwei Speicher, ein 4-Wege-Ventil",
    "Valve on the radiators, slab fed direct":
        "Ventil am Heizkörperkreis, Estrich direkt versorgt",
    "Separate slab shunt":
        "Separate Estrich-Beimischung",
    "Valve on the upper floor, lower floor fed direct":
        "Ventil am Obergeschoss, Untergeschoss direkt versorgt",
    "Separate lower floor shunt":
        "Separate Beimischung im Untergeschoss",
    "Only the upper floor circuit sits behind the valve; the lower floor circuit drinks raw tank water.":
        "Nur der Kreis des Obergeschosses liegt hinter dem Ventil; der Kreis des Untergeschosses bezieht ungemischtes Speicherwasser.",
    "A second shunt on the lower floor circuit. Recorded as a known layout; not selectable until physics exists for it.":
        "Eine zweite Beimischung im Kreis des Untergeschosses. Als bekanntes Layout erfasst; nicht wählbar, bis es dafür ein Physikmodell gibt.",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed lower floor)":
        "ein drosselndes Ventil, zwei Zonen und kein Holzspeicher-Fühler (es gibt kein Modell für zwei Speicher mit direkt versorgtem Untergeschoss)",
    "Everything the pump makes reaches the emitters; the tank is a pass-through with a standing loss.":
        "Alles, was die Pumpe erzeugt, erreicht die Heizflächen; der Speicher ist nur ein Durchlauf mit Standverlust.",
    "The valve regulates one shared flow to every circuit; wood heat, if any, is folded into the heat-pump tank.":
        "Das Ventil regelt einen gemeinsamen Vorlauf für alle Kreise; Holzwärme wird, falls vorhanden, im Wärmepumpenspeicher mitgerechnet.",
    "A wood tank beside the heat-pump tank; the valve draws wood-first while usable and feeds both floors in parallel.":
        "Ein Holzspeicher neben dem Wärmepumpenspeicher; das Ventil nimmt zuerst Holzwärme, solange sie nutzbar ist, und versorgt beide Etagen parallel.",
    "Only the radiator circuit sits behind the valve; the slab drinks raw tank water.":
        "Nur der Heizkörperkreis liegt hinter dem Ventil; der Estrich bezieht ungemischtes Speicherwasser.",
    "A second shunt on the slab circuit. Recorded as a known layout; not selectable until physics exists for it.":
        "Eine zweite Beimischung im Estrichkreis. Als bekanntes Layout erfasst; nicht wählbar, bis es dafür ein Physikmodell gibt.",
    "no throttling mixing valve configured":
        "kein drosselndes Mischventil konfiguriert",
    "a throttling mixing valve":
        "ein drosselndes Mischventil",
    "a throttling valve, two zones and a wood-tank top probe":
        "ein drosselndes Ventil, zwei Zonen und ein Fühler oben am Holzspeicher",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)":
        "ein drosselndes Ventil, zwei Zonen und kein Holzspeicher-Fühler (es gibt kein Modell für zwei Speicher mit direkt versorgtem Estrich)",
    "not selectable: no model variant exists yet":
        "nicht wählbar: noch keine Modellvariante vorhanden",
    "Sensor-gap cost (empty slots, estimated extra / month)":
        "Kosten der Sensorlücken (leere Slots, geschätzte Mehrkosten / Monat)",
}

#: Finnish, keyed and falling back the same way (R11-OWNER-LANGUAGES).
_FI: dict[str, str] = {
    "Valve set-point control": "Venttiilin asetusarvon ohjaus",
    "Heat pump loop flow": "Lämpöpumppupiirin virtaus",
    "Heat pump supply": "Lämpöpumpun meno",
    "Heat pump return": "Lämpöpumpun paluu",
    "Heat output": "Luovutettu lämpöteho",
    "Duty under way": "Käynnissä oleva toiminto",
    "House circuit flow": "Talopiirin virtaus",
    "House circuit supply": "Talopiirin meno",
    "House circuit return": "Talopiirin paluu",
    "Space-heating circulation pump": "Tilalämmityksen kiertovesipumppu",
    "Hot water circulation pump": "Lämpimän käyttöveden kiertopumppu",
    "Outdoor temperature": "Ulkolämpötila",
    "Solar radiation": "Auringonsäteily",
    "PV production": "Aurinkopaneelien tuotanto",
    "Indoor temperature": "Sisälämpötila",
    "Lower floor temperature": "Alakerran lämpötila",
    "Floor loop return": "Lattiapiirin paluu",
    "Radiator loop return": "Patteripiirin paluu",
    "Heat pump switch": "Lämpöpumpun kytkin",
    "Power meter": "Tehomittari",
    "Energy meter": "Energiamittari",
    "Whole-house power": "Koko talon teho",
    "Operating mode": "Toimintatila",
    "Defrosting": "Sulatus",
    "Online status": "Yhteyden tila",
    "Fault alarm": "Vikahälytys",
    "Buffer tank temperature": "Puskurivaraajan lämpötila",
    "Valve target": "Venttiilin asetusarvo",
    "Hot water temperature": "Käyttöveden lämpötila",
    "Room heat source A surface temperature": "Huonelämmönlähde A pintalämpötila",
    "Room heat source A power": "Huonelämmönlähde A teho",
    "Room heat source A firing or on/off": "Huonelämmönlähde A poltto tai päällä/pois",
    "Room heat source B surface temperature": "Huonelämmönlähde B pintalämpötila",
    "Room heat source B power": "Huonelämmönlähde B teho",
    "Room heat source B firing or on/off": "Huonelämmönlähde B poltto tai päällä/pois",
    "Stove or flue sensor": "Takan tai savukaasun anturi",
    "Wood tank top": "Puukattilan varaajan yläosa",
    "Wood tank bottom": "Puukattilan varaajan alaosa",
    "Valve outlet temperature": "Venttiilin lähtölämpötila",
    "House: two zones": "Talo: kaksi vyöhykettä",
    "House: one zone": "Talo: yksi vyöhyke",
    "Heat pump": "Lämpöpumppu",
    "Heat pump tank": "Lämpöpumpun varaaja",
    "Buffer tank": "Puskurivaraaja",
    "Mixing valve": "Sekoitusventtiili",
    "Hot water tank": "Käyttövesivaraaja",
    "Wood furnace tank": "Puukattilan varaaja",
    "Outside": "Ulkona",
    "not configured": "ei määritetty",
    "used as a store up to": "käytetään varastona enintään",
    "too small to store": "liian pieni varastoimaan",
    "none (delivery is not throttled)": "ei mitään (luovutusta ei kuristeta)",
    "(refilled through a coil in the wood tank)": "(täyttyy puukattilan varaajan kierukan kautta)",
    "modelled as its own store": "mallinnetaan omana varastonaan",
    "(modelled as heat into the heat-pump tank)": "(mallinnetaan lämpönä lämpöpumpun varaajaan)",
    "No mixing valve": "Ei sekoitusventtiiliä",
    "One tank behind a valve": "Yksi varaaja venttiilin takana",
    "Two tanks, one 4-way valve": "Kaksi varaajaa, yksi 4-tieventtiili",
    "Valve on the radiators, slab fed direct": "Venttiili pattereilla, laatta syötetään suoraan",
    "Separate slab shunt": "Erillinen laatan shuntti",
    "Everything the pump makes reaches the emitters; the tank is a pass-through with a standing loss.":
        "Kaikki, mitä pumppu tuottaa, päätyy lämmönluovuttimiin; varaaja on läpivirtaus, jolla on pysyvä lämpöhäviö.",
    "The valve regulates one shared flow to every circuit; wood heat, if any, is folded into the heat-pump tank.":
        "Venttiili säätää yhtä yhteistä virtausta kaikkiin piireihin; mahdollinen puulämpö lasketaan mukaan lämpöpumpun varaajaan.",
    "A wood tank beside the heat-pump tank; the valve draws wood-first while usable and feeds both floors in parallel.":
        "Puukattilan varaaja on lämpöpumpun varaajan vieressä; venttiili ottaa ensin puulämpöä niin kauan kuin se on käytettävissä ja syöttää molempia kerroksia rinnakkain.",
    "Only the radiator circuit sits behind the valve; the slab drinks raw tank water.":
        "Vain patteripiiri on venttiilin takana; laatta saa sekoittamatonta varaajan vettä.",
    "A second shunt on the slab circuit. Recorded as a known layout; not selectable until physics exists for it.":
        "Toinen shuntti laattapiirissä. Tallennettu tunnettuna kytkentänä; ei valittavissa, ennen kuin sille on fysiikkaa.",
    "no throttling mixing valve configured": "ei kuristavaa sekoitusventtiiliä määritetty",
    "a throttling mixing valve": "kuristava sekoitusventtiili",
    "a throttling valve, two zones and a wood-tank top probe":
        "kuristava venttiili, kaksi vyöhykettä ja anturi puukattilan varaajan yläosassa",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)":
        "kuristava venttiili, kaksi vyöhykettä eikä puukattilan varaajan anturia (kahdelle varaajalle ja suoraan syötetylle laatalle ei ole mallia)",
    "not selectable: no model variant exists yet": "ei valittavissa: mallivarianttia ei ole vielä",
    "Sensor-gap cost (empty slots, estimated extra / month)":
        "Anturiaukkojen kustannus (tyhjät paikat, arvioitu lisäkustannus / kk)",
    "System water": "Järjestelmän vesi",
    "System water temperature": "Järjestelmän veden lämpötila",
    "Valve on the upper floor, lower floor fed direct":
        "Venttiili yläkerrassa, alakerta syötetään suoraan",
    "Separate lower floor shunt": "Erillinen alakerran shuntti",
    "Only the upper floor circuit sits behind the valve; the lower floor circuit drinks raw tank water.":
        "Vain yläkerran piiri on venttiilin takana; alakerran piiri saa sekoittamatonta varaajan vettä.",
    "A second shunt on the lower floor circuit. Recorded as a known layout; not selectable until physics exists for it.":
        "Toinen shuntti alakerran piirissä. Tallennettu tunnettuna kytkentänä; ei valittavissa, ennen kuin sille on fysiikkaa.",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed lower floor)":
        "kuristava venttiili, kaksi vyöhykettä eikä puukattilan varaajan anturia (kahdelle varaajalle ja suoraan syötetylle alakerralle ei ole mallia)",
}

#: Norwegian Bokmål, keyed and falling back the same way (R11-OWNER-LANGUAGES).
_NB: dict[str, str] = {
    "Valve set-point control": "Ventilens settpunktstyring",
    "Heat pump loop flow": "Varmepumpekretsens strømning",
    "Heat pump supply": "Varmepumpens tur",
    "Heat pump return": "Varmepumpens retur",
    "Heat output": "Avgitt varmeeffekt",
    "Duty under way": "Pågående drift",
    "House circuit flow": "Huskretsens strømning",
    "House circuit supply": "Huskretsens tur",
    "House circuit return": "Huskretsens retur",
    "Space-heating circulation pump": "Sirkulasjonspumpe for romoppvarming",
    "Hot water circulation pump": "Sirkulasjonspumpe for varmtvann",
    "Outdoor temperature": "Utetemperatur",
    "Solar radiation": "Solinnstråling",
    "PV production": "Solcelleproduksjon",
    "Indoor temperature": "Innetemperatur",
    "Lower floor temperature": "Temperatur nedre etasje",
    "Floor loop return": "Retur gulvvarmekrets",
    "Radiator loop return": "Retur radiatorkrets",
    "Heat pump switch": "Varmepumpens bryter",
    "Power meter": "Effektmåler",
    "Energy meter": "Energimåler",
    "Whole-house power": "Husets totale effekt",
    "Operating mode": "Driftsmodus",
    "Defrosting": "Avriming",
    "Online status": "Tilkoblingsstatus",
    "Fault alarm": "Feilalarm",
    "Buffer tank temperature": "Temperatur buffertank",
    "Valve target": "Ventilens settpunkt",
    "Hot water temperature": "Varmtvannstemperatur",
    "Room heat source A surface temperature": "Romvarmekilde A overflatetemperatur",
    "Room heat source A power": "Romvarmekilde A effekt",
    "Room heat source A firing or on/off": "Romvarmekilde A fyring eller på/av",
    "Room heat source B surface temperature": "Romvarmekilde B overflatetemperatur",
    "Room heat source B power": "Romvarmekilde B effekt",
    "Room heat source B firing or on/off": "Romvarmekilde B fyring eller på/av",
    "Stove or flue sensor": "Ovns- eller røykgassføler",
    "Wood tank top": "Toppen av vedkjeltanken",
    "Wood tank bottom": "Bunnen av vedkjeltanken",
    "Valve outlet temperature": "Ventilens utgangstemperatur",
    "House: two zones": "Hus: to soner",
    "House: one zone": "Hus: én sone",
    "Heat pump": "Varmepumpe",
    "Heat pump tank": "Varmepumpetank",
    "Buffer tank": "Buffertank",
    "Mixing valve": "Shuntventil",
    "Hot water tank": "Varmtvannsbereder",
    "Wood furnace tank": "Vedkjeltank",
    "Outside": "Ute",
    "not configured": "ikke konfigurert",
    "used as a store up to": "brukes som lager opp til",
    "too small to store": "for liten til å lagre",
    "none (delivery is not throttled)": "ingen (leveransen strupes ikke)",
    "(refilled through a coil in the wood tank)": "(fylles på via en spiral i vedkjeltanken)",
    "modelled as its own store": "modelleres som et eget lager",
    "(modelled as heat into the heat-pump tank)": "(modelleres som varme inn i varmepumpetanken)",
    "No mixing valve": "Ingen shuntventil",
    "One tank behind a valve": "Én tank bak en ventil",
    "Two tanks, one 4-way valve": "To tanker, én 4-veisventil",
    "Valve on the radiators, slab fed direct": "Ventil på radiatorene, platen mates direkte",
    "Separate slab shunt": "Separat platesjunt",
    "Everything the pump makes reaches the emitters; the tank is a pass-through with a standing loss.":
        "Alt pumpen produserer når varmeavgiverne; tanken er en gjennomstrømning med stillstandstap.",
    "The valve regulates one shared flow to every circuit; wood heat, if any, is folded into the heat-pump tank.":
        "Ventilen regulerer én felles strøm til alle kretser; eventuell vedvarme regnes inn i varmepumpetanken.",
    "A wood tank beside the heat-pump tank; the valve draws wood-first while usable and feeds both floors in parallel.":
        "En vedkjeltank ved siden av varmepumpetanken; ventilen tar først fra veden så lenge den kan brukes og mater begge etasjene parallelt.",
    "Only the radiator circuit sits behind the valve; the slab drinks raw tank water.":
        "Bare radiatorkretsen sitter bak ventilen; platen får ublandet tankvann.",
    "A second shunt on the slab circuit. Recorded as a known layout; not selectable until physics exists for it.":
        "En ekstra shunt på platekretsen. Registrert som et kjent oppsett; kan ikke velges før fysikken for det finnes.",
    "no throttling mixing valve configured": "ingen strupende shuntventil konfigurert",
    "a throttling mixing valve": "en strupende shuntventil",
    "a throttling valve, two zones and a wood-tank top probe":
        "en strupende ventil, to soner og en føler i toppen av vedkjeltanken",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)":
        "en strupende ventil, to soner og ingen vedkjeltankføler (det finnes ingen modell for to tanker med direktematet plate)",
    "not selectable: no model variant exists yet":
        "kan ikke velges: ingen modellvariant finnes ennå",
    "Sensor-gap cost (empty slots, estimated extra / month)":
        "Kostnad for sensorhull (tomme plasser, anslått ekstrakostnad / måned)",
    "System water": "Systemvann",
    "System water temperature": "Temperatur systemvann",
    "Valve on the upper floor, lower floor fed direct":
        "Ventil i øvre etasje, nedre etasje mates direkte",
    "Separate lower floor shunt": "Separat shunt for nedre etasje",
    "Only the upper floor circuit sits behind the valve; the lower floor circuit drinks raw tank water.":
        "Bare kretsen i øvre etasje sitter bak ventilen; kretsen i nedre etasje får ublandet tankvann.",
    "A second shunt on the lower floor circuit. Recorded as a known layout; not selectable until physics exists for it.":
        "En ekstra shunt på kretsen i nedre etasje. Registrert som et kjent oppsett; kan ikke velges før fysikken for det finnes.",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed lower floor)":
        "en strupende ventil, to soner og ingen vedkjeltankføler (det finnes ingen modell for to tanker med direktematet nedre etasje)",
}

#: Danish, keyed and falling back the same way (R11-OWNER-LANGUAGES).
_DA: dict[str, str] = {
    "Valve set-point control": "Ventilens sætpunktsstyring",
    "Heat pump loop flow": "Varmepumpekredsens gennemstrømning",
    "Heat pump supply": "Varmepumpens fremløb",
    "Heat pump return": "Varmepumpens retur",
    "Heat output": "Afgivet varmeeffekt",
    "Duty under way": "Igangværende drift",
    "House circuit flow": "Huskredsens gennemstrømning",
    "House circuit supply": "Huskredsens fremløb",
    "House circuit return": "Huskredsens retur",
    "Space-heating circulation pump": "Cirkulationspumpe til rumopvarmning",
    "Hot water circulation pump": "Cirkulationspumpe til varmt vand",
    "Outdoor temperature": "Udetemperatur",
    "Solar radiation": "Solindstråling",
    "PV production": "Solcelleproduktion",
    "Indoor temperature": "Indetemperatur",
    "Lower floor temperature": "Temperatur nedre etage",
    "Floor loop return": "Returløb gulvvarmekreds",
    "Radiator loop return": "Returløb radiatorkreds",
    "Heat pump switch": "Varmepumpens afbryder",
    "Power meter": "Effektmåler",
    "Energy meter": "Energimåler",
    "Whole-house power": "Husets samlede effekt",
    "Operating mode": "Driftstilstand",
    "Defrosting": "Afrimning",
    "Online status": "Forbindelsesstatus",
    "Fault alarm": "Fejlalarm",
    "Buffer tank temperature": "Buffertankens temperatur",
    "Valve target": "Ventilens setpunkt",
    "Hot water temperature": "Varmtvandstemperatur",
    "Room heat source A surface temperature": "Rumvarmekilde A overfladetemperatur",
    "Room heat source A power": "Rumvarmekilde A effekt",
    "Room heat source A firing or on/off": "Rumvarmekilde A fyring eller tænd/sluk",
    "Room heat source B surface temperature": "Rumvarmekilde B overfladetemperatur",
    "Room heat source B power": "Rumvarmekilde B effekt",
    "Room heat source B firing or on/off": "Rumvarmekilde B fyring eller tænd/sluk",
    "Stove or flue sensor": "Ovn- eller røggasføler",
    "Wood tank top": "Brændekedeltankens top",
    "Wood tank bottom": "Brændekedeltankens bund",
    "Valve outlet temperature": "Ventilens udgangstemperatur",
    "House: two zones": "Hus: to zoner",
    "House: one zone": "Hus: én zone",
    "Heat pump": "Varmepumpe",
    "Heat pump tank": "Varmepumpetank",
    "Buffer tank": "Buffertank",
    "Mixing valve": "Blandeventil",
    "Hot water tank": "Varmtvandsbeholder",
    "Wood furnace tank": "Brændekedeltank",
    "Outside": "Ude",
    "not configured": "ikke konfigureret",
    "used as a store up to": "bruges som lager op til",
    "too small to store": "for lille til at lagre",
    "none (delivery is not throttled)": "ingen (leveringen drosles ikke)",
    "(refilled through a coil in the wood tank)": "(genopfyldes via en spiral i brændekedeltanken)",
    "modelled as its own store": "modelleres som et eget lager",
    "(modelled as heat into the heat-pump tank)": "(modelleres som varme ind i varmepumpetanken)",
    "No mixing valve": "Ingen blandeventil",
    "One tank behind a valve": "Én tank bag en ventil",
    "Two tanks, one 4-way valve": "To tanke, én 4-vejsventil",
    "Valve on the radiators, slab fed direct": "Ventil på radiatorerne, pladen fødes direkte",
    "Separate slab shunt": "Separat pladeshunt",
    "Everything the pump makes reaches the emitters; the tank is a pass-through with a standing loss.":
        "Alt, hvad pumpen producerer, når varmeafgiverne; tanken er en gennemstrømning med stilstandstab.",
    "The valve regulates one shared flow to every circuit; wood heat, if any, is folded into the heat-pump tank.":
        "Ventilen regulerer én fælles strøm til alle kredse; eventuel brændevarme regnes med i varmepumpetanken.",
    "A wood tank beside the heat-pump tank; the valve draws wood-first while usable and feeds both floors in parallel.":
        "En brændekedeltank ved siden af varmepumpetanken; ventilen tager først fra brændekedlen, så længe den kan bruges, og fodrer begge etager parallelt.",
    "Only the radiator circuit sits behind the valve; the slab drinks raw tank water.":
        "Kun radiatorkredsen sidder bag ventilen; pladen får ublandet tankvand.",
    "A second shunt on the slab circuit. Recorded as a known layout; not selectable until physics exists for it.":
        "En ekstra shunt på pladekredsen. Registreret som et kendt layout; kan ikke vælges, før fysikken til det findes.",
    "no throttling mixing valve configured": "ingen drosslende blandeventil konfigureret",
    "a throttling mixing valve": "en drosslende blandeventil",
    "a throttling valve, two zones and a wood-tank top probe":
        "en drosslende ventil, to zoner og en føler i toppen af brændekedeltanken",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)":
        "en drosslende ventil, to zoner og ingen føler i brændekedeltanken (der findes ingen model for to tanke med direkte fodret plade)",
    "not selectable: no model variant exists yet":
        "kan ikke vælges: ingen modelvariant findes endnu",
    "Sensor-gap cost (empty slots, estimated extra / month)":
        "Omkostning ved sensorhuller (tomme pladser, anslået ekstraomkostning / måned)",
    "System water": "Systemvand",
    "System water temperature": "Systemvandets temperatur",
    "Valve on the upper floor, lower floor fed direct":
        "Ventil på øverste etage, nederste etage fødes direkte",
    "Separate lower floor shunt": "Separat shunt til nederste etage",
    "Only the upper floor circuit sits behind the valve; the lower floor circuit drinks raw tank water.":
        "Kun kredsen på øverste etage sidder bag ventilen; kredsen på nederste etage får ublandet tankvand.",
    "A second shunt on the lower floor circuit. Recorded as a known layout; not selectable until physics exists for it.":
        "En ekstra shunt på kredsen på nederste etage. Registreret som et kendt layout; kan ikke vælges, før fysikken til det findes.",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed lower floor)":
        "en drosslende ventil, to zoner og ingen føler i brændekedeltanken (der findes ingen model for to tanke med direkte fodret nederste etage)",
}

#: The translated tables by language prefix; English is the key and needs none.
_TRANSLATIONS: dict[str, dict[str, str]] = {
    "sv": _SV, "de": _DE, "fi": _FI, "nb": _NB, "da": _DA,
}

_HYBRID_TR: dict[str, dict[str, str]] = {
    "sv": {
        "Second heat source": "Extra värmekälla",
        "(configured, not modelled)": "(inställd, modelleras inte)",
        "unlimited": "obegränsad",
        "top-up to curve": "toppar upp till kurvan",
        "owns hot water": "gör varmvattnet",
        "capacity": "effekt",
        "cost": "kostnad",
        "season switch": "säsongsbrytare",
        "always available": "alltid tillgänglig",
    },
    "de": {
        "Second heat source": "Zweite Wärmequelle",
        "(configured, not modelled)": "(konfiguriert, nicht modelliert)",
        "unlimited": "unbegrenzt",
        "top-up to curve": "hebt bis zur Kurve an",
        "owns hot water": "bereitet das Warmwasser",
        "capacity": "Leistung",
        "cost": "Kosten",
        "season switch": "Saisonschalter",
        "always available": "immer verfügbar",
    },
    "fi": {
        "Second heat source": "Toinen lämmönlähde",
        "(configured, not modelled)": "(määritetty, ei mallinneta)",
        "unlimited": "rajoittamaton",
        "top-up to curve": "nostaa lämpökäyrään",
        "owns hot water": "lämmittää käyttöveden",
        "capacity": "teho",
        "cost": "hinta",
        "season switch": "kausikytkin",
        "always available": "aina käytettävissä",
    },
    "nb": {
        "Second heat source": "Ekstra varmekilde",
        "(configured, not modelled)": "(konfigurert, ikke modellert)",
        "unlimited": "ubegrenset",
        "top-up to curve": "løfter til kurven",
        "owns hot water": "lager varmtvannet",
        "capacity": "effekt",
        "cost": "kostnad",
        "season switch": "sesongbryter",
        "always available": "alltid tilgjengelig",
    },
    "da": {
        "Second heat source": "Ekstra varmekilde",
        "(configured, not modelled)": "(konfigureret, ikke modelleret)",
        "unlimited": "ubegrænset",
        "top-up to curve": "løfter til kurven",
        "owns hot water": "laver varmt vand",
        "capacity": "ydelse",
        "cost": "pris",
        "season switch": "sæsonkontakt",
        "always available": "altid tilgængelig",
    },
}
for _hy_lg, _hy_map in _HYBRID_TR.items():
    _TRANSLATIONS[_hy_lg].update(_hy_map)


def _tr(text: str, language: str) -> str:
    """``text`` in ``language`` (a ``_TRANSLATIONS`` prefix; anything else is English)."""
    code = (language or "en").lower().replace("_", "-").split("-")[0]
    return _TRANSLATIONS.get(code, {}).get(text, text)


def _slot_extras(key: str, config: dict[str, Any]) -> dict[str, Any]:
    """Fields the card needs on one slot that the table row does not carry.

    The indoor °C a dumb mixing valve holds lives on the config, not on an
    entity. Publishing it here is what lets the picker edit the number
    without inventing a fake sensor.
    """
    if key != CONF_MIXING_VALVE_TARGET_ENTITY:
        return {}
    return {
        "manual_setpoint": finite_float(config.get(CONF_MIXING_VALVE_TARGET)) or 0.0
    }


def _place_home(place: str, *, two_tank: bool) -> str:
    """Where a slot named for ``place`` actually lives on this topology.

    The "wood valve" stopped being a drawn place in v4.0.0 (#40 feedback,
    item 3): in the two-tank layout the 4-way valve is the one physical
    device the outlet probe sits on, and in the single-tank abstraction the
    probe belongs with the wood tank whose blended output it measures — a
    separate box modelled nothing and could not be removed.
    """
    if place == "wood_valve":
        return "mixing_valve" if two_tank else "wood_tank"
    return place


#: Every place a sensor slot can be homed at, under either re-homing. A box
#: on the setup page is a titled list of those slots, so this is also every
#: place the diagram can draw a box for — and therefore every place a saved
#: box position may be filed under. ``apply_topology`` validates its
#: ``positions`` argument against it.
#:
#: Derived from ``_SLOTS`` rather than listed beside it, because the listed
#: version WAS the defect (#546): ``positions`` used to be validated against
#: ``PLACE_LABELS``, a hand-kept map of English names for the endpoints of
#: drawn edges, which has no ``outdoor`` in it. The card sends the positions
#: the user moved, unfiltered, so dragging the Outside box made the setup
#: page unsaveable — and the layout change rides the same call, so nothing on
#: the page could be saved at all. That map went with the fix: the schema was
#: its only reader, and the card's rejection line labels places from its own
#: translation keys. A drawn box missing from this set now needs a box that
#: holds no slots, which ``tests/features.py`` refuses.
POSITION_PLACES: frozenset[str] = frozenset(
    _place_home(place, two_tank=two_tank)
    for _key, place, _label, _domains, _class in _SLOTS
    for two_tank in (False, True)
)

# ---------------------------------------------------------------------------
# The layout catalog (v3.16.0, issue #40)
# ---------------------------------------------------------------------------
#
# The root-cause fix for "the diagram lies about the physics": one catalog
# of named hydronic layouts that the editor validates against, the drawing
# derives its edges FROM, and the model dispatches on
# (`ThermalParameters.topology_layout`). Free-form graphs are never stored:
# the editor snaps a drawn edge set to a catalog key or rejects it with an
# explanation naming the nearest supported layout.


@dataclass(frozen=True)
class Layout:
    """One supported (or known-but-unmodelled) hydronic arrangement."""

    key: str
    label: str
    description: str
    #: What the configuration must have for this key to be storable — the
    #: prose half of `const.topology_layout_valid`, shown when a selection
    #: is rejected.
    requirement: str
    #: False = drawable in explanations, selectable never, because no model
    #: variant exists — promising physics nobody wrote is the exact failure
    #: this catalog ends.
    selectable: bool = True


LAYOUTS: dict[str, Layout] = {
    layout.key: layout
    for layout in (
        Layout(
            TOPOLOGY_NO_VALVE,
            "No mixing valve",
            "Everything the pump makes reaches the emitters; the tank is a "
            "pass-through with a standing loss.",
            "no throttling mixing valve configured",
        ),
        Layout(
            TOPOLOGY_SINGLE_TANK_VALVE,
            "One tank behind a valve",
            "The valve regulates one shared flow to every circuit; wood "
            "heat, if any, is folded into the heat-pump tank.",
            "a throttling mixing valve",
        ),
        Layout(
            TOPOLOGY_TWO_TANK_4WAY,
            "Two tanks, one 4-way valve",
            "A wood tank beside the heat-pump tank; the valve draws "
            "wood-first while usable and feeds both floors in parallel.",
            "a throttling valve, two zones and a wood-tank top probe",
        ),
        Layout(
            TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
            "Valve on the radiators, slab fed direct",
            "Only the radiator circuit sits behind the valve; the slab "
            "drinks raw tank water.",
            "a throttling valve, two zones, and no wood-tank probe (no "
            "model exists for two tanks with a direct-fed slab)",
        ),
        Layout(
            TOPOLOGY_SLAB_SHUNT,
            "Separate slab shunt",
            "A second shunt on the slab circuit. Recorded as a known "
            "layout; not selectable until physics exists for it.",
            "not selectable: no model variant exists yet",
            selectable=False,
        ),
    )
}

#: The two layouts whose catalog text names each floor by an emitter: the
#: valve's floor by radiators, the direct-fed or shunted floor by its slab.
#: Where the install's own emitter answer for that floor says otherwise
#: (R11-SEAM-product-text), the text names the floor by its position, as the
#: card's zone boxes do; an answer not given keeps the emitter names.
_LAYOUT_TEXT_POSITIONAL: dict[str, tuple[str, str, str]] = {
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: (
        "Valve on the upper floor, lower floor fed direct",
        "Only the upper floor circuit sits behind the valve; the lower "
        "floor circuit drinks raw tank water.",
        "a throttling valve, two zones, and no wood-tank probe (no "
        "model exists for two tanks with a direct-fed lower floor)",
    ),
    TOPOLOGY_SLAB_SHUNT: (
        "Separate lower floor shunt",
        "A second shunt on the lower floor circuit. Recorded as a known "
        "layout; not selectable until physics exists for it.",
        "not selectable: no model variant exists yet",
    ),
}


def _layouts_for(config: Mapping[str, Any]) -> list[Layout]:
    """The catalog's layouts, each worded for this install.

    The emitter names in a layout's text hold only while the answers agree
    with them: the upper floor on radiators and the lower floor a slab. Any
    answer that contradicts one gives those layouts their positional text.
    """
    answers = _zone_emitters(config, two_zone=True)
    contradicted = answers["upper_zone"] not in (None, EMITTER_RADIATORS) or (
        answers["lower_zone"] not in (None, EMITTER_FLOOR))
    return [
        _positional(layout) if contradicted and layout.key in _LAYOUT_TEXT_POSITIONAL else layout
        for layout in LAYOUTS.values()
    ]


def _positional(layout: Layout) -> Layout:
    """``layout`` with its text naming each floor by position."""
    label, description, requirement = _LAYOUT_TEXT_POSITIONAL[layout.key]
    return dataclass_replace(layout, label=label, description=description, requirement=requirement)


def _slot_labels(p: ThermalParameters, zone_emitters: Mapping[str, str | None]) -> dict[str, str]:
    """Every slot's title on this install, by what its probe measures.

    The one table each published row naming a slot reads: the setup
    diagram's slots and the sensor advisor's candidates. The floor-loop
    return probe is drawn in the lower-zone box and sits on that zone's
    emitter loop, so a radiator answer names it as such. A buffer the model
    does not run as a store is the system's water, and its probe is titled
    by that role, as the card titles the box (R11 D12 G6).
    """
    labels = {key: label for key, _place, label, _domains, _class in _SLOTS}
    if zone_emitters["lower_zone"] == "radiators":
        labels[CONF_FLOOR_RETURN_TEMP_ENTITY] = "Radiator loop return"
    if not p.buffer_is_store:
        labels[CONF_BUFFER_TANK_TEMP_ENTITY] = "System water temperature"
    return labels


def layout_edges(
    key: str,
    *,
    two_zone: bool,
    wood: bool,
    dhw_coil: bool = False,
    dhw: bool = False,
    combi: bool = False,
) -> list[tuple[str, str]]:
    """The drawn edge set of a layout under this configuration's flags.

    Place-name pairs, source to sink. The flags matter because the same
    layout draws differently on different houses — a one-zone house has no
    lower-floor edge, a house without a furnace has no wood chain — and
    both the drawing and the editor's matching must agree on the composed
    set, so it is composed here, once.
    """
    edges: list[tuple[str, str]] = [("heat_pump", "buffer_tank")]
    # The single-tank wood chain: the furnace tank's heat folded into the HP
    # tank. Drawn tank-to-tank since v4.0.0 — the wood-side blending valve
    # used to be a box of its own, which modelled nothing, could not be
    # removed, and drew a device nobody owns (#40 feedback, item 3). Only
    # two_tank_4way replaces this chain.
    wood_chain = [("wood_tank", "buffer_tank")]
    if key == TOPOLOGY_NO_VALVE:
        edges.append(("buffer_tank", "upper_zone"))
        if two_zone:
            edges.append(("buffer_tank", "lower_zone"))
        if wood:
            edges.extend(wood_chain)
    elif key == TOPOLOGY_SINGLE_TANK_VALVE:
        edges.extend(
            [("buffer_tank", "mixing_valve"), ("mixing_valve", "upper_zone")]
        )
        if two_zone:
            edges.append(("mixing_valve", "lower_zone"))
        if wood:
            edges.extend(wood_chain)
    elif key == TOPOLOGY_TWO_TANK_4WAY:
        edges.extend(
            [
                ("buffer_tank", "mixing_valve"),
                ("wood_tank", "mixing_valve"),
                ("mixing_valve", "upper_zone"),
                ("mixing_valve", "lower_zone"),
            ]
        )
        if dhw_coil:
            edges.append(("wood_tank", "dhw_tank"))
    elif key == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB:
        edges.extend(
            [
                ("buffer_tank", "mixing_valve"),
                ("mixing_valve", "upper_zone"),
                ("buffer_tank", "lower_zone"),
            ]
        )
        if wood:
            edges.extend(wood_chain)
    elif key == TOPOLOGY_SLAB_SHUNT:
        edges.extend(
            [
                ("buffer_tank", "mixing_valve"),
                ("mixing_valve", "upper_zone"),
                ("buffer_tank", "slab_shunt"),
                ("slab_shunt", "lower_zone"),
            ]
        )
    else:
        raise KeyError(f"unknown layout {key!r}")
    # Electric hot water rides every layout: the heat pump heats the DHW tank
    # whenever hot water is modelled at all. The diagram used to omit this
    # pipe entirely, leaving the tank floating unconnected (#40 feedback,
    # item 2) — with a coil, the only pipe shown was the wood one, which
    # implied the tank had no electric heat source at all.
    # A combi store (#3225) makes hot water from the buffer's own water, so the
    # hot water edge leaves the buffer, not the pump.
    if dhw:
        edges.append(("buffer_tank" if combi else "heat_pump", "dhw_tank"))
    return edges


def _slot_driven(key: str, valve_mode: str, room_keys: frozenset[str]) -> bool:
    """Whether a present place's slot has a consumer on this install.

    The valve's write target is driven only in smart-write mode
    (``coordinator._command_valve_target``); in any other throttling mode the
    slot would offer a control nothing writes. A room-source role is read only
    where ``room_keys`` (``room_source.read_entity_keys``) holds it. Every
    other slot is driven.
    """
    if key in _ROOM_KEYS:
        return key in room_keys
    return (
        key != CONF_MIXING_VALVE_WRITE_ENTITY
        or valve_mode == mixing_valve.MODE_SMART_WRITE
    )


def _zone_emitters(
    config: Mapping[str, Any], *, two_zone: bool
) -> dict[str, str | None]:
    """Each drawn zone's emitter answer, by place (R11 D12 P2-G4).

    The model puts the emitter loop on the lower answer whether or not there
    are two zones (``presets.derive``), so the single-zone house, drawn at
    ``upper_zone``, is the lower answer. An answer not given, or not one of
    ``EMITTERS``, is None, and the card draws the box's positional type.
    """

    def answer(key: str) -> str | None:
        value = config.get(key)
        return value if value in EMITTERS else None

    if two_zone:
        return {
            "upper_zone": answer(CONF_UPPER_EMITTER),
            "lower_zone": answer(CONF_LOWER_EMITTER),
        }
    return {"upper_zone": answer(CONF_LOWER_EMITTER), "lower_zone": None}


def describe_setup(
    config: dict[str, Any], language: str = "en"
) -> dict[str, Any]:
    """The configured system as one structured description.

    ``language`` is the install's (D4-s2-81): the slot labels take it.

    Pure over the config dict. The ``slots`` list includes empty slots for
    every place the configured topology has, each entry
    ``{key, label, place, entity}`` with ``entity`` ``None`` when nothing is
    assigned.
    """
    p = ThermalParameters.from_config(config)
    valve = mixing_valve.is_throttling(p.mixing_valve_mode)
    zone_emitters = _zone_emitters(config, two_zone=p.two_zone_enabled)
    labels = _slot_labels(p, zone_emitters)
    # Whether the wood tank is simulated as its own store, or folded into the
    # heat-pump tank. Both read from the model, never re-derived here, so a
    # picture cannot claim physics the model does not run (issue #40) — the
    # furnace verdict is the canonical predicate's (R9 D14-s2-01).
    two_tank = p.two_tank_modelled
    wood = wood_furnace_on(config)
    room_keys = room_source.read_entity_keys(config)
    present = {
        "outdoor": True,
        "upper_zone": True,
        "heat_pump": True,
        "buffer_tank": not config.get("scenario_entity"),
        "lower_zone": p.two_zone_enabled,
        "floor_loop": p.two_zone_enabled,
        "dhw_tank": p.dhw_enabled,
        "mixing_valve": valve,
        "wood_tank": wood,
    }
    slots = [
        {
            "key": key,
            "label": _tr(labels.get(key, label), language),
            "place": _place_home(place, two_tank=two_tank),
            "entity": config.get(key) or None,
            # Carried so the card's picker offers only what the service will
            # accept for this slot -- one list, not two that can disagree.
            "domains": list(domains),
            # ...and what the slot is actually asking for within those
            # domains, which the picker ranks by. None where the slot has no
            # narrower answer than its domains already give.
            "device_class": device_class,
            **_slot_extras(key, config),
        }
        for key, place, label, domains, device_class in _SLOTS
        if present.get(_place_home(place, two_tank=two_tank), True)
        and _slot_driven(key, p.mixing_valve_mode, room_keys)
    ]
    # The active layout's drawn edges, composed from the catalog — the card
    # draws these rather than hardcoding pipes, so drawing and physics can
    # no longer diverge (v3.16.0). The editor matches edited edge sets
    # against `catalog`, whose entries carry each layout's edges under THIS
    # configuration's flags, plus whether the configuration could store it.
    active_edges = layout_edges(
        p.topology_layout,
        two_zone=p.two_zone_enabled,
        wood=wood,
        dhw_coil=p.dhw_coil_active,
        dhw=p.dhw_enabled,
        combi=p.combi_tank_active,
    )
    catalog = [
        {
            "key": layout.key,
            "label": _tr(layout.label, language),
            "description": _tr(layout.description, language),
            # The prose half of the validity predicate. The card renders it
            # when a drawing matches a layout the configuration cannot store;
            # omitting it was the "needs: undefined" bug (#40 feedback,
            # item 5) — the one message meant to say exactly what is missing
            # said nothing at all.
            "requirement": _tr(layout.requirement, language),
            "selectable": layout.selectable,
            "valid": layout.selectable
            and topology_layout_valid(
                layout.key,
                two_zone=p.two_zone_enabled,
                throttling=valve,
                wood_probe=p.wood_tank_configured,
            ),
            "edges": [list(e) for e in layout_edges(
                layout.key,
                two_zone=p.two_zone_enabled,
                wood=wood,
                dhw_coil=p.dhw_coil_active,
                dhw=p.dhw_enabled,
                combi=p.combi_tank_active,
            )],
        }
        for layout in _layouts_for(config)
    ]
    positions = config.get(CONF_TOPOLOGY_POSITIONS) or {}
    setup: dict[str, Any] = {
        "language": language,
        "two_zone": p.two_zone_enabled,
        "dhw": p.dhw_enabled,
        # Where hot water is made (#3225): "combi" is the buffer store through
        # its exchanger, "tank" the separate hot water tank.
        "dhw_source": "combi" if p.combi_tank_active else "tank",
        "valve_mode": p.mixing_valve_mode,
        # Additive (issue #40): the layout key the model resolved to, and
        # whether it runs the two-tank physics. Both renderers key off these
        # rather than re-deriving "is there a wood tank" for themselves.
        "layout": p.topology_layout,
        "two_tank_modelled": two_tank,
        # Additive (v3.16.0): the drawing and the editor's material.
        "edges": [list(e) for e in active_edges],
        "catalog": catalog,
        "positions": dict(positions) if isinstance(positions, dict) else {},
        # Additive (v3.15.1): the DHW tank refills through a coil in the wood
        # tank. Read from the model's own gate rather than re-derived, so the
        # coil is drawn only when it can actually preheat anything — the
        # option alone, without hot water and a modelled wood tank, changes
        # no physics and must therefore draw no modelled connection.
        "dhw_wood_coil": p.dhw_coil_active,
        # Additive (R10-CARD-VOICE): the option itself, so the card can say
        # "configured, not modelled" where the option is on and the model
        # cannot run it, instead of being silent about it. False without a
        # wood furnace (``ThermalParameters.from_config`` clears it there).
        "dhw_wood_coil_configured": p.dhw_wood_coil_enabled,
        "buffer": {
            "volume_l": p.buffer_tank_volume,
            "is_store": p.buffer_is_store,
            "max_temp": p.buffer_max_temp,
        },
        "wood": {
            "present": wood,
            "volume_l": finite_float(config.get(CONF_WOOD_TANK_VOLUME))
            or DEFAULT_WOOD_TANK_VOLUME,
        },
        "slots": slots,
        "sensor_gaps": rank_sensor_gaps(config, language=language),
        # Additive (R11-OWNER-SETUP-PROCESS-VIEW): the plant as parts, ports
        # and pipes, each pipe implementing one of ``edges``.
        "plant": describe_plant(config, p, active_edges, zone_emitters),
    }
    # Published only where the install answered at least one emitter
    # question, so an install that never did describes itself exactly as
    # before; the card reads an absent field as the positional picture.
    if any(zone_emitters.values()):
        setup["zone_emitters"] = zone_emitters
    if hybrid_source.configured(config):
        setup["hybrid_source"] = hybrid_source.setup_summary(config, _tr("Second heat source", language))
    return setup


def _slot_lines(setup: dict[str, Any], place: str) -> list[str]:
    lang = setup.get("language", "en")
    lines = []
    for slot in setup["slots"]:
        if slot["place"] != place:
            continue
        mark = "*" if slot["entity"] else "-"
        if not slot["entity"] and slot.get("manual_setpoint") is not None:
            value = f"{slot['manual_setpoint']:g} °C"
        else:
            value = slot["entity"] or _tr("not configured", lang)
        lines.append(f"  {mark} {slot['label']}: {value}")
    return lines


def _sensor_gap_lines(setup: dict[str, Any]) -> list[str] | None:
    gaps = setup.get("sensor_gaps") or []
    ranked = [g for g in gaps if float(g.get("sek_per_month") or 0) > 0]
    if not ranked:
        return None
    # Currency-neutral on purpose (round-5 D8-03, #1228): the figures below
    # are priced in the instance's own currency (``coordinator.currency``,
    # SEK where nothing is configured), so the panel names none of its own.
    lines = [_tr("Sensor-gap cost (empty slots, estimated extra / month)",
                 setup.get("language", "en"))]
    for gap in ranked[:5]:
        lines.append(f"  - {gap['label']}: {gap['sek_per_month']:.0f}")
    return lines


def _hybrid_summary(hy: dict[str, Any], t: Any) -> list[str]:
    cap_kw, hold_c = hy.get("capacity_kw") or 0.0, hy.get("hold_temp_c") or 0.0
    cap_txt = f"{cap_kw:g} kW" if cap_kw > 0 else t("unlimited")
    hold_txt = f"{hold_c:.0f} °C" if hold_c > 0 else t("top-up to curve")
    lines = [
        t("Second heat source") + (f" {t('(configured, not modelled)')}" if hy.get("refusal") else ""),
        f"  * {t('capacity')}: {cap_txt}, {hold_txt}",
    ]
    if hy.get("cost_entity") or hy.get("cost") is not None:
        lines.append(f"  * {t('cost')}: {hy['cost_entity'] or hy['cost']}")
    lines.append(f"  * {t('season switch')}: {hy.get('availability_entity') or t('always available')}")
    if hy.get("owns_dhw"):
        lines.append(f"  * {t('owns hot water')}")
    return lines


def render_text_summary(setup: dict[str, Any]) -> str:
    """The read-only overview for the config flow, as monospaced markdown.

    Item 32's recommended staging: a picture of what is configured so far,
    with the empty slots visible. Home Assistant renders flow descriptions
    as markdown, and a fenced block is the one drawing surface that needs no
    endpoint, no authentication story and no frontend support beyond what
    every install already has.
    """
    valve = mixing_valve.is_throttling(setup["valve_mode"])
    # Absent on descriptions captured before issue #40, and false is the
    # right answer for those: the single-tank abstraction is what they ran.
    two_tank = bool(setup.get("two_tank_modelled"))
    parts: list[str] = []

    def t(text: str) -> str:
        return _tr(text, setup.get("language", "en"))

    house = [t("House: two zones" if setup["two_zone"] else "House: one zone")]
    house += _slot_lines(setup, "upper_zone")
    if setup["two_zone"]:
        house += _slot_lines(setup, "lower_zone")
        house += _slot_lines(setup, "floor_loop")
    parts.append("\n".join(house))

    hp = [t("Heat pump")]
    hp += _slot_lines(setup, "heat_pump")
    parts.append("\n".join(hp))

    buf = setup["buffer"]
    tank = [
        # With a second modelled store the bare word "buffer" stops
        # identifying which tank is meant, so name it by what fills it. A
        # buffer the model does not run as a store is the system's water, as
        # the card titles it (R11 D12 G6).
        t(("Heat pump tank" if two_tank else "Buffer tank") if buf["is_store"]
          else "System water")
        + f": {buf['volume_l']:.0f} L"
        + (
            f", {t('used as a store up to')} {buf['max_temp']:.0f} °C"
            if buf["is_store"]
            else (f", {t('too small to store')}" if valve else "")
        )
    ]
    if valve:
        tank.append(f"  * {t('Mixing valve')}: {setup['valve_mode']}")
        tank += _slot_lines(setup, "mixing_valve")
    else:
        tank.append(f"  - {t('Mixing valve')}: {t('none (delivery is not throttled)')}")
    tank += _slot_lines(setup, "buffer_tank")
    parts.append("\n".join(tank))

    if setup["dhw"]:
        dhw = [t("Hot water tank")]
        # Absent on descriptions captured before v3.15.1, and absent is the
        # right rendering for those: no coil, so nothing to say. Placed like
        # the wood tank's caption, immediately under the heading it qualifies.
        if setup.get("dhw_wood_coil"):
            dhw.append("  " + t("(refilled through a coil in the wood tank)"))
        dhw += _slot_lines(setup, "dhw_tank")
        parts.append("\n".join(dhw))

    if setup["wood"]["present"]:
        # Two tanks or one: the caption is the honest difference. Without the
        # two-tank model the separate tank is drawn but its heat is folded
        # into the heat-pump tank, and the summary must admit that; with it,
        # the tank is a store in its own right and the caption would lie.
        wood = [
            f"{t('Wood furnace tank')}: {setup['wood']['volume_l']:.0f} L"
            + (f", {t('modelled as its own store')}" if two_tank else "")
        ]
        if not two_tank:
            wood.append("  " + t("(modelled as heat into the heat-pump tank)"))
        # The valve-outlet probe's slot lives on the wood tank here (or on
        # the 4-way valve in the two-tank layout, rendered above) — there is
        # no separate wood-valve section since v4.0.0.
        wood += _slot_lines(setup, "wood_tank")
        parts.append("\n".join(wood))

    if hy := setup.get("hybrid_source"):
        parts.append("\n".join(_hybrid_summary(hy, t)))

    outside = [t("Outside")]
    outside += _slot_lines(setup, "outdoor")
    parts.append("\n".join(outside))

    gap_lines = _sensor_gap_lines(setup)
    if gap_lines:
        parts.append("\n".join(gap_lines))

    body = "\n\n".join(parts)
    return f"```\n{body}\n```"


def _window_peak(
    series: Sequence[float], window_minutes: int, dt_hours: float
) -> float:
    if not series:
        return 0.0
    windows = metering_windows(
        np.asarray(list(series), dtype=float), int(window_minutes), float(dt_hours)
    )
    if windows.size == 0:
        return 0.0
    return float(windows.max())


def peak_miss_sek(
    house_kw: Sequence[float],
    hp_kw: Sequence[float],
    price_per_kw: float,
    window_minutes: int,
    dt_hours: float = 0.25,
    count: int = 3,
) -> float:
    """Monthly cost the peak term misses when the house meter is absent."""
    true_peak = _window_peak(house_kw, window_minutes, dt_hours)
    blind_peak = _window_peak(hp_kw, window_minutes, dt_hours)
    return max(0.0, (true_peak - blind_peak) * float(price_per_kw) / max(int(count), 1))


def outdoor_cop_miss_sek(
    load_kw: float,
    hours: float,
    price: float,
    cop_true: float,
    cop_guess: float,
) -> float:
    """Cost from a COP miss when the outdoor probe is absent."""
    if cop_true <= 0.0 or cop_guess <= 0.0:
        return 0.0
    extra_kwh = float(load_kw) * float(hours) * (1.0 / cop_guess - 1.0 / cop_true)
    return max(0.0, extra_kwh * float(price))


def dhw_coast_miss_sek(extra_kwh: float, price: float) -> float:
    """Cost from extra DHW reheat when the tank probe is absent."""
    return max(0.0, float(extra_kwh) * float(price))


def _combi_store_probed(config: Mapping[str, Any]) -> bool:
    """A combi store's buffer probe already reads the hot water's store (#3225).

    One node: the seed takes the buffer probe for both levels, so a DHW probe
    adds no information and its miss prices nothing.
    """
    return bool(config.get(CONF_BUFFER_TANK_TEMP_ENTITY)) and (
        ThermalParameters.from_config(config).combi_tank_active
    )


def rank_sensor_gaps(
    config: Mapping[str, Any],
    *,
    house_kw: Sequence[float] = (),
    hp_kw: Sequence[float] = (),
    peak_price: float = 45.0,
    peak_window: int = 60,
    peak_count: int = 3,
    outdoor_load_kw: float = 0.0,
    outdoor_hours: float = 0.0,
    outdoor_price: float = 0.0,
    cop_true: float = 3.2,
    cop_guess: float = 2.6,
    dhw_extra_kwh: float = 0.0,
    dhw_price: float = 0.0,
    language: str = "en",
) -> list[dict[str, Any]]:
    """Rank empty topology slots by estimated extra cost per month (#699).

    A configured slot ranks 0. Peak costs come from ``metering_windows``.
    """
    labels = {
        key: _tr(label, language)
        for key, _place, label, _domains, _class in _SLOTS
    }
    rows = (
        (
            CONF_HOUSE_POWER_ENTITY,
            0.0
            if config.get(CONF_HOUSE_POWER_ENTITY)
            else peak_miss_sek(
                house_kw, hp_kw, peak_price, peak_window, count=peak_count
            ),
        ),
        (
            CONF_OUTDOOR_TEMP_ENTITY,
            0.0
            if config.get(CONF_OUTDOOR_TEMP_ENTITY)
            else outdoor_cop_miss_sek(
                outdoor_load_kw,
                outdoor_hours,
                outdoor_price,
                cop_true,
                cop_guess,
            ),
        ),
        (
            CONF_DHW_TEMP_ENTITY,
            0.0
            if config.get(CONF_DHW_TEMP_ENTITY) or _combi_store_probed(config)
            else dhw_coast_miss_sek(dhw_extra_kwh, dhw_price),
        ),
    )
    ranked: list[dict[str, Any]] = [
        {
            "key": key,
            "label": labels.get(key, key),
            "sek_per_month": round(float(sek), 2),
            "empty": not bool(config.get(key)),
        }
        for key, sek in rows
    ]
    ranked.sort(key=lambda row: float(row["sek_per_month"]), reverse=True)
    return ranked


def looks_like_pulse_power(
    entity_id: str,
    *,
    name: str = "",
    unique_id: str = "",
    manufacturer: str = "",
    device_class: str | None = None,
    domain: str = "",
) -> bool:
    """Whether this looks like Tibber Pulse live power (#703)."""
    resolved_domain = domain or (entity_id.split(".", 1)[0] if "." in entity_id else "")
    if resolved_domain != "sensor":
        return False
    if str(device_class or "").lower() != "power":
        return False
    blob = " ".join(
        part.lower()
        for part in (entity_id, name, unique_id, manufacturer)
        if part
    )
    if "price" in blob:
        return False
    return "pulse" in blob or ("tibber" in blob and "power" in blob)


def suggest_house_power_entity(
    current: str | None,
    candidates: Sequence[Mapping[str, Any]],
) -> str | None:
    """Keep a set house-power entity; otherwise propose Pulse live power."""
    if current:
        return current
    for candidate in candidates:
        entity_id = str(candidate.get("entity_id") or "")
        if not entity_id:
            continue
        if looks_like_pulse_power(
            entity_id,
            name=str(candidate.get("name") or ""),
            unique_id=str(candidate.get("unique_id") or ""),
            manufacturer=str(candidate.get("manufacturer") or ""),
            device_class=candidate.get("device_class"),
            domain=str(candidate.get("domain") or ""),
        ):
            return entity_id
    return None


# ---------------------------------------------------------------------------
# The sensor advisor (#1269): the value of ADDING an unconfigured sensor
# ---------------------------------------------------------------------------

#: The optional temperature slots the setup wizard's optional page offers
#: (`_user_sensors_fields`): the candidate set the issue defines, minus
#: whatever the entry already configures.
_ADVISOR_CANDIDATES: tuple[str, ...] = (
    CONF_INDOOR_TEMP_ENTITY,
    CONF_OUTDOOR_TEMP_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_BUFFER_TANK_TEMP_ENTITY,
)

#: Why a candidate this proxy cannot price is still listed: the row the card
#: renders is honest about the proxy's scope instead of silently omitting a
#: sensor the user knows is real.
_ADVISOR_UNPRICED: dict[str, str] = {
    # The model still gets an outdoor temperature from the weather entity,
    # and an unconfigured slot does not freeze learning (``_learning_frozen``
    # ignores slots with no entity), so no clamped scalar is unreachable
    # without it -- its value is weather-versus-probe accuracy, which this
    # proxy has no structural measurement for.
    CONF_OUTDOOR_TEMP_ENTITY: "weather_backed",
    # Feeds ``update_slab_from_return_temp`` -- a state estimate, not a
    # learned parameter with a clamp band.
    CONF_FLOOR_RETURN_TEMP_ENTITY: "state_estimate",
    # The DHW learners fit the draw profile and coast hours, neither of
    # which is a ``ThermalParameters`` scalar with a published band.
    CONF_DHW_TEMP_ENTITY: "no_clamped_parameter",
}

#: One replay's shape. 48 steps at the learner's own 0.25 h interval is a
#: 12 h window -- two of the learner's maximum sample intervals, long enough
#: that every band below has visibly separated the trajectories. The power
#: is the install's own measured mean where history exists, and half the
#: configured maximum otherwise: the duty a plan actually holds over an
#: evening, not the nameplate.
_ADVISOR_REPLAY_STEPS: Final = 48
_ADVISOR_DUTY_FRACTION: Final = 0.5

#: The state variables the spread is measured over: every temperature the
#: model predicts about this install. The max over them is the candidate's
#: weight -- "how far apart the model's own predictions sit across the band
#: this sensor would pin down" -- one number in one unit, comparable across
#: lanes because every lane's parameter multiplies one of these terms.
_ADVISOR_SPREAD_FIELDS: tuple[str, ...] = (
    "room_temperature",
    "slab_temperature",
    "upper_floor_temperature",
    "lower_floor_temperature",
    "buffer_tank_temperature",
    "dhw_temperature",
)


def _advisor_replay(
    params: ThermalParameters, electrical_power: float
) -> ThermalState:
    """One canonical cold-window replay through the production model.

    Starts from ``ThermalState``'s own defaults -- the model's canonical
    house, not a invented one -- and applies a constant power for
    ``_ADVISOR_REPLAY_STEPS`` steps. Deterministic: the same config and the
    same power produce the same end state bit for bit.
    """
    model = ThermalModel(params)
    state = ThermalState()
    for _ in range(_ADVISOR_REPLAY_STEPS):
        state = model.simulate_step(
            state, electrical_power, state.outdoor_temperature
        )
    return state


def _advisor_edge_params(
    params: ThermalParameters, field: str, value: float
) -> ThermalParameters:
    """One band edge as its own ``ThermalParameters`` instance.

    Named per field rather than splatted from a dict: the lanes table names
    exactly these three scalars, and an explicit keyword per field is what
    keeps the pinned mypy census able to see the types at all. ``replace``
    re-runs ``__post_init__``'s clamp, so a band edge a future field floor
    disagrees with is corrected rather than smuggled past the boundary
    every learner already goes through.
    """
    if field == "house_heat_loss_scale":
        return dataclass_replace(params, house_heat_loss_scale=value)
    if field == "lower_floor_loss_ratio":
        return dataclass_replace(params, lower_floor_loss_ratio=value)
    return dataclass_replace(params, buffer_cooling_rate=value)


def _advisor_spread_c(
    params: ThermalParameters, field: str, low: float, high: float, power: float
) -> float:
    """The predicted-temperature spread between one band's two edges."""
    ends = [
        _advisor_replay(_advisor_edge_params(params, field, value), power)
        for value in (low, high)
    ]
    return max(
        abs(
            float(getattr(ends[0], name)) - float(getattr(ends[1], name))
        )
        for name in _ADVISOR_SPREAD_FIELDS
    )


def rank_sensor_advisor(
    config: Mapping[str, Any],
    hp_kw: Sequence[float] = (),
    language: str = "en",
) -> SensorAdvisor | None:
    """Rank unconfigured optional temperature sensors by model spread (#1269).

    The inverse of `rank_sensor_gaps`: that prices what the absence of a
    CONFIGURED sensor costs per month; this says how much the thermal
    model's own predictions would tighten if each UNCONFIGURED optional
    temperature sensor were added. The proxy is structural, and honest
    about being a prior rather than a measurement: for every candidate
    whose learner cannot run without the sensor, the learned scalar's
    clamp band is swept through ``ThermalModel.simulate_step`` and the
    spread between the band's edges -- in the temperatures the model
    predicts -- is the candidate's weight. An upper bound by construction:
    the configured prior may already be right, which is why the card
    labels every row an estimate.

    Returns ``None`` when nothing can be ranked (every optional temperature
    slot configured), so a fully wired install publishes no attribute at
    all -- the #1260 absence pattern.
    """
    candidates = [key for key in _ADVISOR_CANDIDATES if not config.get(key)]
    if not candidates:
        return None
    params = ThermalParameters.from_config(dict(config))
    samples = [float(v) for v in hp_kw if isinstance(v, (int, float))]
    power = (
        sum(samples) / len(samples)
        if samples
        else params.max_electrical_power * _ADVISOR_DUTY_FRACTION
    )
    # Each priced lane names the clamped scalar its learner fits and the
    # band it may move within; the gates are the learners' own preconditions
    # in the coordinator, cited per row.
    lanes: dict[str, tuple[str, float, float]] = {
        # ``_async_learn_house_heat_loss`` needs the OBSERVED indoor
        # temperature; without the entity no independent measurement
        # exists and the scale sits at its prior.
        CONF_INDOOR_TEMP_ENTITY: (
            "house_heat_loss_scale",
            HOUSE_HEAT_LOSS_SCALE_MIN,
            HOUSE_HEAT_LOSS_SCALE_MAX,
        ),
        # Hard gate: ``if not ctx._config.get(CONF_LOWER_FLOOR_TEMP_ENTITY):
        # return`` -- the ratio only ever moves with a real sensor.
        CONF_LOWER_FLOOR_TEMP_ENTITY: (
            "lower_floor_loss_ratio",
            LOWER_FLOOR_LOSS_RATIO_MIN,
            LOWER_FLOOR_LOSS_RATIO_MAX,
        ),
        # ``_async_learn_buffer_cooling`` runs only on a live buffer
        # reading; the band is the tank's own insulation bounds.
        CONF_BUFFER_TANK_TEMP_ENTITY: (
            "buffer_cooling_rate",
            *buffer_cooling_rate_bounds(params.buffer_tank_volume),
        ),
    }
    titles = _slot_labels(params, _zone_emitters(config, two_zone=params.two_zone_enabled))
    labels = {key: _tr(title, language) for key, title in titles.items()}
    rows: list[SensorAdvisorRow] = []
    for key in candidates:
        lane = lanes.get(key)
        if lane is None:
            rows.append(
                {
                    "key": key,
                    "label": labels.get(key, key),
                    "priced": False,
                    "reason": _ADVISOR_UNPRICED[key],
                }
            )
            continue
        field, low, high = lane
        rows.append(
            {
                "key": key,
                "label": labels.get(key, key),
                "priced": True,
                "parameters": [field],
                "spread_c": round(
                    _advisor_spread_c(params, field, low, high, power), 2
                ),
            }
        )
    rows.sort(
        key=lambda row: (
            not row["priced"],
            -float(row.get("spread_c") or 0.0),
            row["key"],
        )
    )
    return {
        # The history arm: the replay was driven by the install's own
        # measured delivery, not by configured defaults.
        "basis": "history" if samples else "config",
        "candidates": rows,
    }
