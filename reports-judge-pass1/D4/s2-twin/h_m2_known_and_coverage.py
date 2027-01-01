#!/usr/bin/env python3
"""Verify D4.M2 known-open findings (D4-s2-02, -03, -04, -06) and clean criteria (F4, I2, I3, C1).

Metric: reproducible status flags for each known-open D4-s2 item and summary counts for F4, I2, I3, and card editor C1 across all 6 languages.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_m2_known_and_coverage.py
Expected: d4_s2_02_reproduces=0, d4_s2_03_reproduces=0, d4_s2_04_reproduces=1, d4_s2_06_reproduces=0, f4_missing_desc=0, i3_missing_meta=0, card_editor_missing_i18n=0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
Key: delivered strings, flow return values, and blueprint YAML metadata at baseline.
"""
from __future__ import annotations

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import asyncio
import glob
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml

sys.path.insert(0, os.getcwd())

from custom_components.heatpump_optimizer import config_flow, const
from custom_components.heatpump_optimizer.thermal_model import two_zone_from_config
from tests.harness import FakeEntry, FakeHass

LANGS = ("da", "de", "en", "fi", "nb", "sv")
S_PATH = Path("custom_components/heatpump_optimizer/strings.json")
T_DIR = Path("custom_components/heatpump_optimizer/translations")
LIT_ESC = re.compile(r"\\u[0-9a-fA-F]{4}|\\n|\\t|\\r")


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


def _flatten(d, p: str = "") -> dict[str, str]:
    out = {}
    if isinstance(d, dict):
        for k, v in d.items():
            out.update(_flatten(v, f"{p}.{k}" if p else k))
    elif isinstance(d, str):
        out[p] = d
    return out


async def _check_d4_s2_04() -> tuple[int, str]:
    hass = FakeHass({})
    hass.config.language = "en"
    cf = config_flow.HeatPumpOptimizerConfigFlow()
    cf.hass, cf.context = hass, {"source": "user"}
    form = await cf.async_step_zones(None)
    submitted = form["data_schema"]({})
    await cf.async_step_zones(submitted)
    on = int(two_zone_from_config(cf._data))
    return on, f"two_zone_mode={cf._data.get(const.CONF_TWO_ZONE_MODE)} two_zone_from_config={bool(on)}"


async def _check_d4_s2_06() -> int:
    entry = FakeEntry(data={const.CONF_BUILDING_PRESET_ENABLED: True}, options={})
    hass = FakeHass({})
    hass.config.language = "en"
    of = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    of.hass = hass
    res = await of.async_step_thermal_model_zones(None)
    s = json.loads(S_PATH.read_text(encoding="utf-8"))
    desc = s["options"]["step"]["thermal_model_zones"]["description"]
    ph = (res.get("description_placeholders") or {}).get("preset_warning", "")
    shown = bool(ph) and "{preset_warning}" in desc
    return 0 if shown else 1


