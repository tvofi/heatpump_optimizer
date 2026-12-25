"""The zone editor's answers, and the zone groups they describe.

A household knows a zone's rooms, its floor area, what heats it and how warm it
should be. ``ZoneAnswer`` is that, and ``build_groups`` derives the rest of each
``ZoneGroupSpec`` from the house's own model. The setup assistant answers the
same questions with rooms by number, so no entity id leaves the installation.

Pure: no Home Assistant import and no state.
"""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import replace
from itertools import combinations
from typing import TYPE_CHECKING, Any, Final, NamedTuple

from .const import (
    CONF_COMFORT_TEMP_DAY,
    CONF_COMFORT_TEMP_NIGHT,
    CONF_MAX_TEMP,
    CONF_MIN_TEMP,
    DEFAULT_COMFORT_TEMP_DAY,
    DEFAULT_COMFORT_TEMP_NIGHT,
    DEFAULT_MAX_TEMP,
    DEFAULT_MIN_TEMP,
    ROOM_SOURCE_ZONE_BOTH,
    finite_float,
)
from .entry_config import EntryConfig
from .zone_groups import (
    ZONE_GROUPS_MAX,
    ZoneGroupSpec,
    serialize_zone_groups,
    validate_zone_groups_payload,
)

if TYPE_CHECKING:
    from .thermal_model import ThermalParameters

EMITTER_NONE: Final = "none"
EMITTER_KINDS: Final = ("direct", "slab", EMITTER_NONE)
#: Floor area, m². Only the zones' proportions reach the model.
AREA_M2: Final = (1.0, 1000.0)
#: Heat loss per m² against the rest of the house.
LOSS_FACTOR: Final = (0.1, 5.0)
#: A store room or a cellar is held far below what a living room allows.
TARGET_C: Final = (5.0, 28.0)
LABEL_MAX_CHARS: Final = 40


class ZoneAnswer(NamedTuple):
    """One zone as the household describes it; ``group_id`` is None for a new one."""

    label: str
    rooms: tuple[str, ...] = ()
    emitter: str = "direct"
    area_m2: float = 20.0
    loss_factor: float = 1.0
    day_c: float | None = None
    night_c: float | None = None
    group_id: str | None = None


def stored_groups(config: Mapping[str, Any]) -> tuple[ZoneGroupSpec, ...]:
    """The groups ``config`` stores, or () where it stores none a load would use."""
    return EntryConfig.from_mapping(config).zone_groups


def configured_rooms(config: Mapping[str, Any]) -> tuple[str, ...]:
    """The room thermometers a zone may hold, in their stored order."""
    return EntryConfig.from_mapping(config).room_temperature_entities


def answers_of(config: Mapping[str, Any]) -> tuple[ZoneAnswer, ...]:
    """The stored groups as answers, without the rooms no longer configured."""
    rooms = configured_rooms(config)
    return tuple(
        ZoneAnswer(
            label=group.label,
            rooms=tuple(room for room in group.rooms if room in rooms),
            emitter=group.emitter_kind if group.emitter_share > 0.0 else EMITTER_NONE,
            area_m2=group.area_share,
            loss_factor=round(group.ua_share / group.area_share, 4),
            day_c=group.comfort_day_c,
            night_c=group.comfort_night_c,
            group_id=group.group_id,
        )
        for group in stored_groups(config)
    )


def answer_problem(answer: ZoneAnswer, others: Sequence[ZoneAnswer]) -> tuple[str, str] | None:
    """The field and error key refusing ``answer`` beside the ``others``, or None.

    A zone with no emitter is warmed only through its neighbours, so held at the
    house's own target it has the plan overheat every other zone to reach it.
    """
    if not answer.label.strip():
        return "label", "zone_label_needed"
    if any(answer.label.strip().casefold() == other.label.strip().casefold() for other in others):
        return "label", "zone_label_taken"
    if {room for other in others for room in other.rooms} & set(answer.rooms):
        return "rooms", "zone_room_taken"
    if answer.emitter == EMITTER_NONE and answer.day_c is None:
        return "day_c", "zone_target_needed"
    if answer.night_c is not None and answer.day_c is None:
        return "day_c", "zone_night_needs_day"
    if answer.night_c is not None and answer.day_c is not None and answer.night_c > answer.day_c:
        return "night_c", "zone_night_above_day"
    return None


def _slug(label: str, taken: set[str]) -> str:
    """A new group's id from its label, unlike every id in ``taken``."""
    plain = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode().lower()
    stem = re.sub(r"[^a-z0-9]+", "_", plain).strip("_")[:28].rstrip("_") or "zone"
    names = (stem, *(f"{stem}_{number}" for number in range(2, ZONE_GROUPS_MAX + 2)))
    return next(name for name in names if name not in taken)


