"""What the setup check says on a page: the user's words for its verdicts, suggestions, and apply flow."""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Collection, Mapping, Sequence
from dataclasses import replace
from typing import TYPE_CHECKING, Any, cast

from homeassistant.core import HomeAssistant
from homeassistant.helpers import selector

from . import const, settings_index, setup_check, setup_history
from .const import DOMAIN
from .schema_lib import vol

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlowResult

STEP = "setup_check"
APPLY_STEP = "setup_check_apply"
#: The page that asks the building questions, the emitters among them, and the one that asks what is on the power meter.
_BUILDING, _METER = "building_preset", "entities_pump"
_STATES = (setup_check.QUESTION, setup_check.FITS, setup_check.UNCHECKED)
_Validate = Callable[[dict[str, Any], dict[str, Any]], tuple[dict[str, str], dict[str, Any]]]
_NOTE_REFUSALS = frozenset({"transient_ceiling_cap", "out_of_widget_range", "still_learning", "cop_unmeasured", "scale_at_limit"})


def confirm_field() -> dict[Any, Any]:
    """The explicit confirmation a form asks for before it acts."""
    return {vol.Required("confirm", default=False): selector.BooleanSelector()}


_CONFIRM_SCHEMA = vol.Schema(confirm_field())


async def proposals(hass: HomeAssistant, proposed: Mapping[str, str]) -> str:
    """The quick page's note: each answer a chosen setting switched on, and that setting."""
    labels = await settings_index.load_translations(hass, "config")
    path = f"component.{DOMAIN}.config.step.quick_setup.data."
    return "\n".join(f"- {labels.get(path + field, field)}: {source}" for field, source in proposed.items()) or "-"


async def _phrases(hass: HomeAssistant, name: str) -> dict[str, str]:
    """The user's words for each code of ``selector.<name>``."""
    prefix = f"component.{DOMAIN}.selector.{name}.options."
    words = await settings_index.load_translations(hass, "selector")
    return {key[len(prefix):]: text for key, text in words.items() if key.startswith(prefix)}


async def _option_words(hass: HomeAssistant) -> tuple[dict[str, str], dict[str, str]]:
    """Field labels from ``thermal_model`` and error messages from ``options.error``."""
    raw = await settings_index.load_translations(hass, "options")
    label_prefix = f"component.{DOMAIN}.options.step.thermal_model.data."
    err_prefix = f"component.{DOMAIN}.options.error."
    labels = {key[len(label_prefix):]: text for key, text in raw.items() if key.startswith(label_prefix)}
    errors = {key[len(err_prefix):]: text for key, text in raw.items() if key.startswith(err_prefix)}
    return labels, errors


def _not_judged(current: Mapping[str, Any], reasons: Mapping[str, str]) -> list[str]:
    """The mapped temperature slots no rule reads, each with its reason."""
    rows = []
    for key, why in setup_check.NOT_JUDGED.items():
        stored = current.get(key)
        named = [entity for entity in (stored if isinstance(stored, list) else [stored]) if entity and isinstance(entity, str)]
        if named:
            rows.append(f"- {', '.join(named)}: {reasons.get(why, why)}")
    return rows


def _leads_to(verdicts: Collection[setup_check.Verdict], page_of: Mapping[str, str]) -> set[str]:
    """The pages that hold what the questions are about."""
    pages = {page_of[key] for key in setup_check.settings_asked(verdicts) if key in page_of}
    if any(v.state == setup_check.QUESTION and v.rule in ("loop_level", "building") for v in verdicts):
        pages.add(_BUILDING)
    if any(v.why == "ask_heater" for v in verdicts):
        pages.add(_METER)
    return pages


def _filter_suggestions(
    suggestions: Sequence[setup_check.Suggestion], current: Mapping[str, Any], validate: _Validate,
) -> tuple[setup_check.Suggestion, ...]:
    """Run every actionable suggestion through OptionsFlow's sequence (b) validator."""
    out = []
    for item in suggestions:
        if item.why_refused:
            out.append(item)
            continue
        errors, _saved = validate({item.key: setup_check.snap(item.key, item.measured)}, dict(current))
        out.append(replace(item, why_refused=next(iter(errors.values()))) if errors else item)
    return tuple(out)


