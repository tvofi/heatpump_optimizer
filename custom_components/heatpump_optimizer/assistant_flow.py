"""Home Assistant flow mixins and staging slot for the AI setup assistant.

Owns the options-flow assistant page, atomic page-grouped review save, the
single-use 5-minute staging slot of a loaded entry, and the setup-flow entry.
Receives config_flow tables via ``FlowContext`` to avoid circular imports.
"""
from __future__ import annotations

import asyncio
import json
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime
from typing import TYPE_CHECKING, Any, Final, NamedTuple
from weakref import WeakKeyDictionary

import voluptuous as vol

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import selector
from homeassistant.util import dt as dt_util

from . import assistant, diagnostics, settings_index
from .const import AFTER_SAVE_CLOSE, CONF_AFTER_SAVE, CONF_ZONE_GROUPS
from .drift import utc_elapsed_seconds
from .thermal_model import ThermalParameters, dhw_enabled_from_config, two_zone_from_config
from .wood_fuel import wood_furnace_on

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow

    from .coordinator import HeatPumpOptimizerConfigEntry

    # The mixins are typed against the flow class they are mixed into; at run
    # time they stay plain classes, so the host's MRO is unchanged.
    _OptionsFlowBase = OptionsFlow
    _ConfigFlowBase = ConfigFlow
else:
    _OptionsFlowBase = object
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


def ai_task_entity_ids(hass: HomeAssistant) -> list[str]:
    """The AI Task entities that can generate data, sorted; none without the service."""
    if not hass.services.has_service(AI_TASK_DOMAIN, AI_TASK_SERVICE_GENERATE_DATA):
        return []
    return sorted(
        state.entity_id
        for state in hass.states.async_all(AI_TASK_DOMAIN)
        if int(state.attributes.get("supported_features") or 0) & AI_TASK_FEATURE_GENERATE_DATA
    )


def ai_task_available(hass: HomeAssistant) -> bool:
    """True when generate_data is registered and an AI Task entity supports it."""
    return bool(ai_task_entity_ids(hass))


def sole_ai_task_entity(hass: HomeAssistant) -> str | None:
    """The one capable AI Task entity the page preselects, or ``None`` for zero or several."""
    ids = ai_task_entity_ids(hass)
    return ids[0] if len(ids) == 1 else None


def assistant_source(user_input: Mapping[str, Any], sole_entity: str | None) -> tuple[str, str, str | None]:
    """The reply and entity one export-page submit chose, or the error key refusing it.

    The page preselects ``sole_entity``, so a reply pasted beside that
    preselection is the source chosen; any other entity beside a reply is two.
    """
    answer = str(user_input.get(assistant.ANSWER_FIELD) or "").strip()
    entity = str(user_input.get(assistant.AI_TASK_FIELD) or "").strip()
    if answer and entity == sole_entity:
        entity = ""
    if answer and entity:
        return answer, entity, "assistant_one_source"
    if not answer and not entity:
        return answer, entity, "assistant_no_source"
    return answer, entity, None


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


class FlowContext(NamedTuple):
    """Tables and pure helpers passed in by ``config_flow``."""

    option_pages: Sequence[Any]
    option_fields: Sequence[Any]
    page_rows: Callable[[str, dict[str, Any]], list[Any]]
    page_schema: Callable[[str, dict[str, Any], HomeAssistant], vol.Schema]
    prefill_fields: Callable[[Any, Mapping[str, Any], Mapping[str, Any]], dict[Any, Any]]
    options_schema: Callable[[dict[Any, Any]], vol.Schema]
    saves: Mapping[str, Callable[..., Any]]
    optional_entity_keys: tuple[str, ...]
    in_force: Callable[[Any], dict[str, Any]]
    flatten_input: Callable[[dict[str, Any]], dict[str, Any]]
    same_setting: Callable[[Any, Any], bool]
    dynamic_marker: Any
    multiline_text: Callable[[], Any]
    #: The figures a page's refusal text names, from (hass, submit, stored).
    refusal_figures: Callable[[Any, Mapping[str, Any], Mapping[str, Any]], dict[str, str]]


class _StagedProposal(NamedTuple):
    """One dashboard-staged proposal awaiting Configure review."""

    items: tuple[assistant.AcceptedSuggestion, ...]
    refused: tuple[assistant.RefusedSuggestion, ...]
    staged_at: datetime


def page_gates() -> dict[str, Callable[[Mapping[str, Any]], bool]]:
    """Page gates built from existing thermal predicates."""
    return assistant.build_page_gates(two_zone_from_config, dhw_enabled_from_config)


