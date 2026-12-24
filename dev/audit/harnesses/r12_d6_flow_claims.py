#!/usr/bin/env python3
"""Round 12 D6.M2 config-flow claim harness: drive initial and options flows live.

Executes ``HeatPumpOptimizerConfigFlow`` and ``HeatPumpOptimizerOptionsFlow``
over ``tests/harness.py`` (``FakeHass``/``FakeEntry``) so D6 finders can test
claims about steps, menus, fields, defaults, visibility gates, selector bounds,
validation errors, placeholders, and saved options against production code
rather than comments or prose.

Modes:
  (default) | --probe NAME [...]  Run built-in claim probes (one RESULT line each).
  --list                            List built-in probes and live flow steps.
  --perturb                         Apply each probe's in-memory production
                                    perturbation (restored in ``finally``) and
                                    require the measured value to move.
  --menu-tree                       Walk live options and initial menu trees.
  --inspect --flow {config,options} --step STEP [--stored JSON] [--options JSON]
            [--states JSON] [--field KEY] [--allow-missing]
                                    Render one step live and report schema facts.
  --submit --flow {config,options} --step STEP [--stored JSON] [--options JSON]
            [--submit-data JSON] [--raw-submit] [--states JSON]
                                    Submit one step live and report result, errors,
                                    placeholders, saved data/options, and
                                    re-rendered ``suggested_value``s.
  --json                            Emit structured JSON instead of text lines.
  --self-test                       Verify baseline probes, every probe's
                                    perturbation sensitivity, null controls, and
                                    custom inspect/submit/refusal arms.

Usage (from anywhere inside the checkout):
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_flow_claims.py --list
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_flow_claims.py --probe validation_errors
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_flow_claims.py --inspect --flow options --step comfort
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_flow_claims.py --submit --flow options --step comfort --submit-data '{"min_temperature": 25, "max_temperature": 18}'
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_flow_claims.py --self-test

No external network access or GitHub history is used; ``validate_tibber_token``
is stubbed during validation probes so no HTTP call can leave the process.
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import asyncio
import json
import re
import sys
from pathlib import Path
from typing import Any


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(Path(__file__))
for _p in (ROOT / "custom_components", ROOT / "tests", ROOT / "tests" / "hastub"):
    _s = str(_p)
    if _s not in sys.path:
        sys.path.insert(0, _s)

import voluptuous as vol  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.helpers import entity_registry as er  # noqa: E402
from heatpump_optimizer import config_flow as cf  # noqa: E402
from heatpump_optimizer import const as c  # noqa: E402
from heatpump_optimizer.freq_control import FREQ_MODE_CONTROL  # noqa: E402

STRINGS_PATH = ROOT / "custom_components" / "heatpump_optimizer" / "strings.json"
PLACEHOLDER_RE = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")

INITIAL_STEPS: tuple[str, ...] = (
    "user",
    "user_sensors",
    "device_prefill",
    "finish_setup",
    "quick_setup",
    "temperature",
    "building",
    "building_describe",
    "building_extras",
    "thermal",
    "zones",
    "dhw",
    "weather_sensitivity",
    "setup_overview",
    "reauth_confirm",
)

# page -> (stored config opening its gates, submit payload that triggers rejection)
INVALID_SUBMITS: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {
    "entities": (
        {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_TIBBER, c.CONF_TIBBER_TOKEN: "old"},
        {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_TIBBER, c.CONF_TIBBER_TOKEN: "bad-token"},
    ),
    "entities_metering": ({}, {c.CONF_FREQ_CONTROL_MODE: FREQ_MODE_CONTROL}),
    "comfort": ({}, {c.CONF_MIN_TEMP: 25.0, c.CONF_MAX_TEMP: 18.0}),
    "hot_water": ({c.CONF_DHW_ENABLED: True}, {c.CONF_DHW_WINDOWS: "nonsense"}),
    "hot_water_tank": ({}, {c.CONF_DHW_DISINFECTION_MODE: FREQ_MODE_CONTROL}),
    "building": (
        {c.CONF_WOOD_FURNACE_ENABLED: True},
        {c.CONF_WOOD_FURNACE_ENABLED: True, c.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow"},
    ),
    "grid": ({}, {c.CONF_PEAK_TARIFF_MONTHS: "13-14"}),
    "grid_connection": ({}, {c.CONF_SILENT_MODE_WINDOWS: "nonsense"}),
    "grid_fees": ({}, {c.CONF_GRID_FEE_RULES: "nonsense"}),
}


async def _refuse_token(_hass: Any, _token: str) -> str:
    return "invalid_auth"


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if value is cf._STORED:
        return "<_STORED>"
    if value is cf._DYNAMIC:
        return "<_DYNAMIC>"
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))}
    if isinstance(value, set):
        return sorted(_json_safe(v) for v in value)
    if callable(value):
        return f"<callable:{getattr(value, '__name__', type(value).__name__)}>"
    return repr(value)


def _make_hass(states: dict[str, Any] | None = None) -> FakeHass:
    hass = FakeHass()
    for eid, spec in (states or {}).items():
        if isinstance(spec, dict):
            hass.states.set(eid, FakeState(str(spec.get("state", "0")), attributes=dict(spec.get("attributes") or {})))
        else:
            hass.states.set(eid, FakeState(str(spec)))
    return hass


def _make_flow(flow_kind: str, stored: dict[str, Any] | None = None,
               options: dict[str, Any] | None = None,
               states: dict[str, Any] | None = None) -> tuple[Any, FakeEntry | None]:
    hass = _make_hass(states)
    if flow_kind == "config":
        flow = cf.HeatPumpOptimizerConfigFlow()
        flow.hass = hass
        if stored:
            flow._data = dict(stored)
        return flow, None
    if flow_kind == "options":
        entry = FakeEntry(data=dict(stored or {"tibber_token": "x", "weather_entity": "weather.home"}),
                          options=dict(options or {}))
        hass.config_entries.entries.append(entry)
        flow = cf.HeatPumpOptimizerOptionsFlow(entry)
        flow.hass = hass
        return flow, entry
    raise ValueError(f"unknown flow kind: {flow_kind!r}")


def _marker_default(marker: Any) -> Any:
    d = getattr(marker, "default", vol.UNDEFINED)
    if d is vol.UNDEFINED:
        return None
    return d() if callable(d) else d


def _flatten_schema(schema: Any, section: str | None = None) -> list[dict[str, Any]]:
    if schema is None or not hasattr(schema, "schema"):
        return []
    out: list[dict[str, Any]] = []
    for marker, widget in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = cf._section_inner(widget)
        if inner is not None:
            out.extend(_flatten_schema(inner, section=key))
            continue
        desc = getattr(marker, "description", None) or {}
        cfg = getattr(widget, "config", None)
        out.append({
            "key": key,
            "section": section,
            "required": isinstance(marker, vol.Required),
            "default": _json_safe(_marker_default(marker)),
            "suggested_value": _json_safe(desc.get("suggested_value")) if "suggested_value" in desc else None,
            "has_suggested_value": "suggested_value" in desc,
            "selector_type": type(widget).__name__,
            "selector_config": _json_safe(cfg) if isinstance(cfg, dict) else None,
        })
    return out


def _pack_for_schema(schema: Any, flat: dict[str, Any]) -> dict[str, Any]:
    """Pack flat field keys into the nested section layout the frontend posts."""
    if schema is None or not hasattr(schema, "schema"):
        return dict(flat)
    used: set[str] = set()
    packed: dict[str, Any] = {}
    for marker, widget in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = cf._section_inner(widget)
        if inner is not None:
            sub_keys = {f["key"] for f in _flatten_schema(inner)}
            sub_payload = _pack_for_schema(inner, {k: v for k, v in flat.items() if k in sub_keys})
            if sub_payload:
                packed[key] = sub_payload
            used.update(k for k in flat if k in sub_keys)
        elif key in flat:
            packed[key] = flat[key]
            used.add(key)
    for k, v in flat.items():
        if k not in used:
            packed[k] = v
    return packed


def _load_strings() -> dict[str, Any]:
    return json.loads(STRINGS_PATH.read_text(encoding="utf-8"))


def _step_placeholders(step_doc: dict[str, Any]) -> set[str]:
    desc = step_doc.get("description") or ""
    return set(PLACEHOLDER_RE.findall(desc)) if isinstance(desc, str) else set()


def _result_summary(res: dict[str, Any], entry: FakeEntry | None) -> dict[str, Any]:
    fields = _flatten_schema(res.get("data_schema"))
    suggested = {f["key"]: f["suggested_value"] for f in fields if f["has_suggested_value"]}
    menu = res.get("menu_options")
    menu_keys = list(menu.keys()) if isinstance(menu, dict) else list(menu or [])
    return {
        "type": res.get("type"),
        "step_id": res.get("step_id"),
        "reason": res.get("reason"),
        "errors": dict(res.get("errors") or {}),
        "description_placeholders": _json_safe(res.get("description_placeholders") or {}),
        "menu_options": menu_keys,
        "field_count": len(fields),
        "fields": fields,
        "suggested_values": suggested,
        "saved_data": _json_safe(entry.data) if entry is not None else _json_safe(res.get("data")),
        "saved_options": _json_safe(entry.options) if entry is not None else None,
    }


def walk_menu_tree() -> dict[str, Any]:
    """Walk the live options flow menu tree from ``init`` and initial ``finish_setup``."""
    flow, _ = _make_flow("options")
    seen_menus: dict[str, list[str]] = {}
    leaf_pages: set[str] = set()
    queue = ["init"]
    visited: set[str] = set()
    while queue:
        step = queue.pop(0)
        if step in visited:
            continue
        visited.add(step)
        if step == "back":
            continue
        handler = getattr(flow, f"async_step_{step}", None)
        if handler is None:
            continue
        res = asyncio.run(handler(None))
        if res.get("type") == "menu":
            opts = res.get("menu_options")
            keys = list(opts.keys()) if isinstance(opts, dict) else list(opts or [])
            seen_menus[step] = keys
            for k in keys:
                if k != "back" and k not in visited:
                    queue.append(k)
        else:
            leaf_pages.add(step)
    labels = {page.step for page in cf._OPTION_PAGES}
    init_flow, _ = _make_flow("config")
    finish = asyncio.run(init_flow.async_step_finish_setup(None))
    f_opts = finish.get("menu_options")
    return {
        "menus": seen_menus,
        "menu_count": len(seen_menus),
        "reachable_pages": sorted(leaf_pages),
        "reachable_page_count": len(leaf_pages),
        "unreachable_labels": sorted(labels - leaf_pages),
        "initial_finish_menu": list(f_opts.keys()) if isinstance(f_opts, dict) else list(f_opts or []),
    }


def inspect_step(flow_kind: str, step: str, stored: dict[str, Any] | None = None,
                 options: dict[str, Any] | None = None,
                 states: dict[str, Any] | None = None) -> dict[str, Any]:
    flow, entry = _make_flow(flow_kind, stored=stored, options=options, states=states)
    handler = getattr(flow, f"async_step_{step}", None)
    if handler is None:
        raise KeyError(f"unknown {flow_kind} step: {step!r}")
    res = asyncio.run(handler(None))
    summary = _result_summary(res, entry)
    summary["flow"] = flow_kind
    summary["step"] = step
    if flow_kind == "options":
        rows = [r for r in cf._OPTION_FIELDS if r.step == step]
        summary["option_rows"] = [
            {
                "key": r.key,
                "default": _json_safe(r.default),
                "required": r.required,
                "gated": r.when is not None,
                "group": r.group,
            }
            for r in rows
        ]
    return summary


def submit_step(flow_kind: str, step: str, submit_data: dict[str, Any],
                stored: dict[str, Any] | None = None,
                options: dict[str, Any] | None = None,
                states: dict[str, Any] | None = None,
                raw_submit: bool = False) -> dict[str, Any]:
    flow, entry = _make_flow(flow_kind, stored=stored, options=options, states=states)
    handler = getattr(flow, f"async_step_{step}", None)
    if handler is None:
        raise KeyError(f"unknown {flow_kind} step: {step!r}")
    initial = asyncio.run(handler(None))
    payload = dict(submit_data) if raw_submit else _pack_for_schema(initial.get("data_schema"), submit_data)
    saved_val = cf.validate_tibber_token
    cf.validate_tibber_token = _refuse_token
    try:
        res = asyncio.run(handler(payload))
    finally:
        cf.validate_tibber_token = saved_val
    summary = _result_summary(res, entry)
    summary["flow"] = flow_kind
    summary["step"] = step
    summary["submitted_keys"] = sorted(payload.keys())
    return summary


# ---------------------------------------------------------------------------
# Built-in claim probes (each supports in-memory perturbation in try/finally)
# ---------------------------------------------------------------------------

def _probe(name: str, value: Any, unit: str, detail: dict[str, Any]) -> dict[str, Any]:
    return {"probe": name, "value": value, "unit": unit, "detail": detail}


def probe_menu_pages(perturb: bool = False) -> dict[str, Any]:
    orig_nodes = cf._MENU_NODES
    try:
        if perturb:
            cf._MENU_NODES = tuple(n for n in orig_nodes if n.step != "find_setting")
        tree = walk_menu_tree()
        return _probe(
            "menu_pages",
            tree["reachable_page_count"],
            "pages",
            {
                "menu_count": tree["menu_count"],
                "reachable_pages": tree["reachable_pages"],
                "unreachable_labels": tree["unreachable_labels"],
            },
        )
    finally:
        cf._MENU_NODES = orig_nodes


def probe_option_rows(perturb: bool = False) -> dict[str, Any]:
    orig = cf._OPTION_FIELDS
    try:
        if perturb:
            cf._OPTION_FIELDS = orig[:-1]
        rows = cf._OPTION_FIELDS
        steps = sorted({r.step for r in rows})
        return _probe(
            "option_rows",
            len(rows),
            "rows",
            {
                "steps": len(steps),
                "gated": sum(1 for r in rows if r.when is not None),
                "ungated": sum(1 for r in rows if r.when is None),
                "required": sum(1 for r in rows if r.required),
                "grouped": sum(1 for r in rows if r.group is not None),
                "dynamic": sum(1 for r in rows if r.default is cf._DYNAMIC),
            },
        )
    finally:
        cf._OPTION_FIELDS = orig


def probe_gate_visibility(perturb: bool = False) -> dict[str, Any]:
    orig = cf._OPTION_FIELDS
    try:
        if perturb:
            # Open the first gated row's predicate unconditionally in memory.
            idx = next(i for i, r in enumerate(orig) if r.when is not None)
            rows_list = list(orig)
            rows_list[idx] = rows_list[idx]._replace(when=None)
            cf._OPTION_FIELDS = tuple(rows_list)
        gated = [r for r in cf._OPTION_FIELDS if r.when is not None]
        rendered_by_step: dict[str, set[str]] = {}
        hidden: list[str] = []
        shown: list[str] = []
        for row in gated:
            if row.step not in rendered_by_step:
                info = inspect_step("options", row.step, stored={})
                rendered_by_step[row.step] = {f["key"] for f in info["fields"]}
            tag = f"{row.step}.{row.key}"
            if row.key in rendered_by_step[row.step]:
                shown.append(tag)
            else:
                hidden.append(tag)
        return _probe(
            "gate_visibility",
            len(hidden),
            "hidden_rows",
            {
                "gated_total": len(gated),
                "hidden_by_default": len(hidden),
                "shown_by_default": len(shown),
                "shown_sample": shown[:10],
            },
        )
    finally:
        cf._OPTION_FIELDS = orig


def probe_validation_errors(perturb: bool = False) -> dict[str, Any]:
    orig_submits = dict(INVALID_SUBMITS)
    try:
        if perturb:
            # Replace the comfort invalid submit with a valid range so one fewer rejects.
            INVALID_SUBMITS["comfort"] = ({}, {c.CONF_MIN_TEMP: 18.0, c.CONF_MAX_TEMP: 24.0})
        per_page: dict[str, dict[str, Any]] = {}
        rejected = 0
        for step, (stored, bad) in INVALID_SUBMITS.items():
            res = submit_step("options", step, bad, stored=stored)
            is_rej = res["type"] == "form" and bool(res["errors"])
            rejected += int(is_rej)
            per_page[step] = {"type": res["type"], "errors": res["errors"], "rejected": is_rej}
        return _probe(
            "validation_errors",
            rejected,
            "rejected_pages",
            {"pages_tested": len(INVALID_SUBMITS), "per_page": per_page},
        )
    finally:
        INVALID_SUBMITS.clear()
        INVALID_SUBMITS.update(orig_submits)


def probe_clear_required_price_entity(perturb: bool = False) -> dict[str, Any]:
    stored = {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY, c.CONF_PRICE_ENTITY: "sensor.price"}
    submit = {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY}
    if perturb:
        submit[c.CONF_PRICE_ENTITY] = "sensor.other"
    res = submit_step("options", "entities", submit, stored=stored)
    rejected = res["type"] == "form" and bool(res["errors"])
    saved = {**(res["saved_data"] or {}), **(res["saved_options"] or {})}
    return _probe(
        "clear_required_price_entity",
        int(rejected),
        "rejected",
        {
            "type": res["type"],
            "errors": res["errors"],
            "stored_price_entity": saved.get(c.CONF_PRICE_ENTITY),
        },
    )


# One entity the shipped Tuya table resolves (tests/fixtures/tuya_heat_pump_000004k4z6.json). Its
# reading is a setpoint too close to the default hot-water minimum, so keeping it is refused.
PREFILL_DEVICE_ID = "dev_prefill"
PREFILL_ENTITY = "number.rotenso_windmi_dhw_setpoint"
PREFILL_SETPOINT_C = 46.0


def _prefill_flow() -> Any:
    """A config flow whose registry holds one resolvable device; production does the rest."""
    flow, _ = _make_flow("config", states={PREFILL_ENTITY: PREFILL_SETPOINT_C})
    er.async_get(flow.hass).add(
        PREFILL_ENTITY, unique_id="rotenso_windmi_DHWSET", device_id=PREFILL_DEVICE_ID,
        platform="tuya_heat_pump", original_name="DHW Setpoint", unit_of_measurement="\u00b0C",
    )
    return flow


def probe_prefill_placeholders(perturb: bool = False) -> dict[str, Any]:
    strings = _load_strings()
    needed = _step_placeholders(strings["config"]["step"]["device_prefill"])
    flow = _prefill_flow()
    orig_page = cf._prefill_page
    try:
        if perturb:
            def _stripped(fl, step_id, schema, notes, errors):
                res = orig_page(fl, step_id, schema, notes, errors)
                res["description_placeholders"] = {}
                return res
            cf._prefill_page = _stripped
        initial = asyncio.run(flow.async_step_device_prefill(None))
        init_got = set((initial.get("description_placeholders") or {}).keys())
        # The first submit makes production store the notes the refusal below renders.
        preview = asyncio.run(flow.async_step_device_prefill({cf._PREFILL_DEVICE: PREFILL_DEVICE_ID}))
        suggested = _result_summary(preview, None)["suggested_values"]
        refusal = asyncio.run(flow.async_step_device_prefill({c.CONF_DHW_SETPOINT: PREFILL_SETPOINT_C}))
        ref_got = set((refusal.get("description_placeholders") or {}).keys())
        init_missing = sorted(needed - init_got)
        ref_missing = sorted(needed - ref_got)
        return _probe(
            "prefill_placeholders",
            len(ref_missing),
            "missing_on_refusal",
            {
                "required": sorted(needed),
                "initial_missing": init_missing,
                "preview_errors": dict(preview.get("errors") or {}),
                "preview_suggested": suggested,
                "refusal_type": refusal.get("type"),
                "refusal_errors": dict(refusal.get("errors") or {}),
                "refusal_missing": ref_missing,
            },
        )
    finally:
        cf._prefill_page = orig_page


def _doc_field_keys(step_doc: dict[str, Any]) -> set[str]:
    keys = set((step_doc.get("data") or {}).keys())
    for sec_doc in (step_doc.get("sections") or {}).values():
        if isinstance(sec_doc, dict):
            keys.update((sec_doc.get("data") or {}).keys())
    return keys


def probe_strings_step_parity(perturb: bool = False) -> dict[str, Any]:
    strings = _load_strings()
    opt_docs = strings.get("options", {}).get("step", {})
    cfg_docs = strings.get("config", {}).get("step", {})
    if perturb:
        opt_docs = {k: v for k, v in opt_docs.items() if k != "comfort"}
    missing_steps: list[str] = []
    missing_fields: list[str] = []
    for step in sorted({r.step for r in cf._OPTION_FIELDS}):
        if step not in opt_docs:
            missing_steps.append(f"options.{step}")
            continue
        doc_keys = _doc_field_keys(opt_docs[step])
        rows = [r for r in cf._OPTION_FIELDS if r.step == step and r.default is not cf._DYNAMIC]
        for r in rows:
            if r.key not in doc_keys:
                missing_fields.append(f"options.{step}.{r.key}")
    for step in INITIAL_STEPS:
        if step not in cfg_docs:
            missing_steps.append(f"config.{step}")
            continue
        info = inspect_step("config", step)
        doc_keys = _doc_field_keys(cfg_docs[step])
        for f in info["fields"]:
            if f["key"] not in doc_keys:
                missing_fields.append(f"config.{step}.{f['key']}")
    return _probe(
        "strings_step_parity",
        len(missing_steps) + len(missing_fields),
        "gaps",
        {
            "missing_steps": missing_steps,
            "missing_fields": missing_fields[:30],
            "missing_field_count": len(missing_fields),
        },
    )


def probe_comfort_weight_default(perturb: bool = False) -> dict[str, Any]:
    orig = cf._OPTION_FIELDS
    try:
        if perturb:
            cf._OPTION_FIELDS = tuple(
                r._replace(default=9.0) if r.key == c.CONF_COMFORT_WEIGHT else r
                for r in orig
            )
        rows = [r for r in cf._OPTION_FIELDS if r.key == c.CONF_COMFORT_WEIGHT]
        val = float(rows[0].default) if rows else -1.0
        step = rows[0].step if rows else None
        return _probe(
            "comfort_weight_default",
            val,
            "weight",
            {"rows": len(rows), "step": step},
        )
    finally:
        cf._OPTION_FIELDS = orig


PROBES = {
    "menu_pages": probe_menu_pages,
    "option_rows": probe_option_rows,
    "gate_visibility": probe_gate_visibility,
    "validation_errors": probe_validation_errors,
    "clear_required_price_entity": probe_clear_required_price_entity,
    "prefill_placeholders": probe_prefill_placeholders,
    "strings_step_parity": probe_strings_step_parity,
    "comfort_weight_default": probe_comfort_weight_default,
}


def run_self_test() -> int:
    fails: list[str] = []
    checks = 0

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal checks
        checks += 1
        mark = "ok  " if cond else "FAIL"
        print(f"{mark} {name}" + (f" ({detail})" if detail and not cond else ""))
        if not cond:
            fails.append(name)

    # Every built-in probe runs cleanly and moves under its own in-memory perturbation.
    for name, fn in PROBES.items():
        base = fn(perturb=False)
        pert = fn(perturb=True)
        check(f"{name}: executes and returns numeric value", isinstance(base["value"], (int, float)), repr(base))
        check(f"{name}: perturbation moves metric ({base['value']} -> {pert['value']})",
              base["value"] != pert["value"], f"base={base['value']} pert={pert['value']}")

    # Null control: valid comfort submit is accepted (no errors).
    ok_sub = submit_step("options", "comfort", {c.CONF_MIN_TEMP: 18.0, c.CONF_MAX_TEMP: 24.0})
    check("null control: valid comfort submit has no errors",
          ok_sub["type"] != "form" or not ok_sub["errors"], repr(ok_sub["errors"]))

    # Null control: inspect unknown step refuses loudly.
    try:
        inspect_step("options", "no_such_step")
        refused = False
    except KeyError:
        refused = True
    check("null control: unknown step raises KeyError", refused)

    # Custom inspect exercises real schema + field metadata.
    comfort = inspect_step("options", "comfort")
    keys = {f["key"] for f in comfort["fields"]}
    check("inspect options.comfort exposes comfort_weight or temperature bounds",
          c.CONF_MIN_TEMP in keys and c.CONF_MAX_TEMP in keys, repr(sorted(keys)))

    sec_keys = _doc_field_keys({"data": {"top": "a"}, "sections": {"grp": {"data": {"nested": "b"}}}})
    check("_doc_field_keys includes top-level and section data keys",
          sec_keys == {"top", "nested"}, repr(sorted(sec_keys)))

    # What the probes read, not only that it moves.
    prefill = probe_prefill_placeholders()
    check("prefill_placeholders: the refusal follows a real preview and misses no placeholder",
          prefill["value"] == 0
          and prefill["detail"]["preview_suggested"] == {c.CONF_DHW_SETPOINT: PREFILL_SETPOINT_C}
          and prefill["detail"]["refusal_errors"] == {"base": "dhw_min_too_close"}, repr(prefill))

    token = submit_step("options", "entities", INVALID_SUBMITS["entities"][1], stored=INVALID_SUBMITS["entities"][0])
    check("the stubbed token check refuses the submitted token",
          token["errors"].get(c.CONF_TIBBER_TOKEN) == "invalid_tibber_token", repr(token["errors"]))

    grouped = next(f for f in inspect_step("options", "comfort")["fields"] if f["section"])
    flat = {grouped["key"]: grouped["suggested_value"] if grouped["has_suggested_value"] else grouped["default"]}
    packed_keys = submit_step("options", "comfort", flat)["submitted_keys"]
    raw_keys = submit_step("options", "comfort", flat, raw_submit=True)["submitted_keys"]
    check("submit_step packs a sectioned field under its section, and --raw-submit does not",
          packed_keys == [grouped["section"]] and raw_keys == [grouped["key"]], f"{packed_keys} {raw_keys}")

    # The menu perturbation drops the ``find_setting`` page, which must then read as unreachable.
    whole, orphaned = (probe_menu_pages(perturb=p)["detail"]["unreachable_labels"] for p in (False, True))
    check("unreachable_labels is empty on the shipped menu and names a page dropped from it",
          whole == [] and orphaned == ["find_setting"], f"{whole} {orphaned}")

    print(f"r12_d6_flow_claims self-test: {checks} checks, {len(fails)} failed")
    return 1 if fails else 0


def _parse_json_arg(raw: str | None, name: str) -> dict[str, Any]:
    if not raw:
        return {}
    val = json.loads(raw)
    if not isinstance(val, dict):
        raise ValueError(f"{name} must be a JSON object")
    return val


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--probe", action="append", choices=sorted(PROBES))
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--menu-tree", action="store_true")
    ap.add_argument("--inspect", action="store_true")
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--flow", choices=("config", "options"), default="options")
    ap.add_argument("--step")
    ap.add_argument("--field")
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--stored")
    ap.add_argument("--options")
    ap.add_argument("--submit-data")
    ap.add_argument("--raw-submit", action="store_true")
    ap.add_argument("--states")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if args.list:
        payload = {
            "probes": sorted(PROBES),
            "initial_steps": list(INITIAL_STEPS),
            "option_steps": sorted({r.step for r in cf._OPTION_FIELDS}),
        }
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print("PROBES:", ", ".join(payload["probes"]))
            print("INITIAL_STEPS:", ", ".join(payload["initial_steps"]))
            print("OPTION_STEPS:", ", ".join(payload["option_steps"]))
        return 0
    if args.menu_tree:
        tree = walk_menu_tree()
        if args.json:
            print(json.dumps(tree, indent=2, sort_keys=True))
        else:
            print(f"RESULT menu_count={tree['menu_count']} reachable_pages={tree['reachable_page_count']} unreachable={len(tree['unreachable_labels'])}")
            for m, items in tree["menus"].items():
                print(f"  {m}: {items}")
        return 0
    if args.inspect or args.submit:
        if not args.step:
            ap.error("--inspect and --submit require --step")
        stored = _parse_json_arg(args.stored, "--stored")
        options = _parse_json_arg(args.options, "--options")
        states = _parse_json_arg(args.states, "--states")
        try:
            if args.inspect:
                out = inspect_step(args.flow, args.step, stored=stored, options=options, states=states)
                if args.field:
                    hits = [f for f in out["fields"] if f["key"] == args.field]
                    out = {"flow": args.flow, "step": args.step, "field": args.field, "present": bool(hits), "matches": hits}
                    if not hits and not args.allow_missing:
                        print(json.dumps(out, indent=2, sort_keys=True) if args.json else f"RESULT present=0 field={args.field}")
                        return 1
            else:
                submit_data = _parse_json_arg(args.submit_data, "--submit-data")
                out = submit_step(args.flow, args.step, submit_data, stored=stored, options=options, states=states, raw_submit=args.raw_submit)
        except KeyError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(out, indent=2, sort_keys=True))
        else:
            print(f"RESULT type={out.get('type', 'field')} field_count={out.get('field_count', int(out.get('present', 0)))} errors={len(out.get('errors') or {})}")
            if out.get("errors"):
                print(f"  errors: {out['errors']}")
        return 0

    names = args.probe or list(PROBES)
    results = []
    moved_all = True
    for name in names:
        res = PROBES[name](perturb=args.perturb)
        if args.perturb:
            base = PROBES[name](perturb=False)
            res["baseline_value"] = base["value"]
            res["moved"] = res["value"] != base["value"]
            moved_all &= res["moved"]
        results.append(res)
    if args.json:
        print(json.dumps({"results": results}, indent=2, sort_keys=True))
    else:
        for r in results:
            suffix = f" (base={r['baseline_value']} moved={int(r['moved'])})" if args.perturb else ""
            print(f"RESULT {r['probe']}={r['value']} {r['unit']}{suffix}")
    return 0 if (not args.perturb or moved_all) else 1


if __name__ == "__main__":
    raise SystemExit(main())
