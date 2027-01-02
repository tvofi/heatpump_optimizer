"""The zone groups as the plan sensor shows them, in one fixture shape, held to the producer's declared one.

``plan_view.py`` writes :func:`cases` for ``card.mjs`` and ``card_browser.mjs``,
taking each setup from the real ``describe_setup``. ``zones`` and
``zone_forecast`` follow the zone cycle design's shape (``ZoneView``,
``ZonesView`` and ``PlanHorizon.zone_temps`` in ``payload.py``).
:func:`shape_faults` compares the two the day the producer declares them, in
``features_surface.py``.
"""
from __future__ import annotations

import ast
from collections.abc import Mapping, Sequence
from types import ModuleType, SimpleNamespace
from typing import Any

#: One ``zones`` row's keys, and the types its values may have.
ROW: dict[str, Any] = {
    "group_id": str, "label": str, "temperature": float, "measured": bool, "age_minutes": float | None, "problem": str | None, "heated": bool, "target_c": float, "min_c": float, "max_c": float,
    "emitter_kind": str, "verdict": str | None, "call_share": float | None,
}
#: The plan sensor's two attributes; ``zone_forecast`` holds one value per ``forecast`` row under each group's id.
ATTRIBUTES = ("zones", "zone_forecast")
_SERIES = (dict[str, list[float]], dict[str, list[float | None]])
_NAMES = ("Ground floor", "Upper floor", "Store", "Annex", "Attic", "Workshop")
_VERDICTS = ("separable", "collinear", "short_history", "never_calling", "no_response", "no_rooms")


def groups(k: int) -> list[dict[str, Any]]:
    """``k`` stored groups: slab and radiators in turn, the third without an emitter, every slab around the valve."""
    out = []
    for i in range(k):
        slab = i % 2 == 0
        out.append({
            "group_id": f"g{i}", "label": _NAMES[i % len(_NAMES)] + (f" {i // len(_NAMES) + 1}" if i >= len(_NAMES) else ""),
            "rooms": [], "emitter_kind": "slab" if slab else "direct", "emitter_share": 0.0 if i == 2 else 1.0,
            "slab_mass_kwh_per_k": 4.0 if slab else 0.0, "slab_transfer_kw_per_k": 0.5 if slab else 0.0, "bypasses_valve": slab,
        })
    return out


def attributes(stored: Sequence[Mapping[str, Any]], steps: int) -> dict[str, Any]:
    """``zones`` and ``zone_forecast`` for ``stored`` over ``steps`` forecast rows; the fourth group's thermometer is silent."""
    if not stored:
        return {}
    rows = [{
        "group_id": g["group_id"], "label": g["label"], "temperature": 8.4 if i == 2 else 20.9 - 0.6 * i, "measured": i != 3, "age_minutes": 4.0 if i != 3 else None, "problem": "stale" if i == 3 else None,
        "heated": g["emitter_share"] > 0.0, "target_c": 5.0 if i == 2 else 21.0, "min_c": 3.0 if i == 2 else 19.0, "max_c": 10.0 if i == 2 else 23.0,
        "emitter_kind": g["emitter_kind"], "verdict": _VERDICTS[i % len(_VERDICTS)], "call_share": None if i == 2 else round(0.42 - 0.03 * i, 3),
    } for i, g in enumerate(stored)]
    return {"zones": rows, "zone_forecast": {
        row["group_id"]: [round(row["temperature"] - 0.01 * step, 2) for step in range(steps)] for row in rows}}