def shape_tuple(config: Mapping[str, Any]) -> tuple[bool, bool, bool, bool]:
    """Plant shape 4-tuple from ``ThermalParameters.from_config`` and ``wood_furnace_on``."""
    params = ThermalParameters.from_config(config)
    return (
        bool(params.dhw_enabled),
        bool(params.two_zone_enabled),
        bool(params.buffer_is_store),
        bool(wood_furnace_on(config)),
    )


def build_entry_catalog(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    ctx: FlowContext,
    translations: Mapping[str, str],
) -> assistant.CatalogSnapshot:
    """Build the active suggestible catalog for ``entry``."""
    stored = ctx.in_force(entry)
    entries = settings_index.index(
        ctx.option_pages,
        ctx.page_schema,
        translations,
        stored,
        hass,
        [dict(entry.data), dict(entry.options)],
    )
    catalog = assistant.build_catalog(
        entries, ctx.option_fields, stored, page_gates(), assistant.build_row_gates()
    )
    return assistant.with_zones(catalog, stored)


def brief_failure(err: ValueError) -> dict[str, str]:
    """The placeholder naming the stored setting that stopped the brief, ``-``
    when the failure is not a setting's (D4-s2-04)."""
    named = settings_index.named_range(*err.accepts) if isinstance(err, assistant.StoredValueError) else "-"
    return {settings_index.REFUSED_PLACEHOLDER: named}


def build_entry_brief(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    ctx: FlowContext,
    translations: Mapping[str, str],
    *,
    now: datetime | None = None,
) -> tuple[assistant.CatalogSnapshot, dict[str, Any], str]:
    """Build catalog, redacted tuning brief, and full English prompt."""
    catalog = build_entry_catalog(hass, entry, ctx, translations)
    stored = ctx.in_force(entry)
    sections = diagnostics.redacted_published_sections(hass, entry, now or dt_util.utcnow())
    lang = getattr(getattr(hass, "config", None), "language", "en") or "en"

    def render(shown: assistant.CatalogSnapshot) -> tuple[assistant.CatalogSnapshot, dict[str, Any], str]:
        brief = assistant.build_tuning_brief(
            shown,
            stored,
            shape_tuple,
            ctx.optional_entity_keys,
            sections,
            registry_rows=ctx.option_fields,
        )
        return shown, brief, assistant.render_tuning_prompt(brief, lang)

    try:
        return render(catalog)
    except ValueError:  # over a size cap with the zones: the brief goes without them
        if CONF_ZONE_GROUPS not in catalog.items:
            raise
        return render(assistant.without_zones(catalog))


# Each loaded entry's one proposal, keyed by its ``runtime_data``: an unload
# drops the coordinator, and the proposal with it.
_STAGED: WeakKeyDictionary[Any, _StagedProposal] = WeakKeyDictionary()


def stage_proposal(
    entry: HeatPumpOptimizerConfigEntry,
    items: Sequence[assistant.AcceptedSuggestion],
    refused: Sequence[assistant.RefusedSuggestion],
    *,
    now: datetime | None = None,
) -> _StagedProposal:
    """Store one single-use proposal for the loaded ``entry``."""
    slot = _StagedProposal(
        items=tuple(items),
        refused=tuple(refused),
        staged_at=now or dt_util.utcnow(),
    )
    _STAGED[entry.runtime_data] = slot
    return slot


def _pop_staged_proposal(
    entry: HeatPumpOptimizerConfigEntry,
    *,
    now: datetime | None = None,
) -> _StagedProposal | None:
    """Pop and return a live staged proposal, dropping any expired slot."""
    runtime = getattr(entry, "runtime_data", None)  # absent while not loaded
    slot = None if runtime is None else _STAGED.pop(runtime, None)
    if slot is None:
        return None
    ref_now = now or dt_util.utcnow()
    if utc_elapsed_seconds(ref_now, slot.staged_at) > assistant.STAGING_TTL_SECONDS:
        return None
    return slot


def _page_submit_as_stored(
    ctx: FlowContext,
    step: str,
    stored: dict[str, Any],
    kept: Mapping[str, Any],
) -> dict[str, Any]:
    """Build one page's submit as stored values overlaid with ``kept``."""
    submit: dict[str, Any] = {}
    for row in ctx.page_rows(step, stored):
        if row.default is ctx.dynamic_marker:
            for marker in row.widget(stored):
                key = str(getattr(marker, "schema", marker))
                if key in stored:
                    submit[key] = stored[key]
        elif row.key in stored:
            submit[row.key] = stored[row.key]
    submit.update(kept)
    return submit


