#!/usr/bin/env python3
"""D17-s1-twin finding harness (D17-s1-71): OptionsAssistantMixin._render_assistant_export
overwrites base-keyed input validation errors (assistant_one_source, assistant_no_source)
with assistant_brief_failed whenever build_entry_brief raises ValueError.

Metric: count of base error keys returned matching the expected source validation
error (assistant_one_source / assistant_no_source) across valid vs invalid stored
configuration, hooking assistant_flow.OptionsAssistantMixin._render_assistant_export.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/f_assistant_source_error_clobbered.py
Expected: valid stored config returns assistant_one_source and assistant_no_source;
invalid stored config (compressor_modulation='BOGUS_ENUM') returns assistant_brief_failed
instead of preserving assistant_one_source / assistant_no_source.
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

import asyncio
import json
import resource
import sys
import time
from datetime import datetime, timezone

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import harness
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import assistant_flow, config_flow, const
from homeassistant.config_entries import ConfigEntryState

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


async def _run_case(modulation: str, entry_id: str) -> dict:
    cfg = {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_COMPRESSOR_MODULATION: modulation,
    }
    hass = FakeHass({
        "sensor.price": FakeState("0.5", last_updated=T0),
        "weather.home": FakeState("cloudy", last_updated=T0),
        "sensor.indoor": FakeState("20.0", last_updated=T0),
        "sensor.outdoor": FakeState("-5.0", last_updated=T0),
        "ai_task.fake": FakeState("idle", attributes={"supported_features": 1}, last_updated=T0),
    })
    hass.config.language = "en"
    entry = FakeEntry(data=cfg, entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)

    payload = json.dumps({
        "format": "hpo-suggest/1",
        "items": [{"key": "house_heat_loss_coefficient", "value": 0.25, "reason": "test"}],
    })

    seen_in: list[dict | None] = []
    seen_out: list[dict | None] = []
    orig = assistant_flow.OptionsAssistantMixin._render_assistant_export

    async def _wrapped(self, ctx, *, errors=None):
        seen_in.append(dict(errors) if errors else None)
        res = await orig(self, ctx, errors=errors)
        seen_out.append(dict(res.get("errors") or {}))
        return res

    assistant_flow.OptionsAssistantMixin._render_assistant_export = _wrapped  # type: ignore[method-assign]
    try:
        fl_both = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        fl_both.hass = hass
        r_both = await fl_both.async_step_assistant({"assistant_answer": payload, "ai_task_entity": "ai_task.other"})

        fl_none = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        fl_none.hass = hass
        r_none = await fl_none.async_step_assistant({"assistant_answer": "", "ai_task_entity": ""})

        fl_badfmt = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        fl_badfmt.hass = hass
        r_badfmt = await fl_badfmt.async_step_assistant({"assistant_answer": "not json"})

        fl_paste = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        fl_paste.hass = hass
        r_paste = await fl_paste.async_step_assistant({"assistant_answer": payload})
    finally:
        assistant_flow.OptionsAssistantMixin._render_assistant_export = orig  # type: ignore[method-assign]

    return {
        "both_err": dict(r_both.get("errors") or {}),
        "none_err": dict(r_none.get("errors") or {}),
        "badfmt_err": dict(r_badfmt.get("errors") or {}),
        "paste_type": r_paste.get("type"),
        "paste_err": dict(r_paste.get("errors") or {}),
        "seen_in": seen_in,
        "seen_out": seen_out,
    }


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()

    valid = asyncio.run(_run_case("auto", "asst_valid"))
    invalid = asyncio.run(_run_case("BOGUS_ENUM", "asst_invalid"))

    print("INFO valid:", valid)
    print("INFO invalid:", invalid)

    one_src_valid = 1 if valid["both_err"].get("base") == "assistant_one_source" else 0
    one_src_invalid = 1 if invalid["both_err"].get("base") == "assistant_one_source" else 0
    no_src_valid = 1 if valid["none_err"].get("base") == "assistant_no_source" else 0
    no_src_invalid = 1 if invalid["none_err"].get("base") == "assistant_no_source" else 0
    badfmt_preserved = 1 if invalid["badfmt_err"].get("assistant_answer") == "assistant_bad_format" else 0
    paste_succeeds_invalid = 1 if invalid["paste_type"] == "form" and not invalid["paste_err"] else 0

    print(f"RESULT one_source_valid_config={one_src_valid} count")
    print(f"RESULT one_source_invalid_config={one_src_invalid} count")
    print(f"RESULT no_source_valid_config={no_src_valid} count")
    print(f"RESULT no_source_invalid_config={no_src_invalid} count")
    print(f"RESULT bad_format_field_error_preserved={badfmt_preserved} count")
    print(f"RESULT valid_paste_succeeds_despite_bad_brief={paste_succeeds_invalid} count")

    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
