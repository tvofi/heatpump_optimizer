"""Pure AI setup assistant core: catalog, briefs, answer parser, and shape guard.

Imports neither ``homeassistant`` nor ``config_flow``; all registries, options
pages, and predicates arrive from callers so unit tests drive this module
directly. ``zone_answers``, which judges a zones suggestion, is pure as well.
"""
from __future__ import annotations

import json
import math
import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any, Final, NamedTuple

from . import presets, quick_setup, zone_answers
from .const import (
    COMBI_TANK_CUSTOM,
    COMBI_TANK_PRESETS,
    COMPRESSOR_MODULATIONS,
    CONF_BUILDING_ERA,
    CONF_BUILDING_FOUNDATION,
    CONF_BUILDING_STRUCTURE,
    CONF_COMPRESSOR_MODULATION,
    CONF_DHW_COMBI_TANK_ENABLED,
    CONF_DHW_COMBI_TANK_TYPE,
    CONF_HEATED_AREA,
    CONF_LOWER_EMITTER,
    CONF_MIXING_VALVE_MODE,
    CONF_PV_ENABLED,
    CONF_TOPOLOGY_LAYOUT,
    CONF_TWO_ZONE_MODE,
    CONF_UPPER_EMITTER,
    CONF_ZONE_GROUPS,
    DEFAULT_DHW_COMBI_TANK_ENABLED,
    DEFAULT_HEATED_AREA,
    DEFAULT_PV_ENABLED,
    TWO_ZONE_MODES,
)
from .zone_groups import ZONE_GROUPS_MAX

ANSWER_FORMAT_VERSION: Final = "hpo-suggest/1"
ANSWER_FIELD: Final = "assistant_answer"
_MAX_SUGGESTIONS: Final = 12
_MAX_REASON_CHARS: Final = 200
# Raw reason text sanitised: the link patterns rescan from every "[" (#4506).
_MAX_RAW_REASON_CHARS: Final = 4 * _MAX_REASON_CHARS
_MAX_BRIEF_BYTES: Final = 8192
_MAX_PROMPT_BRIEF_BYTES: Final = 12288
STAGING_TTL_SECONDS: Final = 300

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

#: Fallback enum values if a registry row does not supply options directly.
_FALLBACK_SELECT_OPTIONS: Final[dict[str, tuple[str, ...]]] = {
    CONF_MIXING_VALVE_MODE: (),
    CONF_TWO_ZONE_MODE: tuple(TWO_ZONE_MODES),
    CONF_COMPRESSOR_MODULATION: tuple(COMPRESSOR_MODULATIONS),
    CONF_DHW_COMBI_TANK_TYPE: (*COMBI_TANK_PRESETS, COMBI_TANK_CUSTOM),
}
_CONTEXT_ENUM_KEYS: Final = tuple(_FALLBACK_SELECT_OPTIONS)


class _CatalogItem(NamedTuple):
    """One active suggestible setting in this installation.

    ``context`` is the installation's configuration, which only kind ``zones``
    needs: its validator judges a value against the rooms and stored zones.
    """

    key: str
    page: str
    label: str
    section: str | None
    kind: str
    minimum: float | None = None
    maximum: float | None = None
    step: float | None = None
    unit: str | None = None
    options: tuple[str, ...] = ()
    context: Mapping[str, Any] | None = None


class CatalogSnapshot(NamedTuple):
    """Derived suggestible catalog plus refusal classification sets."""

    items: dict[str, _CatalogItem]
    marked_keys: frozenset[str]
    all_option_keys: frozenset[str]
    owning_pages: dict[str, str]


class _BriefEntry(NamedTuple):
    """One allow-listed leaf or section read into the tuning brief."""

    key: str
    source: str
    path: tuple[str, ...]
    kind: str


class AcceptedSuggestion(NamedTuple):
    """Validated setting suggestion ready for review."""

    key: str
    value: Any
    reason: str
    page: str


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
    unchanged: tuple[str, ...]
    error: str | None = None


