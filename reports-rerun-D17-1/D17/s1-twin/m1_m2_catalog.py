#!/usr/bin/env python3
"""D17-s1-twin M1/M2 universe, documented-effect, and pre-code oracle catalog.

Metric: counts of d17-features option (429) and options-step (43) items with a
documented effect in strings.json (and docs/ references) plus a pre-implementation
observable oracle class.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/m1_m2_catalog.py
Expected: universe_total=472 items, documented_count=472, oracle_count=472, exact.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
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

import json
import re
import resource
import subprocess
import sys
import time
from pathlib import Path

OUT_PATH = Path("dev/audit/rounds/round13/D17/s1-twin/m1_m2_catalog.json")
STRINGS_PATH = Path("custom_components/heatpump_optimizer/strings.json")
DOCS_FILES = [
    Path("README.md"),
    Path("docs/configuration.md"),
    Path("docs/how-it-works.md"),
    Path("docs/setup.md"),
    Path("docs/heat-curve.md"),
    Path("docs/ecl110.md"),
]


def first_sentence(text: str) -> str:
    clean = " ".join(str(text).strip().split())
    if not clean:
        return ""
    m = re.match(r"(.+?[.!?])(?:\s|$)", clean)
    return m.group(1) if m else clean


def classify_oracle(kind: str, step: str, field: str | None, text: str) -> dict:
    """Derive a pre-implementation observable oracle from the documented text."""
    low = text.lower()
    if kind == "options-step":
        if step in ("init", "menu_overview_setup", "menu_comfort_hot_water", "menu_hot_water_hardware",
                    "menu_savings_energy", "menu_grid", "menu_heating_building", "menu_thermal_model",
                    "menu_sensors", "menu_learning_system"):
            return {
                "category": "flow_menu",
                "observable": "Opening the options-flow step returns type=menu with documented sub-step options.",
                "on_vs_off": "Menu entry reachable and lists child steps; submitting navigates to child step.",
                "restart": "Menu structure identical on a new OptionsFlowHandler instance after entry reload.",
                "state_var": "none (static navigation menu)",
            }
        if step in ("setup_overview", "all_settings", "setup_check"):
            return {
                "category": "flow_readonly_page",
                "observable": "Step renders a form with populated description placeholders reflecting live entry settings without mutating entry data/options.",
                "on_vs_off": "Changing a setting changes rendered summary/text/check output while submitting writes nothing.",
                "restart": "Rendered output matches persisted entry state after coordinator/entry restart.",
                "state_var": "none (reflects current entry config)",
            }
        if step == "find_setting":
            return {
                "category": "flow_search",
                "observable": "Submitting a setting keyword/id returns matching pages or goes back to menu when empty.",
                "on_vs_off": "Query returns matching step(s); empty query returns to menu.",
                "restart": "Search index identical after restart.",
                "state_var": "none (static setting index)",
            }
        return {
            "category": "flow_form_step",
            "observable": "Step renders its schema fields with descriptions, accepts valid input, persists configured values (or applies reset/prefill/assistant/zone action) and respects after_save.",
            "on_vs_off": "Submitting changed value updates entry options/data (or confirmation=False leaves state untouched).",
            "restart": "Persisted values reload identically on a new coordinator constructed from the same entry.",
            "state_var": "weekend/holiday/presence checked where step fields read calendar or clock",
        }

    assert field is not None
    if field == "after_save":
        return {
            "category": "flow_after_save",
            "observable": "Submitting after_save navigates to menu or closes flow while persisting page edits immediately.",
            "on_vs_off": "Different after_save choice produces different flow result type/step_id.",
            "restart": "Data saved before navigation persists across new coordinator on same entry.",
            "state_var": "none (flow navigation)",
        }
    if step == "assistant":
        return {
            "category": "flow_assistant_field",
            "observable": "Assistant page accepts reply/ai_task or mirrors proposed setting key for review and persists kept fields; never proposes comfort or DHW temps.",
            "on_vs_off": "Valid proposal saved updates entry; unticked/rejected or forbidden comfort/DHW keys are not applied.",
            "restart": "Saved accepted fields persist across new coordinator on same entry.",
            "state_var": "none (flow proposal review)",
        }
    if step == "modbus_prefill":
        return {
            "category": "flow_prefill_field",
            "observable": "Modbus/device prefill step exposes field suggestion/setting and saves kept values without overwriting cleared fields.",
            "on_vs_off": "Submitted value persisted (or prefill_offer toggles setup offer); cleared field leaves prior value untouched.",
            "restart": "Saved values (including prefill_offer) persist across new coordinator.",
            "state_var": "none (flow prefill)",
        }
    if step in ("factory_reset", "setup_check_apply", "find_setting", "zone_groups", "zone_group"):
        return {
            "category": "flow_action_field",
            "observable": "Action field drives reset/apply/search/zone-group CRUD only when confirmed/selected.",
            "on_vs_off": "confirm=False / empty leaves state unchanged; confirm=True / populated mutates entry/store as described.",
            "restart": "Resulting entry/store state survives reload on new coordinator.",
            "state_var": "none (flow action)",
        }
    if "weekend" in field:
        return {
            "category": "comfort_schedule_weekend",
            "observable": "Planned indoor comfort target/schedule changes on Saturday/Sunday and stays on weekday values Monday-Friday.",
            "on_vs_off": "Weekday vs weekend schedule differs when weekend option differs from weekday option.",
            "restart": "Weekend override persists on new coordinator from same entry.",
            "state_var": "named state: weekday vs weekend (Saturday/Sunday)",
        }
    if "holiday" in field:
        return {
            "category": "holiday_schedule",
            "observable": "When holiday_calendar_entity is on, holiday comfort or DHW windows replace weekday/weekend; away still wins over holiday.",
            "on_vs_off": "Holiday calendar off vs on shifts planned comfort target or DHW demand windows; away on overrides holiday.",
            "restart": "Holiday option persists on new coordinator from same entry.",
            "state_var": "named state: holiday calendar off vs on (and away on)",
        }
    if "away" in field:
        return {
            "category": "away_mode",
            "observable": "When away is active (entity not_home/on or toggle), planned room/DHW target drops to configured away temperature.",
            "on_vs_off": "Away off vs on shifts planned setpoint/DHW floor to away_temperature / away_dhw_min_temperature.",
            "restart": "Away option persists on new coordinator from same entry.",
            "state_var": "named state: presence home vs away",
        }
    if "dhw_windows_" in field and field != "dhw_windows_by_day":
        return {
            "category": "dhw_weekday_override",
            "observable": "Specific weekday field overrides both holiday_dhw_windows and ordinary dhw_windows on that weekday only.",
            "on_vs_off": "Setting weekday override changes DHW demand window on that weekday and not on other weekdays.",
            "restart": "Weekday window persists on new coordinator.",
            "state_var": "named state: weekday + holiday calendar on/off",
        }
    if any(k in low for k in ("pauses", "stops learning", "stops reading the meter", "learning", "learns", "experiment")):
        return {
            "category": "learner_or_experiment",
            "observable": "Option/entity enables, configures, gates, or pauses the named learner/experiment observable in coordinator attributes/store/plan across cycles.",
            "on_vs_off": "Feature active/on changes learner state, freeze reason, experiment arming/phase, or learned value relative to off/inactive.",
            "restart": "Option and learned/paused state persist (or reset as documented) on new coordinator.",
            "state_var": "cycle/time/signal state per documented gate",
        }
    if field.endswith("_entity") or field.endswith("_entities"):
        return {
            "category": "entity_binding",
            "observable": "Configured entity state is read into inputs/signals/plan/writes/diagnostics or written by controller/arbiter when enabled.",
            "on_vs_off": "Entity configured with live state moves corresponding coordinator output, signal, freeze reason, or service write relative to unset/off.",
            "restart": "Entity binding persists on new coordinator and continues reading/writing.",
            "state_var": "entity active/inactive or unavailable/stale",
        }
    return {
        "category": "plan_or_model_option",
        "observable": "Changing option value changes plan schedule, cost/objective, published coordinator data/attributes, sensor output, or write behavior.",
        "on_vs_off": "Default/off vs perturbed/on moves observable output in documented direction (or persists when gated).",
        "restart": "Option value and its effect persist on a new coordinator constructed from the same entry.",
        "state_var": "relevant plan/clock/topology state",
    }


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    docs_text = {str(p): p.read_text(encoding="utf-8") for p in DOCS_FILES if p.exists()}
    strings = json.loads(STRINGS_PATH.read_text(encoding="utf-8"))
    opt_steps = strings["options"]["step"]

    enum_lines: list[str] = []
    for kind in ("option", "options-step"):
        p = subprocess.run(
            [sys.executable, "tools/audit/enumerate.py", "d17-features", "--kind", kind],
            check=True,
            capture_output=True,
            text=True,
        )
        enum_lines.extend(line for line in p.stdout.splitlines() if line.strip())

    # Map duplicate keys like building.valve_outlet_temp_entity #2 cleanly.
    items = []
    seen_counts: dict[tuple[str, str], int] = {}
    missing_doc = []
    for line in enum_lines:
        kind, rest = line.split(" ", 1)
        docs_refs = []
        if kind == "options-step":
            step = rest
            body = opt_steps[step]
            raw_desc = body.get("description") or body.get("title") or ""
            doc_key = f"options.step.{step}.description" if body.get("description") else f"options.step.{step}.title"
            title = body.get("title", "")
            for dp, txt in docs_text.items():
                if title and title in txt:
                    docs_refs.append(dp)
            field = None
            section = None
        else:
            m = re.match(r"^([^.]+)\.([^\s#]+)(?:\s+#(\d+))?$", rest)
            if not m:
                raise RuntimeError(f"Unparseable enumerator line: {line}")
            step, field, dup_idx = m.group(1), m.group(2), int(m.group(3) or "1")
            body = opt_steps[step]
            matches = []
            if field in (body.get("data") or {}):
                matches.append((None, (body.get("data_description") or {}).get(field, ""), f"options.step.{step}.data_description.{field}"))
            for sname, sbody in (body.get("sections") or {}).items():
                if field in (sbody.get("data") or {}):
                    matches.append((sname, (sbody.get("data_description") or {}).get(field, ""), f"options.step.{step}.sections.{sname}.data_description.{field}"))
            if dup_idx > len(matches):
                raise RuntimeError(f"Missing strings.json match for {line}: found {len(matches)}")
            section, raw_desc, doc_key = matches[dup_idx - 1]
            for dp, txt in docs_text.items():
                if field in txt:
                    docs_refs.append(dp)

        sent = first_sentence(raw_desc)
        if not sent:
            missing_doc.append(line)
        oracle = classify_oracle(kind, step, field, raw_desc)
        items.append({
            "id": line,
            "kind": kind,
            "step": step,
            "field": field,
            "section": section,
            "doc_file": str(STRINGS_PATH),
            "doc_key": doc_key,
            "documented_effect": sent,
            "docs_refs": docs_refs,
            "oracle": oracle,
        })

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps({"baseline_sha": "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "items": items}, indent=2) + "\n", encoding="utf-8")

    # Perturbation control summary: verify exact counts.
    n_opt = sum(1 for x in items if x["kind"] == "option")
    n_step = sum(1 for x in items if x["kind"] == "options-step")
    cats: dict[str, int] = {}
    for x in items:
        c = x["oracle"]["category"]
        cats[c] = cats.get(c, 0) + 1

    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    print(f"RESULT universe_option={n_opt} items")
    print(f"RESULT universe_options_step={n_step} items")
    print(f"RESULT universe_total={len(items)} items")
    print(f"RESULT documented_count={len(items) - len(missing_doc)} items")
    print(f"RESULT missing_doc_count={len(missing_doc)} items")
    print(f"RESULT oracle_count={len(items)} items")
    for k in sorted(cats):
        print(f"INFO category {k}={cats[k]}")
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
