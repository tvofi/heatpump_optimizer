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

**A slot included by ``slot_driven`` that is empty is shown empty.** Empty
``ASSIGNED_ONLY`` rows are omitted until configured; other unconfigured sensors
are shown so the diagram reveals what is missing.

Kept free of Home Assistant imports so it can be unit-tested directly, like
`manual_plan`, `mixing_valve` and `external_heat`.
"""
from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from typing import Any

from . import hybrid_source, input_rank, mixing_valve, room_source
from .entry_config import EntryConfig
from .process_plant import describe_plant
from .emitters import read_zone_emitters, zone_entries
from .presets import EMITTER_FLOOR, EMITTER_RADIATORS, EMITTERS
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
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_LOWER_EMITTER,
    CONF_MIXING_VALVE_TARGET_ENTITY,
    CONF_UPPER_EMITTER,
    CONF_ZONE_EMITTERS,
    EMITTER_FAN_CONVECTORS,
)
from .setup_slots import SLOTS as _SLOTS, slot_driven
from .thermal_model import ThermalParameters
from .zone_groups import ZoneGroupSpec, zone_place


#: Swedish text for everything ``describe_setup`` and ``render_text_summary``
#: publish, keyed by the English string (D4-s2-81): the setup page and the
#: diagram showed English on a Swedish install because the producers took no
#: language. English is the key and the fallback, while ``_TRANSLATIONS``
#: maps sv, de, fi, nb and da. The card's own text is its own table.
_SV: dict[str, str] = {
    "Outdoor temperature": "Utetemperatur",
    "Solar radiation": "Solinstrålning",
    "PV production": "Solcellsproduktion",
    "Indoor temperature": "Inomhustemperatur",
    "Lower floor temperature": "Temperatur nedre plan",
    "Floor loop return": "Golvslingans retur",
    "Radiator loop return": "Radiatorkretsens retur",
    "Fan convector loop return": "Fläktkonvektorkretsens retur",
    "Heat pump switch": "Värmepumpens brytare",
    "Power meter": "Effektmätare",
    "Energy meter": "Energimätare",
    "Whole-house power": "Husets totala effekt",
    "Operating mode": "Driftläge",
    "Defrosting": "Avfrostning",
    "Online status": "Anslutningsstatus",
    "Fault alarm": "Fellarm",
    "Heat pump COP": "Värmepumpens COP",
    "Heat energy meter": "Värmeenergimätare",
    "Compressor frequency": "Kompressorfrekvens",
    "Backup heater": "Reservvärme",
    "Capacity limited": "Kapacitetsbegränsad",
    "Hot water booster": "Varmvattenbooster",
    "Cold water inlet": "Kallvatteninlopp",
    "Disinfection switch": "Desinfektionsbrytare",
    "Buffer room temperature": "Temperatur i buffertrummet",
    "Indoor humidity": "Inomhusfuktighet",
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
    "Combi store (hot water exchanger)": "Kombitank (varmvattenväxlare)",
    "Wood furnace tank": "Vedpannans tank",
    "Also assigned": "Också tilldelat",
    "Outside": "Ute",
    "not configured": "inte konfigurerad",
    "used as a store up to": "används som lager upp till",
    "too small to store": "för liten för att lagra",
    "none (delivery is not throttled)": "ingen (leveransen stryps inte)",
    "(refilled through a coil in the wood tank)":
        "(fylls på via en slinga i vedtanken)",
    "modelled as its own store": "modelleras som ett eget lager",
    "(modelled as wood heat into the buffer (with a valve) or the heating circuits (without one))":
        "(modelleras som vedvärme in i bufferten (med ventil) eller värmekretsarna (utan))",
    "No mixing valve": "Ingen blandningsventil",
    "One tank behind a valve": "En tank bakom en ventil",
    "Two tanks, one 4-way valve": "Två tankar, en 4-vägsventil",
    "Valve on the radiators, slab fed direct":
        "Ventil på elementen, plattan matas direkt",
    "Separate slab shunt": "Separat plattshunt",
    "Everything the pump makes reaches the emitters; the tank is a "
    "pass-through, with a standing loss modelled for two zones only.":
        "Allt pumpen producerar når värmeavgivarna; tanken är en "
        "genomströmning, med stilleståndsförlust modellerad endast för två zoner.",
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
    "a throttling valve, two zones and a wood-tank probe (top or bottom)":
        "en strypande ventil, två zoner och en givare i vedtanken (topp eller botten)",
    "a throttling valve, two zones, and no wood-tank probe (no "
    "model exists for two tanks with a direct-fed slab)":
        "en strypande ventil, två zoner och ingen vedtanksgivare (modell "
        "saknas för två tankar med direktmatad platta)",
    "not selectable: no model variant exists yet":
        "går inte att välja: ingen modellvariant finns ännu",
    "Needed": "Behövs",
    "Helps most": "Hjälper mest",
    "Helps": "Hjälper",
    "Helps a little": "Hjälper lite",
    "Measured on model homes, not in this one.":
        "Uppmätt på modellhus, inte i detta hem.",
    "Measured on model homes, not in this one. Needed rows are what a switched-on feature relies on.":
        "Uppmätt på modellhus, inte i detta hem. Rader märkta Behövs är vad funktionen bygger på.",
    "Every helpful optional sensor is configured.":
        "Alla valfria givare som hjälper är konfigurerade.",
    "The plan does not see what the rest of the house draws.":
        "Planen ser inte vad resten av huset drar.",
    "With a wood furnace, a fire earns no credit in the plan without this probe.":
        "Med en vedpanna får en eldning ingen effekt i planen utan denna givare.",
    "The plan cannot see whether the house is warm or cold.":
        "Planen ser inte om huset är varmt eller kallt.",
    "How fast the house loses heat is not learned (a compressor frequency sensor is enough instead).":
        "Hur snabbt huset tappar värme lärs inte in (en kompressorfrekvensgivare räcker i stället).",
    "How fast the house loses heat is not learned.":
        "Hur snabbt huset tappar värme lärs inte in.",
    "How fast the house loses heat is not learned (a power meter is enough instead).":
        "Hur snabbt huset tappar värme lärs inte in (en effektmätare räcker i stället).",
    "If the pump heats your hot water, the plan guesses how hot the tank is, and the hot water can run out.":
        "Om pumpen värmer ditt varmvatten gissar planen hur varm tanken är, och varmvattnet kan ta slut.",
    "If you have a buffer tank used as a store, the heat held in it is guessed.":
        "Om du har en bufferttank som används som lager gissas värmen i den.",
    "The plan uses the forecast, which can be degrees off at your house.":
        "Planen använder prognosen, som kan skilja flera grader vid ditt hus.",
    "If the house has two floors, the lower floor is planned at the main room's temperature.":
        "Om huset har två våningar planeras nedre våningen efter huvudrummets temperatur.",
    "The pump's efficiency is not learned, and no saving can be measured.":
        "Pumpens verkningsgrad lärs inte in, och ingen besparing kan mätas.",
    "No saving can be measured.":
        "Ingen besparing kan mätas.",
    "If a zone has floor heating, the heat held in the floor is guessed (use the floor loop's own return, not the pump's).":
        "Om en zon har golvvärme gissas värmen i golvet (använd golvslingans egen retur, inte pumpens).",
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
    "Fan convector loop return": "Gebläsekonvektorkreis-Rücklauf",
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
    "Heat pump COP": "COP der Wärmepumpe",
    "Heat energy meter": "Wärmemengenzähler",
    "Compressor frequency": "Kompressorfrequenz",
    "Backup heater": "Zusatzheizung",
    "Capacity limited": "Leistung begrenzt",
    "Hot water booster": "Warmwasser-Zusatzheizung",
    "Cold water inlet": "Kaltwasserzulauf",
    "Disinfection switch": "Desinfektionsschalter",
    "Buffer room temperature": "Temperatur im Pufferraum",
    "Indoor humidity": "Raumluftfeuchte",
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
    "Combi store (hot water exchanger)":
        "Kombispeicher (Warmwasserwärmetauscher)",
    "Wood furnace tank":
        "Holzkesselspeicher",
    "Also assigned": "Außerdem zugewiesen",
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
    "(modelled as wood heat into the buffer (with a valve) or the heating circuits (without one))":
        "(modelliert als Holzwärme in den Puffer (mit Ventil) oder die Heizkreise (ohne))",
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
    "Everything the pump makes reaches the emitters; the tank is a pass-through, with a standing loss modelled for two zones only.":
        "Alles, was die Pumpe erzeugt, erreicht die Heizflächen; der Speicher ist nur ein Durchlauf, mit Standverlust nur für zwei Zonen modelliert.",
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
    "a throttling valve, two zones and a wood-tank probe (top or bottom)":
        "ein drosselndes Ventil, zwei Zonen und ein Fühler am Holzspeicher (oben oder unten)",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)":
        "ein drosselndes Ventil, zwei Zonen und kein Holzspeicher-Fühler (es gibt kein Modell für zwei Speicher mit direkt versorgtem Estrich)",
    "not selectable: no model variant exists yet":
        "nicht wählbar: noch keine Modellvariante vorhanden",
    "Needed": "Benötigt",
    "Helps most": "Hilft am meisten",
    "Helps": "Hilft",
    "Helps a little": "Hilft ein wenig",
    "Measured on model homes, not in this one.":
        "An Modellhäusern gemessen, nicht in diesem Haus.",
    "Measured on model homes, not in this one. Needed rows are what a switched-on feature relies on.":
        "An Modellhäusern gemessen, nicht in diesem Haus. Als Benötigt markierte Zeilen sind Voraussetzung der jeweiligen Funktion.",
    "Every helpful optional sensor is configured.":
        "Alle hilfreichen optionalen Sensoren sind eingerichtet.",
    "The plan does not see what the rest of the house draws.":
        "Der Plan sieht nicht, was der Rest des Hauses verbraucht.",
    "With a wood furnace, a fire earns no credit in the plan without this probe.":
        "Bei einem Holzkessel wird ein Abbrand im Plan ohne diesen Fühler nicht berücksichtigt.",
    "The plan cannot see whether the house is warm or cold.":
        "Der Plan sieht nicht, ob das Haus warm oder kalt ist.",
    "How fast the house loses heat is not learned (a compressor frequency sensor is enough instead).":
        "Wie schnell das Haus Wärme verliert, wird nicht gelernt (ein Verdichterfrequenz-Sensor reicht stattdessen).",
    "How fast the house loses heat is not learned.":
        "Wie schnell das Haus Wärme verliert, wird nicht gelernt.",
    "How fast the house loses heat is not learned (a power meter is enough instead).":
        "Wie schnell das Haus Wärme verliert, wird nicht gelernt (ein Stromzähler reicht stattdessen).",
    "If the pump heats your hot water, the plan guesses how hot the tank is, and the hot water can run out.":
        "Wenn die Wärmepumpe Ihr Warmwasser bereitet, schätzt der Plan die Speichertemperatur, und das Warmwasser kann ausgehen.",
    "If you have a buffer tank used as a store, the heat held in it is guessed.":
        "Wenn Sie einen Pufferspeicher als Wärmespeicher nutzen, wird dessen Wärmeinhalt geschätzt.",
    "The plan uses the forecast, which can be degrees off at your house.":
        "Der Plan nutzt die Wettervorhersage, die an Ihrem Haus um mehrere Grad abweichen kann.",
    "If the house has two floors, the lower floor is planned at the main room's temperature.":
        "Wenn das Haus zwei Etagen hat, wird das Untergeschoss mit der Temperatur des Hauptraums geplant.",
    "The pump's efficiency is not learned, and no saving can be measured.":
        "Die Effizienz der Wärmepumpe wird nicht gelernt, und es kann keine Ersparnis gemessen werden.",
    "No saving can be measured.":
        "Es kann keine Ersparnis gemessen werden.",
    "If a zone has floor heating, the heat held in the floor is guessed (use the floor loop's own return, not the pump's).":
        "Wenn eine Zone Fußbodenheizung hat, wird die gespeicherte Wärme im Estrich geschätzt (Rücklauf des Heizkreises nutzen, nicht den der Wärmepumpe).",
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
    "Fan convector loop return": "Puhallinkonvektoripiirin paluu",
    "Heat pump switch": "Lämpöpumpun kytkin",
    "Power meter": "Tehomittari",
    "Energy meter": "Energiamittari",
    "Whole-house power": "Koko talon teho",
    "Operating mode": "Toimintatila",
    "Defrosting": "Sulatus",
    "Online status": "Yhteyden tila",
    "Fault alarm": "Vikahälytys",
    "Heat pump COP": "Lämpöpumpun COP",
    "Heat energy meter": "Lämpöenergiamittari",
    "Compressor frequency": "Kompressorin taajuus",
    "Backup heater": "Varalämmitin",
    "Capacity limited": "Teho rajoitettu",
    "Hot water booster": "Käyttöveden lisälämmitin",
    "Cold water inlet": "Kylmän veden tulo",
    "Disinfection switch": "Desinfiointikytkin",
    "Buffer room temperature": "Varaajahuoneen lämpötila",
    "Indoor humidity": "Sisäilman kosteus",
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
    "Combi store (hot water exchanger)": "Yhdistelmävaraaja (käyttövesivaihdin)",
    "Wood furnace tank": "Puukattilan varaaja",
    "Also assigned": "Lisäksi määritetty",
    "Outside": "Ulkona",
    "not configured": "ei määritetty",
    "used as a store up to": "käytetään varastona enintään",
    "too small to store": "liian pieni varastoimaan",
    "none (delivery is not throttled)": "ei mitään (luovutusta ei kuristeta)",
    "(refilled through a coil in the wood tank)": "(täyttyy puukattilan varaajan kierukan kautta)",
    "modelled as its own store": "mallinnetaan omana varastonaan",
    "(modelled as wood heat into the buffer (with a valve) or the heating circuits (without one))":
        "(mallinnetaan puulämpönä puskuriin (venttiilillä) tai lämmityspiireihin (ilman))",
    "No mixing valve": "Ei sekoitusventtiiliä",
    "One tank behind a valve": "Yksi varaaja venttiilin takana",
    "Two tanks, one 4-way valve": "Kaksi varaajaa, yksi 4-tieventtiili",
    "Valve on the radiators, slab fed direct": "Venttiili pattereilla, laatta syötetään suoraan",
    "Separate slab shunt": "Erillinen laatan shuntti",
    "Everything the pump makes reaches the emitters; the tank is a pass-through, with a standing loss modelled for two zones only.":
        "Kaikki, mitä pumppu tuottaa, päätyy lämmönluovuttimiin; varaaja on läpivirtaus, ja lämpöhäviö mallinnetaan vain kahdella vyöhykkeellä.",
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
    "a throttling valve, two zones and a wood-tank probe (top or bottom)":
        "kuristava venttiili, kaksi vyöhykettä ja anturi puukattilan varaajassa (ylä- tai alaosa)",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)":
        "kuristava venttiili, kaksi vyöhykettä eikä puukattilan varaajan anturia (kahdelle varaajalle ja suoraan syötetylle laatalle ei ole mallia)",
    "not selectable: no model variant exists yet": "ei valittavissa: mallivarianttia ei ole vielä",
    "Needed": "Tarvitaan",
    "Helps most": "Auttaa eniten",
    "Helps": "Auttaa",
    "Helps a little": "Auttaa hieman",
    "Measured on model homes, not in this one.":
        "Mitattu mallitaloissa, ei tässä talossa.",
    "Measured on model homes, not in this one. Needed rows are what a switched-on feature relies on.":
        "Mitattu mallitaloissa, ei tässä talossa. Tarvitaan-rivit ovat kytketyn toiminnon edellytys.",
    "Every helpful optional sensor is configured.":
        "Kaikki hyödylliset valinnaiset anturit on määritetty.",
    "The plan does not see what the rest of the house draws.":
        "Suunnitelma ei näe, mitä muu talo kuluttaa.",
    "With a wood furnace, a fire earns no credit in the plan without this probe.":
        "Puukattilan kanssa lämmitys ei näy suunnitelmassa ilman tätä anturia.",
    "The plan cannot see whether the house is warm or cold.":
        "Suunnitelma ei näe, onko talo lämmin vai kylmä.",
    "How fast the house loses heat is not learned (a compressor frequency sensor is enough instead).":
        "Talon lämpöhäviötä ei opita (kompressorin taajuusanturi riittää sen sijaan).",
    "How fast the house loses heat is not learned.":
        "Talon lämpöhäviötä ei opita.",
    "How fast the house loses heat is not learned (a power meter is enough instead).":
        "Talon lämpöhäviötä ei opita (tehomittari riittää sen sijaan).",
    "If the pump heats your hot water, the plan guesses how hot the tank is, and the hot water can run out.":
        "Jos pumppu lämmittää käyttöveden, suunnitelma arvaa varaajan lämpötilan ja lämmin vesi voi loppua.",
    "If you have a buffer tank used as a store, the heat held in it is guessed.":
        "Jos sinulla on varastona käytettävä puskurivaraaja, sen lämpö arvioidaan.",
    "The plan uses the forecast, which can be degrees off at your house.":
        "Suunnitelma käyttää sääennustetta, joka voi poiketa useita asteita talosi kohdalla.",
    "If the house has two floors, the lower floor is planned at the main room's temperature.":
        "Jos talossa on kaksi kerrosta, alakerta suunnitellaan päähuoneen lämpötilan mukaan.",
    "The pump's efficiency is not learned, and no saving can be measured.":
        "Pumpun hyötysuhdetta ei opita eikä säästöä voida mitata.",
    "No saving can be measured.":
        "Säästöä ei voida mitata.",
    "If a zone has floor heating, the heat held in the floor is guessed (use the floor loop's own return, not the pump's).":
        "Jos vyöhykkeellä on lattialämmitys, lattian lämpö arvioidaan (käytä lattiapiirin omaa paluuta, ei pumpun).",
    "System water": "Järjestelmän vesi",
    "System water temperature": "Järjestelmän veden lämpötila",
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
    "Fan convector loop return": "Retur viftekonvektorkrets",
    "Heat pump switch": "Varmepumpens bryter",
    "Power meter": "Effektmåler",
    "Energy meter": "Energimåler",
    "Whole-house power": "Husets totale effekt",
    "Operating mode": "Driftsmodus",
    "Defrosting": "Avriming",
    "Online status": "Tilkoblingsstatus",
    "Fault alarm": "Feilalarm",
    "Heat pump COP": "Varmepumpens COP",
    "Heat energy meter": "Varmeenergimåler",
    "Compressor frequency": "Kompressorfrekvens",
    "Backup heater": "Reservevarme",
    "Capacity limited": "Kapasitetsbegrenset",
    "Hot water booster": "Varmtvannsbooster",
    "Cold water inlet": "Kaldtvannsinntak",
    "Disinfection switch": "Desinfeksjonsbryter",
    "Buffer room temperature": "Temperatur i tankrommet",
    "Indoor humidity": "Innendørs luftfuktighet",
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
    "Combi store (hot water exchanger)": "Kombitank (varmtvannsveksler)",
    "Wood furnace tank": "Vedkjeltank",
    "Also assigned": "Også tildelt",
    "Outside": "Ute",
    "not configured": "ikke konfigurert",
    "used as a store up to": "brukes som lager opp til",
    "too small to store": "for liten til å lagre",
    "none (delivery is not throttled)": "ingen (leveransen strupes ikke)",
    "(refilled through a coil in the wood tank)": "(fylles på via en spiral i vedkjeltanken)",
    "modelled as its own store": "modelleres som et eget lager",
    "(modelled as wood heat into the buffer (with a valve) or the heating circuits (without one))":
        "(modellert som vedvarme inn i bufferen (med ventil) eller varmekretsene (uten))",
    "No mixing valve": "Ingen shuntventil",
    "One tank behind a valve": "Én tank bak en ventil",
    "Two tanks, one 4-way valve": "To tanker, én 4-veisventil",
    "Valve on the radiators, slab fed direct": "Ventil på radiatorene, platen mates direkte",
    "Separate slab shunt": "Separat platesjunt",
    "Everything the pump makes reaches the emitters; the tank is a pass-through, with a standing loss modelled for two zones only.":
        "Alt pumpen produserer når varmeavgiverne; tanken er en gjennomstrømning, med stillstandstap modellert bare for to soner.",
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
    "a throttling valve, two zones and a wood-tank probe (top or bottom)":
        "en strupende ventil, to soner og en føler i vedkjeltanken (topp eller bunn)",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)":
        "en strupende ventil, to soner og ingen vedkjeltankføler (det finnes ingen modell for to tanker med direktematet plate)",
    "not selectable: no model variant exists yet":
        "kan ikke velges: ingen modellvariant finnes ennå",
    "Needed": "Nødvendig",
    "Helps most": "Hjelper mest",
    "Helps": "Hjelper",
    "Helps a little": "Hjelper litt",
    "Measured on model homes, not in this one.":
        "Målt på modellhus, ikke i dette hjemmet.",
    "Measured on model homes, not in this one. Needed rows are what a switched-on feature relies on.":
        "Målt på modellhus, ikke i dette hjemmet. Rader merket Nødvendig er det funksjonen er avhengig av.",
    "Every helpful optional sensor is configured.":
        "Alle nyttige valgfrie sensorer er konfigurert.",
    "The plan does not see what the rest of the house draws.":
        "Planen ser ikke hva resten av huset trekker.",
    "With a wood furnace, a fire earns no credit in the plan without this probe.":
        "Med vedkjel gir ikke en fyring effekt i planen uten denne føleren.",
    "The plan cannot see whether the house is warm or cold.":
        "Planen ser ikke om huset er varmt eller kaldt.",
    "How fast the house loses heat is not learned (a compressor frequency sensor is enough instead).":
        "Hvor raskt huset mister varme blir ikke lært (en kompressorfrekvenssensor er nok i stedet).",
    "How fast the house loses heat is not learned.":
        "Hvor raskt huset mister varme blir ikke lært.",
    "How fast the house loses heat is not learned (a power meter is enough instead).":
        "Hvor raskt huset mister varme blir ikke lært (en effektmåler er nok i stedet).",
    "If the pump heats your hot water, the plan guesses how hot the tank is, and the hot water can run out.":
        "Hvis varmepumpen varmer varmtvannet, gjetter planen hvor varm tanken er, og varmtvannet kan ta slutt.",
    "If you have a buffer tank used as a store, the heat held in it is guessed.":
        "Hvis du har en buffertank brukt som lager, gjettes varmen i den.",
    "The plan uses the forecast, which can be degrees off at your house.":
        "Planen bruker værmeldingen, som kan bomme med flere grader ved huset ditt.",
    "If the house has two floors, the lower floor is planned at the main room's temperature.":
        "Hvis huset har to etasjer, planlegges underetasjen etter hovedrommets temperatur.",
    "The pump's efficiency is not learned, and no saving can be measured.":
        "Varmepumpens virkningsgrad blir ikke lært, og ingen besparelse kan måles.",
    "No saving can be measured.":
        "Ingen besparelse kan måles.",
    "If a zone has floor heating, the heat held in the floor is guessed (use the floor loop's own return, not the pump's).":
        "Hvis en sone har gulvvarme, gjettes varmen i gulvet (bruk gulvsløyfens egen retur, ikke pumpens).",
    "System water": "Systemvann",
    "System water temperature": "Temperatur systemvann",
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
    "Fan convector loop return": "Returløb ventilatorkonvektorkreds",
    "Heat pump switch": "Varmepumpens afbryder",
    "Power meter": "Effektmåler",
    "Energy meter": "Energimåler",
    "Whole-house power": "Husets samlede effekt",
    "Operating mode": "Driftstilstand",
    "Defrosting": "Afrimning",
    "Online status": "Forbindelsesstatus",
    "Fault alarm": "Fejlalarm",
    "Heat pump COP": "Varmepumpens COP",
    "Heat energy meter": "Varmeenergimåler",
    "Compressor frequency": "Kompressorfrekvens",
    "Backup heater": "Backupvarme",
    "Capacity limited": "Ydelse begrænset",
    "Hot water booster": "Varmtvandsbooster",
    "Cold water inlet": "Koldtvandsindløb",
    "Disinfection switch": "Desinfektionskontakt",
    "Buffer room temperature": "Temperatur i tankrummet",
    "Indoor humidity": "Indendørs luftfugtighed",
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
    "Combi store (hot water exchanger)": "Kombitank (varmtvandsveksler)",
    "Wood furnace tank": "Brændekedeltank",
    "Also assigned": "Også tildelt",
    "Outside": "Ude",
    "not configured": "ikke konfigureret",
    "used as a store up to": "bruges som lager op til",
    "too small to store": "for lille til at lagre",
    "none (delivery is not throttled)": "ingen (leveringen drosles ikke)",
    "(refilled through a coil in the wood tank)": "(genopfyldes via en spiral i brændekedeltanken)",
    "modelled as its own store": "modelleres som et eget lager",
    "(modelled as wood heat into the buffer (with a valve) or the heating circuits (without one))":
        "(modelleret som brændevarme ind i bufferen (med ventil) eller varmekredsene (uden))",
    "No mixing valve": "Ingen blandeventil",
    "One tank behind a valve": "Én tank bag en ventil",
    "Two tanks, one 4-way valve": "To tanke, én 4-vejsventil",
    "Valve on the radiators, slab fed direct": "Ventil på radiatorerne, pladen fødes direkte",
    "Separate slab shunt": "Separat pladeshunt",
    "Everything the pump makes reaches the emitters; the tank is a pass-through, with a standing loss modelled for two zones only.":
        "Alt, hvad pumpen producerer, når varmeafgiverne; tanken er en gennemstrømning, med stilstandstab kun modelleret for to zoner.",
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
    "a throttling valve, two zones and a wood-tank probe (top or bottom)":
        "en drosslende ventil, to zoner og en føler i brændekedeltanken (top eller bund)",
    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)":
        "en drosslende ventil, to zoner og ingen føler i brændekedeltanken (der findes ingen model for to tanke med direkte fodret plade)",
    "not selectable: no model variant exists yet":
        "kan ikke vælges: ingen modelvariant findes endnu",
    "Needed": "Nødvendig",
    "Helps most": "Hjælper mest",
    "Helps": "Hjælper",
    "Helps a little": "Hjælper lidt",
    "Measured on model homes, not in this one.":
        "Målt på modelhuse, ikke i dette hjem.",
    "Measured on model homes, not in this one. Needed rows are what a switched-on feature relies on.":
        "Målt på modelhuse, ikke i dette hjem. Rækker mærket Nødvendig er det, funktionen afhænger af.",
    "Every helpful optional sensor is configured.":
        "Alle nyttige valgfrie sensorer er konfigureret.",
    "The plan does not see what the rest of the house draws.":
        "Planen ser ikke, hvad resten af huset bruger.",
    "With a wood furnace, a fire earns no credit in the plan without this probe.":
        "Med en brændekedel giver en optænding ingen effekt i planen uden denne føler.",
    "The plan cannot see whether the house is warm or cold.":
        "Planen ser ikke, om huset er varmt eller koldt.",
    "How fast the house loses heat is not learned (a compressor frequency sensor is enough instead).":
        "Hvor hurtigt huset mister varme læres ikke (en kompressorfrekvenssensor er nok i stedet).",
    "How fast the house loses heat is not learned.":
        "Hvor hurtigt huset mister varme læres ikke.",
    "How fast the house loses heat is not learned (a power meter is enough instead).":
        "Hvor hurtigt huset mister varme læres ikke (en effektmåler er nok i stedet).",
    "If the pump heats your hot water, the plan guesses how hot the tank is, and the hot water can run out.":
        "Hvis varmepumpen varmer dit varme vand, gætter planen hvor varm tanken er, og det varme vand kan slippe op.",
    "If you have a buffer tank used as a store, the heat held in it is guessed.":
        "Hvis du har en buffertank brugt som lager, gættes varmen i den.",
    "The plan uses the forecast, which can be degrees off at your house.":
        "Planen bruger vejrudsigten, som kan ramme flere grader ved siden af ved dit hus.",
    "If the house has two floors, the lower floor is planned at the main room's temperature.":
        "Hvis huset har to etager, planlægges underetagen efter hovedrummets temperatur.",
    "The pump's efficiency is not learned, and no saving can be measured.":
        "Varmepumpens virkningsgrad læres ikke, og ingen besparelse kan måles.",
    "No saving can be measured.":
        "Ingen besparelse kan måles.",
    "If a zone has floor heating, the heat held in the floor is guessed (use the floor loop's own return, not the pump's).":
        "Hvis en zone har gulvvarme, gættes varmen i gulvet (brug gulvkredsens egen retur, ikke pumpens).",
    "System water": "Systemvand",
    "System water temperature": "Systemvandets temperatur",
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


def _slot_extras(key: str, config: Mapping[str, Any]) -> dict[str, Any]:
    """Fields the card needs on one slot that the table row does not carry.

    The indoor °C a dumb mixing valve holds lives on the config, not on an
    entity. Publishing it here is what lets the picker edit the number
    without inventing a fake sensor.
    """
    if key != CONF_MIXING_VALVE_TARGET_ENTITY:
        return {}
    return {
        "manual_setpoint": EntryConfig.from_mapping(config).mixing_valve_target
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
            "pass-through, with a standing loss modelled for two zones only.",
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
            "a throttling valve, two zones and a wood-tank probe (top or bottom)",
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


def layout_words(key: str, language: str) -> tuple[str, str]:
    """Layout ``key``'s label and requirement as the setup page words them."""
    layout = LAYOUTS[key]
    return _tr(layout.label, language), _tr(layout.requirement, language)


