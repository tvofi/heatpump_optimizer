#!/usr/bin/env python3
"""Measure services.yaml select selectors omitting translation_key.

Metric: count of select fields in custom_components/heatpump_optimizer/services.yaml that declare no translation_key (exposing raw enum tokens across all 6 languages).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_services_select_translations.py
Expected: untranslated_service_select_fields=8 count (out of 9 select fields); perturbation moves count down to 7.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
Key: presence of selector.select.translation_key in services.yaml mapped to strings.json selector.<key>.options.*.
"""
from __future__ import annotations

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import copy
import json
import sys
import time
from pathlib import Path

import yaml

sys.path.insert(0, os.getcwd())


def _stats() -> tuple[float, int]:
    load1 = os.getloadavg()[0]
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        swapins = 0
    return load1, swapins


def _audit(svc: dict, strings: dict) -> tuple[int, int, list[str]]:
    total = 0
    missing: list[str] = []
    selectors = strings.get("selector", {})
    for sname, sbody in svc.items():
        for fname, fspec in (sbody.get("fields") or {}).items():
            sel = ((fspec or {}).get("selector") or {}).get("select")
            if sel is None:
                continue
            total += 1
            tk = sel.get("translation_key")
            opts = sel.get("options") or []
            if not tk or any(str(o) not in selectors.get(tk, {}).get("options", {}) for o in opts):
                missing.append(f"{sname}.{fname} ({opts})")
    return total, len(missing), missing


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    svc = yaml.safe_load(Path("custom_components/heatpump_optimizer/services.yaml").read_text(encoding="utf-8"))
    strings = json.loads(Path("custom_components/heatpump_optimizer/strings.json").read_text(encoding="utf-8"))
    total, base_missing, items = _audit(svc, strings)
    for item in items:
        print(f"DETAIL untranslated={item}")

    # Perturbation: wire set_mode.mode to a translation_key with matching options in memory
    svc_p = copy.deepcopy(svc)
    strings_p = copy.deepcopy(strings)
    svc_p["set_mode"]["fields"]["mode"]["selector"]["select"]["translation_key"] = "service_mode"
    strings_p["selector"]["service_mode"] = {
        "options": {o: o for o in svc_p["set_mode"]["fields"]["mode"]["selector"]["select"]["options"]}
    }
    _, pert_missing, _ = _audit(svc_p, strings_p)

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    load1, swapins = _stats()
    print(f"RESULT service_select_fields_total={total} count")
    print(f"RESULT untranslated_service_select_fields={base_missing} count")
    print(f"RESULT perturbed_untranslated_service_select_fields={pert_missing} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
