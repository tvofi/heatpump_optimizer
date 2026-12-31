"""D10-s2-73 harness: exception-translations message-with-translation audit.

Metric: count of HomeAssistantError/subclass calls passing a positional English message alongside translation_key.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_exception_translations.py
Perturb: --perturb=drop-msg (drops positional message on coordinator._raise_update_failed in memory and source copy)
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  msg_and_tkey_calls=42 count (exact)
  direct_raise_no_tkey=0 count (exact)
  runtime_pos_arg_calls=3 count (exact)
  strings_exceptions_count=89 count (exact)
  exc_tr_ph_mismatches=0 count (exact)
Machine: linux x86_64 shared cloud container (counts are contention-immune).
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import ast
import json
import pathlib
import re
import resource
import sys
import time
from unittest.mock import patch

ROOT = pathlib.Path("custom_components/heatpump_optimizer")
sys.path.insert(0, os.getcwd())
sys.path.insert(0, "tests")

from homeassistant.exceptions import HomeAssistantError  # noqa: E402
from homeassistant.helpers.update_coordinator import UpdateFailed  # noqa: E402

from custom_components.heatpump_optimizer import coordinator as coord_mod, services  # noqa: E402

HA_EXCS = {
    "HomeAssistantError",
    "ServiceValidationError",
    "UpdateFailed",
    "ConfigEntryNotReady",
    "ConfigEntryAuthFailed",
    "ConfigEntryError",
    "IntegrationError",
    "UnsupportedStorageVersionError",
}


def _scan_sources(sources: dict[str, str]) -> tuple[int, int, dict[str, int]]:
    msg_and_tkey = 0
    no_tkey = 0
    per_file: dict[str, int] = {}
    for fname, src in sorted(sources.items()):
        tree = ast.parse(src, filename=fname)
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call):
                fn = node.exc.func
                name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else None)
                if name in HA_EXCS:
                    kws = {kw.arg for kw in node.exc.keywords if kw.arg}
                    if "translation_key" not in kws:
                        no_tkey += 1
            if isinstance(node, ast.Call):
                fn = node.func
                name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else None)
                if name in HA_EXCS:
                    kws = {kw.arg for kw in node.keywords if kw.arg}
                    if "translation_key" in kws and node.args:
                        msg_and_tkey += 1
                        per_file[fname] = per_file.get(fname, 0) + 1
    return msg_and_tkey, no_tkey, per_file


def _translations_check() -> tuple[int, int]:
    strings = json.loads((ROOT / "strings.json").read_text())
    exc = strings.get("exceptions", {})
    mism = 0
    for lf in sorted((ROOT / "translations").glob("*.json")):
        t = json.loads(lf.read_text())
        for k, v in exc.items():
            sp = set(re.findall(r"\{([a-zA-Z0-9_]+)\}", v.get("message", "")))
            tp = set(re.findall(r"\{([a-zA-Z0-9_]+)\}", t.get("exceptions", {}).get(k, {}).get("message", "")))
            if sp != tp:
                mism += 1
    return len(exc), mism


def _runtime_probe(perturb: str) -> int:
    def _clean_update_failed(key: str, _message: str, cause: BaseException | None, **placeholders: str):
        raise UpdateFailed(
            translation_domain="heatpump_optimizer",
            translation_key=key,
            translation_placeholders=placeholders,
        ) from cause

    hits = 0
    ctx = (
        patch.object(coord_mod, "_raise_update_failed", side_effect=_clean_update_failed)
        if perturb == "drop-msg"
        else patch.object(coord_mod, "DOMAIN", "heatpump_optimizer")
    )
    with ctx:
        try:
            coord_mod._raise_update_failed("update_failed", "Error updating data", None, error="boom")
        except HomeAssistantError as err:
            if err.args and err.translation_key:
                hits += 1
        try:
            coord_mod._raise_auth_failed("tibber_auth_failed", "Auth refused", error="401")
        except HomeAssistantError as err:
            if err.args and err.translation_key:
                hits += 1
        err3 = services._refused("run_optimization_no_prices", "entry_1")
        if err3.args and err3.translation_key:
            hits += 1
    return hits


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=["none", "drop-msg"], default="none")
    args = ap.parse_args()

    sources = {p.name: p.read_text() for p in sorted(ROOT.glob("*.py"))}
    if args.perturb == "drop-msg":
        sources["coordinator.py"] = sources["coordinator.py"].replace(
            "raise UpdateFailed(\n        message,\n        translation_domain=DOMAIN,",
            "raise UpdateFailed(\n        translation_domain=DOMAIN,",
            1,
        )

    msg_and_tkey, no_tkey, per_file = _scan_sources(sources)
    rt_hits = _runtime_probe(args.perturb)
    exc_count, tr_mism = _translations_check()

    print(f"RESULT msg_and_tkey_calls={msg_and_tkey} count")
    print(f"RESULT msg_and_tkey_files={len(per_file)} count")
    print(f"RESULT direct_raise_no_tkey={no_tkey} count")
    print(f"RESULT runtime_pos_arg_calls={rt_hits} count")
    print(f"RESULT strings_exceptions_count={exc_count} count")
    print(f"RESULT exc_tr_ph_mismatches={tr_mism} count")
    t_cpu = time.thread_time()
    p_cpu = time.process_time()
    tf = (p_cpu / t_cpu) if t_cpu > 0 else 1.0
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
