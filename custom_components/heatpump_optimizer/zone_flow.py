"""Guided 1-room opt-in zone groups editor for the config and options flows.

Defaults every newly bound thermostat or valve to Observe / Shadow (``"monitor"``,
E7) so the optimizer measures ceiling gain before writing any TRV setpoint. A
1-room group can opt into Live mode (``"climate"``) once E8 (not behind a
throttling mixing valve) and C9 (flow share or bypass room when no store tank is
present) are satisfied. Stored ``"valve"`` slots are displayed as Observe / Shadow
and kept byte-for-byte on save (C3).
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Final

import voluptuous as vol

from homeassistant.config_entries import OptionsFlow
from homeassistant.helpers import entity_registry as er, selector

from . import quick_setup, rooms
from .const import (
    AFTER_SAVE_CLOSE,
    CONF_AFTER_SAVE,
    CONF_ROOM_TEMPERATURE_ENTITIES,
    CONF_TWO_ZONE_MODE,
    CONF_ZONE_GROUPS,
    TWO_ZONE_MODE_OFF,
    TWO_ZONE_MODE_ON,
)
from .thermal_model import ThermalParameters
from .zone_answers import (
    AREA_M2,
    CONTROL_CHOICES,
    CONTROL_MODE_CLIMATE,
    CONTROL_MODE_MONITOR,
    CONTROL_MODE_VALVE,
    EMITTER_KINDS,
    FLOW_SHARE_PCT,
    LABEL_MAX_CHARS,
    LOSS_FACTOR,
    SHADOW_REQUIRED_DAYS,
    SHADOW_WINDOW_DAYS,
    TARGET_C,
    ZoneAnswer,
    answer_problem,
    answers_of,
    build_groups,
    configured_rooms,
    control_readiness_reason,
    default_climate_for_room,
    forbidden_actuators,
    plant_c9_required,
    plant_throttled,
    split_group_answers,
    stored_groups,
    suggested_answers,
)
from .zone_groups import ZONE_GROUPS_MAX

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlowResult

FIELD_PICK: Final = "zone_pick"
PICK_ADD: Final = "add"
PICK_DONE: Final = "done"
PICK_CLEAR: Final = "clear"
#: Transient checkbox on the initial wizard's zones page; never stored.
FIELD_EDITOR: Final = "zone_editor"

FIELD_LABEL: Final = "zone_label"
FIELD_ROOMS: Final = "zone_rooms"
FIELD_EMITTER: Final = "zone_emitter"
FIELD_AREA: Final = "zone_area_m2"
FIELD_LOSS: Final = "zone_loss_factor"
FIELD_DAY: Final = "zone_day_c"
FIELD_NIGHT: Final = "zone_night_c"
FIELD_SENSOR: Final = "zone_sensor"
FIELD_BYPASS: Final = "zone_bypasses_valve"
FIELD_CLIMATE: Final = "zone_climate"
FIELD_VALVE: Final = "zone_valve"
FIELD_CONTROL_MODE: Final = "zone_control_mode"
FIELD_FLOW_SHARE: Final = "zone_min_flow_share_pct"
FIELD_GRADUATE: Final = "zone_graduate_live"
FIELD_SPLIT: Final = "zone_split"
FIELD_REMOVE: Final = "zone_remove"


def _box(bounds: tuple[float, float], unit: str | None = None) -> selector.NumberSelector:
    config: selector.NumberSelectorConfig = {
        "min": bounds[0], "max": bounds[1], "step": "any", "mode": selector.NumberSelectorMode.BOX,
    }
    if unit is not None:
        config["unit_of_measurement"] = unit
    return selector.NumberSelector(config)


def _answer_values(answer: ZoneAnswer) -> dict[str, Any]:
    shown_mode = (
        CONTROL_MODE_MONITOR if answer.control_mode == CONTROL_MODE_VALVE else answer.control_mode
    )
    return {
        FIELD_LABEL: answer.label,
        FIELD_ROOMS: list(answer.rooms),
        FIELD_EMITTER: answer.emitter,
        FIELD_AREA: answer.area_m2,
        FIELD_LOSS: answer.loss_factor,
        FIELD_DAY: answer.day_c,
        FIELD_NIGHT: answer.night_c,
        FIELD_SENSOR: answer.sensor_entity,
        FIELD_BYPASS: answer.bypasses_valve,
        FIELD_CLIMATE: default_climate_for_room(answer.rooms, answer.climate_entity),
        FIELD_VALVE: answer.valve_entity,
        FIELD_CONTROL_MODE: shown_mode,
        FIELD_FLOW_SHARE: answer.min_flow_share_pct,
        FIELD_GRADUATE: answer.graduate_to_live,
    }


def _zone_line(answer: ZoneAnswer, config: Mapping[str, Any], c9_required: bool) -> str:
    parts = [f"{answer.area_m2:g} m²"]
    if answer.day_c is not None:
        night = "" if answer.night_c is None else f" / {answer.night_c:g}"
        parts.append(f"{answer.day_c:g}{night} °C")
    if answer.bypasses_valve:
        parts.append("bypass")
    reason = control_readiness_reason(answer, config, c9_required=c9_required)
    parts.append(reason)
    return f"- **{answer.label}**: {', '.join(parts)}"


def _control_note(
    room_count: int,
    config: Mapping[str, Any],
    *,
    c9_required: bool,
    preserved_valve: bool,
) -> str:
    if room_count > 1:
        return "Multi-room group: split into 1-room groups to enable per-room control (the first group keeps its id and history)."
    notes = [
        f"New thermostats default to Observe / Shadow (E7: {SHADOW_REQUIRED_DAYS} of {SHADOW_WINDOW_DAYS} days confirming ceiling gain before live writes)."
    ]
    if preserved_valve:
        notes.append("Stored valve slot is shown as Observe / Shadow and kept byte-for-byte until fail-open valves are confirmed (C3).")
    if plant_throttled(config):
        notes.append("Gated (throttled_valve, E8): live writes stay paused behind a throttling mixing valve.")
    elif c9_required:
        notes.append("C9 minimum flow: set a flow-share % or declare this room as a bypass loop before graduating to Live mode.")
    return " ".join(notes)


def _own_climate_entity(flow: Any) -> str | None:
    entry = getattr(flow, "_entry", None)
    hass = getattr(flow, "hass", None)
    entry_id = getattr(entry, "entry_id", None)
    if hass is None or not isinstance(entry_id, str):
        return None
    registry = er.async_get(hass)
    for item in er.async_entries_for_config_entry(registry, entry_id):
        if item.domain == "climate":
            return item.entity_id
    return None


def _parse_optional_str(value: Any) -> str | None:
    return value if isinstance(value, str) and value else None


def _submitted_answer(user_input: Mapping[str, Any], before: ZoneAnswer) -> ZoneAnswer:
    raw_rooms = tuple(str(r) for r in (user_input.get(FIELD_ROOMS) or ()))
    raw_climate = _parse_optional_str(user_input.get(FIELD_CLIMATE))
    climate = raw_climate if raw_climate is not None else (
        default_climate_for_room(raw_rooms, None) if FIELD_CLIMATE not in user_input else None
    )
    valve = _parse_optional_str(user_input.get(FIELD_VALVE)) if FIELD_VALVE in user_input else before.valve_entity
    sensor = _parse_optional_str(user_input.get(FIELD_SENSOR)) if FIELD_SENSOR in user_input else before.sensor_entity
    bypasses = bool(user_input.get(FIELD_BYPASS, before.bypasses_valve))
    raw_mode = str(user_input.get(FIELD_CONTROL_MODE, CONTROL_MODE_MONITOR))
    if before.preserved_slot is not None and before.preserved_slot.control_mode == CONTROL_MODE_VALVE and raw_mode != CONTROL_MODE_CLIMATE:
        mode = CONTROL_MODE_VALVE
    else:
        mode = raw_mode if raw_mode in CONTROL_CHOICES else CONTROL_MODE_MONITOR
    share_pct = float(user_input.get(FIELD_FLOW_SHARE, before.min_flow_share_pct))
    graduate = bool(user_input.get(FIELD_GRADUATE, False)) if mode == CONTROL_MODE_CLIMATE else False
    return ZoneAnswer(
        label=str(user_input.get(FIELD_LABEL, "")).strip(),
        rooms=raw_rooms,
        emitter=str(user_input.get(FIELD_EMITTER, before.emitter)),
        area_m2=float(user_input.get(FIELD_AREA, before.area_m2)),
        loss_factor=float(user_input.get(FIELD_LOSS, before.loss_factor)),
        day_c=user_input.get(FIELD_DAY),
        night_c=user_input.get(FIELD_NIGHT),
        group_id=before.group_id,
        sensor_entity=sensor,
        bypasses_valve=bypasses,
        climate_entity=climate,
        valve_entity=valve,
        control_mode=mode,
        min_flow_share_pct=share_pct,
        graduate_to_live=graduate,
        preserved_slot=before.preserved_slot,
    )


class ZoneEditor:
    """One open flow's draft of the zone groups; subclasses supply config read/write."""

    def __init__(self, flow: Any) -> None:
        self.flow = flow
        self.draft: tuple[ZoneAnswer, ...] | None = None
        self.at: int | None = None

    def config(self) -> Mapping[str, Any]:
        raise NotImplementedError

    def form(self, fields: dict[Any, Any]) -> vol.Schema:
        return vol.Schema(fields)

    def extra(self, typed: list[str] | None) -> dict[Any, Any]:
        return {}

    async def finish(self, write: dict[str, Any], user_input: Mapping[str, Any]) -> ConfigFlowResult:
        raise NotImplementedError

    def _ensure_draft(self) -> tuple[ZoneAnswer, ...]:
        if self.draft is None:
            self.draft = answers_of(self.config())
        return self.draft

    def overview(
        self, errors: dict[str, str] | None = None, typed_rooms: list[str] | None = None
    ) -> ConfigFlowResult:
        draft = self._ensure_draft()
        config = self.config()
        c9_required = plant_c9_required(config, ThermalParameters.from_config(config))
        options: list[selector.SelectOptionDict] = [
            {"value": str(i), "label": zone.label} for i, zone in enumerate(draft)
        ]
        if len(draft) < ZONE_GROUPS_MAX:
            options.append({"value": PICK_ADD, "label": "Add zone"})
        options.append({"value": PICK_DONE, "label": "Save zones"})
        if draft:
            options.append({"value": PICK_CLEAR, "label": "Remove all zones"})
        fields: dict[Any, Any] = {
            **self.extra(typed_rooms),
            vol.Required(FIELD_PICK, default=PICK_DONE): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=options, translation_key=FIELD_PICK, mode=selector.SelectSelectorMode.DROPDOWN
                )
            ),
        }
        zones_text = "\n".join(_zone_line(z, config, c9_required) for z in draft) or "- None configured yet."
        result: ConfigFlowResult = self.flow.async_show_form(
            step_id="zone_groups",
            errors=errors or {},
            description_placeholders={"zones": zones_text},
            data_schema=self.form(fields),
        )
        return result

    async def groups(self, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        if user_input is None:
            return self.overview()
        draft = self._ensure_draft()
        pick = user_input.get(FIELD_PICK, PICK_DONE)
        if pick == PICK_ADD:
            self.at = None
            return self.group(None)
        if pick == PICK_CLEAR:
            self.draft = ()
            return await self.finish({CONF_ZONE_GROUPS: None}, user_input)
        if pick == PICK_DONE:
            config = self.config()
            if not draft:
                return await self.finish({CONF_ZONE_GROUPS: None} if config.get(CONF_ZONE_GROUPS) else {}, user_input)
            house = ThermalParameters.from_config(config)
            try:
                payload = build_groups(draft, config, house)
            except ValueError:
                return self.overview({"base": "zone_groups_refused"})
            return await self.finish({CONF_ZONE_GROUPS: payload}, user_input)
        if isinstance(pick, str) and pick.isdigit() and (idx := int(pick)) < len(draft):
            self.at = idx
            return self.group(None)
        return self.overview()

    def group(self, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        draft = self._ensure_draft()
        at = self.at
        before = ZoneAnswer(label="") if at is None else draft[at]
        others = tuple(zone for idx, zone in enumerate(draft) if idx != at)
        if user_input is None:
            return self._one(_answer_values(before), others, before)
        if user_input.get(FIELD_REMOVE):
            self.draft = others
            return self.overview()
        if user_input.get(FIELD_SPLIT) and at is not None and len(before.rooms) > 1:
            self.draft = split_group_answers(draft, at)
            return self.overview()
        answer = _submitted_answer(user_input, before)
        config = self.config()
        house = ThermalParameters.from_config(config)
        problem = (
            ("label", "zone_label_too_long")
            if len(answer.label) > LABEL_MAX_CHARS
            else answer_problem(
                answer,
                others,
                config=config,
                c9_required=plant_c9_required(config, house),
                wood_tank=house.wood_tank_configured,
                forbidden=forbidden_actuators(config, own_climate_entity=_own_climate_entity(self.flow)),
            )
        )
        if problem is not None:
            return self._one(user_input, others, before, {f"zone_{problem[0]}": problem[1]})
        self.draft = (*draft, answer) if at is None else (*draft[:at], answer, *draft[at + 1:])
        return self.overview()

    def _one(
        self,
        values: Mapping[str, Any],
        others: tuple[ZoneAnswer, ...],
        before: ZoneAnswer,
        errors: dict[str, str] | None = None,
    ) -> ConfigFlowResult:
        config = self.config()
        house = ThermalParameters.from_config(config)
        c9_required = plant_c9_required(config, house)
        taken = {room for zone in others for room in zone.rooms}
        free = [room for room in configured_rooms(config) if room not in taken]
        selected_rooms = tuple(str(r) for r in (values.get(FIELD_ROOMS) or ()))

        def suggested(key: str) -> vol.Optional:
            val = values.get(key)
            return vol.Optional(key, description={"suggested_value": val} if val not in (None, "", []) else None)

        label = values.get(FIELD_LABEL)
        defaults = ZoneAnswer(label="")
        fields: dict[Any, Any] = {
            vol.Required(FIELD_LABEL, description={"suggested_value": label} if label else None): str,
        }
        if free:
            fields[suggested(FIELD_ROOMS)] = selector.EntitySelector(
                selector.EntitySelectorConfig(include_entities=free, multiple=True)
            )
        fields[vol.Required(FIELD_EMITTER, default=values.get(FIELD_EMITTER, "direct"))] = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=list(EMITTER_KINDS), translation_key=FIELD_EMITTER, mode=selector.SelectSelectorMode.DROPDOWN
            )
        )
        fields[vol.Required(FIELD_AREA, default=values.get(FIELD_AREA, defaults.area_m2))] = _box(AREA_M2, "m²")
        fields[vol.Required(FIELD_LOSS, default=values.get(FIELD_LOSS, defaults.loss_factor))] = _box(LOSS_FACTOR)
        fields[suggested(FIELD_DAY)] = _box(TARGET_C, "°C")
        fields[suggested(FIELD_NIGHT)] = _box(TARGET_C, "°C")
        fields[suggested(FIELD_SENSOR)] = selector.EntitySelector(
            selector.EntitySelectorConfig(domain=["sensor"], device_class=["temperature"])
        )
        fields[vol.Optional(FIELD_BYPASS, default=bool(values.get(FIELD_BYPASS, False)))] = selector.BooleanSelector()
        if len(selected_rooms) > 1:
            fields[vol.Optional(FIELD_SPLIT, default=False)] = selector.BooleanSelector()
        else:
            fields[suggested(FIELD_CLIMATE)] = selector.EntitySelector(
                selector.EntitySelectorConfig(domain=["climate"])
            )
            fields[suggested(FIELD_VALVE)] = selector.EntitySelector(
                selector.EntitySelectorConfig(domain=["number", "switch"])
            )
            fields[vol.Required(FIELD_CONTROL_MODE, default=values.get(FIELD_CONTROL_MODE, CONTROL_MODE_MONITOR))] = selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=list(CONTROL_CHOICES), translation_key=FIELD_CONTROL_MODE, mode=selector.SelectSelectorMode.DROPDOWN
                )
            )
            if c9_required:
                fields[vol.Optional(FIELD_FLOW_SHARE, default=float(values.get(FIELD_FLOW_SHARE, 0.0)))] = _box(FLOW_SHARE_PCT, "%")
            fields[vol.Optional(FIELD_GRADUATE, default=bool(values.get(FIELD_GRADUATE, False)))] = selector.BooleanSelector()
        if self.at is not None:
            fields[vol.Optional(FIELD_REMOVE, default=False)] = selector.BooleanSelector()
        note = _control_note(
            len(selected_rooms),
            config,
            c9_required=c9_required,
            preserved_valve=before.preserved_slot is not None and before.preserved_slot.control_mode == CONTROL_MODE_VALVE,
        )
        result: ConfigFlowResult = self.flow.async_show_form(
            step_id="zone_group",
            errors=errors or {},
            description_placeholders={"control_note": note},
            data_schema=vol.Schema(fields),
        )
        return result


