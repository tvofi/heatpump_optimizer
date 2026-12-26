"""Home Assistant flow mixin and AI Task call for the first-set-up AI assistant."""
from __future__ import annotations

import asyncio
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any, Final

import voluptuous as vol

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import selector

from . import assistant

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

    # The mixin is typed against the flow class it is mixed into; at run time
    # it stays a plain class, so the host's MRO is unchanged.
    _ConfigFlowBase = ConfigFlow
else:
    _ConfigFlowBase = object

_ERROR_KEYS: Final[dict[str, str]] = {
    "unknown-format": "assistant_bad_format",
    "malformed-item": "assistant_bad_format",
    "too-many-items": "assistant_too_many",
}

# Upstream names read as literals because homeassistant.components.ai_task does
# not exist at the 2025.6.0 floor; tests/ha_contract.py pins them to upstream.
AI_TASK_DOMAIN: Final = "ai_task"
AI_TASK_SERVICE_GENERATE_DATA: Final = "generate_data"
AI_TASK_FEATURE_GENERATE_DATA: Final = 1
# Core applies no timeout to generate_data and no provider bounds the read.
AI_TASK_TIMEOUT_SECONDS: Final = 60
_AI_TASK_NAME: Final = "Heat Pump Optimizer settings suggestion"
TRANSPORT_ERROR_KEYS: Final[dict[str, str]] = {
    "unavailable": "assistant_ai_task_unavailable",
    "failed": "assistant_ai_task_failed",
}


class AssistantTransportError(Exception):
    """The AI Task call gave no answer; ``kind`` is ``unavailable`` or ``failed``."""

    def __init__(self, kind: str) -> None:
        self.kind = kind


def ai_task_available(hass: HomeAssistant) -> bool:
    """True when generate_data is registered and an AI Task entity supports it."""
    return hass.services.has_service(AI_TASK_DOMAIN, AI_TASK_SERVICE_GENERATE_DATA) and any(
        int(state.attributes.get("supported_features") or 0) & AI_TASK_FEATURE_GENERATE_DATA
        for state in hass.states.async_all(AI_TASK_DOMAIN)
    )


def ai_task_entity_selector() -> selector.EntitySelector:
    """Entity picker for AI Task entities that can generate data.

    Built only when ``ai_task_available``: upstream resolves the feature string
    by importing ``homeassistant.components.ai_task``, which the floor lacks.
    ``supported_features`` sits under ``filter``: the legacy top-level keys
    upstream accepts are only integration, domain and device_class.
    """
    return selector.EntitySelector(
        selector.EntitySelectorConfig(
            filter=[
                {
                    "domain": AI_TASK_DOMAIN,
                    "supported_features": ["ai_task.AITaskEntityFeature.GENERATE_DATA"],
                }
            ],
        )
    )


def transport_errors(hass: HomeAssistant, err: AssistantTransportError) -> dict[str, str]:
    """Key a transport error on the entity field while the re-rendered form shows it, else ``base``."""
    field = assistant.AI_TASK_FIELD if ai_task_available(hass) else "base"
    return {field: TRANSPORT_ERROR_KEYS[err.kind]}


async def async_answer_from_ai_task(
    hass: HomeAssistant, entity_id: str, instructions: str, keys: Sequence[str]
) -> str:
    """Ask one AI Task entity for an hpo-suggest/1 answer and return its text."""
    if not ai_task_available(hass):
        raise AssistantTransportError("unavailable")
    try:
        async with asyncio.timeout(AI_TASK_TIMEOUT_SECONDS):
            response = await hass.services.async_call(
                AI_TASK_DOMAIN,
                AI_TASK_SERVICE_GENERATE_DATA,
                {
                    "task_name": _AI_TASK_NAME,
                    "entity_id": entity_id,
                    "instructions": instructions,
                    "structure": assistant.suggest_structure(keys),
                },
                blocking=True,
                return_response=True,
            )
    except (ServiceValidationError, vol.Invalid) as err:
        # vol.Invalid: 2025.7's generate_data schema has no structure key.
        raise AssistantTransportError("unavailable") from err
    except (TimeoutError, HomeAssistantError) as err:
        raise AssistantTransportError("failed") from err
    if not isinstance(response, dict):
        raise AssistantTransportError("failed")
    return assistant.answer_from_structured(response.get("data"))