def _revalidate_items(
    items: Sequence[assistant.AcceptedSuggestion],
    refused: Sequence[assistant.RefusedSuggestion],
    catalog: assistant.CatalogSnapshot,
    stored: Mapping[str, Any],
    same_fn: Callable[[Any, Any], bool],
) -> tuple[tuple[assistant.AcceptedSuggestion, ...], tuple[assistant.RefusedSuggestion, ...]]:
    """Re-apply catalog, value validation, stored-equality, and shape guard."""
    payload = {
        "format": assistant.ANSWER_FORMAT_VERSION,
        "items": [{"key": i.key, "value": i.value, "reason": i.reason} for i in items],
    }
    parsed = assistant.parse_tuning_answer(json.dumps(payload), catalog, stored, shape_tuple)
    kept = tuple(
        item
        for item in parsed.accepted
        if (current := assistant.stored_value(item.key, stored)) is None or not same_fn(current, item.value)
    )
    return kept, tuple(refused) + parsed.refused


def _format_review_summary(
    items: Sequence[assistant.AcceptedSuggestion],
    refused: Sequence[assistant.RefusedSuggestion],
    stored: Mapping[str, Any],
    catalog: assistant.CatalogSnapshot,
) -> str:
    lines: list[str] = []
    if items:
        lines.append("Proposed changes:")
        for item in items:
            cur, new = stored.get(item.key, "unset"), item.value
            if item.key == CONF_ZONE_GROUPS:
                cur = assistant.describe_zones(assistant.stored_value(item.key, stored))
                new = assistant.describe_zones(item.value)
            label = catalog.items[item.key].label if item.key in catalog.items else item.key
            lines.append(f"- {label} (`{item.key}`): {cur} -> {new} — {item.reason}")
    else:
        lines.append("No changes to apply (suggestions match current settings or were refused).")
    if refused:
        lines.append("\nRefused:")
        for r in refused:
            lines.append(f"- `{r.key}` ({r.reason_class}): {r.detail}")
    return "\n".join(lines)


def _kept_review_changes(
    flat: Mapping[str, Any],
    review_keys: set[str],
    stored: Mapping[str, Any],
    same_fn: Callable[[Any, Any], bool],
) -> dict[str, Any]:
    """Keep submitted review values that differ from currently stored settings."""
    return {
        key: value
        for key, value in flat.items()
        if key in review_keys
        and value not in (None, "")
        and not (key in stored and stored[key] is not None and same_fn(stored[key], value))
    }


def _approved_changes(
    flat: dict[str, Any],
    items: Sequence[assistant.AcceptedSuggestion],
    stored: Mapping[str, Any],
    same_fn: Callable[[Any, Any], bool],
) -> dict[str, Any]:
    """The review submit's changes; the zones' approval box stands for the proposed list."""
    proposed = {item.key: item.value for item in items}
    zones_approved = flat.pop(CONF_ZONE_GROUPS, None) is True
    kept = _kept_review_changes(flat, set(proposed), stored, same_fn)
    if zones_approved and CONF_ZONE_GROUPS in proposed:  # the boolean goes no further
        kept[CONF_ZONE_GROUPS] = proposed[CONF_ZONE_GROUPS]
    return kept


def _review_fields(
    ctx: FlowContext,
    items: Sequence[assistant.AcceptedSuggestion],
    submitted: Mapping[str, Any] | None,
    stored: Mapping[str, Any],
) -> dict[Any, Any]:
    """The review page's fields: each proposed setting prefilled, the zones one box."""
    proposed = {item.key: item.value for item in items}
    zones = proposed.pop(CONF_ZONE_GROUPS, None)
    typed = proposed if submitted is None else {k: v for k, v in submitted.items() if k != CONF_ZONE_GROUPS}
    fields = ctx.prefill_fields(proposed, typed, stored) if proposed else {}
    if zones is not None:  # one approval of the whole list, not a field to edit
        approved = submitted is None or CONF_ZONE_GROUPS in submitted
        fields[vol.Optional(CONF_ZONE_GROUPS, default=approved)] = selector.BooleanSelector()
    return fields


def shown_current(key: str, stored: Mapping[str, Any]) -> Any:
    """The stored setting a suggestion reply reports beside its new value."""
    if key == CONF_ZONE_GROUPS:
        return assistant.stored_value(key, stored) or "unset"
    return stored.get(key, "unset")