#: The lower floor's loop return where it is no floor loop's.
_LOOP_RETURNS = {EMITTER_RADIATORS: "Radiator loop return", EMITTER_FAN_CONVECTORS: "Fan convector loop return"}


def _slot_labels(p: ThermalParameters, zone_emitters: Mapping[str, str | None]) -> dict[str, str]:
    """Every slot's title on this install, by what its probe measures.

    Setup-diagram slot titles (``word_missing`` reads them for the
    ranked sensor list). The floor-loop return probe is drawn in the lower-zone box and sits on that zone's
    emitter loop, so an answer without floor heating names it as such. A buffer the model
    does not run as a store is the system's water, and its probe is titled
    by that role, as the card titles the box (R11 D12 G6).
    """
    labels = {key: label for key, _place, label, _domains, _class in _SLOTS}
    loop = _LOOP_RETURNS.get(zone_emitters.get("lower_zone") or "")
    if loop is not None:
        labels[CONF_FLOOR_RETURN_TEMP_ENTITY] = loop
    if not p.buffer_is_store:
        labels[CONF_BUFFER_TANK_TEMP_ENTITY] = "System water temperature"
    return labels


def _group_places(
    zone_groups: Sequence[ZoneGroupSpec],
) -> tuple[list[str], list[str], list[str], list[str]]:
    """Heated group places split into valved and bypass lists."""
    heated = [group for group in zone_groups if group.emitter_share > 0.0]
    places = [zone_place(group.group_id) for group in heated]
    around = [zone_place(group.group_id) for group in heated if group.emitter_kind == "slab"]
    return places, places, [place for place in places if place not in around], around


