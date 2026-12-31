#!/usr/bin/env python3
"""Measure mislabelled section fields on options.step.entities (D4-criteria I1) and flat ungrouped pages.

Metric: count of fields placed in options.step.entities sections 'credentials' ('Account and weather') or 'indoor' ('Room temperatures') that are neither account/weather nor room-temperature entities.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_entities_section_grouping.py
Expected: mislabelled_entities_fields=12 count (3 price fields in 'Account and weather' + 1 outdoor sensor + 8 space set-point fields in 'Room temperatures'); perturbation moves count down to 9.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
Key: delivered section grouping of HeatPumpOptimizerOptionsFlow.async_step_entities schema under an all-features config, paired with section titles from strings.json.
"""
from __future__ import annotations

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import asyncio
import json
import sys
import time
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.getcwd())

from custom_components.heatpump_optimizer import config_flow, const
from tests.harness import FakeEntry, FakeHass

EXPECTED_IN_CREDENTIALS = frozenset({"name", const.CONF_TIBBER_TOKEN, const.CONF_WEATHER_ENTITY})
EXPECTED_IN_INDOOR = frozenset({const.CONF_INDOOR_TEMP_ENTITY})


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


async def _measure_entities_page() -> tuple[int, dict[str, list[str]]]:
    entry = FakeEntry(
        data={
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_SPACE_SETPOINT_ENTITY: "number.flow",
            const.CONF_SPACE_SETPOINT_UNIT: "flow",
        },
        options={},
    )
    hass = FakeHass({})
    hass.config.language = "en"
    of = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    of.hass = hass
    res = await of.async_step_entities(None)
    sections: dict[str, list[str]] = {}
    for marker, val in res["data_schema"].schema.items():
        inner = getattr(val, "schema", None)
        if inner is not None and hasattr(inner, "schema"):
            sections[str(marker)] = [str(m) for m in inner.schema]
    bad = 0
    for key in sections.get("credentials", []):
        if key not in EXPECTED_IN_CREDENTIALS:
            bad += 1
    for key in sections.get("indoor", []):
        if key not in EXPECTED_IN_INDOOR:
            bad += 1
    return bad, sections


def _flat_page_counts() -> dict[str, int]:
    by_step: dict[str, list] = {}
    for row in config_flow._OPTION_FIELDS:
        by_step.setdefault(row.step, []).append(row)
    return {
        step: len(rows)
        for step, rows in sorted(by_step.items())
        if all(r.group is None for r in rows) and len(rows) >= 12
    }


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    strings = json.loads(Path("custom_components/heatpump_optimizer/strings.json").read_text(encoding="utf-8"))
    base_bad, sections = asyncio.run(_measure_entities_page())
    flat_pages = _flat_page_counts()

    # Perturbation: move the 3 price rows from 'credentials' into their own 'pricing' group in memory
    patched_fields = tuple(
        row._replace(group="pricing")
        if row.step == "entities" and row.group == "credentials"
        else row
        for row in config_flow._OPTION_FIELDS
    )
    with mock.patch.object(config_flow, "_OPTION_FIELDS", patched_fields):
        pert_bad, _ = asyncio.run(_measure_entities_page())

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    load1, swapins = _stats()
    cred_name = strings["options"]["step"]["entities"]["sections"]["credentials"]["name"]
    ind_name = strings["options"]["step"]["entities"]["sections"]["indoor"]["name"]
    print(f"DETAIL credentials={cred_name!r} fields={sections.get('credentials')}")
    print(f"DETAIL indoor={ind_name!r} fields={sections.get('indoor')}")
    print(f"DETAIL flat_pages_ge12={flat_pages}")
    print(f"RESULT mislabelled_entities_fields={base_bad} count")
    print(f"RESULT perturbed_mislabelled_entities_fields={pert_bad} count")
    print(f"RESULT flat_ungrouped_pages_ge12={len(flat_pages)} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