def _suggestion_lines(
    suggestions: Sequence[setup_check.Suggestion], labels: Mapping[str, str], errors: Mapping[str, str], notes: Mapping[str, str],
) -> str:
    """Render actionable and status-only suggestions in the user's words."""
    rows = []
    for item in suggestions:
        value = setup_check.format_figure(item.measured, item.rounding, item.unit)
        label = labels.get(item.key, item.key)
        source = notes.get(item.source, item.source)
        detail = (
            errors.get(item.why_refused) or notes.get(item.why_refused, item.why_refused)
            if item.why_refused
            else notes.get("not_set", "not set") if item.entered is None else setup_check.format_figure(item.entered, item.rounding, item.unit)
        )
        rows.append(f"- {label}: {value} ({source}; {detail})")
    return "\n".join(rows) or "-"


async def _shown(
    flow: Any, evidence: setup_check.Evidence, verdicts: Collection[setup_check.Verdict],
    suggestions: Sequence[setup_check.Suggestion],
) -> tuple[dict[str, str], dict[str, str]]:
    """The page's four text blocks and the ``take_over_<key>`` menu entries for actionable items."""
    rules, reasons, notes = (
        await _phrases(flow.hass, "setup_check_rule"),
        await _phrases(flow.hass, "setup_check_reason"),
        await _phrases(flow.hass, "setup_check_note"),
    )
    labels, errors = await _option_words(flow.hass)
    rows = {state: setup_check.lines(evidence, verdicts, state, rules, reasons) for state in _STATES}
    rows[setup_check.UNCHECKED] += _not_judged(flow._current, reasons)
    shown = {state: "\n".join(found) or "-" for state, found in rows.items()}
    shown["suggestions"] = _suggestion_lines(suggestions, labels, errors, notes)
    template = notes.get("take_over", "Use {value} for {setting}")
    actions = {
        f"take_over_{item.key}": template.format(value=setup_check.format_figure(item.measured, item.rounding, item.unit), setting=labels.get(item.key, item.key))
        for item in suggestions if not item.why_refused
    }
    return shown, actions


