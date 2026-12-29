"""Pure model for the guided 1-room opt-in zone wizard and actuator bindings.

Translates household answers into ``CONF_ZONE_GROUPS`` payloads carrying
optional ``ZoneActuationSlot`` records. Newly bound TRVs/valves always default
to ``"monitor"`` (Observe / Shadow, E7) until a single-room group satisfies
E8 (not behind a throttling valve) and C9 (flow share or bypass room when no
store tank is present) and the user opts into Live (``"climate"``) mode.
Stored ``"valve"`` slots are displayed as Observe / Shadow and preserved
byte-for-byte on save (C3).

Pure: no Home Assistant import and no state.
"""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any, Final, Literal, NamedTuple

from . import mixing_valve
from .const import (
    CONF_DHW_SETPOINT_ENTITY,
    CONF_MIXING_VALVE_MODE,
    CONF_MIXING_VALVE_TARGET_ENTITY,
    CONF_MIXING_VALVE_WRITE_ENTITY,
    CONF_SPACE_SETPOINT_ENTITY,
    ROOM_SOURCE_ZONE_BOTH,
)
from .entry_config import EntryConfig
from .zone_groups import (
    ZONE_GROUPS_MAX,
    ZoneActuationSlot,
    ZoneGroupSpec,
    serialize_zone_groups,
    validate_zone_groups_payload,
)

if TYPE_CHECKING:
    from .thermal_model import ThermalParameters

EMITTER_NONE: Final = "none"
EMITTER_KINDS: Final = ("direct", "slab", EMITTER_NONE)
CONTROL_MODE_MONITOR: Final = "monitor"
CONTROL_MODE_CLIMATE: Final = "climate"
CONTROL_MODE_VALVE: Final = "valve"
CONTROL_CHOICES: Final = (CONTROL_MODE_MONITOR, CONTROL_MODE_CLIMATE)
#: E7 shadow gate window: 7 of the last 10 days must confirm ceiling gain.
SHADOW_REQUIRED_DAYS: Final = 7
SHADOW_WINDOW_DAYS: Final = 10
#: Floor area, m². Only the zones' proportions reach the model.
AREA_M2: Final = (1.0, 1000.0)
#: Heat loss per m² against the rest of the house.
LOSS_FACTOR: Final = (0.1, 5.0)
#: A store room or cellar may be held well below living-room targets.
TARGET_C: Final = (5.0, 28.0)
FLOW_SHARE_PCT: Final = (0.0, 100.0)
LABEL_MAX_CHARS: Final = 40
_DEFAULT_SLAB_MASS_KWH_PER_K: Final = 2.0
_DEFAULT_SLAB_TRANSFER_KW_PER_K: Final = 0.5
_FORBIDDEN_ENTITY_KEYS: Final = (
    CONF_SPACE_SETPOINT_ENTITY,
    CONF_DHW_SETPOINT_ENTITY,
    CONF_MIXING_VALVE_TARGET_ENTITY,
    CONF_MIXING_VALVE_WRITE_ENTITY,
)


class ZoneAnswer(NamedTuple):
    """One zone as edited by the wizard; ``group_id`` is ``None`` for a new zone."""

    label: str
    rooms: tuple[str, ...] = ()
    emitter: str = "direct"
    area_m2: float = 20.0
    loss_factor: float = 1.0
    day_c: float | None = None
    night_c: float | None = None
    group_id: str | None = None
    sensor_entity: str | None = None
    bypasses_valve: bool = False
    climate_entity: str | None = None
    valve_entity: str | None = None
    control_mode: str = CONTROL_MODE_MONITOR
    min_flow_share_pct: float = 0.0
    graduate_to_live: bool = False
    preserved_slot: ZoneActuationSlot | None = None


def stored_groups(config: Mapping[str, Any]) -> tuple[ZoneGroupSpec, ...]:
    """The groups ``config`` stores, or ``()`` where none is stored or valid."""
    return EntryConfig.from_mapping(config).zone_groups


def configured_rooms(config: Mapping[str, Any]) -> tuple[str, ...]:
    """The room thermometers a zone may hold, in their stored order."""
    return EntryConfig.from_mapping(config).room_temperature_entities