def _recheck_kept_errors(
    kept: Mapping[str, Any],
    catalog: assistant.CatalogSnapshot,
    stored: Mapping[str, Any],
) -> dict[str, str]:
    """Re-validate edited review values against bounds and shape guard."""
    payload = {
        "format": assistant.ANSWER_FORMAT_VERSION,
        "items": [{"key": k, "value": v, "reason": ""} for k, v in kept.items()],
    }
    recheck = assistant.parse_tuning_answer(json.dumps(payload), catalog, stored, shape_tuple)
    if not recheck.refused:
        return {}
    return {r.key: "stored_value_out_of_range" for r in recheck.refused if r.key in kept} or {
        "base": "assistant_bad_format"
    }


async def _prepare_review_pages(
    flow: Any,
    ctx: FlowContext,
    catalog: assistant.CatalogSnapshot,
    kept: Mapping[str, Any],
    stored: Mapping[str, Any],
) -> tuple[dict[str, str] | None, dict[str, Any]]:
    """Run every touched page's save handler before committing any options."""
    grouped: dict[str, dict[str, Any]] = {}
    for key, value in kept.items():
        grouped.setdefault(catalog.owning_pages[key], {})[key] = value
    running = dict(stored)
    to_write: dict[str, Any] = {}
    for page in ctx.option_pages:
        if page.step not in grouped:
            continue
        page_submit = _page_submit_as_stored(ctx, page.step, running, grouped[page.step])
        errs, saved = await ctx.saves[page.step](flow, page.step, page_submit, running)
        if errs:
            mapped = {(ek if ek in kept or ek == "base" else "base"): ev for ek, ev in errs.items()}
            return mapped, {}
        running.update(saved)
        to_write.update(saved)
    return None, to_write


