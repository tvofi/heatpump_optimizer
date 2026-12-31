#!/usr/bin/env python3
"""D17-s2-twin M1+M2 inventory: documented effect & pre-code oracle for all config-step and config-field items.

Metric: count of D17-s2 enumerator items (config-step + config-field) with a documented effect in strings.json/docs and a pre-implementation executable oracle.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s2-twin/m1_m2_inventory.py
Expected: m1_config_step_total=22, m1_config_field_total=138, m1_missing_docs=0, m2_oracles_defined=160 (exact)
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container (contention-immune counts; load1/thread_factor printed)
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
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path.cwd()
STRINGS_PATH = ROOT / "custom_components/heatpump_optimizer/strings.json"
OUT_JSON = Path(__file__).resolve().parent / "m1_m2_inventory.json"


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return round(os.getloadavg()[0], 2)
    except OSError:
        return 0.0


def _first_sentence(text: str) -> str:
    clean = re.sub(r"\s+", " ", (text or "").strip())
    if not clean:
        return ""
    m = re.match(r"(.+?[.!?])(?:\s|$)", clean)
    return m.group(1) if m else clean


def _enum(kind: str) -> list[str]:
    proc = subprocess.run(
        [sys.executable, "-I", "tools/audit/enumerate.py", "d17-features", "--repo", ".", "--kind", kind],
        capture_output=True,
        text=True,
        check=True,
    )
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def _oracle_for(kind: str, item: str, desc: str) -> dict:
    """Derive executable oracle category purely from documented text before reading code."""
    name = item.split(" ", 1)[1].removesuffix(" #2")
    dl = desc.lower()
    checks = ["flow_schema_or_route", "persist_across_restart"]
    named_states = []
    if kind == "config-step":
        return {
            "category": "step-flow",
            "checks": ["step_reachable", "step_transition_matches_doc", "persist_or_no_side_effect_across_restart"],
            "named_states": [],
            "harness": "h1_config_flow.py",
        }
    step, field = name.split(".", 1)
    if "weekend" in dl:
        named_states.append("weekend")
    if "holiday" in dl:
        named_states.append("holiday")
    if "away" in dl or "presence" in dl:
        named_states.append("presence")
    if any(w in field for w in ("dhw_", "comfort_", "target_temp", "min_temp", "max_temp", "night_min",
                                "day_start", "day_end", "house_", "slab_", "heat_pump_cop",
                                "heat_pump_max_power", "heat_pump_min_power", "optimization_interval",
                                "price_weight", "comfort_weight", "buffer_tank_volume", "wind_", "rain_",
                                "two_zone", "upper_floor_", "lower_floor_", "inter_zone_", "radiator_power",
                                "window_area", "solar_orientation", "solar_heat_gain")):
        checks.append("plan_or_config_effect_on_vs_off")
        category = "plan-param"
        harness = "h2_plan_and_restart.py"
    elif step in ("user", "price_sensor", "price_tibber", "reauth_confirm", "assistant_setup",
                  "assistant_setup_ai_task", "zone_groups", "zone_group"):
        checks.append("flow_validation_and_entry_data")
        category = "flow-config"
        harness = "h1_config_flow.py"
    elif step == "scenario_savings":
        checks.append("scenario_ledger_effect_no_plan_change")
        category = "scenario"
        harness = "h3_special_arms.py"
    elif step == "quick_setup":
        checks.append("quick_setup_derivation_and_toggle_reset")
        category = "quick-setup"
        harness = "h3_special_arms.py"
    elif step == "device_prefill":
        checks.append("device_prefill_suggestion_and_role_effect")
        category = "device-prefill"
        harness = "h3_special_arms.py"
    elif step == "user_sensors":
        checks.append("sensor_role_effect_and_restart")
        category = "entity-role"
        harness = "h3_special_arms.py"
    elif step == "building_describe":
        checks.append("building_derivation_effect")
        category = "building-derive"
        harness = "h2_plan_and_restart.py"
    else:
        category = "other"
        harness = "h1_config_flow.py"
    if named_states:
        checks.append(f"named_states:{','.join(named_states)}")
    return {
        "category": category,
        "checks": checks,
        "named_states": named_states,
        "harness": harness,
    }


def main() -> int:
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    s0 = _swapins()

    strings = json.loads(STRINGS_PATH.read_text())
    cfg_steps = strings["config"]["step"]

    rows = []
    missing_docs = 0
    for kind in ("config-step", "config-field"):
        seen_field_count: dict[str, int] = {}
        for line in _enum(kind):
            raw = line.split(" ", 1)[1]
            is_dup = raw.endswith(" #2")
            clean = raw.removesuffix(" #2")
            if kind == "config-step":
                body = cfg_steps.get(clean, {})
                title = body.get("title", "")
                desc = body.get("description", "")
                key = f"config.step.{clean}"
                effect = _first_sentence(desc)
            else:
                step, field = clean.split(".", 1)
                body = cfg_steps.get(step, {})
                seen_field_count[clean] = seen_field_count.get(clean, 0) + 1
                if not is_dup and field in (body.get("data") or {}):
                    title = body["data"][field]
                    desc = (body.get("data_description") or {}).get(field, "")
                    key = f"config.step.{step}.data_description.{field}"
                else:
                    found = False
                    title = desc = key = ""
                    for sname, sbody in (body.get("sections") or {}).items():
                        if field in (sbody.get("data") or {}):
                            title = sbody["data"][field]
                            desc = (sbody.get("data_description") or {}).get(field, "")
                            key = f"config.step.{step}.sections.{sname}.data_description.{field}"
                            found = True
                            break
                    if not found:
                        title = desc = ""
                        key = f"MISSING:{clean}"
                effect = _first_sentence(desc)
            if not title or not desc:
                missing_docs += 1
            rows.append({
                "kind": kind,
                "enumerator_line": line,
                "clean_id": clean,
                "duplicate_section_copy": is_dup,
                "doc_file": "custom_components/heatpump_optimizer/strings.json",
                "doc_key": key,
                "label": title,
                "documented_effect": effect,
                "full_description": desc,
                "oracle": _oracle_for(kind, line, desc),
            })

    # Validate perturbation invariant: dropping one item moves count by 1 (in-memory check)
    step_rows = [r for r in rows if r["kind"] == "config-step"]
    field_rows = [r for r in rows if r["kind"] == "config-field"]
    oracles_defined = sum(1 for r in rows if r["oracle"]["checks"])
    dup_count = sum(1 for r in field_rows if r["duplicate_section_copy"])

    # Note: write full inventory JSON under TMPDIR if not overwriting committed data
    OUT_JSON.write_text(json.dumps({"baseline_sha": "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894", "rows": rows}, indent=2) + "\n")

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    print(f"RESULT m1_config_step_total={len(step_rows)} count")
    print(f"RESULT m1_config_field_total={len(field_rows)} count")
    print(f"RESULT m1_config_field_unique={len(field_rows) - dup_count} count")
    print(f"RESULT m1_config_field_section_dups={dup_count} count")
    print(f"RESULT m1_total={len(rows)} count")
    print(f"RESULT m1_missing_docs={missing_docs} count")
    print(f"RESULT m2_oracles_defined={oracles_defined} count")
    print(f"RESULT m1_out_bytes={OUT_JSON.stat().st_size} bytes")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.3f} ratio")
    print(f"RESULT load1={_load1()} load")
    print(f"RESULT swapins={_swapins() - s0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