def plant_throttled(config: Mapping[str, Any]) -> bool:
    """Whether E8 gates live room control because a throttling mixing valve is active."""
    raw = config.get(CONF_MIXING_VALVE_MODE)
    return mixing_valve.is_throttling(raw if isinstance(raw, str) else None)


def plant_c9_required(config: Mapping[str, Any], house: ThermalParameters) -> bool:
    """Whether C9 hydraulic minimum-flow shares apply (unvalved / non-store plant)."""
    return not house.buffer_is_store and not plant_throttled(config)


def forbidden_actuators(config: Mapping[str, Any], *, own_climate_entity: str | None = None) -> frozenset[str]:
    """Entities that must never be bound as a room thermostat or valve actuator."""
    out = {str(config[k]) for k in _FORBIDDEN_ENTITY_KEYS if isinstance(config.get(k), str) and config[k]}
    if own_climate_entity:
        out.add(own_climate_entity)
    return frozenset(out)


def default_climate_for_room(room_entities: Sequence[str], chosen: str | None) -> str | None:
    """Suggest a single room's own ``climate.*`` entity when no climate override is set."""
    if chosen:
        return chosen
    if len(room_entities) == 1 and room_entities[0].startswith("climate."):
        return room_entities[0]
    return None


def answers_of(config: Mapping[str, Any]) -> tuple[ZoneAnswer, ...]:
    """Stored groups as wizard answers, preserving any stored ``ZoneActuationSlot``."""
    rooms = configured_rooms(config)
    out: list[ZoneAnswer] = []
    for group in stored_groups(config):
        slot = group.actuation_slot
        out.append(
            ZoneAnswer(
                label=group.label,
                rooms=tuple(room for room in group.rooms if room in rooms),
                emitter=group.emitter_kind if group.emitter_share > 0.0 else EMITTER_NONE,
                area_m2=group.area_share,
                loss_factor=round(group.ua_share / group.area_share, 4),
                day_c=group.comfort_day_c,
                night_c=group.comfort_night_c,
                group_id=group.group_id,
                sensor_entity=group.sensor_entity,
                bypasses_valve=group.bypasses_valve,
                climate_entity=slot.climate_entity if slot else None,
                valve_entity=slot.valve_entity if slot else None,
                control_mode=slot.control_mode if slot else CONTROL_MODE_MONITOR,
                min_flow_share_pct=round(slot.min_flow_share * 100.0, 2) if slot else 0.0,
                graduate_to_live=bool(slot and slot.control_mode == CONTROL_MODE_CLIMATE),
                preserved_slot=slot,
            )
        )
    return tuple(out)


def split_group_answers(answers: Sequence[ZoneAnswer], at: int) -> tuple[ZoneAnswer, ...]:
    """Split a multi-room group at ``at`` into 1-room groups, keeping the first id/history."""
    from .entry_config import rooms_to_zone_groups

    target = answers[at]
    if len(target.rooms) <= 1:
        return tuple(answers)
    taken = {a.label.casefold() for a in answers}
    seeded = rooms_to_zone_groups(target.rooms)
    pieces: list[ZoneAnswer] = []
    for idx, (room, spec) in enumerate(zip(target.rooms, seeded)):
        if idx == 0:
            pieces.append(target._replace(rooms=(room,), control_mode=CONTROL_MODE_MONITOR, graduate_to_live=False))
            continue
        stem = spec.label or f"Room {idx + 1}"
        label = next(
            cand for cand in (stem, *(f"{stem} {n}" for n in range(2, ZONE_GROUPS_MAX + 2)))
            if cand.casefold() not in taken
        )[:LABEL_MAX_CHARS]
        taken.add(label.casefold())
        pieces.append(
            ZoneAnswer(
                label=label,
                rooms=(room,),
                emitter=target.emitter,
                area_m2=round(max(AREA_M2[0], target.area_m2 / len(target.rooms)), 2),
                loss_factor=target.loss_factor,
                day_c=target.day_c,
                night_c=target.night_c,
                bypasses_valve=target.bypasses_valve,
                climate_entity=room if room.startswith("climate.") else None,
                control_mode=CONTROL_MODE_MONITOR,
            )
        )
    return (*answers[:at], *pieces, *answers[at + 1:])