def _zone_places(
    two_zone: bool, zone_groups: Sequence[ZoneGroupSpec],
    kinds: Sequence[Collection[str]] = ((EMITTER_RADIATORS,), (EMITTER_FLOOR,)),
) -> tuple[list[str], list[str], list[str], list[str]]:
    """The zones' places: the ones this house heats, every one a layout draws,
    those behind its valve, and those a layout with a way around the valve feeds
    there. The groups by their own answer, else the upper and the lower floor by their ``kinds``: only
    floor heating goes around the valve, and where no floor has it the lower one stands for it, as the layout's name says."""
    if zone_groups:
        return _group_places(zone_groups)
    floors = ["upper_zone", "lower_zone"]
    around = [place for place, held in zip(floors, kinds) if EMITTER_FLOOR in held]
    valved = [place for place, held in zip(floors, kinds) if place not in around or len(held) > 1]
    return floors if two_zone else floors[:1], floors, valved, around


def _floors_kinds(p: ThermalParameters) -> Sequence[Collection[str]]:
    """What :func:`layout_edges` draws the two floors by; one zone draws as an unanswered house's."""
    zones = [[one.kind for one in zone] for zone in zone_entries(p)]
    return zones if len(zones) == 2 else ((EMITTER_RADIATORS,), (EMITTER_FLOOR,))


