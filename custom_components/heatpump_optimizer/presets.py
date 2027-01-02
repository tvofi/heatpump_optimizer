"""Building archetype presets: ask what the user knows, derive the physics.

The thermal step of the config flow asked for ``house_thermal_mass`` in kWh/°C
and ``slab_thermal_mass`` as raw numbers. No homeowner knows either value.
Worse, the shipped defaults quietly encoded one specific house — a two-zone
building with a concrete slab downstairs and radiators upstairs — so every
other house started from a wrong prior, and the learners then spent weeks
walking away from it, rate-limited by guard thresholds that exist precisely
because the prior might be bad.

This module replaces two unanswerable questions with answerable ones -- the
questions ``preset_from_config`` reads: what the building is made of, what it
stands on, roughly when it was built, how much of it is heated, and what the
heat is emitted through on each floor. Those map onto physics that is well characterised, especially
for Swedish era bands, which track the insulation standards of their time
fairly closely.

**Presets set starting values only.** The learners remain authoritative and
converge to the real house. That has to be explicit in the UI too, or users
will read a preset as a claim about their building.

**Everything is scaled by heated area**, which users reliably know, rather than
shipped as absolute numbers per archetype.
"""
from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Final

from .const import (
    CONF_BUILDING_ERA,
    CONF_BUILDING_FOUNDATION,
    CONF_BUILDING_STRUCTURE,
    CONF_HEATED_AREA,
    CONF_LOWER_EMITTER,
    CONF_UPPER_EMITTER,
    DEFAULT_HEATED_AREA,
    EMITTER_FLOOR as EMITTER_FLOOR,
    EMITTER_RADIATORS as EMITTER_RADIATORS,
    finite_float,
)
from .emitters import (
    SLAB_MASS_PER_M2 as _EMITTER_SLAB_MASS_PER_M2, SLAB_TRANSFER_PER_M2 as _EMITTER_SLAB_TRANSFER_PER_M2,
    setup_heat_share, upper_heat_share,
)
from .entry_config import EntryConfig, two_zone_from_config

if TYPE_CHECKING:
    from .thermal_model import ThermalParameters

# --- Structure -------------------------------------------------------------
#
# Thermal mass is what is *inside* the insulation envelope and thermally
# coupled to the room air, per m² of heated floor area, in kWh/°C.
STRUCTURE_TIMBER_CRAWLSPACE = "timber_crawlspace"
STRUCTURE_TIMBER_SLAB = "timber_slab"
STRUCTURE_CONCRETE_SLAB = "concrete_slab"
STRUCTURE_MASONRY = "masonry"

STRUCTURES: tuple[str, ...] = (
    STRUCTURE_TIMBER_CRAWLSPACE,
    STRUCTURE_TIMBER_SLAB,
    STRUCTURE_CONCRETE_SLAB,
    STRUCTURE_MASONRY,
)

# kWh/°C per m² of heated area, split into the fast (air + furnishings + light
# fabric) and slow (slab / heavy masonry) stores.
_STRUCTURE_MASS = {
    # Regelstomme with krypgrund or torpargrund: very little heavy mass inside
    # the envelope, and the floor is a loss path rather than a store.
    STRUCTURE_TIMBER_CRAWLSPACE: {"fast": 0.020, "slow": 0.010},
    # Platta på mark: light walls, heavy floor.
    STRUCTURE_TIMBER_SLAB: {"fast": 0.020, "slow": 0.055},
    STRUCTURE_CONCRETE_SLAB: {"fast": 0.035, "slow": 0.065},
    # Older stone or masonry: very heavy, and usually leakier with it.
    STRUCTURE_MASONRY: {"fast": 0.055, "slow": 0.070},
}

