#!/usr/bin/env python3
"""Measure assistant_brief_failed rendering a placeholder dash ('-') when build_entry_brief raises a non-StoredValueError ValueError.

Metric: count of non-StoredValueError ValueError failures on options.step.assistant whose rendered error names '-' as the stored value to check.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_assistant_brief_error.py
Expected: placeholder_dash_errors=1 count; perturbation moves count to 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
Key: delivered error text formatted from options.error.assistant_brief_failed and description_placeholders returned by HeatPumpOptimizerOptionsFlow.async_step_assistant.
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

from custom_components.heatpump_optimizer import assistant_flow, config_flow, const
from tests.harness import FakeEntry, FakeHass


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


async def _run_case(exc: ValueError) -> tuple[str, str]:
    entry = FakeEntry(
        data={
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_PRICE_SOURCE: "tibber",
            const.CONF_TIBBER_TOKEN: "tok",
        },
        options={},
    )
    hass = FakeHass({})
    hass.config.language = "en"
    of = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    of.hass = hass
    with mock.patch.object(assistant_flow, "build_entry_brief", side_effect=exc):
        res = await of.async_step_assistant(None)
    strings = json.loads(Path("custom_components/heatpump_optimizer/strings.json").read_text(encoding="utf-8"))
    err_key = res["errors"]["base"]
    rendered = strings["options"]["error"][err_key].format(**res["description_placeholders"])
    return res["description_placeholders"]["refused_fields"], rendered


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    cap_err = ValueError("Tuning brief exceeds 8192 B")
    ph_base, msg_base = asyncio.run(_run_case(cap_err))
    count_base = int(ph_base.strip() == "-")

    # Perturbation: patch brief_failure to return a descriptive reason instead of '-'
    with mock.patch.object(assistant_flow, "brief_failure", return_value={"refused_fields": "brief size exceeds 8192 B"}):
        ph_pert, msg_pert = asyncio.run(_run_case(cap_err))
    count_pert = int(ph_pert.strip() == "-")

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    load1, swapins = _stats()
    print(f"DETAIL baseline_rendered={msg_base!r}")
    print(f"DETAIL perturbed_rendered={msg_pert!r}")
    print(f"RESULT placeholder_dash_errors={count_base} count")
    print(f"RESULT perturbed_placeholder_dash_errors={count_pert} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