#: Literal path table governing every leaf permitted inside a tuning brief.
_BRIEF_PATH_TABLE: Final[tuple[_BriefEntry, ...]] = (
    _BriefEntry("config", "config", (), "catalog"),
    _BriefEntry("roles", "roles", (), "role_bools"),
    # Plant shape booleans from the shape guard tuple.
    _BriefEntry("dhw_on", "shape_bool", ("dhw_on",), "boolean"),
    _BriefEntry("two_zones", "shape_bool", ("two_zones",), "boolean"),
    _BriefEntry("buffer_is_store", "shape_bool", ("buffer_is_store",), "boolean"),
    _BriefEntry("combi_tank_active", "shape_bool", ("combi_tank_active",), "boolean"),
    _BriefEntry("wood_on", "shape_bool", ("wood_on",), "boolean"),
    # Plant shape context enums from stored config, validated by registry options.
    *(_BriefEntry(k, "shape_enum", (k,), "enum") for k in _CONTEXT_ENUM_KEYS),
    # Plan summary scalars.
    _BriefEntry("plan_stale", "plan", ("plan_stale",), "boolean"),
    _BriefEntry("space_steps", "plan", ("space", "steps"), "int"),
    _BriefEntry("space_slots", "plan", ("space", "slots"), "int"),
    _BriefEntry("space_total_energy_kwh", "plan", ("space", "total_energy_kwh"), "number"),
    _BriefEntry("space_total_cost", "plan", ("space", "total_cost"), "number"),
    _BriefEntry("dhw_steps", "plan", ("dhw", "steps"), "int"),
    _BriefEntry("dhw_slots", "plan", ("dhw", "slots"), "int"),
    _BriefEntry("dhw_total_energy_kwh", "plan", ("dhw", "total_energy_kwh"), "number"),
    _BriefEntry("dhw_total_cost", "plan", ("dhw", "total_cost"), "number"),
    # Stale inputs count only (never entity ids or free text).
    _BriefEntry("stale_count", "inputs", ("stale_inputs",), "len"),
    # Learning scalars and learned flags.
    _BriefEntry("dhw_cooling_rate", "learning", ("dhw_cooling_rate",), "number"),
    _BriefEntry("dhw_cooling_samples", "learning", ("dhw_cooling_samples",), "int"),
    _BriefEntry("dhw_cooling_rate_learned", "learning", ("dhw_cooling_rate_learned",), "boolean"),
    _BriefEntry("buffer_cooling_rate", "learning", ("buffer_cooling_rate",), "number"),
    _BriefEntry("buffer_cooling_samples", "learning", ("buffer_cooling_samples",), "int"),
    _BriefEntry("buffer_cooling_rate_learned", "learning", ("buffer_cooling_rate_learned",), "boolean"),
    _BriefEntry("house_heat_loss_scale", "learning", ("house_heat_loss_scale",), "number"),
    _BriefEntry("house_heat_loss_samples", "learning", ("house_heat_loss_samples",), "int"),
    _BriefEntry("house_heat_loss_learned", "learning", ("house_heat_loss_learned",), "boolean"),
    _BriefEntry("lower_floor_loss_ratio", "learning", ("lower_floor_loss_ratio",), "number"),
    _BriefEntry("lower_floor_loss_samples", "learning", ("lower_floor_loss_samples",), "int"),
    _BriefEntry("lower_floor_loss_learned", "learning", ("lower_floor_loss_learned",), "boolean"),
    _BriefEntry("cop_scale", "learning", ("cop_scale",), "number"),
    _BriefEntry("cop_samples", "learning", ("cop_samples",), "int"),
    _BriefEntry("measured_cop", "learning", ("measured_cop",), "number"),
    _BriefEntry("defrost_derate", "learning", ("defrost_derate",), "number"),
    _BriefEntry("defrost_samples", "learning", ("defrost_samples",), "int"),
    # Numeric fields of DiagnosisReport from payload.py.
    _BriefEntry("predicted", "last_diagnosis", ("predicted",), "number"),
    _BriefEntry("actual", "last_diagnosis", ("actual",), "number"),
    _BriefEntry("residual", "last_diagnosis", ("residual",), "number"),
    _BriefEntry("unexplained", "last_diagnosis", ("unexplained",), "number"),
)


def _number_widget_spec(cfg: Mapping[str, Any]) -> dict[str, Any]:
    raw_step = cfg.get("step")
    step = float(raw_step) if isinstance(raw_step, (int, float)) and raw_step > 0 else None
    minimum = float(cfg["min"]) if cfg.get("min") is not None else None
    maximum = float(cfg["max"]) if cfg.get("max") is not None else None
    unit = str(cfg["unit_of_measurement"]) if cfg.get("unit_of_measurement") else None
    return {"kind": "number", "minimum": minimum, "maximum": maximum, "step": step, "unit": unit}


def _select_widget_spec(cfg: Mapping[str, Any]) -> dict[str, Any] | None:
    if cfg.get("custom_value"):
        return None
    opts = tuple(
        opt["value"] if isinstance(opt, Mapping) else str(opt)
        for opt in (cfg.get("options") or ())
    )
    return {"kind": "select", "options": opts} if opts else None


def _widget_spec(widget: Any) -> dict[str, Any] | None:
    """Extract kind and bounds from a number, boolean, or closed select widget."""
    name = type(widget).__name__
    if widget is bool or name == "BooleanSelector":
        return {"kind": "boolean"}
    cfg = getattr(widget, "config", None) or {}
    if name == "NumberSelector":
        return _number_widget_spec(cfg)
    if name == "SelectSelector":
        return _select_widget_spec(cfg)
    return None


