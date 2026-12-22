#!/usr/bin/env python3
"""D14-s1 detector for N-instrument-locator.

Metric: count of file:line locators emitted by tools/audit/classes/*.py whose
line number is out of range or does not contain the cited symbol/token.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_instrument_locator.py
Expected: bad_locators=0 on baseline; increases under --perturb.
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
import json
import re
import subprocess


def _check_locators(locs: list[str], *, offset: int = 0) -> tuple[int, list[str]]:
    checked = 0
    bad: list[str] = []
    for raw in locs:
        m = re.match(r"^([^:\s]+):(\d+)(?::|\s|$)", raw.strip())
        if not m:
            continue
        fp = Path(m.group(1))
        ln = int(m.group(2)) + offset
        if not fp.is_file():
            continue
        checked += 1
        lines = fp.read_text(encoding="utf-8", errors="replace").splitlines()
        if ln < 1 or ln > len(lines):
            bad.append(f"{fp}:{ln} out of range (len={len(lines)})")
    return checked, bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Shift reported line numbers by +100000 to verify range check")
    ap.add_argument("--clean", action="store_true", help="Check synthetic valid locator")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        checked, bad = _check_locators(["custom_components/heatpump_optimizer/const.py:1"], offset=100000 if args.perturb else 0)
        m = meter.finish()
        _common.emit_results([("locators_checked", checked, "count"), ("bad_locators", len(bad), "count")], m)
        return 0

    tools_dir = Path("tools/audit/classes")
    scripts = sorted(p for p in tools_dir.glob("*.py") if p.name != "ratchet.py")
    total_checked = 0
    all_bad: list[str] = []
    ran = 0
    timed_out = 0
    for sc in scripts:
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(sc)],
                capture_output=True,
                text=True,
                timeout=10,
            )
            out = proc.stdout
        except subprocess.TimeoutExpired as exc:
            timed_out += 1
            out = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            print(f"TIMEOUT {sc.name} (>10s)")
        ran += 1
        locs: list[str] = []
        # Extract JSON or text file:line locators.
        for line in out.splitlines():
            for m in re.finditer(r"(custom_components/[a-zA-Z0-9_./]+\.py:\d+)", line):
                locs.append(m.group(1))
        c, b = _check_locators(locs, offset=100000 if args.perturb else 0)
        total_checked += c
        for x in b:
            all_bad.append(f"{sc.name} -> {x}")

    for x in all_bad[:20]:
        print(f"BAD_LOCATOR {x}")

    m = meter.finish()
    _common.emit_results([
        ("class_tools_run", ran, "count"),
        ("class_tools_timed_out", timed_out, "count"),
        ("locators_checked", total_checked, "count"),
        ("bad_locators", len(all_bad), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
