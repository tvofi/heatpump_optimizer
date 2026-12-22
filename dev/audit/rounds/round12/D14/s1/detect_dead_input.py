#!/usr/bin/env python3
"""D14-s1 detector for N-dead-input.

Metric: count of CONF_* constants exposed in config_flow.py that are never read
by EntryConfig, coordinator, optimizer, or any consumer module.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_dead_input.py
Expected: dead_conf_keys count on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import re


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Drop consumer reads for one CONF_* key in memory")
    ap.add_argument("--clean", action="store_true", help="Check synthetic wired key")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        ui = {"CONF_FOO"}
        consumers = set() if args.perturb else {"CONF_FOO"}
        dead = len(ui - consumers)
        m = meter.finish()
        _common.emit_results([("ui_conf_keys", len(ui), "count"), ("dead_conf_keys", dead, "count")], m)
        return 0

    pkg = Path("custom_components/heatpump_optimizer")
    cf_txt = (pkg / "config_flow.py").read_text(encoding="utf-8")
    # Also ignore pure UI/flow-control keys.
    ui_only = {
        "CONF_AFTER_SAVE", "CONF_NAME", "CONF_SHOW_ADVANCED", "CONF_CONFIRM_RESET",
        "CONF_RESET_CONFIRM", "CONF_SETUP_MODE", "CONF_SECTION",
        "CONF_DSO_PRODUCT", "CONF_PREFILL_OFFER",
    }
    cf_keys = sorted(set(re.findall(r"\b(CONF_[A-Z0-9_]+)\b", cf_txt)) - ui_only)

    # Read all non-config_flow, non-const, non-strings modules.
    consumer_txt_parts: list[str] = []
    for py in sorted(pkg.glob("*.py")):
        if py.name in ("config_flow.py", "const.py"):
            continue
        consumer_txt_parts.append(py.read_text(encoding="utf-8"))
    consumer_blob = "\n".join(consumer_txt_parts)

    # Build mapping from CONF_FOO -> lowercase attribute name (handles multiline parenthesized strings).
    const_txt = (pkg / "const.py").read_text(encoding="utf-8")
    const_vals: dict[str, str] = {}
    for m_kv in re.finditer(r'^(CONF_[A-Z0-9_]+)(?:\s*:\s*[^=]+)?\s*=\s*\(?\s*"([^"]+)"', const_txt, re.M):
        const_vals[m_kv.group(1)] = m_kv.group(2)

    perturbed_key = cf_keys[0] if (args.perturb and cf_keys) else None
    dead: list[str] = []
    for k in cf_keys:
        if k == perturbed_key:
            dead.append(k)
            continue
        if re.search(rf"\b{k}\b", consumer_blob):
            continue
        val = const_vals.get(k, "")
        if val and re.search(rf"\b{re.escape(val)}\b", consumer_blob):
            continue
        dead.append(k)

    for k in dead:
        print(f"DEAD_CONF {k} val={const_vals.get(k, '?')!r}")

    m = meter.finish()
    _common.emit_results([
        ("ui_conf_keys", len(cf_keys), "count"),
        ("dead_conf_keys", len(dead), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
