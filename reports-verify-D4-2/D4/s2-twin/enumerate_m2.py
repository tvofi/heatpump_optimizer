#!/usr/bin/env python3
"""Enumerate the D4.M2 universe (flows, repairs, blueprints, translations, services, card editors).

Metric: count of D4.M2 universe items emitted one per line.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/enumerate_m2.py
Expected: exact item count (deterministic at a given commit).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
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

import glob
import inspect
import re
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())

import yaml

from custom_components.heatpump_optimizer import config_flow, repairs


def _blueprint_inputs(path: Path) -> list[str]:
    class _InputLoader(yaml.SafeLoader):
        pass

    _InputLoader.add_constructor("!input", lambda loader, node: f"!input:{loader.construct_scalar(node)}")
    doc = yaml.load(path.read_text(encoding="utf-8"), Loader=_InputLoader) or {}
    inputs = ((doc.get("blueprint") or {}).get("input")) or {}
    rel = path.as_posix()
    return [f"blueprint_input:{rel}:{k}" for k in inputs]


def _service_names(path: Path) -> list[str]:
    doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return [f"service:{name}" for name in doc]


def _card_editors(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    found = re.findall(r"^class (HeatpumpOptimizer\w*CardEditor)\s+extends\b", text, re.M)
    return [f"card_editor:{name}" for name in found]


def enumerate_items() -> list[str]:
    items: list[str] = []

    cfg_steps = sorted(
        name.removeprefix("async_step_")
        for name, _ in inspect.getmembers(config_flow.HeatPumpOptimizerConfigFlow)
        if name.startswith("async_step_")
    )
    items.extend(f"config_step:{s}" for s in cfg_steps)

    opt_steps = sorted(
        name.removeprefix("async_step_")
        for name, _ in inspect.getmembers(config_flow.HeatPumpOptimizerOptionsFlow)
        if name.startswith("async_step_")
    )
    items.extend(f"options_step:{s}" for s in opt_steps)

    repair_flows = sorted(
        name
        for name, obj in inspect.getmembers(repairs, inspect.isclass)
        if issubclass(obj, repairs.RepairsFlow) and obj is not repairs.RepairsFlow
        and obj.__module__ == repairs.__name__
    )
    # Include ConfirmRepairFlow handled by async_create_fix_flow for ISSUE_SPACE / fallback
    repair_flows.append("ConfirmRepairFlow")
    items.extend(f"repair_flow:{r}" for r in repair_flows)

    for bp in sorted(glob.glob("blueprints/**/*.yaml", recursive=True)):
        items.extend(_blueprint_inputs(Path(bp)))

    items.append("translation:custom_components/heatpump_optimizer/strings.json")
    for tr in sorted(glob.glob("custom_components/heatpump_optimizer/translations/*.json")):
        items.append(f"translation:{tr}")

    items.extend(_service_names(Path("custom_components/heatpump_optimizer/services.yaml")))
    items.extend(_card_editors(Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js")))
    return items


if __name__ == "__main__":
    for line in enumerate_items():
        print(line)
