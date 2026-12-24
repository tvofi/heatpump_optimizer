"""Home Assistant flow mixins for the zone-group editor.

Two pages shared by the setup and options flows: the list of zones
(``zone_groups``) and the one-zone form (``zone_group``). The list is edited
as a draft of ``zone_answers.ZoneAnswer`` and written only when finished.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, Final

import voluptuous as vol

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
    from homeassistant.config_entries import ConfigEntryBaseFlow, ConfigFlow, ConfigFlowResult, OptionsFlow

    from .assistant_flow import FlowContext

    # The mixins are typed against the flow class they are mixed into; at run
    # time they stay plain classes, so the host's MRO is unchanged.
    _SharedFlowBase = ConfigEntryBaseFlow
    _OptionsFlowBase = OptionsFlow
    _ConfigFlowBase = ConfigFlow
else:
    _SharedFlowBase = object
    _OptionsFlowBase = object
    _ConfigFlowBase = object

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


def _box(bounds: tuple[float, float], step: float, unit: str | None = None) -> selector.NumberSelector:
    config: selector.NumberSelectorConfig = {
        "min": bounds[0], "max": bounds[1], "step": step, "mode": selector.NumberSelectorMode.BOX,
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
    parts = [answer.emitter, f"{answer.area_m2:g} m²"]
    if answer.rooms:
        parts.append(f"rooms: {len(answer.rooms)}")
    if answer.day_c is not None:
        night = "" if answer.night_c is None else f" / {answer.night_c:g}"
        parts.append(f"{answer.day_c:g}{night} °C")
    return f"- **{answer.label}**: {', '.join(parts)}"


class _ZoneSteps(_SharedFlowBase):
    """The two editor steps; a flow says where its config is read and written."""

    _zone_draft: tuple[ZoneAnswer, ...] | None = None
    #: The draft zone the one-zone form edits, or None while it adds one.
    _zone_at: int | None = None

    if TYPE_CHECKING:
        @property
        def _zone_config(self) -> Mapping[str, Any]: ...
        def _zone_form(self, fields: dict[Any, Any]) -> vol.Schema: ...
        async def _zone_finish(
            self, write: dict[str, Any], user_input: Mapping[str, Any]
        ) -> ConfigFlowResult: ...

    def _zone_extra(self, typed: list[str] | None) -> dict[Any, Any]:
        """Fields a flow adds above the zone list."""
        return {}

    def _zone_overview(
        self, errors: dict[str, str] | None = None, typed: list[str] | None = None
    ) -> ConfigFlowResult:
        draft = self._zone_draft or ()
        options: list[selector.SelectOptionDict] = [
            {"value": f"zone_{number}", "label": zone.label} for number, zone in enumerate(draft, 1)
        ]
        if len(draft) < ZONE_GROUPS_MAX:
            options.append({"value": PICK_ADD, "label": "Add a zone"})
        options.append({"value": PICK_DONE, "label": "Done"})
        if draft or stored_groups(self._zone_config):
            options.append({"value": PICK_CLEAR, "label": "Remove all zones"})
        fields = {
            **self._zone_extra(typed),
            vol.Required(FIELD_PICK, default=PICK_DONE if draft else PICK_ADD): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=options, translation_key=FIELD_PICK, mode=selector.SelectSelectorMode.LIST
                )
            ),
        }
        return self.async_show_form(
            step_id="zone_groups",
            errors=errors or {},
            data_schema=self._zone_form(fields),
            description_placeholders={"zones": "\n".join(map(_zone_line, draft)) or "-"},
        )

    async def async_step_zone_groups(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """The zones as a list: pick one, add one, finish or clear."""
        config = self._zone_config
        if user_input is None or self._zone_draft is None:
            self._zone_draft = answers_of(config)
        if user_input is None:
            return self._zone_overview()
        draft = self._zone_draft
        pick = user_input.get(FIELD_PICK, PICK_DONE)
        if pick not in (PICK_DONE, PICK_CLEAR):
            self._zone_at = None if pick == PICK_ADD else int(pick.removeprefix("zone_")) - 1
            return await self.async_step_zone_group()
        stored = bool(stored_groups(config))
        write: dict[str, Any] = {CONF_ZONE_GROUPS: None} if stored else {}
        if pick == PICK_DONE and draft:
            if all(zone.emitter == EMITTER_NONE for zone in draft):
                return self._zone_overview({"base": "zone_no_emitter"})
            try:
                write = {CONF_ZONE_GROUPS: build_groups(draft, config, ThermalParameters.from_config(config))}
            except ValueError:
                return self._zone_overview({"base": "zone_groups_refused"})
        self._zone_draft = self._zone_at = None
        return await self._zone_finish(write, user_input)

    async def async_step_zone_group(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """One zone: add it, change it or remove it."""
        draft = self._zone_draft or ()
        at = self._zone_at
        before = ZoneAnswer(label="") if at is None else draft[at]
        others = tuple(zone for index, zone in enumerate(draft) if index != at)
        if user_input is None:
            return self._zone_one(_answer_values(before), others)
        if user_input.get(FIELD_REMOVE):
            self._zone_draft = others
            return self._zone_overview()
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
            return self._zone_one(user_input, others, {f"zone_{problem[0]}": problem[1]})
        self._zone_draft = (*draft, answer) if at is None else (*draft[:at], answer, *draft[at + 1:])
        return self._zone_overview()

    def _zone_one(
        self, values: Mapping[str, Any], others: tuple[ZoneAnswer, ...], errors: dict[str, str] | None = None
    ) -> ConfigFlowResult:
        taken = {room for zone in others for room in zone.rooms}
        free = [room for room in configured_rooms(self._zone_config) if room not in taken]

        def suggested(key: str) -> vol.Optional:
            # Suggested, never a default: voluptuous would refill a cleared field.
            value = values.get(key)
            return vol.Optional(key, description={"suggested_value": value} if value not in (None, "", []) else None)

        label = values.get(FIELD_LABEL)
        fields: dict[Any, Any] = {
            vol.Required(FIELD_LABEL, description={"suggested_value": label} if label else None): selector.TextSelector(
                selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT)
            ),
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
        fields[vol.Required(FIELD_AREA, default=values.get(FIELD_AREA, defaults.area_m2))] = _box(AREA_M2, 1, "m²")
        fields[vol.Required(FIELD_LOSS, default=values.get(FIELD_LOSS, defaults.loss_factor))] = _box(LOSS_FACTOR, 0.1)
        fields[suggested(FIELD_DAY)] = _box(TARGET_C, 0.5, "°C")
        fields[suggested(FIELD_NIGHT)] = _box(TARGET_C, 0.5, "°C")
        if self._zone_at is not None:
            fields[vol.Optional(FIELD_REMOVE, default=False)] = selector.BooleanSelector()
        return self.async_show_form(step_id="zone_group", errors=errors or {}, data_schema=vol.Schema(fields))


class ConfigZoneMixin(_ZoneSteps, _ConfigFlowBase):
    """The setup flow's editor, over the wizard's accumulating data."""

    if TYPE_CHECKING:
        _data: dict[str, Any]
        #: The room list's one picker, the options registry's own.
        _zone_rooms_widget: selector.EntitySelector

        async def async_step_dhw(
            self, user_input: dict[str, Any] | None = None
        ) -> ConfigFlowResult: ...

    @property
    def _zone_config(self) -> Mapping[str, Any]:
        return self._data

    async def _async_zones_submitted(self, user_input: dict[str, Any]) -> ConfigFlowResult:
        """The zones page's answers: the explicit two-zone one, then the editor if asked for."""
        answers = dict(user_input)
        editor = answers.pop(FIELD_EDITOR, False)
        if quick_setup.FIELD_TWO_ZONE in answers:
            answers[CONF_TWO_ZONE_MODE] = (
                TWO_ZONE_MODE_ON if answers.pop(quick_setup.FIELD_TWO_ZONE) else TWO_ZONE_MODE_OFF
            )
        self._data.update(answers)
        return await (self.async_step_zone_groups() if editor else self.async_step_dhw())

    def _zone_extra(self, typed: list[str] | None) -> dict[Any, Any]:
        # The wizard asks for the rooms nowhere else.
        chosen = list(configured_rooms(self._data)) if typed is None else typed
        return {
            vol.Optional(
                CONF_ROOM_TEMPERATURE_ENTITIES, description={"suggested_value": chosen}
            ): self._zone_rooms_widget,
        }

    def _zone_form(self, fields: dict[Any, Any]) -> vol.Schema:
        return vol.Schema(fields)

    async def async_step_zone_groups(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            # A cleared selector is absent from the submit, so absent means none.
            chosen = list(user_input.get(CONF_ROOM_TEMPERATURE_ENTITIES) or ())
            if len(chosen) > rooms.ROOMS_MAX:
                return self._zone_overview({CONF_ROOM_TEMPERATURE_ENTITIES: "too_many_rooms"}, chosen)
            if chosen:
                self._data[CONF_ROOM_TEMPERATURE_ENTITIES] = chosen
            else:
                self._data.pop(CONF_ROOM_TEMPERATURE_ENTITIES, None)
            if self._zone_draft is not None:
                self._zone_draft = tuple(
                    zone._replace(rooms=tuple(room for room in zone.rooms if room in chosen))
                    for zone in self._zone_draft
                )
        return await super().async_step_zone_groups(user_input)

    async def _zone_finish(self, write: dict[str, Any], user_input: Mapping[str, Any]) -> ConfigFlowResult:
        for key, value in write.items():
            if value is None:
                self._data.pop(key, None)
            else:
                self._data[key] = value
        return await self.async_step_dhw()


class OptionsZoneMixin(_ZoneSteps, _OptionsFlowBase):
    """The options flow's editor, over the entry's effective configuration."""

    if TYPE_CHECKING:
        @property
        def _assistant_ctx(self) -> FlowContext: ...
        @property
        def _current(self) -> dict[str, Any]: ...
        def _save(self, user_input: dict[str, Any]) -> ConfigFlowResult: ...
        async def _save_or_menu(
            self, user_input: dict[str, Any], step_id: str | None = None
        ) -> ConfigFlowResult: ...
        async def _parent_menu(self, step_id: str) -> ConfigFlowResult: ...

    @property
    def _zone_config(self) -> Mapping[str, Any]:
        return self._current

    def _zone_form(self, fields: dict[Any, Any]) -> vol.Schema:
        return self._assistant_ctx.options_schema(fields)

    async def _zone_finish(self, write: dict[str, Any], user_input: Mapping[str, Any]) -> ConfigFlowResult:
        routing = {key: value for key, value in user_input.items() if key == CONF_AFTER_SAVE}
        if write:
            return await self._save_or_menu({**write, **routing}, "zone_groups")
        if routing.get(CONF_AFTER_SAVE) == AFTER_SAVE_CLOSE:
            return self._save({})
        return await self._parent_menu("zone_groups")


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
