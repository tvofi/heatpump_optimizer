#!/usr/bin/env python3
"""Executed checks for the 4 Bronze rules verified in the D10-s1-twin continuation.

Metric definition: checks common-modules (coordinator in coordinator.py, base
entity in entity.py), docs-triggers (0 trigger files/registrations),
docs-conditions (0 condition files/registrations), and docs-high-level-description
(README.md describes integration purpose and external services with links).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s1-twin/bronze_4pages_check.py
Expected (baseline, exact): data_update_coordinator_outside_coordinator_py=0, base_entity_outside_entity_py=0, trigger_sites=0, condition_sites=0, readme_missing_service_mentions=0
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container (4 vCPU, Python 3.14.7)
"""
from __future__ import annotations

import os

# Thread pin before any numeric import (harness contract).
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import ast
import pathlib
import re
import time

PKG = pathlib.Path("custom_components/heatpump_optimizer")

TRIGGER_FILES = ("trigger.py", "device_trigger.py", "triggers.yaml")
CONDITION_FILES = ("condition.py", "device_condition.py", "conditions.yaml")
TRIGGER_SYMS = (
    "async_get_triggers",
    "async_validate_trigger_config",
    "async_attach_trigger",
)
CONDITION_SYMS = (
    "async_get_conditions",
    "async_validate_condition_config",
    "async_condition_from_config",
)
EXPECTED_README_TERMS = (
    "developer.tibber.com",
    "api.open-meteo.com",
    "strutsfarm/ecl110",
    "ha-nuclear-whatif",
    "Home Assistant",
)


def _read_swapins() -> int:
    try:
        for line in pathlib.Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return -1


def main() -> int:
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _read_swapins()

    coord_in = 0
    coord_out = 0
    base_entity_in = 0
    base_entity_out = 0
    trigger_sites = sum(1 for n in TRIGGER_FILES if (PKG / n).exists())
    condition_sites = sum(1 for n in CONDITION_FILES if (PKG / n).exists())

    for py in sorted(PKG.glob("*.py")):
        src = py.read_text()
        tree = ast.parse(src, str(py))
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                bases = [ast.unparse(b) for b in node.bases]
                if any("DataUpdateCoordinator" in b for b in bases):
                    if py.name == "coordinator.py":
                        coord_in += 1
                    else:
                        coord_out += 1
                if any(
                    re.match(r"^(CoordinatorEntity|Entity)(\[|$)", b)
                    for b in bases
                ):
                    if py.name == "entity.py":
                        base_entity_in += 1
                    else:
                        base_entity_out += 1
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name in TRIGGER_SYMS:
                    trigger_sites += 1
                if node.name in CONDITION_SYMS:
                    condition_sites += 1

        if any(f in src for f in TRIGGER_FILES):
            trigger_sites += 1
        if any(f in src for f in CONDITION_FILES):
            condition_sites += 1

    readme = pathlib.Path("README.md").read_text()
    missing_terms = [t for t in EXPECTED_README_TERMS if t not in readme]

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swap1 = _read_swapins()
    tf = (t_proc / t_thr) if t_thr > 0 else 1.0
    load1 = os.getloadavg()[0]
    swapins = (swap1 - swap0) if (swap0 >= 0 and swap1 >= 0) else -1

    print(f"RESULT data_update_coordinator_in_coordinator_py={coord_in} count")
    print(f"RESULT data_update_coordinator_outside_coordinator_py={coord_out} count")
    print(f"RESULT base_entity_in_entity_py={base_entity_in} count")
    print(f"RESULT base_entity_outside_entity_py={base_entity_out} count")
    print(f"RESULT trigger_sites={trigger_sites} count")
    print(f"RESULT condition_sites={condition_sites} count")
    print(f"RESULT readme_missing_service_mentions={len(missing_terms)} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