def control_readiness_reason(
    answer: ZoneAnswer, config: Mapping[str, Any], *, c9_required: bool
) -> str:
    """Return the C10/D12 readiness code for one zone answer."""
    if len(answer.rooms) > 1:
        return "multi_room_group"
    if answer.preserved_slot is not None and answer.preserved_slot.control_mode == CONTROL_MODE_VALVE:
        return "monitor_only"
    if answer.valve_entity and not answer.climate_entity:
        return "monitor_only"
    if not answer.climate_entity:
        return "not_selected"
    if plant_throttled(config):
        return "throttled_valve"
    if c9_required and not answer.bypasses_valve and answer.min_flow_share_pct <= 0.0:
        return "no_flow_share"
    if answer.control_mode == CONTROL_MODE_CLIMATE and answer.graduate_to_live:
        return "live"
    return "watching"


def _entity_binding_problem(
    answer: ZoneAnswer, others: Sequence[ZoneAnswer], forbidden: frozenset[str]
) -> tuple[str, str] | None:
    for field, entity in (("climate", answer.climate_entity), ("valve", answer.valve_entity)):
        if not entity:
            continue
        if entity in forbidden:
            return field, f"zone_{field}_forbidden"
        if any(getattr(other, f"{field}_entity") == entity for other in others):
            return field, f"zone_{field}_taken"
    return None


def _live_mode_problem(
    answer: ZoneAnswer, config: Mapping[str, Any], *, c9_required: bool
) -> tuple[str, str] | None:
    if len(answer.rooms) != 1:
        return "control_mode", "multi_room_group"
    if not answer.climate_entity:
        return "climate", "zone_climate_needed"
    if plant_throttled(config):
        return "control_mode", "throttled_valve"
    if c9_required and not answer.bypasses_valve and answer.min_flow_share_pct <= 0.0:
        return "min_flow_share_pct", "no_flow_share"
    if not answer.graduate_to_live:
        return "graduate_live", "zone_graduate_confirm"
    return None


def _actuator_problem(
    answer: ZoneAnswer,
    others: Sequence[ZoneAnswer],
    config: Mapping[str, Any],
    *,
    c9_required: bool,
    wood_tank: bool,
    forbidden: frozenset[str],
) -> tuple[str, str] | None:
    if wood_tank and answer.bypasses_valve:
        return "bypasses_valve", "zone_bypass_wood_tank"
    if not FLOW_SHARE_PCT[0] <= answer.min_flow_share_pct <= FLOW_SHARE_PCT[1]:
        return "min_flow_share_pct", "zone_flow_share_range"
    if err := _entity_binding_problem(answer, others, forbidden):
        return err
    if answer.control_mode != CONTROL_MODE_CLIMATE:
        return None
    return _live_mode_problem(answer, config, c9_required=c9_required)


def answer_problem(
    answer: ZoneAnswer,
    others: Sequence[ZoneAnswer],
    *,
    config: Mapping[str, Any] = {},
    c9_required: bool = False,
    wood_tank: bool = False,
    forbidden: frozenset[str] = frozenset(),
) -> tuple[str, str] | None:
    """The field suffix and error key refusing ``answer`` beside ``others``, or ``None``."""
    stripped = answer.label.strip()
    if not stripped:
        return "label", "zone_label_needed"
    if any(stripped.casefold() == other.label.strip().casefold() for other in others):
        return "label", "zone_label_taken"
    if {room for other in others for room in other.rooms} & set(answer.rooms):
        return "rooms", "zone_room_taken"
    if answer.emitter == EMITTER_NONE and answer.day_c is None:
        return "day_c", "zone_target_needed"
    if answer.night_c is not None and answer.day_c is None:
        return "day_c", "zone_night_needs_day"
    if answer.night_c is not None and answer.day_c is not None and answer.night_c > answer.day_c:
        return "night_c", "zone_night_above_day"
    return _actuator_problem(
        answer, others, config, c9_required=c9_required, wood_tank=wood_tank, forbidden=forbidden
    )