def assert_registry_marks(
    rows: Sequence[Any],
    *,
    two_zone_fields: Iterable[str],
    page_gates: Mapping[str, Callable[[Mapping[str, Any]], bool]],
    by_hass_type: type[Any],
    computed_type: type[Any],
    zone_gate_fn: Callable[[Mapping[str, Any]], bool],
) -> None:
    """Assert registry invariant on every suggest-marked row."""
    zone_keys = set(two_zone_fields)
    seen_pages: dict[str, str] = {}
    for row in rows:
        if not getattr(row, "suggest", False):
            continue
        assert row.widget is not by_hass_type and not isinstance(row.widget, by_hass_type), (
            f"Marked row {row.key!r} cannot use _ByHass widget"
        )
        assert not isinstance(row.default, computed_type), (
            f"Marked row {row.key!r} cannot use _Computed default"
        )
        assert _widget_spec(row.widget) is not None, (
            f"Marked row {row.key!r} has non-suggestible widget {row.widget!r}"
        )
        assert row.key not in seen_pages, (
            f"Marked key {row.key!r} appears on multiple pages ({seen_pages[row.key]}, {row.step})"
        )
        seen_pages[row.key] = row.step
        if row.key in zone_keys:
            has_gate = page_gates.get(row.step) is zone_gate_fn or row.when is zone_gate_fn
            assert has_gate, f"Two-zone marked row {row.key!r} lacks zone gate"


def build_page_gates(
    two_zone_fn: Callable[[Mapping[str, Any]], bool],
    dhw_fn: Callable[[Mapping[str, Any]], bool],
) -> dict[str, Callable[[Mapping[str, Any]], bool]]:
    """Standard catalog page gates built purely from existing predicates."""
    return {
        "hot_water": dhw_fn,
        "hot_water_tank": dhw_fn,
        "hot_water_pumps": dhw_fn,
        "thermal_model_zones": two_zone_fn,
        "solar_pv": lambda cfg: bool(cfg.get(CONF_PV_ENABLED, DEFAULT_PV_ENABLED)),
    }


def build_row_gates() -> dict[str, Callable[[Mapping[str, Any]], bool]]:
    """Key-level stored gates for conditionally suggestible fields."""
    return {
        "combi_dhw_effectiveness": lambda cfg: bool(
            cfg.get(CONF_DHW_COMBI_TANK_ENABLED, DEFAULT_DHW_COMBI_TANK_ENABLED)
        ),
    }


def _catalog_item(
    row: Any,
    entry: Any,
    stored: Mapping[str, Any],
    p_gates: Mapping[str, Callable[[Mapping[str, Any]], bool]],
    r_gates: Mapping[str, Callable[[Mapping[str, Any]], bool]],
) -> _CatalogItem | None:
    """Return one active catalog item or None if inactive or unsuggestible."""
    if not getattr(row, "suggest", False) or not row.key or entry is None:
        return None
    if row.when is not None and not row.when(stored):
        return None
    pgate = p_gates.get(row.step)
    if pgate is not None and not pgate(stored):
        return None
    rgate = r_gates.get(row.key)
    if rgate is not None and not rgate(stored):
        return None
    spec = _widget_spec(row.widget)
    if spec is None:
        return None
    return _CatalogItem(
        key=row.key,
        page=row.step,
        label=str(getattr(entry, "label", row.key)),
        section=getattr(entry, "section", None),
        kind=spec["kind"],
        minimum=spec.get("minimum"),
        maximum=spec.get("maximum"),
        step=spec.get("step"),
        unit=spec.get("unit"),
        options=spec.get("options", ()),
    )


def build_catalog(
    index_entries: Sequence[Any],
    rows: Sequence[Any],
    stored: Mapping[str, Any],
    page_gates: Mapping[str, Callable[[Mapping[str, Any]], bool]] | None = None,
    row_gates: Mapping[str, Callable[[Mapping[str, Any]], bool]] | None = None,
) -> CatalogSnapshot:
    """Project options index entries and registry rows into an active catalog."""
    p_gates = page_gates or {}
    r_gates = row_gates or {}
    by_key = {row.key: row for row in rows if row.key}
    index_by_key = {entry.key: entry for entry in index_entries}
    marked_keys = frozenset(row.key for row in rows if getattr(row, "suggest", False) and row.key)
    all_option_keys = frozenset(by_key) | {CONF_TOPOLOGY_LAYOUT, "operation_mode"}
    owning_pages = {row.key: row.step for row in rows if getattr(row, "suggest", False) and row.key}

    items: dict[str, _CatalogItem] = {}
    for row in rows:
        item = _catalog_item(row, index_by_key.get(row.key), stored, p_gates, r_gates)
        if item is not None:
            items[item.key] = item
    return CatalogSnapshot(
        items=items,
        marked_keys=marked_keys,
        all_option_keys=all_option_keys,
        owning_pages=owning_pages,
    )