def _feeding(source: str, places: Sequence[str]) -> list[tuple[str, str]]:
    return [(source, place) for place in places]


def layout_edges(
    key: str,
    *,
    two_zone: bool,
    wood: bool,
    dhw_coil: bool = False,
    dhw: bool = False,
    combi: bool = False,
    zone_groups: Sequence[ZoneGroupSpec] = (),
    kinds: Sequence[Collection[str]] = ((EMITTER_RADIATORS,), (EMITTER_FLOOR,)),
) -> list[tuple[str, str]]:
    """The drawn edge set of a layout under this configuration's flags.

    Place-name pairs, source to sink. The flags matter because the same
    layout draws differently on different houses — a one-zone house has no
    lower-floor edge, a house without a furnace has no wood chain — and
    both the drawing and the editor's matching must agree on the composed
    set, so it is composed here, once.

    ``zone_groups`` are drawn in place of the floors where a house has them,
    each at its own ``zone_place``. A layout that feeds one floor around the
    valve feeds the groups that bypass it that way, and of two floors those with
    floor heating: ``kinds`` is what the upper floor has, then the lower.
    """
    drawn, every, valved, around = _zone_places(two_zone, zone_groups, kinds)
    edges: list[tuple[str, str]] = [("heat_pump", "buffer_tank")]
    # The single-tank wood chain: the furnace tank's heat folded into the HP
    # tank. Drawn tank-to-tank since v4.0.0 — the wood-side blending valve
    # used to be a box of its own, which modelled nothing, could not be
    # removed, and drew a device nobody owns (#40 feedback, item 3).
    # ``two_tank_4way`` and ``slab_shunt`` omit this chain.
    wood_chain = [("wood_tank", "buffer_tank")]
    if key == TOPOLOGY_NO_VALVE:
        edges.extend(_feeding("buffer_tank", drawn))
        if wood:
            edges.extend(wood_chain)
    elif key == TOPOLOGY_SINGLE_TANK_VALVE:
        edges.append(("buffer_tank", "mixing_valve"))
        edges.extend(_feeding("mixing_valve", drawn))
        if wood:
            edges.extend(wood_chain)
    elif key == TOPOLOGY_TWO_TANK_4WAY:
        edges.extend(
            [
                ("buffer_tank", "mixing_valve"),
                ("wood_tank", "mixing_valve"),
                *_feeding("mixing_valve", every),
            ]
        )
        if dhw_coil:
            edges.append(("wood_tank", "dhw_tank"))
    elif key == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB:
        edges.extend(
            [
                ("buffer_tank", "mixing_valve"),
                *_feeding("mixing_valve", valved),
                *_feeding("buffer_tank", around),
            ]
        )
        if wood:
            edges.extend(wood_chain)
    elif key == TOPOLOGY_SLAB_SHUNT:
        edges.extend(
            [
                ("buffer_tank", "mixing_valve"),
                *_feeding("mixing_valve", valved),
                ("buffer_tank", "slab_shunt"),
                *_feeding("slab_shunt", around),
            ]
        )
    else:
        raise KeyError(f"unknown layout {key!r}")
    # Electric hot water rides every layout: the heat pump heats the DHW tank
    # whenever hot water is modelled at all. The diagram used to omit this
    # pipe entirely, leaving the tank floating unconnected (#40 feedback,
    # item 2) — with a coil, the only pipe shown was the wood one, which
    # implied the tank had no electric heat source at all.
    # A combi store (#3225) makes hot water from the same store, so its hot-water
    # edge leaves the buffer rather than a separate diverter off the heat pump.
    if dhw:
        edges.append(("buffer_tank" if combi else "heat_pump", "dhw_tank"))
    return edges




