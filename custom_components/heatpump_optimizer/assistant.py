"""Pure first-set-up AI assistant core: questionnaire brief, prompt and answer parser.

Imports neither ``homeassistant`` nor ``config_flow``, so unit tests drive this
module directly.
"""
from __future__ import annotations

import json
import math
import re
from collections.abc import Callable, Iterable, Mapping
from typing import Any, Final, NamedTuple

from . import presets, quick_setup
from .const import (
    CONF_BUILDING_ERA,
    CONF_BUILDING_FOUNDATION,
    CONF_BUILDING_STRUCTURE,
    CONF_HEATED_AREA,
    CONF_LOWER_EMITTER,
    CONF_MIXING_VALVE_MODE,
    CONF_PV_ENABLED,
    CONF_TOPOLOGY_LAYOUT,
    CONF_UPPER_EMITTER,
    DEFAULT_HEATED_AREA,
)

ANSWER_FORMAT_VERSION: Final = "hpo-suggest/1"
ANSWER_FIELD: Final = "assistant_answer"
_MAX_SUGGESTIONS: Final = 12
_MAX_REASON_CHARS: Final = 200
# Raw reason text sanitised: the link patterns rescan from every "[" (#4506).
_MAX_RAW_REASON_CHARS: Final = 4 * _MAX_REASON_CHARS
_MAX_BRIEF_BYTES: Final = 8192
_MAX_PROMPT_BRIEF_BYTES: Final = 12288

_SETUP_EXCLUDE_KEYS: Final = frozenset({
    CONF_TOPOLOGY_LAYOUT,
    CONF_MIXING_VALVE_MODE,
    CONF_PV_ENABLED,
})
_RE_MD_IMAGE: Final = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_RE_MD_LINK: Final = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_RE_URL: Final = re.compile(r"(?:https?://|ftp://|www\.)\S+", re.IGNORECASE)
_RE_MD_CHARS: Final = re.compile(r"[*_`#\[\]~>]")
_RE_SPACE: Final = re.compile(r"[\x00-\x1f\x7f\s]+")

class _CatalogItem(NamedTuple):
    """One quick-setup question the assistant may answer."""

    key: str
    kind: str
    minimum: float | None = None
    maximum: float | None = None
    unit: str | None = None
    options: tuple[str, ...] = ()


class AcceptedSuggestion(NamedTuple):
    """Validated setting suggestion ready for review."""

    key: str
    value: Any
    reason: str


class RefusedSuggestion(NamedTuple):
    """Refused suggestion with its deterministic classification."""

    key: str
    value: Any
    reason_class: str
    detail: str


class _ParsedSuggestions(NamedTuple):
    """Result of parsing and validating one model answer."""

    accepted: tuple[AcceptedSuggestion, ...]
    refused: tuple[RefusedSuggestion, ...]
    error: str | None = None


def _sanitize_reason(text: str) -> str:
    """Strip markdown and URLs from model text and cap length."""
    cleaned = _RE_MD_IMAGE.sub("", text[:_MAX_RAW_REASON_CHARS])
    cleaned = _RE_MD_LINK.sub(r"\1", cleaned)
    cleaned = _RE_URL.sub("", cleaned)
    cleaned = _RE_MD_CHARS.sub("", cleaned)
    cleaned = _RE_SPACE.sub(" ", cleaned).strip()
    if len(cleaned) > _MAX_REASON_CHARS:
        cleaned = cleaned[: _MAX_REASON_CHARS - 1].rstrip() + "…"
    return cleaned


def _validate_number(item: _CatalogItem, val: Any) -> tuple[bool, str, str]:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return False, "wrong-type", f"expected number for {item.key}"
    try:
        fval = float(val)
    except OverflowError:  # a JSON integer has no size limit (#4498)
        fval = math.inf
    if not math.isfinite(fval):
        return False, "out-of-range", f"non-finite number for {item.key}"
    if item.minimum is not None and fval < item.minimum:
        return False, "out-of-range", f"{fval} below min {item.minimum}"
    if item.maximum is not None and fval > item.maximum:
        return False, "out-of-range", f"{fval} above max {item.maximum}"
    return True, "", ""


def _validate_boolean(item: _CatalogItem, val: Any) -> tuple[bool, str, str]:
    if not isinstance(val, bool):
        return False, "wrong-type", f"expected boolean for {item.key}"
    return True, "", ""


def _validate_select(item: _CatalogItem, val: Any) -> tuple[bool, str, str]:
    if not isinstance(val, str):
        return False, "wrong-type", f"expected option string for {item.key}"
    if val not in item.options:
        return False, "invalid-option", f"{val!r} not in allowed options"
    return True, "", ""


_KIND_VALIDATORS: Final[dict[str, Callable[[_CatalogItem, Any], tuple[bool, str, str]]]] = {
    "number": _validate_number,
    "boolean": _validate_boolean,
    "select": _validate_select,
}