def progress(stored: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """``learner_progress`` rows of the groups that have a ratio: every one but the first."""
    phases: tuple[dict[str, Any], ...] = (
        {"phase": "frozen", "progress": 0.1, "waiting_for": "collinear:g0", "frozen_until": None},
        {"phase": "counting", "progress": 0.4, "waiting_for": None, "eta_days": 9.0},
        {"phase": "frozen", "progress": 0.0, "waiting_for": "unread:g3", "frozen_until": None},
    )
    return {f"zone_{g['group_id']}": {"eta_days": None, "samples": 12, "samples_needed": None, **phases[(i - 1) % 3]}
            for i, g in enumerate(stored) if i}


#: What makes ``describe_setup`` resolve each layout a house of groups can have.
_WOOD = {"wood_furnace_enabled": True, "wood_tank_volume": 800.0, "wood_tank_top_entity": "sensor.wood_top"}
LAYOUTS: dict[str, dict[str, Any]] = {
    "no_valve": {},
    "valve_upper_direct_slab": {"mixing_valve_mode": "manual", "topology_layout": "valve_upper_direct_slab"},
    "single_tank_valve": {"mixing_valve_mode": "manual", "topology_layout": "single_tank_valve", "two_zone_mode": "on"},
    "two_tank_4way": {"mixing_valve_mode": "manual", "topology_layout": "two_tank_4way", **_WOOD},
}


def cases(describe: Any, steps: int) -> list[dict[str, Any]]:
    """Every layout a house of groups can have, with 1, 2, 3 and 5 groups, and one with the most it can store; two tanks take two zones."""
    out = []
    for k, layout in [*((k, layout) for k in (1, 2, 3, 5) for layout in LAYOUTS if k > 1 or layout not in ("two_tank_4way", "valve_upper_direct_slab")), (32, "no_valve")]:
        stored = groups(k)
        if layout in ("single_tank_valve", "two_tank_4way"):  # a group around the valve makes it the direct-slab layout
            stored = [{**g, "bypasses_valve": False} for g in stored]
        setup = describe({"zone_groups": stored, "buffer_tank_volume": 300.0, "dhw_enabled": True,
                          "indoor_temp_entity": "sensor.indoor", **LAYOUTS[layout]})
        out.append({"k": k, "want": layout, "layout": setup["layout"], "setup_topology": setup,
                    "learner_progress": progress(stored), **attributes(stored, steps)})
    return out


def codes(*sources: str) -> list[str]:
    """Every reason ``held_back`` and the groups' report can give, read from the learner's own source."""
    found: set[str] = set()
    for tree in map(ast.parse, sources):
        for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name in ("held_back", "_group_row", "separability")):
            for node in ast.walk(fn):
                if isinstance(node, ast.Dict):
                    found |= {text.value for key, value in zip(node.keys, node.values)
                              if isinstance(key, ast.Constant) and key.value in ("code", "verdict")
                              for text in ([value.body, value.orelse] if isinstance(value, ast.IfExp) else [value])
                              if isinstance(text, ast.Constant)}
                if isinstance(node, ast.Tuple) and node.elts and isinstance(node.elts[0], ast.Constant) and fn.name == "held_back":
                    found.add(node.elts[0].value)
    return sorted(found)


def _declared(module: Any, name: str) -> dict[str, Any] | None:
    """A ``TypedDict``'s fields and their types; a type the module imports for the checker alone stays as written."""
    fields: dict[str, Any] = getattr(getattr(module, name, None), "__annotations__", None) or {}
    read = {}
    for key, kind in fields.items():
        text = getattr(kind, "__forward_arg__", kind)
        try:
            read[key] = eval(text, dict(vars(module))) if isinstance(text, str) else kind  # noqa: S307 - this tree's own contract
        except NameError:
            read[key] = text
    return read or None


def shape_faults(payload: ModuleType | SimpleNamespace, shown: Mapping[str, Any] | None = None, forecast: int = 0) -> list[str]:
    """How the producer's declared shape differs from this fixture's; nothing while it declares none.

    ``payload`` is the contract module. ``shown`` is what the plan sensor
    shows for a horizon that carries ``zone_temps``, ``forecast`` its row count.
    """
    faults = []
    row, held, horizon = (_declared(payload, name) for name in ("ZoneView", "ZonesView", "PlanHorizon"))
    rowed = {name: _declared(payload, name) for name in vars(payload) if hasattr(getattr(payload, name), "__total__")}
    carriers = [name for name, fields in rowed.items() if fields and "zones" in fields]
    if carriers and (row is None or held is None):
        faults.append(f"{carriers} declare zones without ZoneView and ZonesView")
    if row is not None:
        if row != ROW:
            faults.append(f"ZoneView differs in {sorted(k for k in {*row, *ROW} if row.get(k) != ROW.get(k))}")
        if held is None or held.get("zones") != list[payload.ZoneView]:
            faults.append(f"ZonesView.zones is {None if held is None else held.get('zones')}")
    if horizon and "zone_temps" in horizon and horizon["zone_temps"] not in _SERIES:
        faults.append(f"PlanHorizon.zone_temps is {horizon['zone_temps']}")
    return faults + _shown_faults(shown or {}, forecast)


def _shown_faults(shown: Mapping[str, Any], forecast: int) -> list[str]:
    """How what the sensor shows differs from the fixture: its rows, and the series the card finds by a row's ``group_id``."""
    if not any(name in shown for name in ATTRIBUTES):
        return []
    rows, series = (shown.get(name) for name in ATTRIBUTES)
    if not isinstance(rows, list) or not rows or not all(isinstance(row, Mapping) for row in rows):
        return ["zones is not a list of rows"]
    faults = [f"row {i} differs in {wrong}" for i, row in enumerate(rows) if (wrong := sorted(
        key for key in {*row, *ROW} if key not in row or key not in ROW or not _is_a(row[key], ROW[key])))]
    ids = [row.get("group_id") for row in rows]
    if not isinstance(series, Mapping) or list(series) != ids:
        faults.append(f"zone_forecast is not keyed by the rows' group_id: {list(series or ())} for {ids}")
    elif any(not isinstance(values, list) or len(values) != forecast or not all(_is_a(v, float | None) for v in values)
             for values in series.values()):
        faults.append(f"zone_forecast is not one number or None per forecast row ({forecast})")
    return faults


def _is_a(value: Any, kind: Any) -> bool:
    """Whether ``value`` is of ``kind``; a flag is no number, and a whole number is one."""
    if isinstance(value, bool):
        return kind is bool
    return isinstance(value, kind) or (isinstance(value, int) and isinstance(0.0, kind))