def _comfort(answer: ZoneAnswer, before: ZoneGroupSpec | None, config: Mapping[str, Any]) -> dict[str, Any]:
    """A zone's four comfort temperatures: the house's own band, moved to its target.

    A zone without an emitter keeps the house's own highest temperature. Its
    neighbours warm it whatever its target, so a lower one has the plan let the
    heated rooms go cold to cool it.
    """
    day = answer.day_c
    night = day if answer.night_c is None else answer.night_c
    if day is None or night is None:
        return dict.fromkeys(("comfort_day_c", "comfort_night_c", "comfort_min_c", "comfort_max_c"))
    heated = answer.emitter != EMITTER_NONE
    if before is not None and (before.comfort_day_c, before.comfort_night_c, before.emitter_share > 0.0) == (day, night, heated):
        return {}

    def house(key: str, default: float) -> float:
        value = finite_float(config.get(key))
        return default if value is None else value

    below = house(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT) - house(CONF_MIN_TEMP, DEFAULT_MIN_TEMP)
    top = house(CONF_MAX_TEMP, DEFAULT_MAX_TEMP)
    above = top - house(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY)
    return {
        "comfort_day_c": day,
        "comfort_night_c": night,
        "comfort_min_c": min(day, night) - max(0.0, below),
        "comfort_max_c": max(day, night) + max(0.0, above) if heated else max(day, night, top),
    }


def _ids(answers: Sequence[ZoneAnswer], stored: Mapping[str, ZoneGroupSpec]) -> list[str]:
    """Each answer's group id: the stored one it edits, else a new one from its label.

    Never ``ROOM_SOURCE_ZONE_BOTH``, stored or new: a room source reads that
    name as every zone, so it could not name such a group.
    """
    taken = {ROOM_SOURCE_ZONE_BOTH, *stored}
    ids: list[str] = []
    for answer in answers:
        held = answer.group_id
        keeps = held is not None and held in stored and held != ROOM_SOURCE_ZONE_BOTH
        ids.append(held if held is not None and keeps else _slug(answer.label, taken))
        taken.add(ids[-1])
    return ids


def _adjacency(ids: Sequence[str], answers: Sequence[ZoneAnswer], conductance: float) -> dict[str, tuple[tuple[str, float], ...]]:
    """The house's one inter-zone conductance over the pairs of zones, by the
    product of their areas: two zones get exactly the two-floor model's."""
    weights = {
        (one, other): a.area_m2 * b.area_m2
        for (one, a), (other, b) in combinations(zip(ids, answers, strict=True), 2)
    }
    total = sum(weights.values())
    return {
        group_id: tuple(
            (other, conductance * weight / total) for (one, other), weight in weights.items() if one == group_id
        )
        for group_id in ids
    }


def _air_mass(house: ThermalParameters) -> float:
    if house.two_zone_enabled:
        return house.upper_floor_thermal_mass + house.lower_floor_thermal_mass
    return house.room_thermal_mass


def _emitter(answer: ZoneAnswer, slab_area: float, house: ThermalParameters) -> dict[str, Any]:
    """The fields that say what heats the zone; the house's slab is split over the slab zones."""
    loss = answer.area_m2 * answer.loss_factor
    if answer.emitter != "slab":
        return {
            "emitter_kind": "direct", "emitter_share": 0.0 if answer.emitter == EMITTER_NONE else loss,
            "slab_mass_kwh_per_k": 0.0, "slab_transfer_kw_per_k": 0.0,
        }
    part = answer.area_m2 / slab_area
    return {
        "emitter_kind": "slab", "emitter_share": loss,
        "slab_mass_kwh_per_k": house.slab_thermal_mass * part,
        "slab_transfer_kw_per_k": house.slab_heat_transfer * part,
    }


def _solar_share(answer: ZoneAnswer, before: ZoneGroupSpec | None) -> float:
    """The zone's sun, by floor area unless something stored another share."""
    if before is None or before.solar_share == before.area_share:
        return answer.area_m2
    return before.solar_share


def build_groups(
    answers: Sequence[ZoneAnswer], config: Mapping[str, Any], house: ThermalParameters
) -> list[dict[str, Any]]:
    """``answers`` as the list ``CONF_ZONE_GROUPS`` stores, or ``ValueError``.

    The house's air mass and slab are split by floor area and its heat by heat
    loss. What no answer covers (the actuation slot, a zone's own sensor, its
    exposure) stays as stored.
    """
    stored = {group.group_id: group for group in stored_groups(config)}
    ids = _ids(answers, stored)
    adjacency = _adjacency(ids, answers, house.inter_zone_transfer)
    area = sum(answer.area_m2 for answer in answers)
    slab_area = sum(answer.area_m2 for answer in answers if answer.emitter == "slab")
    befores = [stored.get(answer.group_id or "") for answer in answers]
    groups = [
        replace(
            before or ZoneGroupSpec(group_id=group_id, label=""),
            group_id=group_id,
            label=answer.label.strip(),
            rooms=answer.rooms,
            thermal_mass_kwh_per_k=_air_mass(house) * answer.area_m2 / area,
            ua_share=answer.area_m2 * answer.loss_factor,
            area_share=answer.area_m2,
            solar_share=_solar_share(answer, before),
            adjacency=adjacency[group_id],
            bypasses_valve=False,  # the plant's, read with the entry
            **_emitter(answer, slab_area, house),
            **_comfort(answer, before, config),
        )
        for group_id, answer, before in zip(ids, answers, befores, strict=True)
    ]
    payload = serialize_zone_groups(groups)
    validate_zone_groups_payload(
        payload, wood_tank=house.wood_tank_configured, room_entities=configured_rooms(config))
    return payload