#: A zone's published emitter where it has more than one kind.
SEVERAL_KINDS = "several"


def _zone_emitters(
    config: Mapping[str, Any], *, two_zone: bool, zone_groups: Sequence[ZoneGroupSpec] = (),
) -> dict[str, str | None]:
    """Each drawn zone's emitter answer, by place (R11 D12 P2-G4).

    The model puts the emitter loop on the lower answer whether or not there
    are two zones (``presets.derive``), so the single-zone house, drawn at
    ``upper_zone``, is the lower answer. A listed zone is its list's kind, or
    :data:`SEVERAL_KINDS`. An answer not given, or not one of
    ``EMITTERS``, is None, and the card draws the box's positional type. A
    zone group states its own.
    """
    if zone_groups:
        return {
            zone_place(group.group_id): EMITTER_FLOOR if group.emitter_kind == "slab" else EMITTER_RADIATORS
            for group in zone_groups
        }

    listed = dict(read_zone_emitters(config.get(CONF_ZONE_EMITTERS))[0])

    def answer(zone: str, key: str) -> str | None:
        kinds = [one.kind for one in listed.get(zone, ())]
        value = config.get(key)
        return SEVERAL_KINDS if len(kinds) > 1 else kinds[0] if kinds else value if value in EMITTERS else None

    if two_zone:
        return {
            "upper_zone": answer("upper", CONF_UPPER_EMITTER),
            "lower_zone": answer("lower", CONF_LOWER_EMITTER),
        }
    return {"upper_zone": answer("house", CONF_LOWER_EMITTER), "lower_zone": None}