def _slug(label: str, taken: set[str]) -> str:
    plain = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode().lower()
    stem = re.sub(r"[^a-z0-9]+", "_", plain).strip("_")[:28].rstrip("_") or "zone"
    return next(
        name for name in (stem, *(f"{stem}_{n}" for n in range(2, ZONE_GROUPS_MAX + 2)))
        if name not in taken
    )


def _ids(answers: Sequence[ZoneAnswer], stored: Mapping[str, ZoneGroupSpec]) -> list[str]:
    taken = {ROOM_SOURCE_ZONE_BOTH, *stored}
    ids: list[str] = []
    for answer in answers:
        held = answer.group_id
        keeps = held is not None and held in stored and held != ROOM_SOURCE_ZONE_BOTH
        gid = held if held is not None and keeps else _slug(answer.label, taken)
        ids.append(gid)
        taken.add(gid)
    return ids


def _slot_for_answer(answer: ZoneAnswer, before: ZoneGroupSpec | None) -> ZoneActuationSlot | None:
    """Build or preserve ``ZoneActuationSlot``; stored ``"valve"`` slots survive byte-for-byte."""
    prev = answer.preserved_slot or (before.actuation_slot if before is not None else None)
    if prev is not None and prev.control_mode == CONTROL_MODE_VALVE and answer.control_mode != CONTROL_MODE_CLIMATE:
        # C3: keep stored "valve" slot untouched byte-for-byte when UI displays Observe / Shadow.
        return prev
    if not answer.climate_entity and not answer.valve_entity and prev is None:
        return None
    mode: Literal["monitor", "climate", "valve"] = (
        CONTROL_MODE_CLIMATE
        if answer.control_mode == CONTROL_MODE_CLIMATE and answer.graduate_to_live and answer.climate_entity
        else CONTROL_MODE_MONITOR
    )
    base = prev or ZoneActuationSlot()
    return replace(
        base,
        climate_entity=answer.climate_entity,
        valve_entity=answer.valve_entity,
        control_mode=mode,
        min_flow_share=round(max(0.0, min(1.0, answer.min_flow_share_pct / 100.0)), 4),
    )


def _slab_fields(
    answer: ZoneAnswer, before: ZoneGroupSpec | None, house: ThermalParameters, total_area: float
) -> tuple[float, float]:
    if answer.emitter != "slab":
        return 0.0, 0.0
    share = answer.area_m2 / total_area
    mass = (
        before.slab_mass_kwh_per_k if before and before.slab_mass_kwh_per_k > 0.0
        else max(0.1, round(house.slab_thermal_mass * share, 3) or _DEFAULT_SLAB_MASS_KWH_PER_K)
    )
    transfer = (
        before.slab_transfer_kw_per_k if before and before.slab_transfer_kw_per_k > 0.0
        else max(0.05, round(house.slab_heat_transfer_floored * share, 3) or _DEFAULT_SLAB_TRANSFER_KW_PER_K)
    )
    return mass, transfer