class OptionsAssistantMixin(_OptionsFlowBase):
    """Options flow step and review/apply logic for the AI setup assistant."""

    _assistant_review: dict[str, Any] | None = None

    if TYPE_CHECKING:
        # Supplied by ``config_flow.HeatPumpOptimizerOptionsFlow``.
        _entry: HeatPumpOptimizerConfigEntry

        @property
        def _assistant_ctx(self) -> FlowContext: ...
        @property
        def _current(self) -> dict[str, Any]: ...
        def _save(self, user_input: dict[str, Any]) -> ConfigFlowResult: ...
        async def _save_or_menu(
            self, user_input: dict[str, Any], step_id: str | None = None
        ) -> ConfigFlowResult: ...
        async def _parent_menu(self, step_id: str) -> ConfigFlowResult: ...

    def _pop_staged(self) -> _StagedProposal | None:
        return _pop_staged_proposal(self._entry)

    async def _load_entry_catalog(self, ctx: FlowContext) -> assistant.CatalogSnapshot:
        translations = await settings_index.load_translations(self.hass, "options")
        return build_entry_catalog(self.hass, self._entry, ctx, translations)

    async def _open_staged_assistant(self, staged: _StagedProposal) -> ConfigFlowResult:
        self._assistant_review = {
            "items": staged.items,
            "refused": staged.refused,
            "staged_at": staged.staged_at,
        }
        return await self._render_assistant_review()

    async def async_step_assistant(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Two-step copy/paste tuning assistant inside Options."""
        if self._assistant_review is not None:
            if user_input is None:
                return await self._render_assistant_review()
            return await self._submit_assistant_review(user_input)

        ctx = self._assistant_ctx
        if user_input is None:
            return await self._render_assistant_export(ctx)

        answer, entity, source_err = assistant_source(user_input, sole_ai_task_entity(self.hass))
        if source_err:
            return await self._render_assistant_export(ctx, errors={"base": source_err})

        err_field = assistant.ANSWER_FIELD
        if not entity:
            catalog = await self._load_entry_catalog(ctx)
        else:
            translations = await settings_index.load_translations(self.hass, "options")
            try:
                catalog, _brief, prompt = build_entry_brief(self.hass, self._entry, ctx, translations)
            except ValueError:  # the export page builds the same brief and names what stopped it
                return await self._render_assistant_export(ctx)
            try:
                answer = await async_answer_from_ai_task(self.hass, entity, prompt, tuple(catalog.items))
            except AssistantTransportError as err:
                return await self._render_assistant_export(ctx, errors=transport_errors(self.hass, err))
            err_field = "base"
        parsed = assistant.parse_tuning_answer(answer, catalog, self._current, shape_tuple)
        if parsed.error:
            err_key = _ERROR_KEYS.get(parsed.error, "assistant_bad_format")
            return await self._render_assistant_export(ctx, errors={err_field: err_key})
        self._assistant_review = {
            "items": parsed.accepted,
            "refused": parsed.refused,
            "staged_at": None,
        }
        return await self._render_assistant_review()

    async def _render_assistant_export(
        self, ctx: FlowContext, *, errors: dict[str, str] | None = None
    ) -> ConfigFlowResult:
        translations = await settings_index.load_translations(self.hass, "options")
        named: dict[str, str] = {}
        try:
            _cat, _brief, prompt = build_entry_brief(self.hass, self._entry, ctx, translations)
            body = prompt
        except ValueError as err:
            named = brief_failure(err)
            body = "Could not build a tuning brief for the current state."
            errors = {**(errors or {}), "base": "assistant_brief_failed"}
        schema = _answer_schema(ctx.multiline_text)
        if ai_task_available(self.hass):
            sole = sole_ai_task_entity(self.hass)
            field = (
                vol.Optional(assistant.AI_TASK_FIELD, description={"suggested_value": sole})
                if sole
                else vol.Optional(assistant.AI_TASK_FIELD)
            )
            schema = schema.extend({field: ai_task_entity_selector()})
        return self.async_show_form(
            step_id="assistant",
            data_schema=schema,
            errors=errors or {},
            description_placeholders={
                "stage_banner": "Copy the prompt below into your assistant and paste its JSON reply.",
                "summary": body,
                **named,
            },
        )

    async def _render_assistant_review(
        self,
        *,
        errors: dict[str, str] | None = None,
        submitted: Mapping[str, Any] | None = None,
    ) -> ConfigFlowResult:
        ctx = self._assistant_ctx
        review = self._assistant_review or {}
        stored = self._current
        catalog = await self._load_entry_catalog(ctx)
        valid_items, refused = _revalidate_items(
            review.get("items") or (),
            review.get("refused") or (),
            catalog,
            stored,
            ctx.same_setting,
        )
        self._assistant_review = {**review, "items": valid_items, "refused": refused}

        schema = ctx.options_schema(_review_fields(ctx, valid_items, submitted, stored))
        staged_at = review.get("staged_at")
        if isinstance(staged_at, datetime):
            banner = (
                f"Assistant proposal staged from the dashboard at {staged_at.strftime('%Y-%m-%d %H:%M UTC')}. "
                "Review every suggested change below before saving."
            )
        else:
            banner = "Assistant proposal review. Review every suggested change below before saving."

        return self.async_show_form(
            step_id="assistant",
            data_schema=schema,
            errors=errors or {},
            description_placeholders={
                **ctx.refusal_figures(self.hass, submitted or {}, stored),
                "stage_banner": banner,
                "summary": _format_review_summary(valid_items, refused, stored, catalog),
            },
        )

    async def _submit_assistant_review(self, user_input: dict[str, Any]) -> ConfigFlowResult:
        ctx = self._assistant_ctx
        stored = self._current
        flat = ctx.flatten_input(dict(user_input))
        after_save = flat.pop(CONF_AFTER_SAVE, None)
        # A review staged from the dashboard opened on the first menu, and
        # returns there; one pasted here returns to the menu listing this page.
        back = "init" if review_staged(self._assistant_review) else "assistant"
        kept = _approved_changes(flat, (self._assistant_review or {}).get("items") or (), stored, ctx.same_setting)
        if not kept:
            self._assistant_review = None
            return self._save({}) if after_save == AFTER_SAVE_CLOSE else await self._parent_menu(back)

        catalog = await self._load_entry_catalog(ctx)
        if errs := _recheck_kept_errors(kept, catalog, stored):
            return await self._render_assistant_review(errors=errs, submitted=kept)
        page_errs, to_write = await _prepare_review_pages(self, ctx, catalog, kept, stored)
        if page_errs:
            return await self._render_assistant_review(errors=page_errs, submitted=kept)

        self._assistant_review = None
        if after_save is not None:
            to_write[CONF_AFTER_SAVE] = after_save
        return await self._save_or_menu(to_write, back)


def review_staged(review: Mapping[str, Any] | None) -> bool:
    """Whether an assistant review was staged from the dashboard."""
    return isinstance((review or {}).get("staged_at"), datetime)


def _answer_schema(multiline_factory: Callable[[], Any]) -> vol.Schema:
    """Return the single-field paste schema used by setup and options assistant steps."""
    return vol.Schema({vol.Optional(assistant.ANSWER_FIELD, default=""): multiline_factory()})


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
                errors[assistant.ANSWER_FIELD] = "assistant_all_refused"
            else:
                self._assistant_setup_suggestions = {item.key: item.value for item in parsed.accepted}
                return await self.async_step_quick_setup()

        lang = getattr(getattr(self.hass, "config", None), "language", "en") or "en"
        brief = assistant.build_setup_brief()
        prompt = assistant.render_setup_prompt(brief, lang)
        schema = _answer_schema(self._assistant_multiline)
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
                    errors["base"] = "assistant_all_refused"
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
