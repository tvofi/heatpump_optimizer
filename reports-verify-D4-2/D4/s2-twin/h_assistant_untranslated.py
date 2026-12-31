#!/usr/bin/env python3
"""Measure hardcoded English UI chrome rendered by OptionsAssistantMixin across non-English languages.

Metric: count of non-English (da, de, fi, nb, sv) assistant UI chrome slots identical to the English render (excluding the fixed-English LLM prompt).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_assistant_untranslated.py
Expected: english_ui_slots_non_en=30 count (5 languages x 6 UI chrome slots); perturbation moves count down to 25.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
Key: delivered description_placeholders['stage_banner'] and UI headings/messages in description_placeholders['summary'] returned by HeatPumpOptimizerOptionsFlow.async_step_assistant.
"""
from __future__ import annotations

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import asyncio
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.getcwd())

from custom_components.heatpump_optimizer import assistant_flow, config_flow, const
from tests.harness import FakeEntry, FakeHass

NON_EN = ("da", "de", "fi", "nb", "sv")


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


async def _collect_slots(lang: str) -> dict[str, str]:
    entry = FakeEntry(
        data={
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_PRICE_SOURCE: "tibber",
            const.CONF_TIBBER_TOKEN: "tok",
        },
        options={},
    )
    hass = FakeHass({"weather.home": {"state": "cloudy", "attributes": {}}})
    hass.config.language = lang
    of = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    of.hass = hass

    export_res = await of.async_step_assistant(None)
    ans = json.dumps({
        "format": "hpo-suggest/1",
        "items": [
            {"key": "price_weight", "value": 2.0, "reason": "ok"},
            {"key": "unknown_key", "value": 1, "reason": "bad"},
        ],
    })
    review_res = await of.async_step_assistant({"assistant_answer": ans})
    of._assistant_review = {"items": (), "refused": (), "staged_at": datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)}
    staged_res = await of._render_assistant_review()
    with mock.patch.object(assistant_flow, "build_entry_brief", side_effect=ValueError("cap")):
        of._assistant_review = None
        err_res = await of.async_step_assistant(None)

    rev_summary = review_res["description_placeholders"]["summary"]
    return {
        "export_banner": export_res["description_placeholders"]["stage_banner"],
        "brief_err_summary": err_res["description_placeholders"]["summary"],
        "review_banner": review_res["description_placeholders"]["stage_banner"],
        "review_header": rev_summary.splitlines()[0],
        "staged_banner": staged_res["description_placeholders"]["stage_banner"],
        "empty_summary": staged_res["description_placeholders"]["summary"],
    }


async def _measure(en_ref: dict[str, str] | None = None) -> tuple[int, dict[str, dict[str, str]]]:
    en = en_ref if en_ref is not None else await _collect_slots("en")
    same_count = 0
    seen: dict[str, dict[str, str]] = {"en": en}
    for lang in NON_EN:
        got = await _collect_slots(lang)
        seen[lang] = got
        for slot, val in got.items():
            if val == en[slot]:
                same_count += 1
    return same_count, seen


async def _measure_perturbed(en_ref: dict[str, str]) -> int:
    orig = assistant_flow._format_review_summary

    def _localized_summary(items, refused, stored, catalog) -> str:
        text = orig(items, refused, stored, catalog)
        return text.replace("Proposed changes:", "Localized changes:")

    with mock.patch.object(assistant_flow, "_format_review_summary", side_effect=_localized_summary):
        count, _ = await _measure(en_ref)
    return count


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    baseline_count, seen = asyncio.run(_measure())
    perturbed_count = asyncio.run(_measure_perturbed(seen["en"]))
    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    load1, swapins = _stats()

    for slot, val in seen["sv"].items():
        print(f"DETAIL sv.{slot}={val!r}")
    print(f"RESULT non_en_langs={len(NON_EN)} count")
    print(f"RESULT ui_chrome_slots_per_lang={len(seen['en'])} count")
    print(f"RESULT english_ui_slots_non_en={baseline_count} count")
    print(f"RESULT perturbed_english_ui_slots_non_en={perturbed_count} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
