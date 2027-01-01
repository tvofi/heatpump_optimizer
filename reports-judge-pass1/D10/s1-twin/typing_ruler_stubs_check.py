#!/usr/bin/env python3
"""Check whether tests/typing_ruler.py guards against shadowing *-stubs packages.

Metric definition: counts third-party packages declared in tests/typing_budgets.json
that ship py.typed yet have a separate *-stubs distribution installed in the active
environment, and whether tests/typing_ruler.py:check_pins() and
find_suppression_surfaces() accept that shadowed environment. With --run-mypy, also
runs tests/typing_ruler.py:run_mypy() against the active environment and (under
--perturb drop-shadow-stubs) against a temporary symlinked venv excluding the
shadowing *-stubs package.

Command: <typing-python> dev/audit/rounds/round13/D10/s1-twin/typing_ruler_stubs_check.py [--perturb {drop-shadow-stubs,reject-shadow-stubs}] [--run-mypy]
Expected (under shadowed typing venv with homeassistant-stubs): shadowing_stubs_installed=1, check_pins_accepts_shadowed_env=1, suppression_surfaces_found=0; with --run-mypy: mypy_error_count=29 -> 0 under --perturb drop-shadow-stubs.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container (4 vCPU, Python 3.14.7)
"""
from __future__ import annotations

import os

# Thread pin before any numeric import (harness contract).
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import contextlib
import importlib.metadata as importlib_metadata
import importlib.util
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from typing import Any
from unittest.mock import patch

sys.path.insert(0, ".")
from tests import typing_ruler


def _read_swapins() -> int:
    try:
        for line in pathlib.Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return -1


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name.lower())


def _has_py_typed(dist_name: str) -> bool:
    try:
        dist = importlib_metadata.distribution(dist_name)
    except importlib_metadata.PackageNotFoundError:
        return False
    files = dist.files or []
    return any(str(f).endswith("py.typed") for f in files)


def _find_shadowing_stubs(third_party: list[str], exclude_stubs: set[str] | None = None) -> list[str]:
    exclude = {_norm(s) for s in (exclude_stubs or set())}
    installed = {_norm(d.metadata["Name"]): d.metadata["Name"] for d in importlib_metadata.distributions() if d.metadata.get("Name")}
    shadows: list[str] = []
    for pkg in sorted(third_party):
        stub_key = f"{_norm(pkg)}-stubs"
        if stub_key in exclude:
            continue
        if stub_key in installed and _has_py_typed(pkg):
            shadows.append(installed[stub_key])
    return shadows