def with_zones(catalog: CatalogSnapshot, stored: Mapping[str, Any]) -> CatalogSnapshot:
    """``catalog`` with the heated-zones setting, where room thermometers exist."""
    if not zone_answers.configured_rooms(stored):
        return catalog
    item = _CatalogItem(
        key=CONF_ZONE_GROUPS, page="zone_groups", label="Heated zones", section=None, kind="zones", context=stored
    )
    return CatalogSnapshot(
        items={**catalog.items, item.key: item},
        marked_keys=catalog.marked_keys | {item.key},
        all_option_keys=catalog.all_option_keys | {item.key},
        owning_pages={**catalog.owning_pages, item.key: item.page},
    )


def without_zones(catalog: CatalogSnapshot) -> CatalogSnapshot:
    """``catalog`` without the heated-zones setting: its brief would not fit."""
    drop = {CONF_ZONE_GROUPS}
    return CatalogSnapshot(
        items={k: v for k, v in catalog.items.items() if k not in drop},
        marked_keys=catalog.marked_keys - drop,
        all_option_keys=catalog.all_option_keys - drop,
        owning_pages={k: v for k, v in catalog.owning_pages.items() if k not in drop},
    )


def stored_value(key: str, stored: Mapping[str, Any]) -> Any:
    """A setting as the assistant sees it: zones as numbers, never ids or labels."""
    if key == CONF_ZONE_GROUPS:
        return zone_answers.suggestion_of(stored)
    return stored.get(key)


def describe_zones(zones: Sequence[Mapping[str, Any]] | None) -> str:
    """Zones in the assistant's form, in plain words for the review page."""
    told = []
    for number, zone in enumerate(zones or (), 1):
        rooms = len(zone.get("rooms", ()))
        words = [
            _sanitize_reason(zone.get("label", "")) or f"zone {zone.get('zone', number)}",
            f"{rooms} room{'' if rooms == 1 else 's'}",
            zone.get("emitter", "direct"),
            f"{zone['area_m2']:g} m²",
            *(f"{name} {zone[name + '_c']:g} °C" for name in ("day", "night") if name + "_c" in zone),
        ]
        told.append(", ".join(words))
    return "; ".join(told) or "unset"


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


def _same_value(stored: Any, proposed: Any) -> bool:
    """Compare stored and proposed scalar settings cleanly across int/float."""
    if isinstance(stored, bool) or isinstance(proposed, bool):
        return type(stored) is type(proposed) and stored == proposed
    if isinstance(stored, (int, float)) and isinstance(proposed, (int, float)):
        return math.isclose(float(stored), float(proposed), rel_tol=1e-9, abs_tol=1e-9)
    return bool(stored == proposed)


def _is_on_step_grid(value: float, minimum: float | None, step: float) -> bool:
    """True when value lands on ``minimum + k * step`` within float tolerance."""
    base = 0.0 if minimum is None else float(minimum)
    steps = (value - base) / step
    if not math.isfinite(steps):
        return False
    k = round(steps)
    snapped = base + k * step
    tol = 1e-6 * max(1.0, abs(step), abs(value))
    return abs(snapped - value) <= tol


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
    if item.step is not None and not _is_on_step_grid(fval, item.minimum, item.step):
        return False, "off-step-grid", f"{fval} off step {item.step}"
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


def _validate_zones(item: _CatalogItem, val: Any) -> tuple[bool, str, str]:
    try:
        zone_answers.suggested_answers(val, item.context or {})
    except ValueError as err:
        return False, "invalid-zones", str(err)[:_MAX_REASON_CHARS]
    return True, "", ""


_KIND_VALIDATORS: Final[dict[str, Callable[[_CatalogItem, Any], tuple[bool, str, str]]]] = {
    "number": _validate_number,
    "boolean": _validate_boolean,
    "select": _validate_select,
    "zones": _validate_zones,
}