def _strip_json_fence(raw_text: str) -> str:
    text = raw_text.strip()
    if text.startswith("```") and text.endswith("```"):
        lines = text.splitlines()
        if len(lines) >= 2:
            return "\n".join(lines[1:-1]).strip()
    return text


def _reject_constant(token: str) -> Any:
    raise ValueError(f"Non-finite constant {token!r} is not allowed")


def _parse_json_envelope(raw_text: str) -> tuple[list[dict[str, Any]] | None, str | None]:
    """Decode and validate the ``hpo-suggest/1`` envelope."""
    text = _strip_json_fence(raw_text)
    if not text:
        return None, "unknown-format"
    try:
        doc = json.loads(text, parse_constant=_reject_constant)
        # A lone surrogate decodes, but no reply or page can carry it.
        json.dumps(doc, ensure_ascii=False).encode()
    except (ValueError, TypeError, RecursionError):
        return None, "unknown-format"
    if not isinstance(doc, dict) or set(doc) != {"format", "items"}:
        return None, "unknown-format"
    if doc.get("format") != ANSWER_FORMAT_VERSION:
        return None, "unknown-format"
    items = doc.get("items")
    if not isinstance(items, list):
        return None, "unknown-format"
    if len(items) > _MAX_SUGGESTIONS:
        return None, "too-many-items"
    return items, None


def _shown_value(val: Any) -> Any:
    """``val`` as a refusal carries it: a container or an integer past 64 bits,
    which the service's JSON reply cannot, becomes the name of its type."""
    if isinstance(val, (dict, list)) or (type(val) is int and val.bit_length() > 63):
        return type(val).__name__
    return val


def _validate_parsed_entry(
    entry: Any, seen_keys: set[str]
) -> tuple[str | None, AcceptedSuggestion | None, RefusedSuggestion | None]:
    """Validate one parsed answer item into error, accepted, or refused."""
    if not isinstance(entry, dict) or set(entry) != {"key", "value", "reason"}:
        return "malformed-item", None, None
    key, val, reason_raw = entry["key"], entry["value"], entry["reason"]
    if not isinstance(key, str) or not isinstance(reason_raw, str):
        return "malformed-item", None, None
    shown = _shown_value(val)
    if key in seen_keys:
        return None, None, RefusedSuggestion(key, shown, "duplicate-key", "duplicate key in answer")
    seen_keys.add(key)
    item = _SETUP_CATALOG.get(key)
    if item is None:
        if key in _SETUP_EXCLUDE_KEYS:
            return None, None, RefusedSuggestion(key, shown, "not-suggestible", "setting is not suggestible")
        return None, None, RefusedSuggestion(key, shown, "unknown-key", "unknown setting key")
    ok, err_cls, detail = _KIND_VALIDATORS[item.kind](item, val)
    if not ok:
        return None, None, RefusedSuggestion(key, shown, err_cls, detail)
    return None, AcceptedSuggestion(key=key, value=val, reason=_sanitize_reason(reason_raw)), None


_SETUP_BOOLEAN_FIELDS: Final = tuple(quick_setup.FIELD_QUESTIONS)
_SETUP_ENUM_FIELDS: Final[dict[str, tuple[str, ...]]] = {
    CONF_BUILDING_STRUCTURE: tuple(presets.STRUCTURES),
    CONF_BUILDING_ERA: tuple(presets.ERAS),
    CONF_BUILDING_FOUNDATION: tuple(presets.FOUNDATIONS),
    CONF_UPPER_EMITTER: tuple(presets.EMITTERS),
    CONF_LOWER_EMITTER: tuple(presets.EMITTERS),
}
_SETUP_CATALOG: Final[dict[str, _CatalogItem]] = {
    **{key: _CatalogItem(key=key, kind="boolean") for key in _SETUP_BOOLEAN_FIELDS},
    **{
        key: _CatalogItem(key=key, kind="select", options=opts)
        for key, opts in _SETUP_ENUM_FIELDS.items()
    },
    CONF_HEATED_AREA: _CatalogItem(
        key=CONF_HEATED_AREA, kind="number", minimum=20.0, maximum=1000.0, unit="m²"
    ),
}


