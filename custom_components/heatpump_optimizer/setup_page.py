"""What the setup check says on a page: the user's words for its verdicts, and the pages its questions lead to."""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any

import voluptuous as vol
from homeassistant.core import HomeAssistant

from . import settings_index, setup_check, setup_history
from .const import DOMAIN

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigFlowResult

STEP = "setup_check"
#: The page that asks the building questions, the emitters among them, and the one that asks what is on the power meter.
_BUILDING, _METER = "building_preset", "entities_pump"
_STATES = (setup_check.QUESTION, setup_check.FITS, setup_check.UNCHECKED)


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


def _not_judged(current: Mapping[str, Any], reasons: Mapping[str, str]) -> list[str]:
    """The mapped temperature slots no rule reads, each with its reason."""
    rows = []
    for key, why in setup_check.NOT_JUDGED.items():
        stored = current.get(key)
        named = [entity for entity in (stored if isinstance(stored, list) else [stored]) if entity and isinstance(entity, str)]
        if named:
            rows.append(f"- {', '.join(named)}: {reasons.get(why, why)}")
    return rows


def check_step(nodes: Sequence[Any], fields: Sequence[Any]) -> Callable[..., Awaitable[ConfigFlowResult]]:
    """The options step: what the history says; the submit opens the pages its questions are about, else goes back. It writes nothing."""
    page_of = {row.key: row.step for row in fields}

    async def step(flow: Any, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            options, shown = flow._setup_check
            if len(options) > 1:
                return flow.async_show_menu(step_id=STEP, menu_options=options, description_placeholders=shown)
            return await settings_index.parent_menu(flow, nodes, STEP)
        evidence = await setup_history.async_evidence(flow.hass, flow._entry)
        verdicts = await flow.hass.async_add_executor_job(setup_check.review, evidence)
        rules, reasons = await _phrases(flow.hass, "setup_check_rule"), await _phrases(flow.hass, "setup_check_reason")
        rows = {state: setup_check.lines(evidence, verdicts, state, rules, reasons) for state in _STATES}
        rows[setup_check.UNCHECKED] += _not_judged(flow._current, reasons)
        wanted = {page_of.get(key) for key in setup_check.settings_asked(verdicts)}
        wanted |= {_BUILDING for v in verdicts if v.state == setup_check.QUESTION and v.rule in ("loop_level", "building")}
        wanted |= {_METER for v in verdicts if v.why == "ask_heater"}
        options: dict[str, str] = {}
        # The menu this page stands in is the way back, last.
        back = settings_index.parent_of(nodes, STEP)
        for node in (*(n for n in nodes if n.step in wanted), *(n for n in nodes if n.step == back)):
            options |= await settings_index.translated_menu(flow.hass, "options", node.menu, {node.step: node.label})
        flow._setup_check = options, {state: "\n".join(found) or "-" for state, found in rows.items()}
        return flow.async_show_form(
            step_id=STEP, data_schema=vol.Schema({}), last_step=False, description_placeholders=flow._setup_check[1])

    return step