def describe_setup(config: Mapping[str, Any], language: str = "en", *, missing: Sequence[input_rank.Input] | None = None) -> dict[str, Any]:
    """The configured system as one structured description.

    ``language`` is the install's (D4-s2-81): the slot labels take it.

    Pure over the config dict. The ``slots`` list includes empty slots for
    every place the configured topology has, each entry
    ``{key, label, place, entity}`` with ``entity`` ``None`` when nothing is
    assigned.
    """
    p = ThermalParameters.from_config(config)
    valve = mixing_valve.is_throttling(p.mixing_valve_mode)
    zone_emitters = _zone_emitters(config, two_zone=p.two_zone_enabled, zone_groups=p.zone_groups)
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
        "buffer_tank": True,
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
        and slot_driven(key, config, p.mixing_valve_mode, room_keys)
    ]
    # The active layout's drawn edges, composed from the catalog — the card
    # draws these rather than hardcoding pipes, so drawing and physics can
    # no longer diverge (v3.16.0). The editor matches edited edge sets
    # against `catalog`, whose entries carry each layout's edges under THIS
    # configuration's flags, plus whether the configuration could store it.
    drawn_edges = partial(
        layout_edges,
        two_zone=p.two_zone_enabled,
        wood=wood,
        dhw_coil=p.dhw_coil_active,
        dhw=p.dhw_enabled,
        combi=p.one_store,
        zone_groups=p.zone_groups,
        kinds=_floors_kinds(p),
    )
    active_edges = drawn_edges(p.topology_layout)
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
                two_zone=p.several_zones,
                throttling=valve,
                wood_probe=p.wood_tank_configured,
            ),
            "edges": [list(e) for e in drawn_edges(layout.key)],
        }
        for layout in LAYOUTS.values()
    ]
    positions = config.get(CONF_TOPOLOGY_POSITIONS) or {}
    setup: dict[str, Any] = {
        "language": language,
        "two_zone": p.two_zone_enabled,
        "dhw": p.dhw_enabled,
        # Whether the two tanks are one combi store's zones (#3225).
        "dhw_source": "combi" if p.one_store else "tank",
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
            "volume_l": p.buffer_tank_volume + p.dhw_tank_volume if p.one_store else p.buffer_tank_volume,
            "is_store": p.buffer_is_store,
            "max_temp": p.buffer_max_temp,
        },
        "wood": {
            "present": wood,
            "volume_l": EntryConfig.from_mapping(config).wood_tank_volume,
        },
        "slots": slots,
        "sensor_gaps": word_missing(config, missing, language, params=p),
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