def check_step(
    nodes: Sequence[Any], fields: Sequence[Any], validate: _Validate,
) -> Callable[..., Awaitable[ConfigFlowResult]]:
    """The options step: verdicts and suggested figures; submit opens pages/actions, else goes back. Writes nothing."""
    page_of = {row.key: row.step for row in fields}
    back = [node for node in nodes if node.step == settings_index.parent_of(nodes, STEP)]

    async def step(flow: Any, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is None:
            evidence, live_rows = await setup_history.async_check_inputs(flow.hass, flow._entry)
            verdicts = await flow.hass.async_add_executor_job(setup_check.review, evidence)
            raw_suggestions = setup_check.suggested_figures(evidence, verdicts, live_rows, flow._current)
            suggestions = _filter_suggestions(raw_suggestions, flow._current, validate)
            shown, actions = await _shown(flow, evidence, verdicts, suggestions)
            flow._setup_check = (_leads_to(verdicts, page_of), shown, actions, evidence, verdicts, live_rows)
            return cast("ConfigFlowResult", flow.async_show_form(
                step_id=STEP, data_schema=vol.Schema({}), last_step=False, description_placeholders=shown))
        wanted, shown, actions, _ev, _verdicts, _live = flow._setup_check
        if not wanted and not actions:
            return await settings_index.parent_menu(flow, nodes, STEP)
        options: dict[str, str] = {}
        for node in (node for node in nodes if node.step in wanted):
            options |= await settings_index.translated_menu(flow.hass, "options", node.menu, {node.step: node.label})
        options |= actions
        for node in back:
            options |= await settings_index.translated_menu(flow.hass, "options", node.menu, {node.step: node.label})
        return cast("ConfigFlowResult", flow.async_show_menu(step_id=STEP, menu_options=options, description_placeholders=shown))

    return step


async def _apply_placeholders(
    hass: HomeAssistant, item: setup_check.Suggestion, current: Mapping[str, Any],
) -> dict[str, str]:
    notes = await _phrases(hass, "setup_check_note")
    labels, _errors = await _option_words(hass)
    preset_on = bool(current.get(const.CONF_BUILDING_PRESET_ENABLED, const.DEFAULT_BUILDING_PRESET_ENABLED))
    disarm = notes.get("preset_disarm_note", "") if item.key == const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT and preset_on else ""
    return {
        "setting": labels.get(item.key, item.key),
        "measured": setup_check.format_figure(item.measured, item.rounding, item.unit).removesuffix(f" {item.unit}"),
        "entered": notes.get("not_set", "not set") if item.entered is None else setup_check.format_figure(item.entered, item.rounding, item.unit),
        "unit": item.unit,
        "source": notes.get(item.source, item.source),
        "note": f"\n{disarm}" if disarm else "",
    }


async def _refusal_form(
    flow: Any, item: setup_check.Suggestion, fresh: Mapping[str, Any], code: str,
) -> ConfigFlowResult:
    return cast("ConfigFlowResult", flow.async_show_form(
        step_id=APPLY_STEP, data_schema=_CONFIRM_SCHEMA, errors={"base": code},
        description_placeholders=await _apply_placeholders(flow.hass, item, fresh)))


async def _confirm_apply(
    flow: Any, nodes: Sequence[Any], validate: _Validate,
    key: str, suggestions: Sequence[setup_check.Suggestion], fresh: Mapping[str, Any],
) -> ConfigFlowResult:
    item = next((s for s in suggestions if s.key == key and not s.why_refused), None)
    if item is None:
        refused = next((s for s in suggestions if s.key == key and s.why_refused and s.why_refused not in _NOTE_REFUSALS), None)
        if refused is None:
            return await settings_index.parent_menu(flow, nodes, STEP)
        return await _refusal_form(flow, refused, fresh, refused.why_refused)
    errors, saved = validate({item.key: setup_check.snap(item.key, item.measured)}, dict(fresh))
    if errors:
        return await _refusal_form(flow, item, fresh, next(iter(errors.values())))
    flow.hass.config_entries.async_update_entry(flow._entry, options={**flow._entry.options, **saved})
    return await settings_index.parent_menu(flow, nodes, STEP)


def apply_step(
    nodes: Sequence[Any], validate: _Validate,
) -> Callable[..., Awaitable[ConfigFlowResult]]:
    """Shared confirm step for one suggested figure; writes only on ``confirm=True`` after fresh re-validation."""

    async def step(flow: Any, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        state = getattr(flow, "_setup_check", None)
        key = getattr(flow, "_setup_check_key", "")
        if state is None or not key:
            return await settings_index.parent_menu(flow, nodes, STEP)
        if user_input is not None and not user_input.get("confirm"):
            return await settings_index.parent_menu(flow, nodes, STEP)
        _wanted, _shown_map, _actions, evidence, verdicts, live_rows = state
        fresh = {**flow._entry.data, **flow._entry.options}
        suggestions = _filter_suggestions(setup_check.suggested_figures(evidence, verdicts, live_rows, fresh), fresh, validate)
        if user_input is None:
            item = next((s for s in suggestions if s.key == key and not s.why_refused), None)
            if item is None:
                return await settings_index.parent_menu(flow, nodes, STEP)
            return cast("ConfigFlowResult", flow.async_show_form(
                step_id=APPLY_STEP, data_schema=_CONFIRM_SCHEMA,
                description_placeholders=await _apply_placeholders(flow.hass, item, fresh)))
        return await _confirm_apply(flow, nodes, validate, key, suggestions, fresh)

    return step


def take_over_step(
    key: str, nodes: Sequence[Any], validate: _Validate,
) -> Callable[..., Awaitable[ConfigFlowResult]]:
    """Bind one ``take_over_<key>`` menu entry onto the shared confirm step."""
    shared = apply_step(nodes, validate)

    async def step(flow: Any, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        flow._setup_check_key = key
        return await shared(flow, user_input)

    return step


def bind_steps(cls: type[Any], nodes: Sequence[Any], fields: Sequence[Any], validate: _Validate) -> None:
    """Attach the set-up check, confirm step, and all four ``take_over_<key>`` steps to ``cls``."""
    cls.async_step_setup_check = check_step(nodes, fields, validate)
    cls.async_step_setup_check_apply = apply_step(nodes, validate)
    for key in setup_check.SUGGESTED_KEYS:
        setattr(cls, f"async_step_take_over_{key}", take_over_step(key, nodes, validate))