# Extra loss area and mass from a heated basement.
FOUNDATION_NONE = "none"
FOUNDATION_CRAWLSPACE = "crawlspace"
FOUNDATION_BASEMENT = "heated_basement"
FOUNDATIONS: tuple[str, ...] = (
    FOUNDATION_NONE,
    FOUNDATION_CRAWLSPACE,
    FOUNDATION_BASEMENT,
)
_FOUNDATION_ADJUST = {
    FOUNDATION_NONE: {"mass": 1.0, "loss": 1.0},
    FOUNDATION_CRAWLSPACE: {"mass": 0.9, "loss": 1.12},
    # A heated basement adds both mass and loss area.
    FOUNDATION_BASEMENT: {"mass": 1.25, "loss": 1.18},
}

# --- Era -------------------------------------------------------------------
#
# Specific heat loss in W/(m²·K) of heated floor area, which is the figure
# Swedish energy declarations are effectively built from.
ERA_PRE_1960 = "pre_1960"
ERA_1960_1980 = "1960_1980"
ERA_1980_2005 = "1980_2005"
ERA_POST_2005 = "post_2005"
ERA_LOW_ENERGY = "low_energy"

ERAS: tuple[str, ...] = (
    ERA_PRE_1960,
    ERA_1960_1980,
    ERA_1980_2005,
    ERA_POST_2005,
    ERA_LOW_ENERGY,
)

_ERA_LOSS_W_PER_M2K = {
    ERA_PRE_1960: 1.55,
    ERA_1960_1980: 1.15,
    ERA_1980_2005: 0.80,
    ERA_POST_2005: 0.55,
    ERA_LOW_ENERGY: 0.35,
}

# --- Emitters --------------------------------------------------------------

# A heated screed or slab is a large thermal store that is *actively charged*,
# so floor heating raises effective thermal mass well beyond the same house
# with radiators. Kept separate from the structural mass above because the two
# are physically distinct: one is what the building is, the other is what the
# heating system couples into (``emitters.SLAB_MASS_PER_M2`` and
# ``SLAB_TRANSFER_PER_M2``, the figures the model's upper slab takes too).
EMITTERS: tuple[str, ...] = (EMITTER_FLOOR, EMITTER_RADIATORS)
# Response time in hours, which bounds how far ahead load can usefully shift.
_EMITTER_RESPONSE_HOURS = {EMITTER_FLOOR: 4.0, EMITTER_RADIATORS: 0.3}

# What the slab's two fields hold where radiators stand in its place: a few litres
# of water and some steel, with the good coupling radiators are sized for
# (0.002 kW/°C·m² is ~50 W/m² at a 25 K flow-to-room difference). The model heats
# the air directly there and reads neither, but a house whose answer is removed
# falls back to the slab, and the building's slow mass behind the 0.05 kW/°C floor
# transfer would be effectively unheatable.
_EMITTER_RADIATOR_LOOP_MASS_PER_M2 = 0.002  # kWh/°C per m² served
_EMITTER_RADIATOR_TRANSFER_PER_M2 = 0.002  # kW/°C per m² served


@dataclass
class BuildingPreset:
    """User-answerable description of a building."""

    structure: str = STRUCTURE_TIMBER_SLAB
    era: str = ERA_1980_2005
    foundation: str = FOUNDATION_NONE
    heated_area_m2: float = 140.0
    upper_emitter: str = EMITTER_RADIATORS
    lower_emitter: str = EMITTER_FLOOR
    #: Fraction of the heated area on the upper floor. Only meaningful in
    #: two-zone mode; a single-storey house leaves this at 0.
    upper_area_ratio: float = 0.5
    two_zone: bool = False

    def validate(self) -> "BuildingPreset":
        """Clamp to known values so a bad option cannot produce nonsense."""
        if self.structure not in STRUCTURES:
            self.structure = STRUCTURE_TIMBER_SLAB
        if self.era not in _ERA_LOSS_W_PER_M2K:
            self.era = ERA_1980_2005
        if self.foundation not in _FOUNDATION_ADJUST:
            self.foundation = FOUNDATION_NONE
        if self.upper_emitter not in EMITTERS:
            self.upper_emitter = EMITTER_RADIATORS
        if self.lower_emitter not in EMITTERS:
            self.lower_emitter = EMITTER_FLOOR
        self.heated_area_m2 = max(20.0, min(1000.0, float(self.heated_area_m2)))
        self.upper_area_ratio = max(0.0, min(1.0, float(self.upper_area_ratio)))
        return self


