"""The quick-setup path's answer-to-config mapping.

The full initial wizard is eleven pages. Only two answers are genuinely
required — a price source (a Tibber token, or a price entity) and a weather
entity — so a new user who stops
after the first two screens already has a working entry with shipped defaults
(``finish_setup``'s "finish now"). What that minimal path cannot know is what
the house *is*: how many zones, whether there is a buffer store, a DHW tank,
a wood furnace with its own tank, and what the building is made of. Those are
the answers that change the thermal model from "a plausible prior" into "this
house", and they are exactly the answers ``presets.py`` already derives physics
from.

This module turns the quick-setup page's handful of yes/no answers plus the
building questionnaire into the config keys the coordinator reads. It writes
only existing keys (no new option keys), it is the *only* place that maps a
question to a key, and it stays free of Home Assistant imports like
``presets``, ``modbus_prefill`` and ``device_prefill`` so ``tests/features.py``
can drive it directly.

Two of the questions have no boolean flag in the model, and the mapping states
the convention rather than hiding it:

* "Buffer tank" — the integration always models a buffer; what the question
  means is *is it a store*. That is derived, not configured: a buffer is a
  store only when its volume reaches ``BUFFER_STORE_MIN_VOLUME``. "yes" writes a
  store-sized volume, "no" leaves the shipped small default (not a store).
* "Wood buffer tank" — a second tank only enters the two-tank physics when
  ``wood_furnace_on`` holds and a top/bottom probe entity is present, which is
  why the page asks for the probes beside the question. "yes" records the tank
  volume and the probes; neither is the model's whole gate: the plan uses the
  two-tank variant only on a throttling mixing valve
  (``ThermalParameters.topology_layout``), which this page does not set, and
  the pump stands down for the fire only under the external-heat detection
  switch, which it does not set either (D17-s2-03; the page text says both).

The zone answer is written as the explicit override (``two_zone_mode``), never
by adding or removing the two-zone presence keys, because the latter is exactly
the trap the options flow defends against (a fresh entry's voluptuous defaults
silently flipping a 1-zone house to 2-zone).
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Any, Final

from . import presets
from .comfort_band import combi_store_keys
from .const import (
    BUFFER_STORE_MIN_VOLUME,
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_BUFFER_TANK_VOLUME,
    CONF_BUILDING_ERA,
    CONF_BUILDING_FOUNDATION,
    CONF_BUILDING_PRESET_ENABLED,
    CONF_BUILDING_STRUCTURE,
    CONF_COMBI_STORE,
    CONF_DHW_ENABLED,
    CONF_DHW_TEMP_ENTITY,
    CONF_DHW_WINDOWS,
    CONF_HEATED_AREA,
    CONF_LOWER_EMITTER,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_TWO_ZONE_MODE,
    CONF_UPPER_EMITTER,
    CONF_WOOD_FURNACE_ENABLED,
    CONF_WOOD_TANK_BOTTOM_ENTITY,
    CONF_WOOD_TANK_TOP_ENTITY,
    CONF_WOOD_TANK_VOLUME,
    DEFAULT_BUFFER_TANK_VOLUME,
    DEFAULT_HEATED_AREA,
    DEFAULT_UPPER_FLOOR_AREA_RATIO,
    DEFAULT_WOOD_TANK_VOLUME,
    TWO_ZONE_MODE_AUTO,
    TWO_ZONE_MODE_OFF,
    TWO_ZONE_MODE_ON,
    finite_float,
)
from .thermal_model import dhw_enabled_from_config, two_zone_from_config
from .wood_fuel import wood_furnace_on

#: The quick-setup form's transient fields. These are *questions*, not option
#: keys — the keys below would collide with real option names if spelled as
#: such, so they are named for what the user is asked.
FIELD_TWO_ZONE: Final = "two_zone"
FIELD_BUFFER_TANK: Final = "buffer_tank"
FIELD_DHW_TANK: Final = "dhw_tank"
FIELD_WOOD_FURNACE: Final = "wood_furnace"
FIELD_WOOD_BUFFER_TANK: Final = "wood_buffer_tank"

#: The volume "buffer tank: yes" writes, in litres. Store-sized — above
#: ``BUFFER_STORE_MIN_VOLUME`` (100 L) — but not an assumption about a specific
#: house; the user refines it on the building page. Kept here rather than in
#: ``const.py`` so the quick-setup mapping is self-contained, like ``presets``
#: own tables.
QUICK_SETUP_BUFFER_VOLUME: Final = 500.0

#: The five questions, in the order the page asks them.
FIELD_QUESTIONS: Final = (
    FIELD_TWO_ZONE,
    FIELD_BUFFER_TANK,
    FIELD_DHW_TANK,
    FIELD_WOOD_FURNACE,
    FIELD_WOOD_BUFFER_TANK,
)

#: The wood tank's probe pickers, asked beside its question.
WOOD_PROBES: Final = (CONF_WOOD_TANK_TOP_ENTITY, CONF_WOOD_TANK_BOTTOM_ENTITY)

#: The questions' shipped answers — ONE source, read by the fresh form's
#: defaults, by the Configure form's suggestions for questions nothing answers,
#: and by :func:`derive`'s own fallbacks, so the three can never disagree.
#: v6.6.5 carried the same values inline in each place; #1273 is what happened
#: the one time a caller (the Configure page) fed them back without knowing
#: they were answers.
SHIPPED_ANSWERS: Final[dict[str, bool]] = {
    FIELD_TWO_ZONE: False,
    FIELD_BUFFER_TANK: False,
    FIELD_DHW_TANK: True,
    FIELD_WOOD_FURNACE: False,
    FIELD_WOOD_BUFFER_TANK: False,
}


#: The settings that answer a question by being there, picked before the page or on it.
_ANSWERED_BY: Final[dict[str, tuple[str, ...]]] = {
    FIELD_TWO_ZONE: (CONF_LOWER_FLOOR_TEMP_ENTITY,),
    FIELD_BUFFER_TANK: (CONF_BUFFER_TANK_TEMP_ENTITY,),
    FIELD_DHW_TANK: (CONF_DHW_TEMP_ENTITY, CONF_DHW_WINDOWS),
    FIELD_WOOD_FURNACE: WOOD_PROBES,
    FIELD_WOOD_BUFFER_TANK: WOOD_PROBES,
}


def proposed_answers(chosen: Mapping[str, Any]) -> dict[str, str]:
    """The questions the chosen settings answer with yes, each with the value that does. The page shows them; only its submit writes."""
    return {field: str(chosen[found]) for field, keys in _ANSWERED_BY.items() if (found := next((key for key in keys if chosen.get(key)), None))}


def stored_answers(current: Mapping[str, Any]) -> dict[str, bool]:
    """The five questions' answers as an existing entry records them (#1258).

    The REVERSE of ``derive``, question by question, and honest about what
    the config actually says: an answer the entry carries comes back as that
    answer, and a question the entry has never answered is ABSENT — never a
    guessed False — so the Configure page can leave it at its shipped default
    for the user to answer and an untouched submit cannot turn "never
    answered" into "answered no" underneath them. That absence is what
    #1273's nightly-ha red hinged on: re-deriving an existing entry with the
    shipped answers flipped its two-zone mode off.

    What each question leaves behind, read back:

    * two zones — the explicit ``two_zone_mode`` override, when it is the
      on/off value ``derive`` writes (``auto`` is not an answer; the page
      shows what the model runs for it, :func:`suggested_answers`);
    * buffer tank — a stored ``buffer_tank_volume``: a store-sized volume is
      the "yes" the question writes, anything smaller is a recorded "no";
    * DHW tank / wood furnace — the flags ``derive`` always writes;
    * wood buffer tank — the two probes or a stored tank volume say "yes";
      a "no" over them stores them as None (:func:`changed_answers`), and an
      entry without any of them is unrecorded.
    """
    answers: dict[str, bool] = {}
    # The default names the absent value exactly (``auto``), which the
    # absent-fallback proof reads: absent and default are the same state, an
    # entry that never chose is not recorded as having chosen either way.
    mode = current.get(CONF_TWO_ZONE_MODE, TWO_ZONE_MODE_AUTO)
    if mode in (TWO_ZONE_MODE_ON, TWO_ZONE_MODE_OFF):
        answers[FIELD_TWO_ZONE] = mode == TWO_ZONE_MODE_ON
    volume = finite_float(current.get(CONF_BUFFER_TANK_VOLUME))
    if volume is not None:
        answers[FIELD_BUFFER_TANK] = volume >= BUFFER_STORE_MIN_VOLUME
    if current.get(CONF_DHW_ENABLED) is not None:
        answers[FIELD_DHW_TANK] = bool(current.get(CONF_DHW_ENABLED))
    if current.get(CONF_WOOD_FURNACE_ENABLED) is not None:
        answers[FIELD_WOOD_FURNACE] = bool(current.get(CONF_WOOD_FURNACE_ENABLED))
    if (
        current.get(CONF_WOOD_TANK_TOP_ENTITY)
        or current.get(CONF_WOOD_TANK_BOTTOM_ENTITY)
        or current.get(CONF_WOOD_TANK_VOLUME) is not None
    ):
        answers[FIELD_WOOD_BUFFER_TANK] = True
    return answers


def suggested_answers(current: Mapping[str, Any]) -> dict[str, bool]:
    """What the Configure page suggests: the entry's own answer, what the model
    runs, else the shipped one.

    Zones, hot water and the wood furnace run without an answer, on the
    presence of their keys (``two_zone_from_config``,
    ``dhw_enabled_from_config``, ``wood_furnace_on``), so a question never
    answered suggests that. The page suggested the shipped answer there, and
    the next change to any other question stored it: a house with no hot water
    got a planned tank, a two-zone house one zone, a furnace was off (#4442).
    """
    return {
        **SHIPPED_ANSWERS,
        FIELD_TWO_ZONE: two_zone_from_config(current),
        FIELD_DHW_TANK: dhw_enabled_from_config(current),
        FIELD_WOOD_FURNACE: wood_furnace_on(current),
        **stored_answers(current),
    }


def changed_answers(answers: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, Any]:
    """The keys of each answer that differs from what the entry says, written
    even at a shipped default (D17-s1-04, #4442).

    An answer the entry already gives writes nothing, so a volume refined on
    the building page survives a change to another question, and an unasked
    "no" to hot water is not stored over a tank sensor assigned later. A
    changed one is stored either way: "no" to a wood tank clears its volume
    and its probes, because each of them reads back as "yes"
    (:func:`stored_answers`). A probe the page showed and ``answers`` leaves
    out is cleared; a "yes" left with no probe and no volume records the volume.
    """
    said = suggested_answers(current)
    answer = {field: bool(answers.get(field, SHIPPED_ANSWERS[field])) for field in FIELD_QUESTIONS}
    written = _wood_tank_keys(answer[FIELD_WOOD_BUFFER_TANK], said[FIELD_WOOD_BUFFER_TANK], answers, current)
    if answer[FIELD_DHW_TANK] != said[FIELD_DHW_TANK]:
        written[CONF_DHW_ENABLED] = answer[FIELD_DHW_TANK]
    if answer[FIELD_BUFFER_TANK] != said[FIELD_BUFFER_TANK]:
        written[CONF_BUFFER_TANK_VOLUME] = (
            QUICK_SETUP_BUFFER_VOLUME if answer[FIELD_BUFFER_TANK] else DEFAULT_BUFFER_TANK_VOLUME
        )
    return written


def _wood_tank_keys(
    tank: bool, said: bool, answers: Mapping[str, Any], current: Mapping[str, Any]
) -> dict[str, Any]:
    """:func:`changed_answers` for the wood tank: its volume and its probes."""
    if said and not tank:
        return {key: None for key in (CONF_WOOD_TANK_VOLUME, *WOOD_PROBES) if current.get(key) is not None}
    written = {key: None for key in WOOD_PROBES if current.get(key) is not None and not answers.get(key)}
    recorded = current.get(CONF_WOOD_TANK_VOLUME) is not None or any(answers.get(key) for key in WOOD_PROBES)
    if tank and not (said and recorded):
        return {**written, CONF_WOOD_TANK_VOLUME: DEFAULT_WOOD_TANK_VOLUME}
    return written


def _configure_baseline(current: Mapping[str, Any], questionnaire: Mapping[str, Any]) -> dict[str, Any]:
    """Every value the Configure page suggests over ``current``."""
    return {
        **suggested_answers(current),
        **{key: current.get(key, default) for key, default in questionnaire.items()},
        **{key: current[key] for key in WOOD_PROBES if current.get(key)},
    }


def reanswer(
    submitted: Mapping[str, Any],
    current: Mapping[str, Any],
    questionnaire: Mapping[str, Any],
    same: Callable[[Any, Any], bool],
) -> tuple[dict[str, Any], dict[str, Any]] | None:
    """What a submit of the Configure page writes over ``current``: the derived
    keys, and the changed answers to store as given (:func:`changed_answers`).

    ``questionnaire`` is the building questions' shipped answers.
    ``None`` when the submit says nothing the page did not already suggest
    (#1273), judged by ``same``: an untouched page writes nothing. A field a
    bare post leaves out is unchanged, but a probe missing from a post that
    answers a question is one the user cleared.
    """
    shown = _configure_baseline(current, questionnaire)
    answered = any(field in submitted for field in FIELD_QUESTIONS)
    cleared = {key for key in WOOD_PROBES if answered and not submitted.get(key)}
    answers = {key: value for key, value in {**shown, **submitted}.items() if key not in cleared}
    if answers.keys() == shown.keys() and all(same(answers[key], shown[key]) for key in shown):
        return None
    changed = changed_answers(answers, current)
    derived = derive(answers, current)
    if CONF_DHW_ENABLED not in changed:
        del derived[CONF_DHW_ENABLED]
    return derived, changed


def _combi_store(answers: Mapping[str, Any]) -> dict[str, Any]:
    """The keys of a tank that serves the rooms and the taps, with the valve it is used through."""
    store = combi_store_keys(answers.get(CONF_COMBI_STORE))
    valve = answers.get(CONF_MIXING_VALVE_MODE)
    return {**store, **({CONF_MIXING_VALVE_MODE: valve} if store and valve else {})}


def derive(
    answers: Mapping[str, Any], current: Mapping[str, Any] = MappingProxyType({})
) -> dict[str, Any]:
    """Turn the quick-setup answers into config keys.

    ``answers`` is the page's flattened ``user_input``: the transient
    :data:`FIELD_*` booleans plus the building-questionnaire keys
    (``building_structure``, ``building_era``, ``building_foundation``,
    ``heated_area_m2``, ``upper_floor_emitter``, ``lower_floor_emitter``).

    ``current`` is what the entry already stores, empty on a fresh install.

    Returns the config-key dict to merge into the entry's setup data. The
    tanks have no flag, so :func:`changed_answers` writes them only where the
    answer changed; every other question writes its key on each answer.
    """
    two_zone = bool(answers.get(FIELD_TWO_ZONE, SHIPPED_ANSWERS[FIELD_TWO_ZONE]))
    structure = answers.get(CONF_BUILDING_STRUCTURE, presets.STRUCTURE_TIMBER_SLAB)
    era = answers.get(CONF_BUILDING_ERA, presets.ERA_1980_2005)
    foundation = answers.get(CONF_BUILDING_FOUNDATION, presets.FOUNDATION_NONE)
    heated_area = finite_float(answers.get(CONF_HEATED_AREA), DEFAULT_HEATED_AREA)
    upper_emitter = answers.get(CONF_UPPER_EMITTER, presets.EMITTER_RADIATORS)
    lower_emitter = answers.get(CONF_LOWER_EMITTER, presets.EMITTER_FLOOR)
    wood_tank = bool(answers.get(FIELD_WOOD_BUFFER_TANK, SHIPPED_ANSWERS[FIELD_WOOD_BUFFER_TANK]))

    preset = presets.BuildingPreset(
        structure=structure,
        era=era,
        foundation=foundation,
        heated_area_m2=heated_area,
        upper_emitter=upper_emitter,
        lower_emitter=lower_emitter,
        upper_area_ratio=DEFAULT_UPPER_FLOOR_AREA_RATIO,
        two_zone=two_zone,
    )
    derived = presets.derive(preset)
    # Informational only; not a thermal parameter and rejected by the model.
    derived.pop("heating_response_hours", None)

    return {
        # The explicit override, never zone-key presence: a fresh entry has no
        # zone keys, and adding them is what silently flips a house to 2-zone.
        CONF_TWO_ZONE_MODE: TWO_ZONE_MODE_ON if two_zone else TWO_ZONE_MODE_OFF,
        CONF_DHW_ENABLED: bool(
            answers.get(FIELD_DHW_TANK, SHIPPED_ANSWERS[FIELD_DHW_TANK])
        ),
        CONF_WOOD_FURNACE_ENABLED: bool(
            answers.get(FIELD_WOOD_FURNACE, SHIPPED_ANSWERS[FIELD_WOOD_FURNACE])
        ),
        CONF_BUILDING_PRESET_ENABLED: True,
        CONF_BUILDING_STRUCTURE: structure,
        CONF_BUILDING_ERA: era,
        CONF_BUILDING_FOUNDATION: foundation,
        CONF_HEATED_AREA: heated_area,
        CONF_UPPER_EMITTER: upper_emitter,
        CONF_LOWER_EMITTER: lower_emitter,
        # A probe is part of the two-tank model's gate (with a throttling
        # valve, set in Options), so they are written whenever the user
        # picked them for a tank the house has; the volume alone changes
        # nothing. Over a "no" they would read back as "yes" (D12-s3-73).
        **{key: answers[key] for key in WOOD_PROBES if wood_tank and answers.get(key)},
        **_combi_store(answers),
        **changed_answers(answers, current),
        **derived,
    }