def build_groups(
    answers: Sequence[ZoneAnswer], config: Mapping[str, Any], house: ThermalParameters
) -> list[dict[str, Any]]:
    """Serialize validated ``answers`` as ``CONF_ZONE_GROUPS`` payload, or raise ``ValueError``."""
    stored = {group.group_id: group for group in stored_groups(config)}
    ids = _ids(answers, stored)
    total_area = sum(a.area_m2 for a in answers) or 1.0
    groups: list[ZoneGroupSpec] = []
    for group_id, answer in zip(ids, answers, strict=True):
        before = stored.get(answer.group_id or "")
        slab_mass, slab_transfer = _slab_fields(answer, before, house, total_area)
        solar = (
            before.solar_share if before is not None and before.solar_share != before.area_share
            else answer.area_m2
        )
        groups.append(
            replace(
                before or ZoneGroupSpec(group_id=group_id, label=""),
                group_id=group_id,
                label=answer.label.strip(),
                rooms=answer.rooms,
                ua_share=answer.area_m2 * answer.loss_factor,
                area_share=answer.area_m2,
                solar_share=solar,
                emitter_kind="slab" if answer.emitter == "slab" else "direct",
                slab_mass_kwh_per_k=slab_mass,
                slab_transfer_kw_per_k=slab_transfer,
                emitter_share=0.0 if answer.emitter == EMITTER_NONE else answer.area_m2 * answer.loss_factor,
                sensor_entity=answer.sensor_entity,
                bypasses_valve=answer.bypasses_valve,
                comfort_day_c=answer.day_c,
                comfort_night_c=answer.night_c,
                comfort_min_c=None,
                comfort_max_c=None,
                actuation_slot=_slot_for_answer(answer, before),
            )
        )
    payload = serialize_zone_groups(groups)
    validate_zone_groups_payload(
        payload, wood_tank=house.wood_tank_configured, room_entities=configured_rooms(config)
    )
    return payload


_SUGGESTED_KEYS: Final = frozenset({
    "zone", "label", "rooms", "emitter", "area_m2", "loss_factor", "day_c", "night_c", "climate_entity",
})
SUGGESTED_RANGES: Final = {
    "area_m2": AREA_M2, "loss_factor": LOSS_FACTOR, "day_c": TARGET_C, "night_c": TARGET_C,
}


def _whole(value: Any, highest: int, name: str) -> int:
    if type(value) is not int or not 1 <= value <= highest:
        raise ValueError(f"{name} is not a number from 1 to {highest}")
    return value


def _suggested_rooms(numbers: Any, rooms: Sequence[str]) -> tuple[str, ...]:
    if not isinstance(numbers, list):
        raise ValueError("rooms is not a list")
    places = [_whole(number, len(rooms), "a room") for number in numbers]
    if len(set(places)) != len(places):
        raise ValueError("a room is named twice")
    return tuple(rooms[place - 1] for place in places)


def _one_suggested(item: Any, idx: int, rooms: Sequence[str]) -> ZoneAnswer:
    if not isinstance(item, Mapping) or not set(item) <= _SUGGESTED_KEYS or "area_m2" not in item:
        raise ValueError(f"zone {idx}: invalid keys or missing area_m2")
    emitter = str(item.get("emitter", "direct"))
    if emitter not in EMITTER_KINDS:
        raise ValueError(f"zone {idx}: unknown emitter {emitter}")
    figures: dict[str, float] = {}
    for key, (lo, hi) in SUGGESTED_RANGES.items():
        if key not in item:
            continue
        val = item[key]
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not lo <= val <= hi:
            raise ValueError(f"zone {idx}: {key} outside {lo:g} to {hi:g}")
        figures[key] = float(val)
    room_ids = _suggested_rooms(item.get("rooms", []), rooms) if "rooms" in item else ()
    climate = item.get("climate_entity")
    if climate is not None and (not isinstance(climate, str) or not climate.startswith("climate.")):
        raise ValueError(f"zone {idx}: climate_entity must be a climate entity")
    return ZoneAnswer(
        label=str(item.get("label", f"Zone {idx}")).strip()[:LABEL_MAX_CHARS],
        rooms=room_ids,
        emitter=emitter,
        area_m2=figures["area_m2"],
        loss_factor=figures.get("loss_factor", 1.0),
        day_c=figures.get("day_c"),
        night_c=figures.get("night_c"),
        climate_entity=climate,
        control_mode=CONTROL_MODE_MONITOR,
    )


def suggested_answers(raw: Any, config: Mapping[str, Any]) -> tuple[ZoneAnswer, ...]:
    """Parse assistant-proposed zones; may suggest a climate entity, never ``"climate"`` mode."""
    if not isinstance(raw, list) or not 1 <= len(raw) <= ZONE_GROUPS_MAX:
        raise ValueError(f"zone_groups is not a list of 1 to {ZONE_GROUPS_MAX}")
    rooms = configured_rooms(config)
    return tuple(_one_suggested(item, idx, rooms) for idx, item in enumerate(raw, 1))