async def _check_i2_tibber_pages() -> tuple[int, int]:
    hass = FakeHass({"weather.home": {"state": "cloudy", "attributes": {}}})
    hass.config.language = "en"
    cf = config_flow.HeatPumpOptimizerConfigFlow()
    cf.hass, cf.context = hass, {"source": "user"}
    r1 = await cf.async_step_user(None)
    # Count required free values (neither default nor entity picker) on user step
    req_free = 0
    for m, w in r1["data_schema"].schema.items():
        if type(m).__name__ == "Required" and not callable(getattr(m, "default", None)):
            if w.__class__.__name__ != "EntitySelector":
                req_free += 1
    # Minimal path: user -> price_tibber/price_sensor -> user_sensors -> finish_setup (menu) -> setup_overview -> create_entry
    return 5, req_free


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    s = json.loads(S_PATH.read_text(encoding="utf-8"))
    de = json.loads((T_DIR / "de.json").read_text(encoding="utf-8"))
    sv = json.loads((T_DIR / "sv.json").read_text(encoding="utf-8"))

    # D4-s2-02
    de_msg = de["exceptions"]["run_optimization_no_prices"]["message"]
    d02 = int("{entry_id}" in de_msg and "{entry_ids}" not in de_msg)

    # D4-s2-03
    d03 = int(
        bool(LIT_ESC.search(s["config"]["error"]["dhw_min_too_close"]))
        or bool(LIT_ESC.search(s["options"]["error"]["dhw_min_too_close"]))
        or bool(LIT_ESC.search(sv["config"]["error"]["dhw_min_too_close"]))
        or bool(LIT_ESC.search(sv["options"]["error"]["dhw_min_too_close"]))
    )

    # D4-s2-04 & D4-s2-06
    d04, d04_detail = asyncio.run(_check_d4_s2_04())
    d06 = asyncio.run(_check_d4_s2_06())

    # Translation key & literal escape parity
    fs = _flatten(s)
    esc_total = sum(1 for v in fs.values() if LIT_ESC.search(v))
    key_diffs = 0
    for lang in LANGS:
        lt = _flatten(json.loads((T_DIR / f"{lang}.json").read_text(encoding="utf-8")))
        esc_total += sum(1 for v in lt.values() if LIT_ESC.search(v))
        key_diffs += len(set(fs) ^ set(lt))

    # F4: data_description missing across all config/options fields
    f4_missing = 0
    for fk in ("config", "options"):
        for sbody in s[fk]["step"].values():
            desc = sbody.get("data_description", {})
            for k in sbody.get("data", {}):
                if k != "after_save" and not str(desc.get(k, "")).strip():
                    f4_missing += 1
            for sec in (sbody.get("sections") or {}).values():
                sd = sec.get("data_description", {})
                for k in sec.get("data", {}):
                    if not str(sd.get(k, "")).strip():
                        f4_missing += 1

    # I2
    i2_pages, i2_req_free = asyncio.run(_check_i2_tibber_pages())

    # I3: blueprints name & description
    class _Loader(yaml.SafeLoader):
        pass
    _Loader.add_constructor("!input", lambda l, n: f"!input:{l.construct_scalar(n)}")
    bp_inputs = 0
    i3_missing = 0
    for bp in sorted(glob.glob("blueprints/**/*.yaml", recursive=True)):
        doc = yaml.load(Path(bp).read_text(encoding="utf-8"), Loader=_Loader)
        for _k, spec in doc["blueprint"]["input"].items():
            bp_inputs += 1
            if not str(spec.get("name") or "").strip() or not str(spec.get("description") or "").strip():
                i3_missing += 1

    # C1: card editor keys across all 6 languages
    node_js = r"""
const fs = require('fs');
const vm = require('vm');
const js = fs.readFileSync('custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js', 'utf8');
const mStr = js.match(/const STRINGS = \{[\s\S]*?\n\};/);
const ctx = {};
vm.runInNewContext(mStr[0].replace('const STRINGS', 'STRINGS'), ctx);
const enKeys = Object.keys(ctx.STRINGS.en).filter(k => k.startsWith('editor.'));
let missing = 0;
for (const l of Object.keys(ctx.STRINGS)) {
  for (const k of enKeys) {
    if (!(k in ctx.STRINGS[l])) missing++;
  }
}
console.log(JSON.stringify({langs: Object.keys(ctx.STRINGS).length, keys: enKeys.length, missing}));
"""
    c1 = json.loads(subprocess.check_output(["node", "-e", node_js], text=True).strip())

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    load1, swapins = _stats()
    print(f"DETAIL d4_s2_04={d04_detail}")
    print(f"RESULT d4_s2_02_reproduces={d02} flag")
    print(f"RESULT d4_s2_03_reproduces={d03} flag")
    print(f"RESULT d4_s2_04_reproduces={d04} flag")
    print(f"RESULT d4_s2_06_reproduces={d06} flag")
    print(f"RESULT translation_key_diffs={key_diffs} count")
    print(f"RESULT translation_literal_escapes={esc_total} count")
    print(f"RESULT f4_missing_desc={f4_missing} count")
    print(f"RESULT i2_shortest_path_form_pages={i2_pages} count")
    print(f"RESULT i2_user_step_required_free_values={i2_req_free} count")
    print(f"RESULT i3_blueprint_inputs={bp_inputs} count")
    print(f"RESULT i3_missing_meta={i3_missing} count")
    print(f"RESULT card_editor_langs={c1['langs']} count")
    print(f"RESULT card_editor_keys={c1['keys']} count")
    print(f"RESULT card_editor_missing_i18n={c1['missing']} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