def _build_clean_venv(tmp_root: pathlib.Path, exclude_stubs: set[str]) -> pathlib.Path:
    excluded_norm = {_norm(s) for s in exclude_stubs}
    excluded_prefix = tuple(f"{n.replace('-', '_')}-" for n in excluded_norm)
    site_pkgs = next(pathlib.Path(p) for p in sys.path if p.endswith("site-packages"))
    ver_dir = f"python{sys.version_info.major}.{sys.version_info.minor}"
    venv = tmp_root / "clean-venv"
    dst_sp = venv / "lib" / ver_dir / "site-packages"
    dst_bin = venv / "bin"
    dst_sp.mkdir(parents=True)
    dst_bin.mkdir(parents=True)
    for item in site_pkgs.iterdir():
        name_norm = _norm(item.name)
        if name_norm in excluded_norm or item.name.startswith(excluded_prefix):
            continue
        os.symlink(item, dst_sp / item.name)
    os.symlink(sys.executable, dst_bin / "python3")
    cfg = pathlib.Path(sys.prefix) / "pyvenv.cfg"
    if cfg.is_file():
        (venv / "pyvenv.cfg").write_text(cfg.read_text())
    else:
        (venv / "pyvenv.cfg").write_text(
            f"home = {pathlib.Path(sys.base_prefix) / 'bin'}\n"
            "include-system-site-packages = false\n"
            f"version = {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}\n"
        )
    return dst_bin / "python3"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=["drop-shadow-stubs", "reject-shadow-stubs"], default=None)
    ap.add_argument("--run-mypy", action="store_true")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _read_swapins()

    budget = json.loads((pathlib.Path("tests") / "typing_budgets.json").read_text())
    third_party = list(budget["ruler"]["third_party"])
    raw_shadows = _find_shadowing_stubs(third_party)

    exclude_set = set(raw_shadows) if args.perturb == "drop-shadow-stubs" else set()
    active_shadows = _find_shadowing_stubs(third_party, exclude_stubs=exclude_set)

    # Check typing_ruler.find_suppression_surfaces()
    surfaces = typing_ruler.find_suppression_surfaces()

    # Check typing_ruler.check_pins() (with optional perturbation enforcing stub rejection)
    buf = io.StringIO()
    orig_check_pins = typing_ruler.check_pins
    if args.perturb == "reject-shadow-stubs":
        def _strict_check_pins(report: Any, b: dict, **kwargs: Any) -> bool:
            ok = orig_check_pins(report, b, **kwargs)
            sh = _find_shadowing_stubs(list(b["ruler"]["third_party"]))
            ok &= report.check("no *-stubs package shadows a py.typed third-party dist", not sh, f"found {sh}")
            return bool(ok)
        pin_ctx = patch.object(typing_ruler, "check_pins", _strict_check_pins)
    else:
        pin_ctx = patch.object(typing_ruler, "check_pins", orig_check_pins)

    with pin_ctx, contextlib.redirect_stdout(buf):
        rep = typing_ruler.Report("shadow-stubs probe")
        pins_ok = typing_ruler.check_pins(rep, budget)
        pins_failures = rep.failures

    # Confirm whether selftest checks only requirement_lines (static list), not live dists
    st_src = pathlib.Path("tests/typing_ruler.py").read_text()
    checks_live_stubs = int("homeassistant-stubs" in st_src and "_find_shadowing" in st_src)
    mypy_errors = -1
    mypy_rc = -1
    if args.run_mypy:
        if args.perturb == "drop-shadow-stubs" and raw_shadows:
            with tempfile.TemporaryDirectory() as tmp:
                clean_py = _build_clean_venv(pathlib.Path(tmp), exclude_set)
                proc = subprocess.run(
                    [str(clean_py), "tests/typing_ruler.py", "--mypy"],
                    capture_output=True,
                    text=True,
                    env={k: v for k, v in os.environ.items() if k not in ("MYPYPATH", "PYTHONPATH")},
                )
                mypy_rc = proc.returncode
                combined = (proc.stdout + proc.stderr).splitlines()
                mypy_errors = sum(1 for ln in combined if ": error:" in ln)
                if mypy_errors == 0:
                    m = re.search(r"measured (\d+) error", proc.stdout)
                    if m:
                        mypy_errors = int(m.group(1))
        else:
            mypy_rc, lines = typing_ruler.run_mypy(budget)
            parsed, total = typing_ruler.parse_errors(lines)
            mypy_errors = total

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swap1 = _read_swapins()
    tf = (t_proc / t_thr) if t_thr > 0 else 1.0
    load1 = os.getloadavg()[0]
    swapins = (swap1 - swap0) if (swap0 >= 0 and swap1 >= 0) else -1

    print(f"RESULT raw_shadowing_stubs_installed={len(raw_shadows)} count")
    print(f"RESULT shadowing_stubs_installed={len(active_shadows)} count")
    print(f"RESULT check_pins_ok={int(pins_ok)} flag")
    print(f"RESULT check_pins_failures={pins_failures} count")
    print(f"RESULT check_pins_accepts_shadowed_env={int(bool(pins_ok) and len(active_shadows) > 0)} flag")
    print(f"RESULT suppression_surfaces_found={len(surfaces)} count")
    print(f"RESULT check_pins_checks_live_stubs={checks_live_stubs} flag")
    if args.run_mypy:
        print(f"RESULT mypy_rc={mypy_rc} exit_code")
        print(f"RESULT mypy_error_count={mypy_errors} count")
    print(f"RESULT perturb={args.perturb or 'none'} flag")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