class _SetupEditor(ZoneEditor):
    """Over the initial wizard's accumulating ``_data``."""

    def config(self) -> Mapping[str, Any]:
        data: dict[str, Any] = self.flow._data
        return data

    def extra(self, typed: list[str] | None) -> dict[Any, Any]:
        chosen = list(configured_rooms(self.config())) if typed is None else typed
        return {
            vol.Optional(CONF_ROOM_TEMPERATURE_ENTITIES, description={"suggested_value": chosen}): self.flow._zone_rooms_widget,
        }

    async def groups(self, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        if user_input is not None:
            chosen = list(user_input.get(CONF_ROOM_TEMPERATURE_ENTITIES, []))
            if len(chosen) > rooms.ROOMS_MAX:
                return self.overview({CONF_ROOM_TEMPERATURE_ENTITIES: "too_many_rooms"}, chosen)
            if chosen:
                self.flow._data[CONF_ROOM_TEMPERATURE_ENTITIES] = chosen
            else:
                self.flow._data.pop(CONF_ROOM_TEMPERATURE_ENTITIES, None)
            if self.draft is not None:
                self.draft = tuple(
                    zone._replace(rooms=tuple(room for room in zone.rooms if room in chosen))
                    for zone in self.draft
                )
        return await super().groups(user_input)

    async def finish(self, write: dict[str, Any], user_input: Mapping[str, Any]) -> ConfigFlowResult:
        for key, value in write.items():
            if value is None:
                self.flow._data.pop(key, None)
            else:
                self.flow._data[key] = value
        result: ConfigFlowResult = await self.flow.async_step_dhw()
        return result


class _OptionsEditor(ZoneEditor):
    """Over an existing config entry's effective configuration."""

    def config(self) -> Mapping[str, Any]:
        current: dict[str, Any] = self.flow._current
        return current

    def form(self, fields: dict[Any, Any]) -> vol.Schema:
        schema: vol.Schema = self.flow._assistant_ctx.options_schema(fields)
        return schema

    async def finish(self, write: dict[str, Any], user_input: Mapping[str, Any]) -> ConfigFlowResult:
        routing = {key: value for key, value in user_input.items() if key == CONF_AFTER_SAVE}
        result: ConfigFlowResult
        if write:
            result = await self.flow._save_or_menu({**write, **routing}, "zone_groups")
        elif routing.get(CONF_AFTER_SAVE) == AFTER_SAVE_CLOSE:
            result = self.flow._save({})
        else:
            result = await self.flow._parent_menu("zone_groups")
        return result


def _editor(flow: Any) -> ZoneEditor:
    editor: ZoneEditor | None = getattr(flow, "_zone_editor", None)
    if editor is None:
        kind = _OptionsEditor if isinstance(flow, OptionsFlow) else _SetupEditor
        editor = flow._zone_editor = kind(flow)
    return editor


async def groups_step(flow: Any, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
    """``async_step_zone_groups`` of either flow."""
    return await _editor(flow).groups(user_input)


async def zone_group_step(flow: Any, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
    """``async_step_zone_group`` of either flow."""
    return _editor(flow).group(user_input)


async def zones_submitted(flow: Any, user_input: dict[str, Any]) -> ConfigFlowResult:
    """The initial wizard's zones page: save two-zone choice, then open the zone editor if requested."""
    answers = dict(user_input)
    editor = answers.pop(FIELD_EDITOR, False)
    if quick_setup.FIELD_TWO_ZONE in answers:
        answers[CONF_TWO_ZONE_MODE] = (
            TWO_ZONE_MODE_ON if answers.pop(quick_setup.FIELD_TWO_ZONE) else TWO_ZONE_MODE_OFF
        )
    flow._data.update(answers)
    result: ConfigFlowResult = await (flow.async_step_zone_groups() if editor else flow.async_step_dhw())
    return result


def superseded(key: str, config: Mapping[str, Any]) -> bool:
    """Whether stored zone groups override ``key``."""
    return key in (CONF_TWO_ZONE_MODE, quick_setup.FIELD_TWO_ZONE) and bool(stored_groups(config))


async def save_suggested(
    flow: Any, step: str, flat: dict[str, Any], stored: dict[str, Any]
) -> tuple[dict[str, str], dict[str, Any]]:
    """Validate assistant-suggested zone groups, always keeping ``control_mode`` in Observe / Shadow."""
    try:
        answers = suggested_answers(flat[CONF_ZONE_GROUPS], stored)
        groups = build_groups(answers, stored, ThermalParameters.from_config(stored))
    except ValueError:
        return {"base": "zone_groups_refused"}, flat
    return {}, {CONF_ZONE_GROUPS: groups}