def _undrawn_section(undrawn: Iterable[tuple[str, str | list[str]]], t: Any) -> list[str]:
    rows = [f"  * {label}: {value if isinstance(value, str) else ', '.join(value)}" for label, value in undrawn]
    return ["\n".join([t("Also assigned"), *rows])] if rows else []


_DHW_HEADING = {False: "Hot water tank", True: "Combi store (hot water exchanger)"}


def render_text_summary(setup: dict[str, Any], undrawn: Iterable[tuple[str, str | list[str]]] = ()) -> str:
    """The read-only overview for the config flow, as monospaced markdown.

    Item 32's recommended staging: a picture of what is configured so far,
    with the empty slots visible. Home Assistant renders flow descriptions
    as markdown, and a fenced block is the one drawing surface that needs no
    endpoint, no authentication story and no frontend support beyond what
    every install already has.

    ``undrawn`` is the label and entities of each setting ``setup`` draws no
    slot for; they close the list under their own heading.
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
        dhw = [t(_DHW_HEADING[setup.get("dhw_source") == "combi"])]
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
            wood.append("  " + t("(modelled as wood heat into the buffer (with a valve) or the heating circuits (without one))"))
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

    parts += _undrawn_section(undrawn, t)

    body = "\n\n".join(parts)
    return f"```\n{body}\n```"


_GAIN_HEADINGS: dict[str, str] = {
    input_rank.NEEDED: "Needed",
    input_rank.MOST: "Helps most",
    input_rank.SOME: "Helps",
    input_rank.LITTLE: "Helps a little",
}


def word_missing(
    config: Mapping[str, Any],
    rows: Sequence[input_rank.Input] | None,
    language: str,
    *,
    params: ThermalParameters | None = None,
    setup_labels: bool = False,
) -> list[dict[str, str]]:
    """Word ranked ``input_rank.Input`` rows in ``language`` using the card's slot names."""
    p = ThermalParameters.from_config(dict(config)) if params is None and (rows is None or (rows and not setup_labels)) else params
    items = input_rank.missing(config, p) if rows is None and p is not None else (rows or ())
    if not items:
        return []
    if setup_labels or p is None:
        labels = {key: label for key, _place, label, _domains, _class in _SLOTS}
    else:
        labels = _slot_labels(p, _zone_emitters(config, two_zone=p.two_zone_enabled, zone_groups=p.zone_groups))
    return [
        {
            "key": row.key,
            "label": _tr(labels.get(row.key, row.key), language),
            "loses": _tr(row.loses, language),
            "gain": row.gain,
            "basis": row.basis,
        }
        for row in items
    ]