def _loop_area_m2(preset: BuildingPreset) -> float:
    """The heated area the lower loop serves: all of it on a single-zone house."""
    return preset.heated_area_m2 * (1.0 - preset.upper_area_ratio if preset.two_zone else 1.0)


def radiator_loop_mass(preset: BuildingPreset) -> float:
    """The heat a radiator loop on ``preset``'s lower floor can hold, kWh/K."""
    return round(max(0.1, _EMITTER_RADIATOR_LOOP_MASS_PER_M2 * _loop_area_m2(preset)), 2)


def derive(preset: BuildingPreset) -> dict[str, Any]:
    """Turn a preset into starting values for the thermal parameters.

    Returns a dict of configuration keys, so the caller can merge it into the
    config entry without this module needing to know about Home Assistant.
    """
    preset = preset.validate()
    area = preset.heated_area_m2
    mass = _STRUCTURE_MASS[preset.structure]
    adjust = _FOUNDATION_ADJUST[preset.foundation]

    fast_mass = mass["fast"] * area * adjust["mass"]
    slow_per_m2 = mass["slow"]
    if preset.foundation == FOUNDATION_CRAWLSPACE and preset.structure in (
        STRUCTURE_TIMBER_SLAB,
        STRUCTURE_CONCRETE_SLAB,
    ):
        # A slab-bearing structure paired with a crawl-space foundation
        # counted the floor twice: once as the structure table's heavy
        # slow store and once as the foundation's loss path. Subtract the
        # slab exactly once -- the delta between the timber table's own
        # slab-on-grade and crawl-space rows, so it moves with a future
        # table edit -- floored at the crawl-space row, which is what is
        # actually under that house (issue #93). Scoped to slab-bearing
        # structures: "stone or masonry" makes no claim about what is
        # under the floor, so masonry + crawl space is two honest
        # answers with nothing to remove, and the timber crawl-space row
        # is already floorless. Timber-on-slab over a crawl space now
        # derives identically to the crawl-space structure, which the
        # features suite pins as this rule's mutation anchor.
        slow_per_m2 = max(
            slow_per_m2
            - (
                _STRUCTURE_MASS[STRUCTURE_TIMBER_SLAB]["slow"]
                - _STRUCTURE_MASS[STRUCTURE_TIMBER_CRAWLSPACE]["slow"]
            ),
            _STRUCTURE_MASS[STRUCTURE_TIMBER_CRAWLSPACE]["slow"],
        )
    slow_mass = slow_per_m2 * area * adjust["mass"]

    # These two keys describe the *emitter loop* — the slab circuit of the
    # zone it serves, or the radiator circuit where there is no floor heating.
    # In two-zone mode that store feeds the lower zone; in single-zone, the
    # room. The structural slow mass goes to exactly one store, below.
    emitter_area = _loop_area_m2(preset)
    if preset.lower_emitter == EMITTER_FLOOR:
        # An actively charged screed on top of the structural slow mass,
        # which lives here: a heated slab *is* the building's heavy floor.
        slab_mass = slow_mass + _EMITTER_SLAB_MASS_PER_M2 * emitter_area
        slab_transfer = max(
            0.05, _EMITTER_SLAB_TRANSFER_PER_M2 * emitter_area
        )
    else:
        slab_mass = radiator_loop_mass(preset)
        slab_transfer = max(
            0.05, _EMITTER_RADIATOR_TRANSFER_PER_M2 * emitter_area
        )

    # W/(m²·K) → kW/°C
    loss = _ERA_LOSS_W_PER_M2K[preset.era] * area * adjust["loss"] / 1000.0

    house_mass = fast_mass
    if not preset.two_zone and preset.lower_emitter != EMITTER_FLOOR:
        # With radiators the heavy floor is not the emitter, but it is still
        # inside the envelope and coupled to the room air — it is what lets a
        # radiator house coast at all, so it belongs to the room store.
        house_mass += slow_mass

    result: dict[str, Any] = {
        "house_thermal_mass": round(house_mass, 2),
        "house_heat_loss_coefficient": round(loss, 4),
        "slab_thermal_mass": round(slab_mass, 2),
        "slab_heat_transfer": round(slab_transfer, 3),
    }

    if preset.two_zone:
        upper_ratio = preset.upper_area_ratio
        lower_ratio = 1.0 - upper_ratio
        # The upper floor carries the light mass; the slab mass belongs to
        # whichever store the floor heating actually charges.
        upper_mass = fast_mass * upper_ratio
        lower_mass = fast_mass * lower_ratio
        if preset.upper_emitter == EMITTER_FLOOR:
            # Stored in the air's figure; :func:`setup_floors` moves it to the floor's own slab.
            upper_mass += _EMITTER_SLAB_MASS_PER_M2 * area * upper_ratio
        if preset.lower_emitter == EMITTER_FLOOR:
            # The slow mass is already in ``slab_thermal_mass`` above — the
            # heated slab is the heavy floor. Counting it in the lower zone
            # as well doubled the downstairs store and let plans coast on
            # heat the building does not have.
            pass
        else:
            upper_mass += slow_mass * 0.5
            lower_mass += slow_mass * 0.5

        result.update(
            {
                "upper_floor_thermal_mass": round(max(0.5, upper_mass), 2),
                "lower_floor_thermal_mass": round(max(0.5, lower_mass), 2),
                "upper_floor_heat_loss": round(loss * upper_ratio, 4),
                "lower_floor_heat_loss": round(loss * lower_ratio, 4),
                "upper_floor_area_ratio": round(upper_ratio, 2),
                "radiator_power_fraction": round(
                    setup_heat_share(upper_ratio, preset.upper_emitter, preset.lower_emitter), 2
                ),
            }
        )

    result["heating_response_hours"] = round(response_hours(preset), 2)
    return result