def _check_shape_guard(
    shape_fn: Callable[[Mapping[str, Any]], tuple[bool, bool, bool, bool, bool]],
    stored: Mapping[str, Any],
    items: Sequence[AcceptedSuggestion],
) -> tuple[tuple[AcceptedSuggestion, ...], tuple[RefusedSuggestion, ...]]:
    """Refuse items individually or jointly that change the plant shape tuple.

    Zone groups are left out on both sides: proposing them is not a shape change.
    """

    def shape(config: Mapping[str, Any]) -> tuple[bool, bool, bool, bool, bool]:
        return shape_fn({k: v for k, v in config.items() if k != CONF_ZONE_GROUPS})

    baseline = shape(stored)
    surviving: list[AcceptedSuggestion] = []
    refused: list[RefusedSuggestion] = []
    for item in items:
        if shape({**stored, item.key: item.value}) != baseline:
            refused.append(
                RefusedSuggestion(item.key, item.value, "changes-plant-shape", "changes plant shape")
            )
        else:
            surviving.append(item)
    if surviving:
        joint = {**stored, **{item.key: item.value for item in surviving}}
        if shape(joint) != baseline:
            for item in surviving:
                refused.append(
                    RefusedSuggestion(
                        item.key, item.value, "changes-plant-shape", "jointly changes plant shape"
                    )
                )
            surviving = []
    return tuple(surviving), tuple(refused)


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
    entry: Any,
    catalog: CatalogSnapshot,
    stored: Mapping[str, Any],
    seen_keys: set[str],
) -> tuple[str | None, AcceptedSuggestion | None, RefusedSuggestion | None, str | None]:
    """Validate one parsed answer item into error, accepted, refused, or unchanged."""
    if not isinstance(entry, dict) or set(entry) != {"key", "value", "reason"}:
        return "malformed-item", None, None, None
    key, val, reason_raw = entry["key"], entry["value"], entry["reason"]
    if not isinstance(key, str) or not isinstance(reason_raw, str):
        return "malformed-item", None, None, None
    shown = _shown_value(val)
    if key in seen_keys:
        return None, None, RefusedSuggestion(key, shown, "duplicate-key", "duplicate key in answer"), None
    seen_keys.add(key)
    if key not in catalog.all_option_keys:
        return None, None, RefusedSuggestion(key, shown, "unknown-key", "unknown setting key"), None
    if key not in catalog.marked_keys:
        return None, None, RefusedSuggestion(key, shown, "not-suggestible", "setting is not suggestible"), None
    item = catalog.items.get(key)
    if item is None:
        return None, None, RefusedSuggestion(key, shown, "not-in-this-installation", "setting inactive here"), None
    ok, err_cls, detail = _KIND_VALIDATORS[item.kind](item, val)
    if not ok:
        return None, None, RefusedSuggestion(key, shown, err_cls, detail), None
    current = stored_value(key, stored)
    if current is not None and _same_value(current, val):
        return None, None, None, key
    return None, AcceptedSuggestion(key=key, value=val, reason=_sanitize_reason(reason_raw), page=item.page), None, None


def parse_tuning_answer(
    raw_text: str,
    catalog: CatalogSnapshot,
    stored: Mapping[str, Any],
    shape_fn: Callable[[Mapping[str, Any]], tuple[bool, bool, bool, bool, bool]],
) -> _ParsedSuggestions:
    """Parse and deterministically validate one tuning assistant response."""
    raw_items, envelope_err = _parse_json_envelope(raw_text)
    if envelope_err is not None or raw_items is None:
        return _ParsedSuggestions((), (), (), error=envelope_err)

    valid_items: list[AcceptedSuggestion] = []
    refused: list[RefusedSuggestion] = []
    unchanged: list[str] = []
    seen_keys: set[str] = set()

    for entry in raw_items:
        item_err, acc, ref, unch = _validate_parsed_entry(entry, catalog, stored, seen_keys)
        if item_err is not None:
            return _ParsedSuggestions((), (), (), error=item_err)
        if acc is not None:
            valid_items.append(acc)
        elif ref is not None:
            refused.append(ref)
        elif unch is not None:
            unchanged.append(unch)

    guarded, shape_refused = _check_shape_guard(shape_fn, stored, valid_items)
    refused.extend(shape_refused)
    return _ParsedSuggestions(tuple(guarded), tuple(refused), tuple(unchanged), error=None)


class StoredValueError(ValueError):
    """A stored setting the tuning brief cannot carry, with what the setting accepts."""

    def __init__(self, detail: str, label: str, *, minimum: float | None = None, maximum: float | None = None,
                 unit: str | None = None, options: tuple[str, ...] = ()) -> None:
        super().__init__(detail)
        self.accepts: tuple[Any, ...] = (label, minimum, maximum, unit, options)


def _check_scalar(val: Any, kind: str) -> Any:
    """Validate a scalar brief leaf strictly against its path-table kind."""
    if val is None:
        return None
    if kind == "boolean":
        if not isinstance(val, bool):
            raise ValueError(f"Expected boolean brief leaf, got {type(val).__name__}")
        return val
    if kind == "int":
        if isinstance(val, bool) or not isinstance(val, int):
            raise ValueError(f"Expected int brief leaf, got {type(val).__name__}")
        return val
    if kind == "number":
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
            raise ValueError(f"Expected finite numeric brief leaf, got {val!r}")
        return float(val) if isinstance(val, float) else val
    raise ValueError(f"Unknown brief leaf kind {kind!r}")


