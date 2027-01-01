"""The zone-group editor of the setup and options flows.

Two pages shared by both: the list of zones (``zone_groups``) and the one-zone
form (``zone_group``). The list is edited as a draft of
``zone_answers.ZoneAnswer`` and written only when finished. Each open flow
holds one editor; the flow classes take the step functions below as methods.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Final

from homeassistant.config_entries import OptionsFlow
from homeassistant.helpers import selector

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
from .schema_lib import vol
from .thermal_model import ThermalParameters
from .zone_answers import (
    AREA_M2,
    EMITTER_KINDS,
    EMITTER_NONE,
    LABEL_MAX_CHARS,
    LOSS_FACTOR,
    TARGET_C,
    ZoneAnswer,
    answer_problem,
    answers_of,
    build_groups,
    configured_rooms,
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
#: The wizard's transient question on its zones page; never stored.
FIELD_EDITOR: Final = "zone_editor"

FIELD_LABEL: Final = "zone_label"
FIELD_ROOMS: Final = "zone_rooms"
FIELD_EMITTER: Final = "zone_emitter"
FIELD_AREA: Final = "zone_area_m2"
FIELD_LOSS: Final = "zone_loss_factor"
FIELD_DAY: Final = "zone_day_c"
FIELD_NIGHT: Final = "zone_night_c"
FIELD_REMOVE: Final = "zone_remove"


def _box(bounds: tuple[float, float], unit: str | None = None) -> selector.NumberSelector:
    # Step "any" (#1679): a stored or suggested value off a grid stays submittable.
    config: selector.NumberSelectorConfig = {
        "min": bounds[0], "max": bounds[1], "step": "any", "mode": selector.NumberSelectorMode.BOX,
    }
    if unit is not None:
        config["unit_of_measurement"] = unit
    return selector.NumberSelector(config)


def _answer_values(answer: ZoneAnswer) -> dict[str, Any]:
    """``answer`` as the one-zone form's field values."""
    return {
        FIELD_LABEL: answer.label,
        FIELD_ROOMS: list(answer.rooms),
        FIELD_EMITTER: answer.emitter,
        FIELD_AREA: answer.area_m2,
        FIELD_LOSS: answer.loss_factor,
        FIELD_DAY: answer.day_c,
        FIELD_NIGHT: answer.night_c,
    }


def _zone_line(answer: ZoneAnswer) -> str:
    """One zone in figures and its own name, which read the same in every language."""
    parts = [f"{answer.area_m2:g} m²"]
    if answer.day_c is not None:
        night = "" if answer.night_c is None else f" / {answer.night_c:g}"
        parts.append(f"{answer.day_c:g}{night} °C")
    return f"- **{answer.label}**: {', '.join(parts)}"