class ConfigAssistantMixin(_ConfigFlowBase):
    """First-time setup assistant entry that pre-fills ``quick_setup``."""

    _assistant_setup_suggestions: dict[str, Any] | None = None
    _assistant_multiline: Callable[[], Any]

    if TYPE_CHECKING:
        # Supplied by ``config_flow.HeatPumpOptimizerConfigFlow``.
        async def async_step_finish_setup(
            self, user_input: dict[str, Any] | None = None
        ) -> ConfigFlowResult: ...
        async def async_step_quick_setup(
            self, user_input: dict[str, Any] | None = None
        ) -> ConfigFlowResult: ...

    async def async_step_assistant_setup(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show setup brief/prompt and parse answer to pre-fill ``quick_setup``."""
        errors: dict[str, str] = {}
        if user_input is not None:
            answer = str(user_input.get(assistant.ANSWER_FIELD) or "").strip()
            if not answer:
                return await self.async_step_finish_setup()
            parsed = assistant.parse_setup_answer(answer)
            if parsed.error:
                errors[assistant.ANSWER_FIELD] = _ERROR_KEYS.get(parsed.error, "assistant_bad_format")
            elif not parsed.accepted and parsed.refused:
                errors[assistant.ANSWER_FIELD] = "assistant_bad_format"
            else:
                self._assistant_setup_suggestions = {item.key: item.value for item in parsed.accepted}
                return await self.async_step_quick_setup()

        lang = getattr(getattr(self.hass, "config", None), "language", "en") or "en"
        brief = assistant.build_setup_brief()
        prompt = assistant.render_setup_prompt(brief, lang)
        schema = vol.Schema(
            {vol.Optional(assistant.ANSWER_FIELD, default=""): self._assistant_multiline()}
        )
        return self.async_show_form(
            step_id="assistant_setup",
            data_schema=schema,
            errors=errors,
            description_placeholders={"summary": prompt},
        )

    async def async_step_assistant_setup_ai_task(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Setup assistant that asks an AI Task entity; notes and entity are not stored."""
        lang = getattr(getattr(self.hass, "config", None), "language", "en") or "en"
        brief = assistant.build_setup_brief()
        errors: dict[str, str] = {}
        if user_input is not None:
            entity = str(user_input.get(assistant.AI_TASK_FIELD) or "").strip()
            if not entity:
                return await self.async_step_finish_setup()
            notes = str(user_input.get(assistant.NOTES_FIELD) or "")
            instructions = assistant.render_setup_prompt(brief, lang, notes)
            try:
                text = await async_answer_from_ai_task(self.hass, entity, instructions, assistant.SETUP_KEYS)
            except AssistantTransportError as err:
                errors.update(transport_errors(self.hass, err))
            else:
                parsed = assistant.parse_setup_answer(text)
                if parsed.error:
                    errors["base"] = _ERROR_KEYS.get(parsed.error, "assistant_bad_format")
                elif not parsed.accepted and parsed.refused:
                    errors["base"] = "assistant_bad_format"
                else:
                    self._assistant_setup_suggestions = {item.key: item.value for item in parsed.accepted}
                    return await self.async_step_quick_setup()

        fields: dict[Any, Any] = {vol.Optional(assistant.NOTES_FIELD, default=""): self._assistant_multiline()}
        if ai_task_available(self.hass):
            fields[vol.Optional(assistant.AI_TASK_FIELD)] = ai_task_entity_selector()
        return self.async_show_form(
            step_id="assistant_setup_ai_task",
            data_schema=vol.Schema(fields),
            errors=errors,
            description_placeholders={"summary": assistant.render_setup_prompt(brief, lang)},
        )
