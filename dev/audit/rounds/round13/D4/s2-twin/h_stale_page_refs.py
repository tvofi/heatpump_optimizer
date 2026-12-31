#!/usr/bin/env python3
"""Measure stale/wrong options-flow page names inside options.error messages.

Metric: count of options.error entries directing users to a non-existent or wrong options page title (en and across all 6 languages).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_stale_page_refs.py
Expected: stale_error_page_refs_en=2 count, stale_error_page_refs_all_langs=12 count (exact); perturbation moves both down.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
Key: delivered error text resolved via strings.json/translations/*.json when HeatPumpOptimizerOptionsFlow.async_step_entities_metering returns the error code, compared against the actual owning page title from config_flow._OPTION_FIELDS.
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

sys.path.insert(0, os.getcwd())

from custom_components.heatpump_optimizer import config_flow, const
from tests.harness import FakeEntry, FakeHass

LANGS = ("da", "de", "en", "fi", "nb", "sv")
S_PATH = Path("custom_components/heatpump_optimizer/strings.json")
T_DIR = Path("custom_components/heatpump_optimizer/translations")

# (error_key, owning_option_key, wrong_phrase_per_lang)
CHECKS = (
    (
        "freq_control_needs_modulating",
        const.CONF_COMPRESSOR_MODULATION,
        {
            "en": "House and heating system",
            "da": "husets og varmesystemets",
            "de": "Haus und Heizsystem",
            "fi": "talon ja lämmitysjärjestelmän",
            "nb": "hus og varmesystem",
            "sv": "husets och värmesystemets",
        },
    ),
    (
        "flow_meter_needs_probes",
        const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
        {
            "en": "heat pump page",
            "da": "varmepumpesiden",
            "de": "Wärmepumpen-Seite",
            "fi": "lämpöpumppusivulla",
            "nb": "varmepumpesiden",
            "sv": "värmepumpssidan",
        },
    ),
)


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


def _measure(catalogs: dict[str, dict], fields: tuple) -> tuple[int, int, dict[str, str]]:
    owners = {row.key: row.step for row in fields if row.key}
    en_titles = {k: v["title"] for k, v in catalogs["en"]["options"]["step"].items()}
    all_titles = {t.lower() for t in en_titles.values()}
    en_count = 0
    all_count = 0
    details: dict[str, str] = {}
    for err_key, opt_key, phrases in CHECKS:
        actual_step = owners[opt_key]
        actual_title = en_titles[actual_step]
        for lang in LANGS:
            msg = catalogs[lang]["options"]["error"][err_key]
            wrong = phrases[lang]
            if wrong.lower() in msg.lower() and wrong.lower() not in all_titles:
                all_count += 1
                if lang == "en":
                    en_count += 1
                    details[err_key] = f"says={wrong!r} actual={actual_title!r} (step={actual_step})"
    return en_count, all_count, details


async def _trigger_both() -> tuple[dict[str, str], dict[str, str]]:
    hass = FakeHass({})
    hass.config.language = "en"
    entry = FakeEntry(
        data={const.CONF_WEATHER_ENTITY: "weather.home", const.CONF_COMPRESSOR_MODULATION: "on_off"},
        options={},
    )
    of = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    of.hass = hass
    r_freq = await of.async_step_entities_metering({
        "compressor": {
            const.CONF_COMPRESSOR_FREQ_ENTITY: "number.freq",
            const.CONF_FREQ_CONTROL_MODE: "control",
            const.CONF_COMPRESSOR_FREQ_MIN_HZ: 20,
            const.CONF_COMPRESSOR_FREQ_MAX_HZ: 90,
        }
    })
    r_flow = await of.async_step_entities_metering({"flow": {const.CONF_FLOW_METER_ENTITY: "sensor.flow"}})
    return dict(r_freq.get("errors") or {}), dict(r_flow.get("errors") or {})


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    catalogs = {
        lang: json.loads((T_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        for lang in LANGS
    }
    e_freq, e_flow = asyncio.run(_trigger_both())
    assert e_freq.get("freq_control_mode") == "freq_control_needs_modulating", e_freq
    assert e_flow.get("base") == "flow_meter_needs_probes", e_flow

    en_bad, all_bad, details = _measure(catalogs, config_flow._OPTION_FIELDS)
    for k, v in details.items():
        print(f"DETAIL {k}: {v}")

    # Perturbation: replace wrong phrase in freq_control_needs_modulating (all 6 languages) with actual title
    perturbed = json.loads(json.dumps(catalogs))
    actual_step = next(r.step for r in config_flow._OPTION_FIELDS if r.key == const.CONF_COMPRESSOR_MODULATION)
    for lang in LANGS:
        actual_title = perturbed[lang]["options"]["step"][actual_step]["title"]
        wrong = CHECKS[0][2][lang]
        perturbed[lang]["options"]["error"]["freq_control_needs_modulating"] = (
            perturbed[lang]["options"]["error"]["freq_control_needs_modulating"].replace(wrong, actual_title)
        )
    p_en, p_all, _ = _measure(perturbed, config_flow._OPTION_FIELDS)

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    load1, swapins = _stats()
    print(f"RESULT live_freq_error={e_freq['freq_control_mode']} code")
    print(f"RESULT live_flow_error={e_flow['base']} code")
    print(f"RESULT stale_error_page_refs_en={en_bad} count")
    print(f"RESULT stale_error_page_refs_all_langs={all_bad} count")
    print(f"RESULT perturbed_stale_error_page_refs_en={p_en} count")
    print(f"RESULT perturbed_stale_error_page_refs_all_langs={p_all} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