def _extract_path(root: Mapping[str, Any] | None, path: tuple[str, ...]) -> Any:
    cur: Any = root
    for seg in path:
        if not isinstance(cur, Mapping):
            return None
        cur = cur.get(seg)
    return cur


def _enum_choices(registry_rows: Sequence[Any] | None) -> dict[str, tuple[str, ...]]:
    choices = dict(_FALLBACK_SELECT_OPTIONS)
    for row in registry_rows or ():
        if row.key in _CONTEXT_ENUM_KEYS:
            spec = _widget_spec(row.widget)
            if spec and spec.get("options"):
                choices[row.key] = spec["options"]
    return choices


def _zones_brief(item: _CatalogItem) -> dict[str, Any]:
    """What the model needs to write the zones: numbers only, no id or label."""
    config = item.context or {}
    ranges = {
        "area_m2": zone_answers.AREA_M2, "loss_factor": zone_answers.LOSS_FACTOR,
        "day_c": zone_answers.TARGET_C, "night_c": zone_answers.TARGET_C,
    }
    value = stored_value(item.key, config)
    return {
        "value": "unset" if value is None else value,
        "type": item.kind,
        "rooms": len(zone_answers.configured_rooms(config)),
        "emitters": list(zone_answers.EMITTER_KINDS),
        "ranges": {name: list(bounds) for name, bounds in ranges.items()},
        "zones_max": ZONE_GROUPS_MAX,
        "label_max_chars": zone_answers.LABEL_MAX_CHARS,
        "rules": (
            "value is the whole list of zones; rooms are numbers from 1 to rooms, each in one zone at most; "
            'a current zone is "zone": n, a new one has a unique "label"; every zone needs area_m2; '
            'at least one zone has an emitter; emitter "none" needs day_c; night_c needs day_c and is at most that'
        ),
    }


def _brief_config_block(
    catalog: CatalogSnapshot, stored: Mapping[str, Any]
) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, item in catalog.items.items():
        if item.kind == "zones":
            out[key] = _zones_brief(item)
            continue
        if key in stored and stored[key] is not None:
            raw_val = stored[key]
            ok, _cls, detail = _KIND_VALIDATORS[item.kind](item, raw_val)
            if not ok:
                # Stored values outside bounds stay numeric if finite; reject strings on numeric slots.
                if item.kind != "number" or isinstance(raw_val, bool) or not isinstance(raw_val, (int, float)) or not math.isfinite(float(raw_val)):
                    raise StoredValueError(detail, item.label, minimum=item.minimum, maximum=item.maximum,
                                           unit=item.unit, options=item.options)
            val: Any = raw_val
        else:
            val = "unset"
        meta: dict[str, Any] = {"value": val, "type": item.kind}
        if item.minimum is not None:
            meta["min"] = item.minimum
        if item.maximum is not None:
            meta["max"] = item.maximum
        if item.step is not None:
            meta["step"] = item.step
        if item.unit is not None:
            meta["unit"] = item.unit
        if item.options:
            meta["options"] = list(item.options)
        out[key] = meta
    return out


def _apply_brief_row(
    brief: dict[str, Any],
    row: _BriefEntry,
    *,
    catalog: CatalogSnapshot,
    stored: Mapping[str, Any],
    shape_map: Mapping[str, bool],
    enum_choices: Mapping[str, tuple[str, ...]],
    optional_entity_keys: Iterable[str],
    sections: Mapping[str, Any],
) -> None:
    """Populate one row from ``_BRIEF_PATH_TABLE`` into ``brief``."""
    if row.source == "config":
        brief["config"] = _brief_config_block(catalog, stored)
    elif row.source == "roles":
        brief["roles"] = {key: bool(stored.get(key)) for key in optional_entity_keys}
    elif row.source == "shape_bool":
        brief.setdefault("shape", {})[row.key] = _check_scalar(shape_map[row.path[0]], "boolean")
    elif row.source == "shape_enum":
        key = row.path[0]
        if key in stored and stored[key] is not None:
            val = stored[key]
            choices = enum_choices.get(key, ())
            if not isinstance(val, str) or val not in choices:
                raise StoredValueError(f"Invalid stored enum value for {key}: {val!r}", key, options=choices)
            brief.setdefault("shape", {})[row.key] = val
        else:
            brief.setdefault("shape", {})[row.key] = "unset"
    elif row.source == "inputs":
        raw_stale = _extract_path(sections.get("inputs"), row.path)
        if raw_stale is None:
            brief.setdefault("inputs", {})[row.key] = 0
        elif isinstance(raw_stale, (list, tuple, set)):
            brief.setdefault("inputs", {})[row.key] = len(raw_stale)
        else:
            raise ValueError("stale_inputs must be a sequence")
    elif row.source in ("plan", "learning", "last_diagnosis"):
        raw = _extract_path(sections.get(row.source), row.path)
        brief.setdefault(row.source, {})[row.key] = _check_scalar(raw, row.kind)
    else:
        raise ValueError(f"Unknown brief source {row.source!r}")