def preset_from_config(
    answers: Mapping[str, Any], current: Mapping[str, Any]
) -> BuildingPreset:
    """The questionnaire's preset for ``answers`` on the configuration ``current``.

    ``two_zone`` is the canonical predicate's verdict on the configuration in
    force (R9 D14-s2-01) -- the rule ``ThermalParameters.from_config``
    applies -- never a proxy read of one zone key. An unanswered question, or
    one posted blank, falls to the preset's own default: named here rather
    than left to ``validate``, because a reader outside ``config_flow`` has
    to state what absence means. ``config_flow._ABSENT_FALLBACKS`` pairs each
    key with the same value, and ``tests/config_flow_steps.py``'s absent-key
    proof reads the two against each other.
    """
    return BuildingPreset(
        structure=answers.get(CONF_BUILDING_STRUCTURE, STRUCTURE_TIMBER_SLAB),
        era=answers.get(CONF_BUILDING_ERA, ERA_1980_2005),
        foundation=answers.get(CONF_BUILDING_FOUNDATION, FOUNDATION_NONE),
        heated_area_m2=finite_float(answers.get(CONF_HEATED_AREA), DEFAULT_HEATED_AREA),
        upper_emitter=answers.get(CONF_UPPER_EMITTER, EMITTER_RADIATORS),
        lower_emitter=answers.get(CONF_LOWER_EMITTER, EMITTER_FLOOR),
        upper_area_ratio=EntryConfig.from_mapping(current).upper_floor_area_ratio,
        two_zone=two_zone_from_config(current),
    ).validate()