class ZoneEditor:
    """One open flow's draft of the zones; a subclass says where its config is
    read and written."""

    def __init__(self, flow: Any) -> None:
        self.flow = flow
        self.draft: tuple[ZoneAnswer, ...] | None = None
        #: The draft zone the one-zone form edits, or None while it adds one.
        self.at: int | None = None

    def config(self) -> Mapping[str, Any]:
        raise NotImplementedError

    def form(self, fields: dict[Any, Any]) -> vol.Schema:
        return vol.Schema(fields)

    def extra(self, typed: list[str] | None) -> dict[Any, Any]:
        """Fields a flow adds above the zone list."""
        return {}

    async def finish(self, write: dict[str, Any], user_input: Mapping[str, Any]) -> ConfigFlowResult:
        raise NotImplementedError

    def overview(
        self, errors: dict[str, str] | None = None, typed: list[str] | None = None
    ) -> ConfigFlowResult:
        draft = self.draft or ()
        options: list[selector.SelectOptionDict] = [
            {"value": f"zone_{number}", "label": zone.label} for number, zone in enumerate(draft, 1)
        ]
        if len(draft) < ZONE_GROUPS_MAX:
            options.append({"value": PICK_ADD, "label": "Add a zone"})
        options.append({"value": PICK_DONE, "label": "Done"})
        if draft or self.config().get(CONF_ZONE_GROUPS):
            options.append({"value": PICK_CLEAR, "label": "Remove all zones"})
        fields = {
            **self.extra(typed),
            vol.Required(FIELD_PICK, default=PICK_DONE): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=options, translation_key=FIELD_PICK, mode=selector.SelectSelectorMode.DROPDOWN
                )
            ),
        }
        result: ConfigFlowResult = self.flow.async_show_form(
            step_id="zone_groups",
            errors=errors or {},
            data_schema=self.form(fields),
            description_placeholders={"zones": "\n".join(map(_zone_line, draft)) or "-"},
        )
        return result

    async def groups(self, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        """The zones as a list: pick one, add one, finish or clear."""
        config = self.config()
        if user_input is None or self.draft is None:
            self.draft = answers_of(config)
        if user_input is None:
            return self.overview()
        draft = self.draft
        pick = user_input.get(FIELD_PICK, PICK_DONE)
        if pick not in (PICK_DONE, PICK_CLEAR):
            self.at = None if pick == PICK_ADD else int(pick.removeprefix("zone_")) - 1
            return self.group(None)
        # A stored list no load would use has no draft, and can still be removed.
        write: dict[str, Any] = {CONF_ZONE_GROUPS: None} if config.get(CONF_ZONE_GROUPS) else {}
        if pick == PICK_DONE and draft:
            if all(zone.emitter == EMITTER_NONE for zone in draft):
                return self.overview({"base": "zone_no_emitter"})
            try:
                write = {CONF_ZONE_GROUPS: build_groups(draft, config, ThermalParameters.from_config(config))}
            except ValueError:
                return self.overview({"base": "zone_groups_refused"})
        self.draft = self.at = None
        return await self.finish(write, user_input)

    def group(self, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        """One zone: add it, change it or remove it."""
        draft = self.draft or ()
        at = self.at
        before = ZoneAnswer(label="") if at is None else draft[at]
        others = tuple(zone for index, zone in enumerate(draft) if index != at)
        if user_input is None:
            return self._one(_answer_values(before), others)
        if user_input.get(FIELD_REMOVE):
            self.draft = others
            return self.overview()
        answer = ZoneAnswer(
            label=str(user_input.get(FIELD_LABEL, "")).strip(),
            rooms=tuple(user_input.get(FIELD_ROOMS) or ()),
            emitter=user_input.get(FIELD_EMITTER, before.emitter),
            area_m2=float(user_input.get(FIELD_AREA, before.area_m2)),
            loss_factor=float(user_input.get(FIELD_LOSS, before.loss_factor)),
            day_c=user_input.get(FIELD_DAY),
            night_c=user_input.get(FIELD_NIGHT),
            group_id=before.group_id,
        )
        problem = (
            ("label", "zone_label_too_long")
            if len(answer.label) > LABEL_MAX_CHARS
            else answer_problem(answer, others)
        )
        if problem:
            return self._one(user_input, others, {f"zone_{problem[0]}": problem[1]})
        self.draft = (*draft, answer) if at is None else (*draft[:at], answer, *draft[at + 1:])
        return self.overview()

    def _one(
        self, values: Mapping[str, Any], others: tuple[ZoneAnswer, ...], errors: dict[str, str] | None = None
    ) -> ConfigFlowResult:
        taken = {room for zone in others for room in zone.rooms}
        free = [room for room in configured_rooms(self.config()) if room not in taken]

        def suggested(key: str) -> vol.Optional:
            # Suggested, never a default: voluptuous would refill a cleared field.
            value = values.get(key)
            return vol.Optional(key, description={"suggested_value": value} if value not in (None, "", []) else None)

        label = values.get(FIELD_LABEL)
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
        defaults = ZoneAnswer(label="")
        fields[vol.Required(FIELD_AREA, default=values.get(FIELD_AREA, defaults.area_m2))] = _box(AREA_M2, "m²")
        fields[vol.Required(FIELD_LOSS, default=values.get(FIELD_LOSS, defaults.loss_factor))] = _box(LOSS_FACTOR)
        fields[suggested(FIELD_DAY)] = _box(TARGET_C, "°C")
        fields[suggested(FIELD_NIGHT)] = _box(TARGET_C, "°C")
        if self.at is not None:
            fields[vol.Optional(FIELD_REMOVE, default=False)] = selector.BooleanSelector()
        result: ConfigFlowResult = self.flow.async_show_form(
            step_id="zone_group", errors=errors or {}, data_schema=vol.Schema(fields)
        )
        return result


class _SetupEditor(ZoneEditor):
    """Over the wizard's accumulating data."""

    def config(self) -> Mapping[str, Any]:
        data: dict[str, Any] = self.flow._data
        return data

    def extra(self, typed: list[str] | None) -> dict[Any, Any]:
        # The wizard asks for the rooms nowhere else.
        chosen = list(configured_rooms(self.config())) if typed is None else typed
        return {
            vol.Optional(
                CONF_ROOM_TEMPERATURE_ENTITIES, description={"suggested_value": chosen}
            ): self.flow._zone_rooms_widget,
        }

    async def groups(self, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        if user_input is not None:
            # A cleared selector is absent from the submit, so absent means none.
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
    """Over the entry's effective configuration."""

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
    """``flow``'s one editor, made on first use."""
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
    """The wizard's zones page: the explicit two-zone answer, then the editor if asked for."""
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
    """Whether stored zone groups win over the setting or question ``key``, which then does nothing."""
    return key in (CONF_TWO_ZONE_MODE, quick_setup.FIELD_TWO_ZONE) and bool(stored_groups(config))


async def save_suggested(
    flow: Any, step: str, flat: dict[str, Any], stored: dict[str, Any]
) -> tuple[dict[str, str], dict[str, Any]]:
    """An assistant's zones as the groups to store (``config_flow._SAVES``)."""
    try:
        answers = suggested_answers(flat[CONF_ZONE_GROUPS], stored)
        groups = build_groups(answers, stored, ThermalParameters.from_config(stored))
    except ValueError:
        return {"base": "zone_groups_refused"}, flat
    return {}, {CONF_ZONE_GROUPS: groups}