def build_setup_brief() -> dict[str, Any]:
    """Questionnaire schema brief for first-time setup with zero HA state."""
    brief = {
        "questions": {
            key: {
                "type": item.kind,
                **({"default": quick_setup.SHIPPED_ANSWERS[key]} if key in quick_setup.SHIPPED_ANSWERS else {}),
                **({"options": list(item.options)} if item.options else {}),
                **({"min": item.minimum, "max": item.maximum, "step": None, "unit": item.unit} if item.kind == "number" else {}),
                **({"default": DEFAULT_HEATED_AREA} if key == CONF_HEATED_AREA else {}),
            }
            for key, item in _SETUP_CATALOG.items()
        }
    }
    encoded = json.dumps(brief, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(encoded) > _MAX_BRIEF_BYTES:
        raise ValueError("Setup brief exceeds 8 kB cap")
    return brief


def render_setup_prompt(brief: Mapping[str, Any], language: str, notes: str = "") -> str:
    """Render the setup prompt and brief JSON (12 kB cap asserted)."""
    extra = f"\nHouse description:\n{_sanitize_reason(notes)}\n" if notes.strip() else ""
    brief_json = json.dumps(brief, ensure_ascii=False, separators=(",", ":"))
    if len(brief_json.encode("utf-8")) > _MAX_BRIEF_BYTES:
        raise ValueError("Setup brief exceeds 8 kB cap")
    prompt = (
        "You are pre-filling Heat Pump Optimizer quick-setup answers. Reply ONLY with one JSON object "
        f'matching format "{ANSWER_FORMAT_VERSION}": '
        f'{{"format": "{ANSWER_FORMAT_VERSION}", "items": [{{"key": "<key>", "value": <val>, "reason": "<short>"}}]}}.\n'
        f"Rules: at most {_MAX_SUGGESTIONS} items; "
        "only keys under brief.questions; never propose topology_layout, "
        "mixing_valve_mode, pv_enabled, or temperatures; "
        f'write each "reason" in language "{language}" (plain text, <= {_MAX_REASON_CHARS} chars, no URLs).\n'
        f"{extra}\nBrief JSON:\n```json\n{brief_json}\n```"
    )
    if len(prompt.encode("utf-8")) > _MAX_PROMPT_BRIEF_BYTES:
        raise ValueError("Setup prompt + brief exceeds 12 kB cap")
    return prompt


def parse_setup_answer(raw_text: str) -> _ParsedSuggestions:
    """Parse and validate a first-time setup questionnaire suggestion."""
    raw_items, envelope_err = _parse_json_envelope(raw_text)
    if envelope_err is not None or raw_items is None:
        return _ParsedSuggestions((), (), error=envelope_err)

    accepted: list[AcceptedSuggestion] = []
    refused: list[RefusedSuggestion] = []
    seen_keys: set[str] = set()
    for entry in raw_items:
        item_err, acc, ref = _validate_parsed_entry(entry, seen_keys)
        if item_err is not None:
            return _ParsedSuggestions((), (), error=item_err)
        if acc is not None:
            accepted.append(acc)
        elif ref is not None:
            refused.append(ref)
    return _ParsedSuggestions(tuple(accepted), tuple(refused), error=None)


AI_TASK_FIELD: Final = "ai_task_entity"
NOTES_FIELD: Final = "assistant_notes"
SETUP_KEYS: Final = tuple(_SETUP_CATALOG)
_VALUE_FIELDS: Final = ("value_number", "value_boolean", "value_text")


def suggest_structure(keys: Iterable[str]) -> dict[str, Any]:
    """AI Task structure for an ``hpo-suggest/1`` answer over ``keys``.

    One optional value field per JSON kind, because no selector serialises to an
    untyped value and the parser refuses coercion; ``answer_from_structured``
    renames the one filled field back to ``value``.
    """
    return {
        "format": {"required": True, "selector": {"select": {"options": [ANSWER_FORMAT_VERSION]}}},
        "items": {
            "required": True,
            "selector": {
                "object": {
                    "multiple": True,
                    "fields": {
                        "key": {"required": True, "selector": {"select": {"options": list(keys)}}},
                        "reason": {"required": True, "selector": {"text": {}}},
                        "value_number": {"selector": {"number": {}}},
                        "value_boolean": {"selector": {"boolean": {}}},
                        "value_text": {"selector": {"text": {}}},
                    },
                }
            },
        },
    }


def _item_from_structured(item: Any) -> Any:
    """Rename an item's one non-null value field to ``value``; else pass it through."""
    if not isinstance(item, dict) or "value" in item:
        return item
    filled = [field for field in _VALUE_FIELDS if item.get(field) is not None]
    if len(filled) != 1:
        return item
    renamed = {k: v for k, v in item.items() if k not in _VALUE_FIELDS}
    renamed["value"] = item[filled[0]]
    return renamed


def answer_from_structured(data: Any) -> str:
    """Map AI Task structured ``data`` to the answer text the parsers read.

    Nothing is converted or rounded: a dict keeps every key it returned, each
    item only has its value field renamed, so a shape the parser refuses for a
    pasted answer is refused here alike. Data JSON cannot carry is no answer.
    """
    if not isinstance(data, dict):
        return ""
    mapped = dict(data)
    if isinstance(mapped.get("items"), list):
        mapped["items"] = [_item_from_structured(item) for item in mapped["items"]]
    try:
        return json.dumps(mapped)
    except (ValueError, TypeError, RecursionError):
        return ""
