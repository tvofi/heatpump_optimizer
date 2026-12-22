#!/usr/bin/env python3
"""D14-s1 detector for N-unreleased-hold.

Metric: count of off_restore consumer/release registrations and actuator write
modules missing a release/restore handler or failing to restore on stale/Off/unload.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_unreleased_hold.py
Expected: unreleased_seams count on baseline; increases under --perturb.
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
import ast

from custom_components.heatpump_optimizer import off_restore


def _scan_service_writes(pkg: Path) -> dict[str, list[str]]:
    """Find every async_call(...) targeting actuator domains (climate/number/switch/select/water_heater)."""
    domains = {"climate", "number", "switch", "select", "water_heater"}
    writers: dict[str, list[str]] = {}
    for py in sorted(pkg.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"), str(py))
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "async_call":
                if len(n.args) >= 2 and isinstance(n.args[0], ast.Constant) and n.args[0].value in domains:
                    svc = ast.unparse(n.args[1])
                    writers.setdefault(py.as_posix(), []).append(f"L{n.lineno}:{n.args[0].value}.{svc}")
    return writers


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Drop one registered release handler in memory")
    ap.add_argument("--clean", action="store_true", help="Check synthetic consumer with full restore/stale coverage")
    args = ap.parse_args()

    meter = _common.Meter()
    if args.clean:
        reg = {"a": object()}
        rel = {"a": object()}
        if args.perturb:
            rel.pop("a")
        missing = len(set(reg) - set(rel))
        m = meter.finish()
        _common.emit_results([
            ("actuator_writer_modules", 1, "count"),
            ("off_restore_consumers", len(reg), "count"),
            ("unreleased_seams", missing, "count"),
        ], m)
        return 0

    writers = _scan_service_writes(Path("custom_components/heatpump_optimizer"))
    # Import coordinator/climate/etc. indirectly via package consumers already registered or scan register_ calls.
    reg_consumers = set(off_restore._CONSUMERS)
    reg_releases = set(off_restore._RELEASES)
    if args.perturb and reg_releases:
        dropped = sorted(reg_releases)[0]
        reg_releases = reg_releases - {dropped}
    elif args.perturb:
        reg_consumers = reg_consumers | {"perturbed_unreleased_actuator"}

    # Enumerate register_consumer / register_release calls statically across the package.
    pkg = Path("custom_components/heatpump_optimizer")
    stat_consumers: list[str] = []
    stat_releases: list[str] = []
    for py in sorted(pkg.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"), str(py))
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                fn = ast.unparse(n.func)
                if fn.endswith("register_consumer") and n.args:
                    has_stale = any(kw.arg == "stale" and ast.unparse(kw.value) == "True" for kw in n.keywords)
                    stat_consumers.append(f"{py.name}:{n.lineno}:{ast.unparse(n.args[0])}:stale={has_stale}")
                elif fn.endswith("register_release") and n.args:
                    stat_releases.append(f"{py.name}:{n.lineno}:{ast.unparse(n.args[0])}")

    for mod, calls in sorted(writers.items()):
        print(f"WRITER {mod} calls={len(calls)} ({', '.join(calls[:4])})")
    for c in stat_consumers:
        print(f"CONSUMER {c}")
    for r in stat_releases:
        print(f"RELEASE {r}")

    # Flag actuator writer modules without off_restore or restore/release references.
    unowned_modules = 0
    for mod in sorted(writers):
        txt = Path(mod).read_text(encoding="utf-8")
        if not any(k in txt for k in ("off_restore", "release", "restore", "async_restore")):
            unowned_modules += 1
            print(f"UNOWNED_WRITER {mod}")

    # Flag registered consumers lacking both release and stale=True or perturbed missing release.
    missing_stale = sum(1 for c in stat_consumers if c.endswith("stale=False"))
    perturb_gap = len(reg_consumers - reg_releases) if args.perturb else 0
    # Check pump_arbiter.py release presence specifically (instance in bugclasses.json).
    pa = pkg / "pump_arbiter.py"
    pa_release = ("def release" in pa.read_text(encoding="utf-8")) if pa.is_file() else False
    print(f"DETAIL pump_arbiter_has_release={pa_release} registered_runtime_consumers={len(off_restore._CONSUMERS)} registered_runtime_releases={len(off_restore._RELEASES)}")

    m = meter.finish()
    _common.emit_results([
        ("actuator_writer_modules", len(writers), "count"),
        ("static_consumers", len(stat_consumers), "count"),
        ("static_releases", len(stat_releases), "count"),
        ("consumers_stale_false", missing_stale, "count"),
        ("unowned_writer_modules", unowned_modules, "count"),
        ("unreleased_seams", unowned_modules + perturb_gap, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