def missing_inputs(
    config: Mapping[str, Any],
    language: str,
    page: Collection[str] = (),
    *,
    params: ThermalParameters | None = None,
    all_absent: bool = False,
) -> list[dict[str, str]]:
    """The ranked inputs as every surface shows them: this home's, or a setup ``page``'s own."""
    p = ThermalParameters.from_config(dict(config)) if params is None else params
    rows = input_rank.missing(config, p, page, all_absent=all_absent)
    return word_missing(config, rows, language, params=p, setup_labels=bool(page))


def best_first(rows: Iterable[Mapping[str, str]], language: str = "en") -> str:
    """Ranked inputs as the setup pages print them, grouped by gain with the basis sentence below."""
    items = list(rows)
    if not items:
        return _tr("Every helpful optional sensor is configured.", language)
    sections: list[str] = []
    for gain in input_rank.GAINS:
        group = [row for row in items if row["gain"] == gain]
        if group:
            lines = [f"**{_tr(_GAIN_HEADINGS[gain], language)}**"]
            lines += [f"- {row['label']}: {row['loses']}" for row in group]
            sections.append("\n".join(lines))
    note = (
        "Measured on model homes, not in this one. Needed rows are what a switched-on feature relies on."
        if any(row["basis"] == input_rank.ESTIMATED for row in items)
        else "Measured on model homes, not in this one."
    )
    sections.append(_tr(note, language))
    return "\n\n".join(sections)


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