def setup_floors(params: ThermalParameters, config: Mapping[str, Any]) -> dict[str, Any]:
    """The ``params`` fields the setup wrote before the model knew each floor's emitters, as it now reads them.

    The share is the upper floor's part of the heat (:func:`emitters.upper_heat_share`). An upper slab's
    mass, which :func:`derive` puts in that floor's air, leaves it only where the stored figure is
    :func:`derive`'s own: a mass the user typed is kept."""
    answers = (params.upper_floor_emitter, params.lower_floor_emitter)
    if not params.two_zone_enabled or params.nzone_active or None in answers:
        return {}
    preset, air = preset_from_config(config, config), params.upper_floor_thermal_mass
    if preset.upper_emitter == EMITTER_FLOOR and air == derive(preset)["upper_floor_thermal_mass"]:
        air -= _EMITTER_SLAB_MASS_PER_M2 * preset.heated_area_m2 * preset.upper_area_ratio
    return {
        "heated_area_m2": preset.heated_area_m2, "upper_floor_thermal_mass": air,
        "radiator_power_fraction": upper_heat_share(params.radiator_power_fraction, preset.upper_area_ratio, answers),
    }


#: The house grade's slope in log loss ratio: a pre-1960 house
#: at 1.5x the typical pre-1960 loss grades 35, inside #2816's asked 30-40.
_GRADE_SLOPE = 1.5
#: 0 is reserved for no data (#2816), so a measured house never rounds onto it.
_GRADE_FLOOR = 1.0


def house_grade(
    params: ThermalParameters, scale: float, config: Mapping[str, Any]
) -> tuple[float, list[dict[str, Any]]]:
    """The house grade (#65, #2816) and the drivers that account for it.

    The loss ratio is the model's envelope loss (W/K) against the loss
    ``derive`` gives the configured type, era, foundation and area,
    corrected for thermal mass: the learner identifies the time constant
    ``mass / loss``, so a loss read off a mass unlike the typical one is
    rescaled by ``typical_mass / mass``. The ratio is therefore
    ``typical_tau / tau``, and its log is the sum of three drivers: the
    configured loss against typical, the learned correction (``scale``),
    and the mass correction. The grade is ``100 / (1 + ratio ** slope)``:
    50 at typical, above for tighter, below for leakier, never 0. Each
    driver's ``points`` is its log share of the distance from 50, so the
    points sum to ``grade - 50``.

    There is deliberately no driver for an unconfigured building era: an
    absent era grades exactly as the form's default era, which the entry's
    absent-key contract states (``config_flow._ABSENT_FALLBACKS``) and
    ``tests/config_flow_steps.py`` proves, so the two cases are one and
    there is nothing to disclose. A read that told them apart would fail
    that proof; the grade says so here rather than in a driver.
    """
    # With the answers beside the figures, so both houses keep the same mass in the same stores.
    answers = {key: config.get(key) for key in (CONF_HEATED_AREA, CONF_UPPER_EMITTER, CONF_LOWER_EMITTER)}
    typical = params.from_config({**answers, **derive(preset_from_config(config, config))})
    logs = {
        "loss_vs_typical": math.log(params.house_heat_loss_base / typical.house_heat_loss_base),
        "learned_heat_loss": math.log(scale),
        "thermal_mass": math.log(
            typical.envelope_thermal_mass / params.envelope_thermal_mass
        ),
    }
    total = sum(logs.values())
    grade = max(100.0 / (1.0 + math.exp(_GRADE_SLOPE * total)), _GRADE_FLOOR)
    return grade, [
        {"code": code, "points": (grade - 50.0) * value / total if total else 0.0}
        for code, value in logs.items()
    ]


def response_hours(preset: BuildingPreset) -> float:
    """How long the heating system takes to move the room temperature.

    This bounds how far the optimizer can usefully shift load and how
    quickly it can recover from a setback. A slow emitter makes pre-heating
    both more valuable and more necessary, which is why it is derived and
    published rather than left implicit in the thermal masses.
    """
    preset = preset.validate()
    if not preset.two_zone:
        return _EMITTER_RESPONSE_HOURS[preset.lower_emitter]
    upper = _EMITTER_RESPONSE_HOURS[preset.upper_emitter]
    lower = _EMITTER_RESPONSE_HOURS[preset.lower_emitter]
    ratio = preset.upper_area_ratio
    return upper * ratio + lower * (1.0 - ratio)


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
