#!/usr/bin/env python3
"""D12.M3 surfaces harness: all 5 blueprints + heatpump-optimizer-card.js.

Checks every blueprint YAML (parse with HA-tag loader, required keys,
inputs, referenced events/services/modes/attributes/default entity IDs against
custom_components/heatpump_optimizer/) and invokes d12_s3_card_surface.mjs +
node --check on the card bundle.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/d12_s3_surfaces.py
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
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

import re
import resource
import subprocess
import sys
import time
from pathlib import Path

try:
    import yaml
except ImportError as exc:
    raise SystemExit(f"PyYAML required: {exc}")

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[6]
PKG = ROOT / "custom_components" / "heatpump_optimizer"


class _InputTag:
    def __init__(self, name: str) -> None:
        self.name = name

    def __repr__(self) -> str:
        return f"!input {self.name}"


class _HALoader(yaml.SafeLoader):
    pass


_HALoader.add_constructor("!input", lambda loader, node: _InputTag(loader.construct_scalar(node)))


def _prod_text() -> str:
    return "\n".join(p.read_text(errors="ignore") for p in sorted(PKG.glob("*.py")))


def check_blueprints(prod: str) -> tuple[int, list[dict[str, object]]]:
    bp_dir = ROOT / "blueprints" / "automation"
    files = sorted(bp_dir.glob("*.yaml"))
    results: list[dict[str, object]] = []
    # Extract known operation modes and events and services from production code.
    services_yaml = (PKG / "services.yaml").read_text(errors="ignore") if (PKG / "services.yaml").exists() else ""
    for path in files:
        rel = str(path.relative_to(ROOT))
        raw = path.read_text()
        problems: list[str] = []
        notes: list[str] = []
        data = yaml.load(raw, Loader=_HALoader)
        if not isinstance(data, dict) or "blueprint" not in data:
            problems.append("missing_blueprint_root")
            results.append({"surface": rel, "ok": False, "problems": problems, "notes": notes})
            continue
        bp = data["blueprint"]
        if bp.get("domain") != "automation":
            problems.append(f"bad_domain:{bp.get('domain')}")
        if not bp.get("name") or not bp.get("source_url"):
            problems.append("missing_metadata")
        # Check referenced !input tags all exist in blueprint.input.
        declared_inputs = set((bp.get("input") or {}).keys())
        used_inputs = set(re.findall(r"!input\s+([A-Za-z0-9_]+)", raw))
        missing_inputs = sorted(used_inputs - declared_inputs)
        if missing_inputs:
            problems.append(f"undeclared_inputs:{missing_inputs}")
        # Check event_type references and fields against notifier.EVENT_DATA.
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from custom_components.heatpump_optimizer import notifier  # noqa: E402
        event_fields = set().union(*notifier.EVENT_DATA.values()) if notifier.EVENT_DATA else set()
        for ev in sorted(set(re.findall(r"heatpump_optimizer_[a-z_]+", raw))):
            if ev not in notifier.EVENT_DATA:
                problems.append(f"unknown_event:{ev}")
        # Check heatpump_optimizer.<svc> references exist in services.yaml or const/services.
        for svc in sorted(set(re.findall(r"heatpump_optimizer\.([a-z_]+)", raw))):
            if f"{svc}:" not in services_yaml and svc not in prod:
                problems.append(f"unknown_service:{svc}")
        # Check data.<field> references for event-driven blueprints exist in notifier.EVENT_DATA.
        if "notifications.yaml" in rel:
            for fld in sorted(set(re.findall(r"data\.([a-z_]+)", raw))):
                if fld not in event_fields:
                    problems.append(f"missing_event_field:{fld}")
            # Check cause literals against production strings.
            for cause in sorted(set(re.findall(r"data\.cause\s*==\s*'([a-z_]+)'", raw))):
                if cause not in prod:
                    problems.append(f"missing_cause:{cause}")
            # Flag optional event data referenced directly without default/is defined guard.
            for opt in sorted(notifier.OPTIONAL_EVENT_DATA):
                if f"data.{opt}" in raw and f"{opt} is defined" not in raw:
                    notes.append(f"optional_event_field_direct_read:{opt}")
        # Check entity_id defaults mention known integration patterns / multi-entry note.
        for inp_name, inp_spec in (bp.get("input") or {}).items():
            dflt = (inp_spec or {}).get("default")
            if isinstance(dflt, str) and dflt.startswith(("sensor.heat_pump_optimizer_", "binary_sensor.heat_pump_optimizer_")):
                desc = str((inp_spec or {}).get("description") or "")
                if "regardless of the entry name" in desc:
                    notes.append(f"multi_entry_doc_claim:{inp_name}")
        # Check template guards on optional / nullable fields.
        if "notify_on_manual_plan.yaml" in rel:
            if "state_attr(plan_sensor, 'manual_override').expires_at" in raw:
                notes.append("manual_override_action_uses_condition_guard")
            if "manual_override" not in prod:
                problems.append("missing_attr:manual_override")
        if "notify_wood_cheaper_window.yaml" in rel:
            for attr in ("cheaper_windows", "lighting_start", "lighting_end"):
                if f'"{attr}"' not in prod and f"'{attr}'" not in prod:
                    problems.append(f"missing_attr:{attr}")
            if "device_attr(notify_device, 'name') | slugify" in raw:
                notes.append("uses_device_name_not_name_by_user")
            if "lighting_end" in raw and "lighting_end') is not none" not in raw:
                notes.append("lighting_end_not_checked_in_condition")
        results.append({
            "surface": rel,
            "ok": not problems,
            "problems": problems,
            "notes": notes,
            "inputs": len(declared_inputs),
        })
    return len(files), results


def check_card() -> dict[str, object]:
    card = ROOT / "custom_components" / "heatpump_optimizer" / "www" / "heatpump-optimizer-card.js"
    chk = subprocess.run(["node", "--check", str(card)], capture_output=True, text=True, timeout=60)
    run = subprocess.run(
        ["node", str(HERE / "d12_s3_card_surface.mjs")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    return {
        "surface": str(card.relative_to(ROOT)),
        "syntax_ok": chk.returncode == 0,
        "syntax_err": chk.stderr.strip()[:400],
        "rig_rc": run.returncode,
        "rig_out": run.stdout.strip().splitlines(),
        "rig_err": run.stderr.strip()[:400],
        "ok": chk.returncode == 0 and run.returncode == 0,
    }


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    prod = _prod_text()
    n_bp, bp_res = check_blueprints(prod)
    card_res = check_card()
    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    bp_bad = sum(1 for r in bp_res if not r["ok"])
    for r in bp_res:
        print(f"BLUEPRINT {r['surface']} ok={r['ok']} problems={r['problems']} notes={r['notes']}")
    print(f"CARD {card_res['surface']} syntax_ok={card_res['syntax_ok']} rig_rc={card_res['rig_rc']}")
    for line in card_res["rig_out"]:
        print(f"  {line}")
    if card_res["rig_err"]:
        print(f"  CARD_ERR {card_res['rig_err']}")
    print(f"RESULT surfaces_examined={n_bp + 1} count")
    print(f"RESULT blueprints_total={n_bp} count")
    print(f"RESULT blueprints_failed={bp_bad} count")
    print(f"RESULT card_ok={int(bool(card_res['ok']))} flag")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