def build_tuning_brief(
    catalog: CatalogSnapshot,
    stored: Mapping[str, Any],
    shape_fn: Callable[[Mapping[str, Any]], tuple[bool, bool, bool, bool, bool]],
    optional_entity_keys: Iterable[str],
    sections: Mapping[str, Any],
    *,
    registry_rows: Sequence[Any] | None = None,
    path_table: Sequence[_BriefEntry] = _BRIEF_PATH_TABLE,
) -> dict[str, Any]:
    """Build the tuning brief strictly from ``path_table`` and enforce 8 kB cap."""
    dhw_on, two_zones, buffer_is_store, combi_active, wood_on = shape_fn(stored)
    shape_map = {
        "dhw_on": dhw_on,
        "two_zones": two_zones,
        "buffer_is_store": buffer_is_store,
        "combi_tank_active": combi_active,
        "wood_on": wood_on,
    }
    enum_choices = _enum_choices(registry_rows)
    brief: dict[str, Any] = {}
    for row in path_table:
        _apply_brief_row(
            brief,
            row,
            catalog=catalog,
            stored=stored,
            shape_map=shape_map,
            enum_choices=enum_choices,
            optional_entity_keys=optional_entity_keys,
            sections=sections,
        )
    encoded = json.dumps(brief, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(encoded) > _MAX_BRIEF_BYTES:
        raise ValueError(f"Tuning brief exceeds {_MAX_BRIEF_BYTES} B ({len(encoded)} B)")
    return brief


def _render_prompt(
    brief: Mapping[str, Any],
    language: str,
    header: str,
    scope_line: str,
    cap_label: str,
    extra: str = "",
) -> str:
    """Format an assistant prompt with compact JSON brief and assert size caps."""
    brief_json = json.dumps(brief, ensure_ascii=False, separators=(",", ":"))
    if len(brief_json.encode("utf-8")) > _MAX_BRIEF_BYTES:
        raise ValueError(f"{cap_label} brief exceeds 8 kB cap")
    prompt = (
        f"{header} Reply ONLY with one JSON object "
        f'matching format "{ANSWER_FORMAT_VERSION}": '
        f'{{"format": "{ANSWER_FORMAT_VERSION}", "items": [{{"key": "<key>", "value": <val>, "reason": "<short>"}}]}}.\n'
        f"Rules: at most {_MAX_SUGGESTIONS} items; {scope_line}; "
        f'write each "reason" in language "{language}" (plain text, <= {_MAX_REASON_CHARS} chars, no URLs).\n'
        f"{extra}\nBrief JSON:\n```json\n{brief_json}\n```"
    )
    if len(prompt.encode("utf-8")) > _MAX_PROMPT_BRIEF_BYTES:
        raise ValueError(f"{cap_label} prompt + brief exceeds 12 kB cap")
    return prompt


def render_tuning_prompt(brief: Mapping[str, Any], language: str) -> str:
    """Render the fixed English prompt plus compact JSON tuning brief."""
    return _render_prompt(
        brief,
        language,
        "You are tuning Heat Pump Optimizer settings.",
        (
            "only keys under brief.config; respect min, max, step, and options "
            "exactly; never change plant shape; never propose comfort temperatures "
            "or hot-water temperatures"
        ),
        "Tuning",
    )


_SETUP_BOOLEAN_FIELDS: Final = tuple(quick_setup.FIELD_QUESTIONS)
_SETUP_ENUM_FIELDS: Final[dict[str, tuple[str, ...]]] = {
    CONF_BUILDING_STRUCTURE: tuple(presets.STRUCTURES),
    CONF_BUILDING_ERA: tuple(presets.ERAS),
    CONF_BUILDING_FOUNDATION: tuple(presets.FOUNDATIONS),
    CONF_UPPER_EMITTER: tuple(presets.EMITTERS),
    CONF_LOWER_EMITTER: tuple(presets.EMITTERS),
}
_SETUP_CATALOG: Final[dict[str, _CatalogItem]] = {
    **{
        key: _CatalogItem(key=key, page="quick_setup", label=key, section=None, kind="boolean")
        for key in _SETUP_BOOLEAN_FIELDS
    },
    **{
        key: _CatalogItem(
            key=key, page="quick_setup", label=key, section=None, kind="select", options=opts
        )
        for key, opts in _SETUP_ENUM_FIELDS.items()
    },
    CONF_HEATED_AREA: _CatalogItem(
        key=CONF_HEATED_AREA,
        page="quick_setup",
        label=CONF_HEATED_AREA,
        section=None,
        kind="number",
        minimum=20.0,
        maximum=1000.0,
        step=None,
        unit="m²",
    ),
}
_SETUP_ALL_KEYS: Final = frozenset(_SETUP_CATALOG) | _SETUP_EXCLUDE_KEYS


def build_setup_brief() -> dict[str, Any]:
    """Questionnaire schema brief for first-time setup with zero HA state."""
    brief = {
        "questions": {
            key: {
                "type": item.kind,
                **({"default": quick_setup.SHIPPED_ANSWERS[key]} if key in quick_setup.SHIPPED_ANSWERS else {}),
                **({"options": list(item.options)} if item.options else {}),
                **({"min": item.minimum, "max": item.maximum, "step": item.step, "unit": item.unit} if item.kind == "number" else {}),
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
    return _render_prompt(
        brief,
        language,
        "You are pre-filling Heat Pump Optimizer quick-setup answers.",
        (
            "only keys under brief.questions; never propose topology_layout, "
            "mixing_valve_mode, pv_enabled, or temperatures"
        ),
        "Setup",
        extra=extra,
    )


def parse_setup_answer(raw_text: str) -> _ParsedSuggestions:
    """Parse and validate a first-time setup questionnaire suggestion."""
    setup_catalog = CatalogSnapshot(
        items=_SETUP_CATALOG,
        marked_keys=frozenset(_SETUP_CATALOG),
        all_option_keys=_SETUP_ALL_KEYS,
        owning_pages={key: "quick_setup" for key in _SETUP_CATALOG},
    )
    return parse_tuning_answer(raw_text, setup_catalog, {}, lambda _cfg: (False, False, False, False, False))


AI_TASK_FIELD: Final = "ai_task_entity"
NOTES_FIELD: Final = "assistant_notes"
SETUP_KEYS: Final = tuple(_SETUP_CATALOG)
_VALUE_FIELDS: Final = ("value_number", "value_boolean", "value_text", "value_zones")


def suggest_structure(keys: Iterable[str]) -> dict[str, Any]:
    """AI Task structure for an ``hpo-suggest/1`` answer over ``keys``.

    One optional value field per JSON kind, because no selector serialises to an
    untyped value and the parser refuses coercion; ``answer_from_structured``
    renames the one filled field back to ``value``. ``value_zones`` is offered
    only when ``keys`` holds the zones setting.
    """
    keys = list(keys)
    zones = {"value_zones": _zones_structure()} if CONF_ZONE_GROUPS in keys else {}
    return {
        "format": {"required": True, "selector": {"select": {"options": [ANSWER_FORMAT_VERSION]}}},
        "items": {
            "required": True,
            "selector": {
                "object": {
                    "multiple": True,
                    "fields": {
                        "key": {"required": True, "selector": {"select": {"options": keys}}},
                        "reason": {"required": True, "selector": {"text": {}}},
                        "value_number": {"selector": {"number": {}}},
                        "value_boolean": {"selector": {"boolean": {}}},
                        "value_text": {"selector": {"text": {}}},
                        **zones,
                    },
                }
            },
        },
    }


def _zones_structure() -> dict[str, Any]:
    """``value_zones``: a list of zones; no selector yields bare numbers, so a
    room is ``{"room": n}``."""
    number: dict[str, Any] = {"selector": {"number": {}}}
    room = {"object": {"multiple": True, "fields": {"room": {"required": True, **number}}}}
    fields = {
        "zone": number,
        "label": {"selector": {"text": {}}},
        "rooms": {"selector": room},
        "emitter": {"selector": {"select": {"options": list(zone_answers.EMITTER_KINDS)}}},
        **{name: number for name in ("area_m2", "loss_factor", "day_c", "night_c")},
    }
    return {"selector": {"object": {"multiple": True, "fields": fields}}}


def _zone_from_structured(zone: Any) -> Any:
    """One structured zone without unfilled fields, its rooms as numbers; any
    other shape passes through for the validator to refuse."""
    if not isinstance(zone, dict):
        return zone
    out = {k: v for k, v in zone.items() if v is not None}
    rooms = out.get("rooms")
    if isinstance(rooms, list) and all(isinstance(r, dict) and set(r) == {"room"} for r in rooms):
        out["rooms"] = [r["room"] for r in rooms]
    return out


def _item_from_structured(item: Any) -> Any:
    """Rename an item's one non-null value field to ``value``; else pass it through."""
    if not isinstance(item, dict) or "value" in item:
        return item
    filled = [field for field in _VALUE_FIELDS if item.get(field) is not None]
    if len(filled) != 1:
        return item
    renamed = {k: v for k, v in item.items() if k not in _VALUE_FIELDS}
    value = item[filled[0]]
    if filled[0] == "value_zones" and isinstance(value, list):
        value = [_zone_from_structured(zone) for zone in value]
    renamed["value"] = value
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