# -- the assistant's form of the same answers --------------------------------


def suggestion_of(config: Mapping[str, Any]) -> list[dict[str, Any]] | None:
    """The stored zones as an assistant sees them, or None where none is stored.

    A zone and its rooms are numbers: a label or an entity id may name a person.
    """
    rooms = configured_rooms(config)
    zones = [
        {
            "zone": number,
            "rooms": [rooms.index(room) + 1 for room in answer.rooms],
            "emitter": answer.emitter,
            "area_m2": answer.area_m2,
            "loss_factor": answer.loss_factor,
            **({"day_c": answer.day_c} if answer.day_c is not None else {}),
            **({"night_c": answer.night_c} if answer.night_c is not None else {}),
        }
        for number, answer in enumerate(answers_of(config), 1)
    ]
    return zones or None


_SUGGESTED_KEYS: Final = frozenset(
    {"zone", "label", "rooms", "emitter", "area_m2", "loss_factor", "day_c", "night_c"}
)
#: The range of each number a suggested zone may carry.
SUGGESTED_RANGES: Final = {
    "area_m2": AREA_M2, "loss_factor": LOSS_FACTOR, "day_c": TARGET_C, "night_c": TARGET_C,
}


def _whole(value: Any, highest: int, name: str) -> int:
    if type(value) is not int or not 1 <= value <= highest:
        raise ValueError(f"{name} is not a number from 1 to {highest}")
    return value


def _suggested_figures(item: Mapping[str, Any]) -> dict[str, float]:
    figures: dict[str, float] = {}
    for key, (low, high) in SUGGESTED_RANGES.items():
        if key not in item:
            continue
        value = item[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
            raise ValueError(f"{key} is not a number from {low:g} to {high:g}")
        figures[key] = float(value)
    return figures


def _suggested_rooms(numbers: Any, rooms: Sequence[str]) -> tuple[str, ...]:
    if not isinstance(numbers, list):
        raise ValueError("rooms is not a list")
    places = [_whole(number, len(rooms), "a room") for number in numbers]
    if len(set(places)) != len(places):
        raise ValueError("a room is named twice")
    return tuple(rooms[place - 1] for place in places)


def _one_suggested(item: Any, known: Sequence[ZoneAnswer], rooms: Sequence[str]) -> ZoneAnswer:
    if not isinstance(item, Mapping) or not set(item) <= _SUGGESTED_KEYS or "area_m2" not in item:
        raise ValueError(f"a zone needs area_m2 and takes only {', '.join(sorted(_SUGGESTED_KEYS))}")
    emitter = item.get("emitter", "direct")
    if emitter not in EMITTER_KINDS:
        raise ValueError(f"emitter is none of {', '.join(EMITTER_KINDS)}")
    held = known[_whole(item["zone"], len(known), "zone") - 1] if "zone" in item else None
    label = item.get("label", held.label if held else None)
    if not isinstance(label, str) or not label.isprintable() or len(label) > LABEL_MAX_CHARS:
        raise ValueError(f"label is not a name of at most {LABEL_MAX_CHARS} characters")
    return ZoneAnswer(
        label=label, rooms=_suggested_rooms(item.get("rooms", []), rooms), emitter=emitter,
        group_id=held.group_id if held else None, **_suggested_figures(item),
    )


def suggested_answers(value: Any, config: Mapping[str, Any]) -> tuple[ZoneAnswer, ...]:
    """An assistant's zones as answers to this installation, or ``ValueError`` naming what is wrong."""
    if not isinstance(value, list) or not 1 <= len(value) <= ZONE_GROUPS_MAX:
        raise ValueError(f"the zones are not a list of 1 to {ZONE_GROUPS_MAX}")
    known, rooms = answers_of(config), configured_rooms(config)
    answers = tuple(_one_suggested(item, known, rooms) for item in value)
    kept = [answer.group_id for answer in answers if answer.group_id]
    if len(set(kept)) != len(kept):
        raise ValueError("a zone is named twice")
    for index, answer in enumerate(answers):
        if problem := answer_problem(answer, answers[:index]):
            raise ValueError(f"zone {index + 1}: {problem[1].removeprefix('zone_').replace('_', ' ')}")
    if all(answer.emitter == EMITTER_NONE for answer in answers):
        raise ValueError("no zone has an emitter")
    return answers
